"""Тесты класса WeatherPipeline."""
import unittest
import _bootstrap  # noqa: F401
from weathercli.factories import create_rainfall_filter
from weathercli.pipeline import WeatherPipeline

class TestWeatherPipeline(unittest.TestCase):
    def test_process(self):
        pipeline = WeatherPipeline([create_rainfall_filter(5)])
        self.assertEqual(pipeline.process([1, 5, 10], verbose=False), [5, 10])
    def test_len_and_iteration(self):
        transformer = create_rainfall_filter(5)
        pipeline = WeatherPipeline([transformer])
        self.assertEqual(len(pipeline), 1)
        self.assertEqual(list(pipeline), [transformer])

if __name__ == "__main__":
    unittest.main()
