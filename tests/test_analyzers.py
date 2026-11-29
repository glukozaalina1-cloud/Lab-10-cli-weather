"""Тесты класса WeatherReport."""
import unittest
import _bootstrap  # noqa: F401
from weathercli.analyzers import WeatherReport
from weathercli.factories import create_rainfall_filter

class TestWeatherReport(unittest.TestCase):
    def test_call_len_and_history(self):
        report = WeatherReport([1, 5, 10])
        report(create_rainfall_filter(5))
        self.assertEqual(len(report), 2)
        self.assertEqual(report.history(), ["rainfall_filter"])
    def test_string_representation(self):
        self.assertIn("WeatherReport", str(WeatherReport([1, 2])))
    def test_data_returns_copy(self):
        report = WeatherReport([1, 2])
        data = report.data
        data.append(3)
        self.assertEqual(report.data, [1, 2])

if __name__ == "__main__":
    unittest.main()
