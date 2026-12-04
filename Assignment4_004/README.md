# Assignment 4: Practical (Git)

Demonstrates Git initialization, branching, 3-way merge with conflict resolution, and annotated tagging.

## Objectives & Tools
- **Tools Used:** Git 2.54.0 (Apple Git-157), Python 3.13.14, macOS Terminal (`zsh`)
- **Objective:** Demonstrate repository initialization, sequential commits, feature branching (`feature/login`), genuine 3-way merge with conflict resolution, and annotated tagging (`v1.0-beta`).

## Status
- Main branch documentation updated for `v1.0-beta`.
- Login module implemented in `login.py` on `feature/login` and integrated via 3-way merge.

## What Was Implemented
1. **Repository Initialization (`main`):** Initialized repository on `main` and created three descriptive commits (`chore: initialize Git repository with project README`, `docs: add assignment objectives and tools to README`, `docs: document baseline status in README`).
2. **Feature Branch (`feature/login`):** Created and switched to `feature/login`, implemented `login.py` with SHA-256 salted credential verification (`authenticate` and `login_prompt`), verified execution with `python3 login.py`, and committed the changes.
3. **3-Way Merge & Conflict Resolution:** Returned to `main`, added a diverging commit updating `README.md`, and ran `git merge --no-ff feature/login`. Resolved the resulting content conflict in `README.md` by retaining both the `main` release note and the `feature/login` status update, then completed the two-parent merge commit.
4. **Annotated Tag (`v1.0-beta`):** Attached an annotated tag `v1.0-beta` to the final merge commit and verified it with `git tag -l` and `git show v1.0-beta`.

## Commands Executed
All commands executed in order are recorded in `commands_executed.txt`. Key workflow commands:
- `git init -b main`
- `git add` / `git commit -m "..."` (3 initial commits on `main`)
- `git checkout -b feature/login`
- `python3 login.py`
- `git commit -m "feat(auth): implement login module and update status"`
- `git checkout main`
- `git commit -am "docs: update release status on main branch"`
- `git merge --no-ff feature/login`
- `git add README.md && git commit -m "merge: integrate feature/login into main with conflict resolution"`
- `git tag -a v1.0-beta -m "Release v1.0-beta: 3-way merge of feature/login into main"`

## Verification
- **Git Graph:** `git log --oneline --graph --all` (saved in `git_log.txt`)
- **Merge Commit:** `git show --stat --format=fuller HEAD` (saved in `merge_verification.txt`)
- **Annotated Tag:** `git tag -l` and `git show v1.0-beta` (saved in `tag_verification.txt`)
- **Python Login Module:** Run `python3 login.py` to test valid and invalid authentication cases.
