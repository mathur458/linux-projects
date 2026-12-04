## Summary of Changes
Implemented a clean, validated Python calculator module (`calculator.py`) supporting addition and subtraction along with comprehensive unit tests (`test_calculator.py`) on branch `feature/calc`.

## Features Implemented
- `add(a, b)`: Adds two validated numeric inputs (`int` or `float`).
- `subtract(a, b)`: Subtracts `b` from `a` after validating both inputs.
- `_validate_number(value, param_name)`: Rejects booleans, non-numeric types (`TypeError`), and non-finite floats (`NaN`, `inf`, `-inf` -> `ValueError`).

## Files Modified / Added
- `calculator.py` (added)
- `test_calculator.py` (added)

## Testing Performed
- Executed `python3 calculator.py` (`add(12, 8) = 20`, `subtract(12, 8) = 4`)
- Executed `python3 -m unittest -v test_calculator.py` (6/6 unit tests passed)

## How to Reproduce the Changes
1. Clone `https://github.com/mathur458/linux-work.git` and check out `feature/calc`.
2. Run `python3 calculator.py` to execute sample operations.
3. Run `python3 -m unittest -v test_calculator.py` to run the full test suite.
