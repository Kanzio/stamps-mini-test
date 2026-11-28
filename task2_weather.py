"""Task 2 entrypoint: Display Jakarta's 5-day weather forecast."""

from __future__ import annotations

import sys

from weather import OpenWeatherClient, WeatherForecastService


def main() -> int:
    try:
        client = OpenWeatherClient.from_env()
        service = WeatherForecastService(client)
        daily = service.get_daily_forecast("Jakarta")
        print(service.format_forecast(daily))
        return 0
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
