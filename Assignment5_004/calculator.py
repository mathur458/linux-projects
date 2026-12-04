"""Basic calculator module supporting validated addition and subtraction."""

import math
from typing import Union

Number = Union[int, float]


def _validate_number(value: object, param_name: str) -> float | int:
    """Ensure input is a finite int or float (rejecting booleans and non-numbers)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(
            f"Invalid input for '{param_name}': expected int or float, got {type(value).__name__}."
        )
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        raise ValueError(f"Invalid input for '{param_name}': value must be finite.")
    return value


def add(a: Number, b: Number) -> Number:
    """Return the sum of two validated numbers."""
    x = _validate_number(a, "a")
    y = _validate_number(b, "b")
    return x + y


def subtract(a: Number, b: Number) -> Number:
    """Return the difference (a - b) of two validated numbers."""
    x = _validate_number(a, "a")
    y = _validate_number(b, "b")
    return x - y


if __name__ == "__main__":
    print(f"add(12, 8) = {add(12, 8)}")
    print(f"subtract(12, 8) = {subtract(12, 8)}")
