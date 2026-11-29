"""Точка входа CLI-утилиты для обработки показаний метеостанции."""
from __future__ import annotations
import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Sequence
ROOT = Path(__file__).resolve().parents[2]
from weathercli import __version__
from weathercli.analyzers import WeatherReport
from weathercli.factories import create_celsius_to_fahrenheit, create_pressure_normalizer, create_rainfall_filter
from weathercli.pipeline import WeatherPipeline

def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(description="CLI-утилита для обработки числовых показаний метеостанции.", epilog="Пример: python main.py -i data/input.txt -m process --min-mm 10 -v")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-i", "--input", required=True, help="Путь к входному TXT-файлу.")
    parser.add_argument("-o", "--output", default="data/output.txt", help="Путь к выходному TXT-файлу (по умолчанию: data/output.txt).")
    parser.add_argument("-m", "--mode", choices=("process", "analyze", "stats"), default="process", help="Режим: обработка, анализ или статистика.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Показывать промежуточные шаги конвейера.")
    parser.add_argument("--min-mm", type=float, default=None, help="Оставить показания не меньше указанного порога (мм).")
    parser.add_argument("--reference", type=float, default=None, help="Вычесть опорное значение из каждого показания.")
    parser.add_argument("--to-fahrenheit", action="store_true", help="Преобразовать значения Цельсия в Фаренгейты.")
    return parser.parse_args(argv)

def write_log(level: str, message: str) -> None:
    """Добавляет запись с временной меткой в data/app.log."""
    log_path = ROOT / "data" / "app.log"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(f"[{timestamp}] [{level}] {message}" + chr(10))
    except OSError as exc:
        print(f"Предупреждение: не удалось записать журнал: {exc}", file=sys.stderr)

def load_data(path: Path) -> list[float]:
    """Читает числа из TXT-файла: одно число на строку."""
    if not path.exists():
        raise FileNotFoundError(f"Входной файл не найден: {path}")
    if not path.is_file():
        raise IsADirectoryError(f"Указанный путь не является файлом: {path}")
    # utf-8-sig удаляет необязательный BOM; файл с одним BOM считается пустым.
    content = path.read_text(encoding="utf-8-sig")
    if not content.strip():
        print(f"Предупреждение: файл {path} пуст. Продолжаю с пустым набором данных.")
        write_log("WARNING", f"Входной файл пуст: {path}")
        return []
    values: list[float] = []
    for line_number, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            values.append(float(stripped))
        except ValueError as exc:
            raise ValueError(f"Неверное число в файле {path}, строка {line_number}: {stripped!r}") from exc
    return values

def save_data(path: Path, data: list[float]) -> None:
    """Создаёт родительские каталоги и сохраняет числа в TXT-файл."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(chr(10).join(str(value) for value in data) + (chr(10) if data else ""), encoding="utf-8")

def build_transformers(args: argparse.Namespace):
    """Собирает преобразователи ЛР №8 из заданных пользователем параметров."""
    transformers = []
    if args.to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())
    if args.min_mm is not None:
        transformers.append(create_rainfall_filter(args.min_mm))
    if args.reference is not None:
        transformers.append(create_pressure_normalizer(args.reference))
    return transformers

def mode_process(data: list[float], args: argparse.Namespace) -> list[float]:
    """Обрабатывает данные через класс-конвейер ЛР №8."""
    transformers = build_transformers(args)
    if not transformers:
        print("Предупреждение: фильтры не заданы — возвращаю исходные данные.")
        write_log("WARNING", "Преобразователи не заданы; данные не изменены")
        return data
    logged_transformers = []
    for transformer in transformers:
        def logged_step(values: list[float], current=transformer) -> list[float]:
            write_log("INFO", f"Применён преобразователь: {current.__name__}")
            result = current(values)
            write_log(
                "INFO",
                f"Объём после преобразователя {current.__name__}: {len(result)} значений",
            )
            return result

        logged_step.__name__ = transformer.__name__
        logged_transformers.append(logged_step)
    return WeatherPipeline(logged_transformers).process(data, verbose=args.verbose)

def mode_analyze(data: list[float], args: argparse.Namespace) -> list[float]:
    """Применяет преобразователи через класс-анализатор и показывает историю."""
    report = WeatherReport(data)
    for transformer in build_transformers(args):
        write_log("INFO", f"Анализатор применил преобразователь: {transformer.__name__}")
        report(transformer)
        write_log(
            "INFO",
            f"Объём после преобразователя {transformer.__name__}: {len(report)} значений",
        )
    if not report.history():
        print("Предупреждение: преобразователи не заданы — данные не изменены.")
        write_log("WARNING", "Преобразователи не заданы; анализ выполнен без изменений")
    print(report)
    print(f"Количество значений: {len(report)}")
    print(f"История преобразований: {report.history()}")
    return report.data

def mode_stats(data: list[float]) -> list[float]:
    """Выводит количество, диапазон, среднее и число уникальных показаний."""
    print("Статистика показаний метеостанции:")
    if not data:
        stats = {"count": 0, "unique": 0}
    else:
        stats = {"count": len(data), "min": min(data), "max": max(data), "mean": sum(data) / len(data), "unique": len(set(data))}
    for name, value in stats.items():
        print(f"  {name}: {value}")
        write_log("INFO", f"Статистика {name}: {value}")
    return data

def main(argv: Sequence[str] | None = None) -> int:
    """Запускает CLI и возвращает согласованный код завершения."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск weathercli версии {__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")
    write_log("INFO", f"Выбран режим работы: {args.mode}")
    try:
        input_path = Path(args.input)
        data = load_data(input_path)
        write_log("INFO", f"Загружен файл: {input_path} ({len(data)} значений)")
        print(f"Загружено значений: {len(data)}")
    except (FileNotFoundError, IsADirectoryError, PermissionError) as exc:
        print(f"Ошибка чтения входного файла: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except ValueError as exc:
        print(f"Ошибка формата входных данных: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 3
    except OSError as exc:
        print(f"Ошибка чтения входного файла: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    try:
        if args.mode == "process":
            result = mode_process(data, args)
            output_path = Path(args.output)
            save_data(output_path, result)
            write_log("INFO", f"Результат сохранён: {output_path} ({len(result)} значений)")
            print(f"Результат сохранён в: {output_path}")
        elif args.mode == "analyze":
            result = mode_analyze(data, args)
            output_path = Path(args.output)
            save_data(output_path, result)
            write_log("INFO", f"Результат анализа сохранён: {output_path}")
        elif args.mode == "stats":
            mode_stats(data)
        write_log("INFO", "Работа завершена успешно")
        return 0
    except OSError as exc:
        print(f"Ошибка записи выходного файла: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 2
    except (ValueError, TypeError) as exc:
        print(f"Ошибка обработки данных: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 3

if __name__ == "__main__":
    sys.exit(main())
