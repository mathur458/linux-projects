# Assignment 9: Practical (AI Prompting)

## Objective
Demonstrate effective AI-assisted software development: initial code generation, intentional error injection and AI-guided debugging, modular refactoring with type hints and error handling, and static code analysis with Pylint.

## Tools Used
- Python `3.13.14`
- `pandas` (`3.1.1`)
- `pylint` (`4.1.5`)
- Antigravity AI Assistant (subagent conversation `e7fb2d46-c418-42c8-9581-7c8b8a8ca175`)

## What Was Implemented
1. **Initial Generation (`Q1`):** Generated `initial_code.py` from an AI prompt to read `data.csv` and compute mean (`85.75`) and median (`86.5`) for the `score` column.
2. **Intentional Error & AI Debugging (`Q2`):** Created `broken_code.py` forcing `dtype={column_name: str}`, observed `TypeError: Cannot perform reduction 'mean' with string dtype`, sent the exact traceback to the AI assistant, and applied its fix (`pd.to_numeric`) in `debugged_code.py`.
3. **Refactoring (`Q3`):** Refactored into `statistics.py` with separated `load_csv_data`, `compute_mean_and_median`, `calculate_column_statistics`, and `main` functions, full type hints, docstrings, and handling for missing files, empty datasets, missing columns, boolean columns, and non-numeric values.
4. **Static Analysis with Pylint (`Q4`):**
   - Initial run (`/opt/homebrew/bin/pylint` under Python `3.15.2`) scored **8.98/10** with `E0401: Unable to import 'pandas' (import-error)` due to the Python environment mismatch.
   - Running `python3 -m pylint statistics.py` in Python `3.13.14` (where `pandas` is installed) scored **10.00/10** with zero warnings or errors and zero `# pylint: disable` suppressions.

## Verification
```zsh
cd ~/Desktop/Git_Python_Assignments/Assignment_9_AI_Prompting
python3 initial_code.py
python3 debugged_code.py
python3 statistics.py
python3 -m pylint statistics.py
```
