# Assignment 5: Project (GitHub Collaboration)

## Objective
Simulate a real open-source collaboration workflow using GitHub repositories, branches, Conventional Commits, Pull Requests, code review, and PR merging.

## Tools Used
- Git `2.54.0`
- GitHub CLI (`gh`) authenticated as `mathur458`
- Python `3.13.14` (`unittest`)

## What Was Implemented (Q1–Q4 Completed)
1. **Repository Setup & Branching (`Q1`):**
   - Initialized `https://github.com/mathur458/linux-work` with a baseline `main` commit (`896c612`).
   - Cloned locally into `Assignment_5_Collaboration/linux-work/`, configured `upstream` remote (`https://github.com/mathur458/linux-work.git`), and created & checked out `feature/calc`.
   - *Note on Fork:* GitHub does not permit an account to fork its own personal repository into the same account, so `mathur458/linux-work` was used directly.
2. **Calculator Implementation & Conventional Commits (`Q2`):**
   - `aa1dcc7` — `feat: add addition function with input validation` (`calculator.py`)
   - `92d9b60` — `feat: add subtraction function` (`calculator.py`)
   - `222e90f` — `test: add calculator function tests` (`test_calculator.py`)
   - Verified `python3 calculator.py` and `python3 -m unittest -v test_calculator.py` (`Ran 6 tests in 0.000s`, `OK`).
3. **Push & Pull Request (`Q3`):**
   - Pushed `feature/calc` to `origin`.
   - Opened Pull Request #1 (`feature/calc` -> `main`): https://github.com/mathur458/linux-work/pull/1.
4. **Code Review & Merge (`Q4`):**
   - Submitted a real PR code review comment (`PRR_kwDOWA9Guc8AAAABcS8Mog`) on PR #1 checking `_validate_number`, type hints, docstrings, and unit tests. *(Single-account constraint: GitHub disallows self-approval on one's own PR, so the review was posted with `COMMENTED` state under `mathur458`.)*
   - Merged PR #1 into `main` via GitHub merge commit `17a8e80bfb94ee0e99650ea604085b0500bd7535` (`2026-12-04T17:47:24Z`).
   - Pulled `main` locally and re-verified `calculator.py` and all 6 unit tests on `main`.

## Verification
```zsh
cd ~/Desktop/Linux-Assignments-004/Assignment_5_Collaboration/linux-work
git log --oneline --graph --all
python3 calculator.py
python3 -m unittest -v test_calculator.py
gh pr view 1 -R mathur458/linux-work --json state,mergedAt,mergeCommit,reviews
```
