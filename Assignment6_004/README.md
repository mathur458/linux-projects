# Assignment 6: Practical (Python Environment)

## Objective
Create an isolated, reproducible Python development environment using `venv` and Poetry, manage runtime and development dependencies, and safely load environment variables from a `.env` file without exposing credentials.

## Tools Used
- Python `3.13.14` (`venv`) and `pip 26.1.2`
- Poetry `2.5.2`
- Runtime dependencies: `pandas` (`3.1.2`), `numpy` (`2.5.5`), `matplotlib` (`3.11.2`), `python-dotenv` (`1.2.4`)
- Development dependencies (`dev` group): `pytest` (`9.2.0`), `black` (`26.10.1`)

## What Was Implemented
1. **Virtual Environment (`venv`):** Created `.venv` with `python3 -m venv .venv`, activated it via `source .venv/bin/activate`, and verified `python` and `pip` paths resolved inside `.venv/bin/`.
2. **Dependency Management (`pip` + `requirements.txt`):** Installed `pandas`, `numpy`, and `matplotlib`, exported exact pinned versions to `requirements.txt` via `pip freeze`, and verified `analysis.py` runs cleanly (`mean=1565.00, std=276.60, max=1950.00`).
3. **Migration to Poetry:** Initialized `pyproject.toml` using `poetry init`, added runtime dependencies (`pandas`, `numpy`, `matplotlib`, `python-dotenv`) and dev dependencies (`pytest`, `black`) using `poetry add --group dev`, generated `poetry.lock`, and verified with `poetry check` (`All set!`) and `poetry show --top-level`.
4. **Environment Configuration (`.env` & `config.py`):** Created `.env.example` and `.gitignore` (excluding `.venv/`, `.env`, `__pycache__/`, `.pytest_cache/`), tested `config.py` with a local `.env` containing dummy credentials, and verified `DATABASE_URL` loads via `python-dotenv` + `os.getenv()` while masking the password in console output.
5. **Clean Submission Hygiene:** After verification and screenshot capture, `.venv/`, `.env`, `__pycache__/`, and `.pytest_cache/` were removed from the submission folder so no virtual environments, caches, or `.env` files are bundled in the deliverables.

## Commands Executed
All executed commands are recorded in `commands_executed.txt`.

## How to Reproduce & Verify
1. Create a `.env` file from the template:
   ```zsh
   cp .env.example .env
   ```
2. **Option A — Using `venv` + `pip`:**
   ```zsh
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   pip install python-dotenv
   python analysis.py
   python config.py
   ```
3. **Option B — Using Poetry:**
   ```zsh
   poetry install
   poetry check
   poetry run python analysis.py
   poetry run python config.py
   poetry run python -m pytest -v
   poetry run black --check analysis.py config.py tests/
   ```
