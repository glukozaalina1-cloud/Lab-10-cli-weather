"""Тесты декораторов."""
import unittest
import _bootstrap  # noqa: F401
from weathercli.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def add(a, b):
            return a + b
        self.assertEqual(add(2, 3), 5)
        add(1, 1)
        self.assertEqual(add.call_count, 2)
    def test_retry_success_after_failure(self):
        attempts = {"count": 0}
        @retry(times=3)
        def unstable():
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise ValueError("temporary")
            return "ok"
        self.assertEqual(unstable(), "ok")
    def test_retry_raises_after_limit(self):
        @retry(times=2)
        def always_fails():
            raise ValueError("failure")
        with self.assertRaises(ValueError):
            always_fails()

if __name__ == "__main__":
    unittest.main()
