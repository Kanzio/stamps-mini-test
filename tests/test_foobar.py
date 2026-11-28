"""Unit tests for Task 1 (FooBar reverse non-prime sequence)."""

from __future__ import annotations

import unittest

from task1_foobar import FooBarProgram


class FooBarProgramTests(unittest.TestCase):
    def test_is_prime(self) -> None:
        self.assertFalse(FooBarProgram.is_prime(-5))
        self.assertFalse(FooBarProgram.is_prime(0))
        self.assertFalse(FooBarProgram.is_prime(1))
        self.assertTrue(FooBarProgram.is_prime(2))
        self.assertTrue(FooBarProgram.is_prime(3))
        self.assertFalse(FooBarProgram.is_prime(4))
        self.assertTrue(FooBarProgram.is_prime(5))
        self.assertFalse(FooBarProgram.is_prime(91))
        self.assertTrue(FooBarProgram.is_prime(97))

    def test_format_number(self) -> None:
        self.assertEqual(FooBarProgram.format_number(6), "Foo")
        self.assertEqual(FooBarProgram.format_number(10), "Bar")
        self.assertEqual(FooBarProgram.format_number(15), "FooBar")
        self.assertEqual(FooBarProgram.format_number(98), "98")

    def test_build_numbers_1_to_100(self) -> None:
        numbers = FooBarProgram().build_numbers()
        self.assertEqual(len(numbers), 100)
        self.assertEqual(numbers[0], 1)
        self.assertEqual(numbers[-1], 100)

    def test_invalid_range_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            FooBarProgram(start=10, end=1)

    def test_run_matches_expected_output(self) -> None:
        expected = (
            "Bar, Foo, 98, Foo, Bar, 94, Foo, 92, 91, FooBar, "
            "88, Foo, 86, Bar, Foo, 82, Foo, Bar, Foo, 77, 76, FooBar, "
            "74, Foo, Bar, Foo, 68, Foo, Bar, 64, Foo, 62, FooBar, "
            "58, Foo, 56, Bar, Foo, 52, Foo, Bar, 49, Foo, 46, FooBar, "
            "44, Foo, Bar, Foo, 38, Foo, Bar, 34, Foo, 32, FooBar, "
            "28, Foo, 26, Bar, Foo, 22, Foo, Bar, Foo, 16, FooBar, "
            "14, Foo, Bar, Foo, 8, Foo, 4, 1"
        )
        self.assertEqual(FooBarProgram().run(), expected)


if __name__ == "__main__":
    unittest.main()
