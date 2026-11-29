"""Проверки CLI и файловых ошибок."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _bootstrap  # noqa: F401

from weathercli.cli import load_data, main, save_data


class TestFileHandling(unittest.TestCase):
    def test_load_data_reads_floats(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.txt"
            path.write_text(chr(10).join(["1.5", "2"]), encoding="utf-8")
            self.assertEqual(load_data(path), [1.5, 2.0])

    def test_load_data_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                load_data(Path(directory) / "missing.txt")

    def test_load_data_invalid_number(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.txt"
            path.write_text("bad", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_data(path)

    def test_load_data_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.txt"
            path.write_text("", encoding="utf-8")
            self.assertEqual(load_data(path), [])

    def test_load_data_directory_path(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(IsADirectoryError):
                load_data(Path(directory))

    def test_save_data_creates_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "result.txt"
            save_data(path, [1.0, 2.5])
            self.assertEqual(
                path.read_text(encoding="utf-8"),
                chr(10).join(["1.0", "2.5"]) + chr(10),
            )

    def test_main_missing_file_returns_one(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(main(["-i", str(Path(directory) / "missing.txt")]), 1)

    def test_main_invalid_format_returns_three(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.txt"
            source.write_text("not-a-float", encoding="utf-8")
            self.assertEqual(main(["-i", str(source)]), 3)

    def test_main_output_error_returns_two(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            source.write_text(chr(10).join(["1", "2"]), encoding="utf-8")
            output_dir = Path(directory) / "is-a-directory"
            output_dir.mkdir()
            with patch("weathercli.cli.write_log"):
                self.assertEqual(main(["-i", str(source), "-o", str(output_dir)]), 2)


if __name__ == "__main__":
    unittest.main()
