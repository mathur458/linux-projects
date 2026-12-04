# Prompts and AI Responses — Assignment 9

All AI interactions below were executed directly with the Antigravity AI Code Generator (`e7fb2d46-c418-42c8-9581-7c8b8a8ca175`).

---

## Stage 1: Initial Code Generation (`initial_code.py`)

### Exact Prompt
> Write a simple, beginner-friendly Python function using pandas that reads a CSV file, accepts a column name, calculates the mean and median of that column, and returns both results. Also include a short `__main__` example reading `'data.csv'` and printing the mean and median of the `'score'` column.

### Actual AI Response
Here is a simple, beginner-friendly Python function using `pandas` to calculate the mean and median of a specified CSV column:

- `pd.read_csv(csv_path)` loads the CSV file into a pandas DataFrame.
- It checks that `column_name` exists in the DataFrame, raising a clear `ValueError` if not.
- `.mean()` and `.median()` compute the average and middle value of the selected column, and `float(...)` converts the results into standard Python numbers.
- The function returns both values as a tuple `(mean_value, median_value)`, which is unpacked in the `if __name__ == "__main__":` block when reading `'data.csv'` and analyzing the `'score'` column.

```python
import pandas as pd


def calculate_mean_and_median(csv_path, column_name):
    """Read a CSV file and return the mean and median of a specified column."""
    df = pd.read_csv(csv_path)

    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found in {csv_path}.")

    mean_value = float(df[column_name].mean())
    median_value = float(df[column_name].median())

    return mean_value, median_value


if __name__ == "__main__":
    mean_score, median_score = calculate_mean_and_median("data.csv", "score")
    print(f"Mean score: {mean_score}")
    print(f"Median score: {median_score}")
```

**Observed Output (`python3 initial_code.py`):**
- `Mean score: 85.75`
- `Median score: 86.5`

---

## Stage 2: Debugging (`broken_code.py` -> `debugged_code.py`)

### Exact Debugging Prompt
> Here is my broken code (`broken_code.py`):
> ```python
> import pandas as pd
>
> def calculate_mean_and_median(csv_path, column_name):
>     """Intentionally broken version: forces the target column to string dtype."""
>     df = pd.read_csv(csv_path, dtype={column_name: str})
>     if column_name not in df.columns:
>         raise ValueError(f"Column '{column_name}' not found in {csv_path}.")
>     mean_value = float(df[column_name].mean())
>     median_value = float(df[column_name].median())
>     return mean_value, median_value
> ```
> When I run `python3 broken_code.py`, I get this exact error:
> ```text
> Traceback (most recent call last):
>   File "/Users/deeyamathur/Desktop/Git_Python_Assignments/Assignment_9_AI_Prompting/broken_code.py", line 18, in <module>
>     mean_score, median_score = calculate_mean_and_median("data.csv", "score")
>   File "/Users/deeyamathur/Desktop/Git_Python_Assignments/Assignment_9_AI_Prompting/broken_code.py", line 11, in calculate_mean_and_median
>     mean_value = float(df[column_name].mean())
>   ...
>   File "/Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13/site-packages/pandas/core/arrays/string_arrow.py", line 619, in _reduce
>     raise TypeError(f"Cannot perform reduction '{name}' with string dtype")
> TypeError: Cannot perform reduction 'mean' with string dtype
> ```
> Identify the problem, explain why it occurred, and provide the corrected Python code (`debugged_code.py`) so that mean and median are calculated correctly even if the column was initially read as strings.

### Actual AI Response
- **Problem and Cause:** `df = pd.read_csv(csv_path, dtype={column_name: str})` forces pandas to load `column_name` (`"score"`) as a string column (`string` dtype) instead of inferring a numeric type. Because `.mean()` and `.median()` are numeric reductions, calling `df[column_name].mean()` raises `TypeError: Cannot perform reduction 'mean' with string dtype`.
- **Fix:**
  1. Remove `dtype={column_name: str}` from `pd.read_csv(csv_path)`.
  2. Convert the target column explicitly using `pd.to_numeric(df[column_name])` before computing `.mean()` and `.median()`.
- **Applied Correction:** Saved in `debugged_code.py` and verified (`Mean score: 85.75`, `Median score: 86.5`).

---

## Stage 3: Refactoring (`statistics.py`)

### Exact Refactoring Prompt
> Please refactor `debugged_code.py` into clean, beginner-friendly, production-quality Python code for `statistics.py` meeting all of these requirements:
> 1. Modular functions: separate CSV reading (e.g. `load_csv_data`) from statistical calculations (e.g. `compute_mean_and_median` and a coordinator `calculate_column_statistics`).
> 2. Appropriate type hints and meaningful docstrings on the module and every function.
> 3. Clear, descriptive variable names.
> 4. Graceful handling with clear error messages for missing files (`FileNotFoundError`), empty datasets, invalid column names (`ValueError`), and non-numeric data.
> 5. Return `(mean_value, median_value)` as `tuple[float, float]`.
> 6. Include an `if __name__ == "__main__":` block and follow PEP 8 / clean Pylint conventions.

### Actual AI Response & Final Changes
The AI produced a modular 4-function design saved directly to `statistics.py`:
- `load_csv_data(csv_path: str | Path) -> pd.DataFrame`
- `compute_mean_and_median(dataframe: pd.DataFrame, column_name: str) -> tuple[float, float]`
- `calculate_column_statistics(csv_path: str | Path, column_name: str) -> tuple[float, float]`
- `main() -> None`

Final verification achieved **10.00/10** under `python3 -m pylint statistics.py` and verified all valid and error-handling paths.
