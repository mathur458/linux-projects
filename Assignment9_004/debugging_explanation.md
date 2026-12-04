# Debugging Explanation — Assignment 9

## Original Error
Running `python3 broken_code.py` produced:
```text
Traceback (most recent call last):
  File "/Users/deeyamathur/Desktop/Git_Python_Assignments/Assignment_9_AI_Prompting/broken_code.py", line 18, in <module>
    mean_score, median_score = calculate_mean_and_median("data.csv", "score")
                               ~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
  File "/Users/deeyamathur/Desktop/Git_Python_Assignments/Assignment_9_AI_Prompting/broken_code.py", line 11, in calculate_mean_and_median
    mean_value = float(df[column_name].mean())
                       ~~~~~~~~~~~~~~~~~~~~^^
  ...
  File "/Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13/site-packages/pandas/core/arrays/string_arrow.py", line 619, in _reduce
    raise TypeError(f"Cannot perform reduction '{name}' with string dtype")
TypeError: Cannot perform reduction 'mean' with string dtype
```

## Why It Occurred
`broken_code.py` passed `dtype={column_name: str}` to `pd.read_csv()`, forcing pandas 3.1.1 to store the numeric `score` column as Arrow-backed strings instead of `int64`. Calling `.mean()` on a string column is undefined and raises `TypeError`.

## Changes Made in `debugged_code.py`
1. Removed `dtype={column_name: str}` from `pd.read_csv(csv_path)`.
2. Added `numeric_series = pd.to_numeric(df[column_name])` before calling `.mean()` and `.median()`.

## Successful Execution Output (`python3 debugged_code.py`)
```text
Mean score: 85.75
Median score: 86.5
```
