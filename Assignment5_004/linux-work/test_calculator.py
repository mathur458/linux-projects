"""Unit tests for the calculator module (compatible with unittest and pytest)."""

import math
import unittest

from calculator import add, subtract


class TestCalculator(unittest.TestCase):
    """Test cases for add and subtract with valid and invalid inputs."""

    def test_add_integers(self) -> None:
        self.assertEqual(add(5, 3), 8)
        self.assertEqual(add(-4, 10), 6)
        self.assertEqual(add(0, 0), 0)

    def test_add_floats(self) -> None:
        self.assertAlmostEqual(add(2.5, 1.25), 3.75)

    def test_subtract_integers(self) -> None:
        self.assertEqual(subtract(10, 4), 6)
        self.assertEqual(subtract(3, 7), -4)
        self.assertEqual(subtract(0, 0), 0)

    def test_subtract_floats(self) -> None:
        self.assertAlmostEqual(subtract(5.5, 2.2), 3.3)

    def test_invalid_types_raise_type_error(self) -> None:
        for bad_val in ("5", None, [1], True, False):
            with self.assertRaises(TypeError):
                add(bad_val, 1)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                subtract(1, bad_val)  # type: ignore[arg-type]

    def test_non_finite_values_raise_value_error(self) -> None:
        for bad_float in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                add(bad_float, 1.0)
            with self.assertRaises(ValueError):
                subtract(1.0, bad_float)


if __name__ == "__main__":
    unittest.main()
