"""Task 1: Print 1..100 in reverse order, skipping primes and applying Foo/Bar rules."""

from __future__ import annotations

from math import isqrt


class FooBarProgram:
    """Builds, filters, formats, and renders the reverse FooBar sequence."""

    def __init__(self, start: int = 1, end: int = 100) -> None:
        if start > end:
            raise ValueError(f"start ({start}) must be <= end ({end})")
        self._start = start
        self._end = end

    def build_numbers(self) -> list[int]:
        """Create the initial list of integers from start to end inclusive."""
        return list(range(self._start, self._end + 1))

    @staticmethod
    def is_prime(number: int) -> bool:
        """Return True if ``number`` is a prime integer."""
        if number < 2:
            return False
        if number == 2:
            return True
        if number % 2 == 0:
            return False

        for divisor in range(3, isqrt(number) + 1, 2):
            if number % divisor == 0:
                return False
        return True

    @staticmethod
    def format_number(number: int) -> str:
        """Replace multiples of 3 with Foo, 5 with Bar, and both with FooBar."""
        if number % 3 == 0 and number % 5 == 0:
            return "FooBar"
        if number % 3 == 0:
            return "Foo"
        if number % 5 == 0:
            return "Bar"
        return str(number)

    def generate(self) -> list[str]:
        """Return formatted items in reverse order, excluding prime numbers."""
        numbers = self.build_numbers()
        return [
            self.format_number(number)
            for number in reversed(numbers)
            if not self.is_prime(number)
        ]

    def run(self) -> str:
        """Render the sequence horizontally as a comma-separated string."""
        return ", ".join(self.generate())


if __name__ == "__main__":
    print(FooBarProgram().run())
