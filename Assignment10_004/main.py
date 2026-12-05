"""Command-line entry point for the 5-day weather forecast CLI."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from weather import (
    VALID_UNITS,
    WeatherAPIError,
    format_forecast_report,
    get_five_day_forecast,
)


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser for the weather CLI.

    Returns:
        Configured `argparse.ArgumentParser` instance.
    """
    parser = argparse.ArgumentParser(
        description="Fetch and display a 5-day weather forecast for a given city.",
    )
    parser.add_argument(
        "--city",
        required=True,
        help="Name of the city to fetch the weather forecast for (e.g., Mumbai).",
    )
    parser.add_argument(
        "--units",
        choices=VALID_UNITS,
        default="metric",
        help="Temperature units: 'metric' (Celsius) or 'imperial' (Fahrenheit). Default: metric.",
    )
    return parser


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments.

    Args:
        argv: Optional sequence of argument strings (defaults to `sys.argv[1:]`).

    Returns:
        Parsed `argparse.Namespace` with `city` and `units` attributes.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.city.strip():
        parser.error("--city must be a non-empty city name.")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    """Run the weather CLI application.

    Args:
        argv: Optional sequence of CLI arguments.

    Returns:
        Exit status code (0 on success, 1 on application/API error).
    """
    args = parse_args(argv)
    try:
        resolved_city, forecasts = get_five_day_forecast(
            city=args.city,
            units=args.units,
        )
        print(format_forecast_report(resolved_city, forecasts, units=args.units))
    except WeatherAPIError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
