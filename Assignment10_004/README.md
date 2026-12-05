# Assignment 10 – Weather Forecast CLI (Vibe Coding)

A modular Python CLI application that fetches real 5-day weather forecast data from the OpenWeatherMap 5-Day / 3-Hour Forecast API and displays daily summaries (`date`, `temperature`, and `weather conditions`) grouped in each city's local timezone.

## Project Files

- `main.py` — `argparse` CLI entry point (`--city`, `--units`).
- `weather.py` — OpenWeatherMap API client, timezone-aware 5-day forecast processor, error handling, and report formatter.
- `test_weather.py` — `pytest` unit test suite using mocked API responses.
- `requirements.txt` — Python dependencies (`requests`, `python-dotenv`, `pytest`).
- `.env.example` — Environment variable template (`OPENWEATHER_API_KEY`).
- `.gitignore` — Excludes `.env`, Python caches, `.pytest_cache/`, and local editor/OS files from Git.
- `submission_documentation.md` — Consolidated Vibe Coding log, test & live verification results, and production handoff checklist.

## Installation

1. (Optional) Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure your OpenWeatherMap API key:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and replace `your_openweathermap_api_key_here` with your OpenWeatherMap API key (or export `OPENWEATHER_API_KEY` in your shell). `.gitignore` ensures `.env` is never committed to Git.

## Usage

Run the CLI with `--city` and optional `--units` (`metric` or `imperial`, default `metric`):

```bash
python3 main.py --city Mumbai --units metric
python3 main.py --city Mumbai --units imperial
```

View CLI options:

```bash
python3 main.py --help
```

## Running Tests

Run the mocked unit test suite (no real API key required):

```bash
pytest -v
```
