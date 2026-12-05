"""Weather API client and 5-day forecast processing module."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import requests
from dotenv import load_dotenv

OPENWEATHER_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
VALID_UNITS = ("metric", "imperial")
DEFAULT_TIMEOUT_SECONDS = 10


class WeatherAPIError(Exception):
    """Raised when configuration, network, or API response errors occur."""


@dataclass(frozen=True)
class DailyForecast:
    """Represents a single day's summarized weather forecast."""

    date: str
    temperature: float
    condition: str
    description: str


def get_api_key(env_var: str = "OPENWEATHER_API_KEY") -> str:
    """Load and return the OpenWeatherMap API key from environment variables.

    Args:
        env_var: Name of the environment variable holding the API key.

    Returns:
        The non-empty API key string.

    Raises:
        WeatherAPIError: If the API key is missing or still set to a placeholder.
    """
    load_dotenv()
    api_key = os.getenv(env_var, "").strip()
    if not api_key or api_key == "your_openweathermap_api_key_here":
        raise WeatherAPIError(
            f"Missing API key. Set '{env_var}' in your environment or .env file."
        )
    return api_key


def fetch_forecast_data(
    city: str,
    api_key: str,
    units: str = "metric",
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Fetch raw 5-day / 3-hour forecast JSON data from OpenWeatherMap.

    Args:
        city: Target city name (e.g., 'Mumbai' or 'London,UK').
        api_key: Valid OpenWeatherMap API key.
        units: Measurement system ('metric' or 'imperial').
        timeout: HTTP request timeout in seconds.

    Returns:
        Parsed JSON dictionary returned by the OpenWeatherMap forecast API.

    Raises:
        WeatherAPIError: On invalid inputs, network failures, HTTP errors,
            or malformed JSON responses.
    """
    cleaned_city = city.strip()
    if not cleaned_city:
        raise WeatherAPIError("City name cannot be empty.")
    if units not in VALID_UNITS:
        raise WeatherAPIError(
            f"Invalid units '{units}'. Choose from: {', '.join(VALID_UNITS)}."
        )
    if not api_key.strip():
        raise WeatherAPIError("API key cannot be empty.")

    params = {
        "q": cleaned_city,
        "appid": api_key.strip(),
        "units": units,
    }

    try:
        response = requests.get(
            OPENWEATHER_FORECAST_URL,
            params=params,
            timeout=timeout,
        )
    except requests.exceptions.Timeout as exc:
        raise WeatherAPIError(
            f"Request timed out after {timeout}s while fetching weather for '{cleaned_city}'."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise WeatherAPIError(
            "Unable to connect to OpenWeatherMap. Check your internet connection."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise WeatherAPIError(f"Weather API request failed: {exc}") from exc

    try:
        payload: dict[str, Any] = response.json()
    except ValueError as exc:
        raise WeatherAPIError(
            f"Received invalid JSON response from weather API (HTTP {response.status_code})."
        ) from exc

    if response.status_code == 401:
        raise WeatherAPIError(
            "Invalid or inactive OpenWeatherMap API key (HTTP 401)."
        )
    if response.status_code == 404:
        raise WeatherAPIError(f"City '{cleaned_city}' was not found (HTTP 404).")
    if response.status_code == 429:
        raise WeatherAPIError("API rate limit exceeded. Please try again later.")
    if not response.ok:
        api_message = payload.get("message", "Unknown API error")
        raise WeatherAPIError(
            f"Weather API error (HTTP {response.status_code}): {api_message}"
        )

    if not isinstance(payload.get("list"), list) or not payload["list"]:
        raise WeatherAPIError("Weather API response did not contain forecast entries.")

    return payload


def _parse_entry_local_datetime(
    entry: dict[str, Any],
    tz_offset_seconds: int,
) -> datetime | None:
    """Convert a forecast entry timestamp to the city's local naive datetime."""
    if "dt" in entry and entry["dt"] is not None:
        try:
            utc_dt = datetime.fromtimestamp(float(entry["dt"]), tz=timezone.utc)
            return (utc_dt + timedelta(seconds=tz_offset_seconds)).replace(tzinfo=None)
        except (TypeError, ValueError, OSError):
            return None

    dt_txt = entry.get("dt_txt")
    if isinstance(dt_txt, str):
        try:
            utc_dt = datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S")
            return utc_dt + timedelta(seconds=tz_offset_seconds)
        except ValueError:
            return None

    return None


def process_five_day_forecast(
    raw_data: dict[str, Any],
    max_days: int = 5,
) -> list[DailyForecast]:
    """Extract one representative forecast per day for up to five local days.

    OpenWeatherMap returns 3-hour interval entries in UTC alongside the city's
    `timezone` offset (in seconds). This function converts timestamps to the
    city's local date and selects the reading closest to local noon (12:00).

    Args:
        raw_data: Raw JSON dictionary from `fetch_forecast_data`.
        max_days: Maximum number of forecast days to return (default: 5).

    Returns:
        Ordered list of `DailyForecast` objects.

    Raises:
        WeatherAPIError: If forecast entries are missing required fields.
    """
    entries = raw_data.get("list")
    if not isinstance(entries, list) or not entries:
        raise WeatherAPIError("No forecast entries available to process.")

    city_info = raw_data.get("city")
    tz_offset_seconds = 0
    if isinstance(city_info, dict) and city_info.get("timezone") is not None:
        try:
            tz_offset_seconds = int(city_info["timezone"])
        except (TypeError, ValueError):
            tz_offset_seconds = 0

    grouped_by_date: dict[str, list[tuple[datetime, dict[str, Any]]]] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        local_dt = _parse_entry_local_datetime(entry, tz_offset_seconds)
        if local_dt is None:
            continue
        date_str = local_dt.strftime("%Y-%m-%d")
        grouped_by_date.setdefault(date_str, []).append((local_dt, entry))

    if not grouped_by_date:
        raise WeatherAPIError("Forecast entries did not contain valid timestamps.")

    daily_forecasts: list[DailyForecast] = []
    for date_str in list(grouped_by_date.keys())[:max_days]:
        day_items = grouped_by_date[date_str]
        _, chosen = min(
            day_items,
            key=lambda pair: abs((pair[0].hour * 60 + pair[0].minute) - 12 * 60),
        )
        try:
            temperature = float(chosen["main"]["temp"])
            weather_list = chosen["weather"]
            if not weather_list:
                raise KeyError("weather")
            condition = str(weather_list[0].get("main", "Unknown"))
            description = str(weather_list[0].get("description", condition)).capitalize()
        except (KeyError, TypeError, ValueError, IndexError) as exc:
            raise WeatherAPIError(
                f"Malformed forecast entry for date '{date_str}'."
            ) from exc

        daily_forecasts.append(
            DailyForecast(
                date=date_str,
                temperature=temperature,
                condition=condition,
                description=description,
            )
        )

    return daily_forecasts


def format_forecast_report(
    city_name: str,
    forecasts: list[DailyForecast],
    units: str = "metric",
) -> str:
    """Format a 5-day forecast list into a human-readable CLI report.

    Args:
        city_name: Resolved city name for display.
        forecasts: Processed list of daily forecasts.
        units: Measurement system ('metric' or 'imperial').

    Returns:
        Formatted multi-line string ready for terminal output.
    """
    unit_symbol = "°C" if units == "metric" else "°F"
    header = f"5-Day Weather Forecast for {city_name} ({units})"
    separator = "-" * len(header)
    lines = [header, separator]
    for item in forecasts:
        lines.append(
            f"{item.date} | {item.temperature:6.1f}{unit_symbol} | "
            f"{item.condition} ({item.description})"
        )
    return "\n".join(lines)


def get_five_day_forecast(
    city: str,
    units: str = "metric",
    api_key: str | None = None,
) -> tuple[str, list[DailyForecast]]:
    """Fetch and process a 5-day weather forecast for a given city.

    Args:
        city: Target city name.
        units: Measurement system ('metric' or 'imperial').
        api_key: Optional API key override; reads from environment if omitted.

    Returns:
        A tuple of `(resolved_city_name, list_of_daily_forecasts)`.
    """
    resolved_key = api_key if api_key is not None else get_api_key()
    raw_data = fetch_forecast_data(city=city, api_key=resolved_key, units=units)
    resolved_city = str(raw_data.get("city", {}).get("name") or city.strip())
    forecasts = process_five_day_forecast(raw_data)
    return resolved_city, forecasts
