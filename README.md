# weather-cli — обработка показаний метеостанции

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-unittest-informational)](https://docs.python.org/3/library/unittest.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

CLI-утилита для чтения, фильтрации, преобразования и анализа числовых показаний метеостанции. Переносит четыре задания ЛР №8 в модульный Python-пакет.

## 1. Вариант и предметная область
**ЛР №8, Closure_4.** Предметная область — показания метеостанции. Перенесены фабрики преобразователей, декораторы `log_calls`, `count_calls`, `retry`, класс `WeatherReport` и `WeatherPipeline`.

## 2. Формат входных данных
Входной тип — `list[float]`. Используется TXT: это плоский список чисел без полей и вложенной структуры, поэтому достаточно хранить по одному числу на строку.

## 3. Структура проекта
```text
weather-cli/
├── .gitignore, LICENSE, README.md, REPORT.md
├── main.py, pyproject.toml, requirements.txt
├── data/ (input.txt, pressure.txt, temperature.txt)
├── examples/demo_usage.sh
├── src/weathercli/ (factories/, decorators/, analyzers/, pipeline/, cli.py)
└── tests/
```

## 4. Требования и установка
Python 3.10+, внешние библиотеки не требуются. Клонирование: `git clone https://github.com/glukozaalina1-cloud/Lab-10-cli-weather.git`. Основной запуск из корня проекта: `python main.py`. Установка проекта в editable-режиме командой `python -m pip install -e .` необязательна и нужна только для использования установленной консольной команды `weather`.

**Windows:** если команда `python` не распознаётся, используйте лаунчер `py` вместо `python` (например, `py main.py --help`). Для команд ниже это также относится к запуску тестов.

## 5. Примеры запуска
```bash
python main.py --help
python main.py --version
python main.py -i data/input.txt -m process --min-mm 10 -v
python main.py -i data/pressure.txt -m process --reference 1000
python main.py -i data/temperature.txt -m process --to-fahrenheit
python main.py -i data/input.txt -m analyze --min-mm 10
python main.py -i data/input.txt -m stats
```

## 6. Пример входного файла
`data/input.txt`, одно вещественное число на строку:
```text
2
10
15
5
20
```
Пустые строки пропускаются; пустой файл даёт предупреждение и пустой список.

## 7. Аргументы CLI
| Аргумент | Тип | По умолчанию | Назначение |
|---|---|---|---|
| `-i`, `--input` | str | обязателен | Входной TXT-файл |
| `-o`, `--output` | str | `data/output.txt` | Файл результата |
| `-m`, `--mode` | выбор | `process` | `process`, `analyze`, `stats` |
| `-v`, `--verbose` | флаг | выключен | Промежуточные шаги конвейера |
| `--version` | флаг | — | Показать версию программы и завершить работу |
| `--min-mm` | float | не задан | Фильтр: оставить значения не ниже порога |
| `--reference` | float | не задан | Вычесть опорное значение из каждого значения |
| `--to-fahrenheit` | флаг | выключен | Перевод Цельсия в Фаренгейты |

## 8. Режимы работы
`process` применяет `WeatherPipeline` и сохраняет результат; `analyze` использует `WeatherReport`, выводит историю и сохраняет результат; `stats` выводит количество, минимум, максимум, среднее и число уникальных значений. Если преобразователи не заданы, выводится предупреждение.

## 9. Тестирование
Тесты запускаются из корневой папки клонированного репозитория или распакованного ZIP-архива. **Устанавливать пакет, задавать `PYTHONPATH` или устанавливать дополнительные библиотеки не требуется.** Используется стандартный модуль `unittest`, входящий в Python.

**Windows PowerShell:**
```powershell
py -m unittest discover tests -v
```

**Linux / macOS:**
```bash
python3 -m unittest discover tests -v
```

Вспомогательный модуль `tests/_bootstrap.py` добавляет каталог `src` в путь поиска Python. Поэтому указанная в задании команда работает непосредственно после клонирования репозитория. Тесты покрывают фабрики, декораторы, анализатор, конвейер и CLI.

Установка `python -m pip install -e .` необязательна и нужна только для дополнительной консольной команды `weather`; для выполнения инструкций этой лабораторной она не требуется.

## 10. Файлы, ошибки и журнал
Пути обрабатываются через `pathlib.Path`, текст — UTF-8. Каталог результата создаётся автоматически. `data/app.log` дополняется в формате `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`. В `process` и `analyze` журналируются каждый преобразователь и количество значений после него; в `stats` — все рассчитанные показатели. При запуске без преобразователей записывается предупреждение.

| Код | Значение |
|---:|---|
| 0 | Успех, в том числе пустой файл |
| 1 | Входной файл отсутствует, является каталогом или не читается |
| 2 | Ошибка записи результата |
| 3 | Неверный формат или ошибка обработки |

## 11. Git и публикация
Публичный репозиторий: https://github.com/glukozaalina1-cloud/Lab-10-cli-weather. Созданы ветки `feature/refactoring` и `feature/cli`; обе слиты в `main` через PR [#1](https://github.com/glukozaalina1-cloud/Lab-10-cli-weather/pull/1) и [#2](https://github.com/glukozaalina1-cloud/Lab-10-cli-weather/pull/2). Исправления логирования и запуска тестов внесены через [PR #3](https://github.com/glukozaalina1-cloud/Lab-10-cli-weather/pull/3). Итоговая документация и отчёт дополнительно обновлены через [PR #4](https://github.com/glukozaalina1-cloud/Lab-10-cli-weather/pull/4). Полный отчёт с аргументами CLI, тестированием, негативными сценариями и примером журнала находится в [REPORT.md](REPORT.md). История проверяется командой `git log --graph --oneline --all`.

## 12. Автор
**Зиганшина Алина Руслановна**, группа **ИТ-3**. GitHub: [glukozaalina1-cloud](https://github.com/glukozaalina1-cloud).
