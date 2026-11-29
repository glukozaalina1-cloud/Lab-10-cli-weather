"""Тесты фабрик-преобразователей."""
import unittest
import _bootstrap  # noqa: F401
from weathercli.factories import create_celsius_to_fahrenheit, create_pipeline, create_pressure_normalizer, create_rainfall_filter

class TestFactories(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        self.assertEqual(create_celsius_to_fahrenheit()([0, 100]), [32, 212])
    def test_rainfall_filter(self):
        self.assertEqual(create_rainfall_filter(10)([2, 10, 15]), [10, 15])
    def test_pressure_normalizer(self):
        self.assertEqual(create_pressure_normalizer(1000)([1005, 990]), [5, -10])
    def test_pipeline(self):
        pipeline = create_pipeline([create_rainfall_filter(5), create_pressure_normalizer(5)])
        self.assertEqual(pipeline([2, 5, 10]), [0, 5])
    def test_empty_input(self):
        self.assertEqual(create_rainfall_filter(1)([]), [])

if __name__ == "__main__":
    unittest.main()
