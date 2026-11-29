import unittest

from profiler import total


class TestTotal(unittest.TestCase):
    def test_sum(self):
        self.assertEqual(total([12, 8]), 20)

    def test_empty(self):
        self.assertEqual(total([]), 0)

    def test_zero(self):
        self.assertEqual(total([0]), 0)

    def test_negative(self):
        with self.assertRaises(ValueError):
            total([-1])


if __name__ == '__main__':
    unittest.main()
