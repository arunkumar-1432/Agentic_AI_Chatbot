import unittest

from tools.calculator import calculate, normalize_expression


class TestCalculator(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(calculate("10 + 5"), 15)

    def test_subtraction(self):
        self.assertEqual(calculate("10 - 5"), 5)

    def test_multiplication(self):
        self.assertEqual(calculate("10 * 5"), 50)

    def test_division(self):
        self.assertEqual(calculate("20 / 5"), 4)

    def test_floor_division(self):
        self.assertEqual(calculate("10 // 3"), 3)

    def test_modulo(self):
        self.assertEqual(calculate("10 % 3"), 1)

    def test_power(self):
        self.assertEqual(calculate("2 ** 3"), 8)

    def test_negative_numbers(self):
        self.assertEqual(calculate("-10 + 5"), -5)

    def test_question_prefix(self):
        self.assertEqual(calculate("What is 50 + 50?"), 100)

    def test_calculate_prefix(self):
        self.assertEqual(calculate("calculate 12 * 3"), 36)

    def test_natural_language_addition(self):
        self.assertEqual(calculate("add 10 and 5"), 15)

    def test_natural_language_subtraction(self):
        self.assertEqual(calculate("subtract 5 from 10"), 5)

    def test_natural_language_multiplication(self):
        self.assertEqual(calculate("multiply 10 by 5"), 50)

    def test_natural_language_division(self):
        self.assertEqual(calculate("divide 20 by 5"), 4)

    def test_decimal_numbers(self):
        self.assertAlmostEqual(calculate("2.5 + 1.5"), 4.0)

    def test_division_by_zero(self):
        with self.assertRaisesRegex(ValueError, "Division by zero"):
            calculate("10 / 0")

    def test_invalid_expression(self):
        with self.assertRaises(ValueError):
            calculate("hello world")

    def test_unsupported_expression(self):
        with self.assertRaises(ValueError):
            calculate("import os")

    def test_empty_expression(self):
        with self.assertRaises(ValueError):
            calculate("")

    def test_expression_too_long(self):
        with self.assertRaisesRegex(ValueError, "short arithmetic"):
            calculate("1" * 101)

    def test_large_exponent(self):
        with self.assertRaisesRegex(ValueError, "Exponent is too large"):
            calculate("2 ** 9")


if __name__ == "__main__":
    unittest.main(verbosity=2)
