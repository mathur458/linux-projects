# Assignment 10 – Submission Documentation (Vibe Coding & Production Handoff)

## 1. AI-Assisted Development Process (Vibe Coding Log)

This document records the actual AI-assisted development workflow executed across this session using Antigravity (Gemini 4 Hydrogen). Only real prompts, code iterations, refactoring diffs, and observed command outputs are recorded.

### 1.1 Initial Prompt Used

The user provided the `Assignment 10 – Vibe Coding` specification requesting:

- A Python CLI application inside `Linux-Assignments-004/Assignment_10_Vibe_Coding/` that fetches a real 5-day weather forecast from a public API (such as OpenWeatherMap) without hardcoded weather data.
- `argparse` CLI support for `--city` and `--units` (`metric` or `imperial`, default `metric`), handling missing arguments and invalid units appropriately.
- Modular separation across `main.py`, `weather.py`, and `test_weather.py` (separating API requests from forecast processing, with error handling, type hints, docstrings, and at least three mocked `pytest` unit tests).
- A production handoff checklist, `requirements.txt`, `.env.example`, `README.md`, and consolidated `submission_documentation.md`.

### 1.2 Initial Generated Implementation (Pass 1)

In the initial pass, the application was generated across `weather.py`, `main.py`, and `test_weather.py`:

- **`weather.py` (Pass 1)**: Implemented `WeatherAPIError`, `DailyForecast`, `get_api_key()`, `fetch_forecast_data()`, `process_five_day_forecast()`, `format_forecast_report()`, and `get_five_day_forecast()`. In Pass 1, `process_five_day_forecast()` grouped entries directly by UTC `dt_txt` strings:

```python
    grouped_by_date: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        dt_txt = entry.get("dt_txt")
        if not isinstance(dt_txt, str) or " " not in dt_txt:
            continue
        date_str = dt_txt.split(" ", 1)[0]
        grouped_by_date.setdefault(date_str, []).append(entry)
...
        chosen = next(
            (item for item in day_entries if item.get("dt_txt", "").endswith("12:00:00")),
            day_entries[0],
        )
```

- **`main.py`**: Implemented `build_parser()`, `parse_args()`, and `main()`.
- **`test_weather.py` (Pass 1)**: Started with 6 unit tests covering forecast selection, `metric`/`imperial` request params, HTTP/timeout error handling, missing API key, and CLI output for `imperial` units.

### 1.3 Debugging & Iterative Improvements

Several real issues were caught and resolved across iterations:

1. **Test coverage gap (Pass 1 -> Pass 2)**:
   - *Issue*: `test_cli_main_success_and_invalid_units` only verified `imperial` (`°F`) CLI output and invalid `--units`, leaving `metric` (`°C`) CLI formatting and missing `--city` (`main.main([])`) unverified.
   - *Fix*: Refactored into parameterized `test_cli_main_success_for_metric_and_imperial` (`("metric", "°C")` and `("imperial", "°F")`) and `test_cli_main_rejects_invalid_units_and_missing_city`, expanding the suite from 6 to 8 tests.
2. **API key configuration & activation debugging**:
   - *Issue*: Testing locally initially failed with `Missing API key` because the key had been placed in `.env.example` instead of `.env`, and then briefly returned `HTTP 401` while the newly created OpenWeatherMap key was propagating (~10–120 min activation window).
   - *Fix*: Moved the key into `.env`, restored `.env.example` to its safe placeholder, added `.gitignore` to exclude `.env` and caches, and re-verified once the OpenWeatherMap key activated.

### 1.4 Refactoring Prompt & Before-and-After Changes (Pass 3)

After reviewing the initial solution against production edge cases and submission feedback, the user asked to finalize the repository for submission and GitHub upload while addressing:
- Using the city's local timezone instead of UTC `12:00:00` when selecting daily midday forecasts.
- Adding `.gitignore` and restoring `.env.example`.
- Running live `200 OK` verification with the activated key and keeping a clean zip without `.env`.

**Before (`weather.py` Pass 1):**
- Grouped entries by `entry["dt_txt"].split(" ", 1)[0]` (UTC calendar date) and matched `dt_txt.endswith("12:00:00")` (UTC noon). For a city like Mumbai (`UTC+05:30`), `12:00:00 UTC` actually corresponds to `17:30` local time, and late-night IST slots roll into the previous UTC date.

**After (`weather.py` Refactored):**
- Added `_parse_entry_local_datetime(entry, tz_offset_seconds)` to convert either `dt` (Unix timestamp) or `dt_txt` into the city's local time using `raw_data["city"]["timezone"]`.
- Updated `process_five_day_forecast()` to group by local calendar date and select the entry closest to **12:00 local noon**:

```python
    for date_str in list(grouped_by_date.keys())[:max_days]:
        day_items = grouped_by_date[date_str]
        _, chosen = min(
            day_items,
            key=lambda pair: abs((pair[0].hour * 60 + pair[0].minute) - 12 * 60),
        )
```

- Added `test_process_five_day_forecast_uses_city_local_timezone` in `test_weather.py` (bringing the suite to **9 tests**), verifying that `06:00 UTC` (`11:30 IST`) is preferred over `12:00 UTC` (`17:30 IST`) and `21:00 UTC` on Dec 5 maps to `2026-12-06` local time.

### 1.5 How the Final Implementation Improved Upon the Initial Version

- **Accurate local-day forecasts**: Moving from raw UTC string splitting to timezone-offset-aware `datetime` grouping shifted Mumbai's selected midday temperatures from `17:30 IST` readings (`27.4°C–27.6°C`) to `11:30 IST` readings (`28.2°C–28.5°C`).
- **Complete error & input handling**: Handles missing/placeholder `.env` keys, empty city strings, invalid `--units`, timeouts, connection errors, invalid JSON, and HTTP `401` / `404` / `429` responses cleanly.
- **Repository & secret hygiene**: Added `.gitignore` and restored `.env.example` so `.env` and cache directories are excluded from Git commits and submission archives.
- **Stronger test suite**: Expanded from 6 to 9 mocked `pytest` tests covering `metric`/`imperial` CLI formatting, argument rejection, API errors, and local timezone grouping.

---

## 2. Testing & Verification Results

### 2.1 Dependency Installation

Installed dependencies from `requirements.txt` on Python 3.13.14:

- `requests==2.34.2`
- `python-dotenv==1.2.4`
- `pytest==9.2.0`

### 2.2 Unit Test Execution (`pytest`)

Executed after the final edit to `weather.py` and `test_weather.py`:

```text
$ PYTHONDONTWRITEBYTECODE=1 pytest -v -o cache_dir=/tmp/pytest_cache_a10
============================= test session starts ==============================
platform darwin -- Python 3.13.14, pytest-9.2.0, pluggy-1.7.0 -- /Library/Frameworks/Python.framework/Versions/3.13/bin/python3
cachedir: /tmp/pytest_cache_a10
rootdir: /Users/deeyamathur/Documents/Linux-Assignments-004/Assignment_10_Vibe_Coding
plugins: platformdirs-4.14.9, anyio-4.15.1
collecting ... 
collected 9 items                                                              

test_weather.py::test_process_five_day_forecast_prefers_midday_and_limits_to_five_days PASSED [ 11%]
test_weather.py::test_fetch_forecast_data_success[metric] PASSED         [ 22%]
test_weather.py::test_fetch_forecast_data_success[imperial] PASSED       [ 33%]
test_weather.py::test_fetch_forecast_data_handles_api_errors PASSED      [ 44%]
test_weather.py::test_get_api_key_missing_raises_error PASSED            [ 55%]
test_weather.py::test_cli_main_success_for_metric_and_imperial[metric-°C] PASSED [ 66%]
test_weather.py::test_cli_main_success_for_metric_and_imperial[imperial-°F] PASSED [ 77%]
test_weather.py::test_cli_main_rejects_invalid_units_and_missing_city PASSED [ 88%]
test_weather.py::test_process_five_day_forecast_uses_city_local_timezone PASSED [100%]

============================== 9 passed in 0.09s ===============================
```

### 2.3 Live API & CLI Verification

Observed terminal outputs after the final refactor using a valid `OPENWEATHER_API_KEY` in local `.env`:

- **Live `metric` run** (`python3 main.py --city Mumbai --units metric`):

```text
5-Day Weather Forecast for Mumbai (metric)
------------------------------------------
2026-12-05 |   29.0°C | Clear (Clear sky)
2026-12-06 |   28.5°C | Clear (Clear sky)
2026-12-07 |   28.4°C | Clear (Clear sky)
2026-12-08 |   28.2°C | Clear (Clear sky)
2026-12-09 |   28.5°C | Clear (Clear sky)
```

*(Note: Because the live run occurred at `22:15 IST` on `2026-12-05`, only late-evening intervals remained for the first partial day `2026-12-05`, while `2026-12-06` through `2026-12-09` selected the `11:30 IST` interval closest to local noon.)*

- **Live `imperial` run** (`python3 main.py --city Mumbai --units imperial`):

```text
5-Day Weather Forecast for Mumbai (imperial)
--------------------------------------------
2026-12-05 |   84.2°F | Clear (Clear sky)
2026-12-06 |   83.3°F | Clear (Clear sky)
2026-12-07 |   83.1°F | Clear (Clear sky)
2026-12-08 |   82.8°F | Clear (Clear sky)
2026-12-09 |   83.3°F | Clear (Clear sky)
```

- **Live unknown city (`HTTP 404`)** (`python3 main.py --city InvalidCityXYZ999 --units metric`):
  - `Error: City 'InvalidCityXYZ999' was not found (HTTP 404).` (exit code `1`)
- **Missing `--city`** (`python3 main.py`):
  - `main.py: error: the following arguments are required: --city` (exit code `2`)
- **Invalid `--units`** (`python3 main.py --city Mumbai --units kelvin`):
  - `main.py: error: argument --units: invalid choice: 'kelvin' (choose from 'metric', 'imperial')` (exit code `2`)
- **Missing API key** (`python3 main.py --city Mumbai --units metric` without `OPENWEATHER_API_KEY`):
  - `Error: Missing API key. Set 'OPENWEATHER_API_KEY' in your environment or .env file.` (exit code `1`)
- **Invalid/inactive API key (`HTTP 401`)** (`OPENWEATHER_API_KEY=invalid_test_key python3 main.py --city Mumbai --units imperial`):
  - `Error: Invalid or inactive OpenWeatherMap API key (HTTP 401).` (exit code `1`)

---

## 3. Production Handoff Checklist

### 1. Environment Variables and API Key Security
- [x] `.env.example` provides the `OPENWEATHER_API_KEY` template with no real credentials.
- [x] `.gitignore` excludes `.env` so secrets are never committed or pushed to GitHub.
- [x] Application reads `OPENWEATHER_API_KEY` at runtime via `python-dotenv` / `os.getenv` and rejects missing or placeholder keys.
- [x] Clean submission archive (`Assignment_10_Vibe_Coding.zip`) excludes `.env` and macOS/Python cache files.

### 2. Required Python Dependencies
- [x] Dependencies declared in `requirements.txt`: `requests>=2.31.0`, `python-dotenv>=1.0.0`, `pytest>=8.0.0`.
- [x] Tested and verified on Python 3.13.14.
- [x] Production note: for larger deployments, `pytest` can be split into a separate `requirements-dev.txt` and runtime versions pinned via `pip freeze`.

### 3. Installation and Deployment Instructions
- [x] `README.md` documents virtual environment setup, `pip install -r requirements.txt`, `.env` creation from `.env.example`, and CLI invocation (`python3 main.py --city Mumbai --units metric`).
- [x] Predictable exit codes (`0` success, `1` configuration/API error, `2` invalid CLI arguments) support automation and scripting.

### 4. Testing and Verification
- [x] 9 mocked `pytest` unit tests pass (`9 passed in 0.09s`) with no live API key required.
- [x] Live OpenWeatherMap `200 OK` forecasts verified for both `metric` (`°C`) and `imperial` (`°F`), plus live `404` and `401` error paths and CLI argument validation.

### 5. Documentation and Maintenance
- [x] Type hints and docstrings included across `weather.py`, `main.py`, and `test_weather.py`.
- [x] `README.md` and `submission_documentation.md` are complete and aligned with the repository files.
- **Ongoing Operational Maintenance (post-handoff):** Monitor OpenWeatherMap `/data/2.5/forecast` rate limits (60 calls/min on the free tier), rotate `OPENWEATHER_API_KEY` if exposed, and apply periodic updates to `requests` and `python-dotenv`.
