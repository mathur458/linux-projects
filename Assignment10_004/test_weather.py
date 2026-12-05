"""Unit tests for the 5-day weather CLI application using mocked API responses."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock, patch

import pytest
import requests

import main
import weather


def _sample_forecast_payload() -> dict[str, Any]:
    """Build a realistic multi-day OpenWeatherMap forecast payload."""
    return {
        "city": {"name": "Mumbai"},
        "list": [
            {
                "dt_txt": "2026-12-05 09:00:00",
                "main": {"temp": 29.0},
                "weather": [{"main": "Clear", "description": "clear sky"}],
            },
            {
                "dt_txt": "2026-12-05 12:00:00",
                "main": {"temp": 31.5},
                "weather": [{"main": "Clouds", "description": "few clouds"}],
            },
            {
                "dt_txt": "2026-12-06 12:00:00",
                "main": {"temp": 30.2},
                "weather": [{"main": "Clear", "description": "clear sky"}],
            },
            {
                "dt_txt": "2026-12-07 12:00:00",
                "main": {"temp": 28.4},
                "weather": [{"main": "Rain", "description": "light rain"}],
            },
            {
                "dt_txt": "2026-12-08 12:00:00",
                "main": {"temp": 27.8},
                "weather": [{"main": "Clouds", "description": "scattered clouds"}],
            },
            {
                "dt_txt": "2026-12-09 12:00:00",
                "main": {"temp": 29.6},
                "weather": [{"main": "Clear", "description": "sunny"}],
            },
            {
                "dt_txt": "2026-12-10 12:00:00",
                "main": {"temp": 30.0},
                "weather": [{"main": "Clear", "description": "extra sixth day"}],
            },
        ],
    }


def _mock_response(
    status_code: int,
    payload: dict[str, Any],
) -> MagicMock:
    """Create a mocked `requests.Response` object."""
    response = MagicMock()
    response.status_code = status_code
    response.ok = 200 <= status_code < 300
    response.json.return_value = payload
    return response


def test_process_five_day_forecast_prefers_midday_and_limits_to_five_days() -> None:
    """Ensure processor picks midday readings and caps output at 5 days."""
    forecasts = weather.process_five_day_forecast(_sample_forecast_payload())

    assert len(forecasts) == 5
    assert [item.date for item in forecasts] == [
        "2026-12-05",
        "2026-12-06",
        "2026-12-07",
        "2026-12-08",
        "2026-12-09",
    ]
    assert forecasts[0].temperature == 31.5
    assert forecasts[0].condition == "Clouds"
    assert forecasts[2].description == "Light rain"


@pytest.mark.parametrize("units", ["metric", "imperial"])
def test_fetch_forecast_data_success(units: str) -> None:
    """Verify API request parameters and payload return for valid responses."""
    expected_payload = _sample_forecast_payload()
    mock_resp = _mock_response(200, expected_payload)

    with patch("weather.requests.get", return_value=mock_resp) as mock_get:
        result = weather.fetch_forecast_data(
            city="Mumbai",
            api_key="dummy-key",
            units=units,
        )

    assert result == expected_payload
    mock_get.assert_called_once_with(
        weather.OPENWEATHER_FORECAST_URL,
        params={"q": "Mumbai", "appid": "dummy-key", "units": units},
        timeout=weather.DEFAULT_TIMEOUT_SECONDS,
    )


def test_fetch_forecast_data_handles_api_errors() -> None:
    """Verify 404, 401, and network timeout raise WeatherAPIError."""
    not_found_resp = _mock_response(404, {"cod": "404", "message": "city not found"})
    with patch("weather.requests.get", return_value=not_found_resp):
        with pytest.raises(weather.WeatherAPIError, match="not found"):
            weather.fetch_forecast_data(city="NoSuchCity", api_key="dummy-key")

    unauthorized_resp = _mock_response(401, {"cod": 401, "message": "Invalid API key"})
    with patch("weather.requests.get", return_value=unauthorized_resp):
        with pytest.raises(weather.WeatherAPIError, match="HTTP 401"):
            weather.fetch_forecast_data(city="Mumbai", api_key="bad-key")

    with patch(
        "weather.requests.get",
        side_effect=requests.exceptions.Timeout("timed out"),
    ):
        with pytest.raises(weather.WeatherAPIError, match="timed out"):
            weather.fetch_forecast_data(city="Mumbai", api_key="dummy-key")


def test_get_api_key_missing_raises_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify missing OPENWEATHER_API_KEY raises WeatherAPIError."""
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    with patch("weather.load_dotenv"):
        with pytest.raises(weather.WeatherAPIError, match="Missing API key"):
            weather.get_api_key()


@pytest.mark.parametrize(
    ("units", "expected_symbol"),
    [("metric", "°C"), ("imperial", "°F")],
)
def test_cli_main_success_for_metric_and_imperial(
    units: str,
    expected_symbol: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify CLI prints formatted forecast for both metric and imperial units."""
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-key")
    mock_resp = _mock_response(200, _sample_forecast_payload())

    with patch("weather.load_dotenv"), patch("weather.requests.get", return_value=mock_resp):
        exit_code = main.main(["--city", "Mumbai", "--units", units])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert f"5-Day Weather Forecast for Mumbai ({units})" in captured.out
    assert expected_symbol in captured.out
    assert "2026-12-05" in captured.out


def test_cli_main_rejects_invalid_units_and_missing_city() -> None:
    """Verify argparse rejects invalid --units and missing --city."""
    with pytest.raises(SystemExit) as exc_units:
        main.main(["--city", "Mumbai", "--units", "kelvin"])
    assert exc_units.value.code != 0

    with pytest.raises(SystemExit) as exc_city:
        main.main([])
    assert exc_city.value.code != 0


def test_process_five_day_forecast_uses_city_local_timezone() -> None:
    """Verify forecasts group by city local date and pick closest to local noon."""
    payload = {
        "city": {"name": "Mumbai", "timezone": 19800},  # UTC+05:30
        "list": [
            {
                # 06:00 UTC -> 11:30 IST (closest to 12:00 local noon)
                "dt_txt": "2026-12-05 06:00:00",
                "main": {"temp": 31.0},
                "weather": [{"main": "Clear", "description": "sunny"}],
            },
            {
                # 12:00 UTC -> 17:30 IST
                "dt_txt": "2026-12-05 12:00:00",
                "main": {"temp": 28.0},
                "weather": [{"main": "Clouds", "description": "evening clouds"}],
            },
            {
                # 21:00 UTC on Dec 5 -> 02:30 IST on Dec 6
                "dt_txt": "2026-12-05 21:00:00",
                "main": {"temp": 24.5},
                "weather": [{"main": "Clear", "description": "clear night"}],
            },
        ],
    }

    forecasts = weather.process_five_day_forecast(payload)

    assert len(forecasts) == 2
    assert forecasts[0].date == "2026-12-05"
    assert forecasts[0].temperature == 31.0
    assert forecasts[0].condition == "Clear"
    assert forecasts[1].date == "2026-12-06"
    assert forecasts[1].temperature == 24.5
