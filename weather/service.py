"""Daily aggregation and terminal formatting for Jakarta weather forecasts."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Any, Sequence

from weather.client import OpenWeatherClient


@dataclass(frozen=True)
class DailyForecast:
    """One representative forecast temperature for a calendar date."""

    forecast_date: date
    temperature: float


class WeatherForecastService:
    """Reduces 3-hour OpenWeatherMap intervals into one reading per day and formats output."""

    def __init__(self, client: OpenWeatherClient, target_hour: int = 12) -> None:
        self._client = client
        self._target_seconds = target_hour * 3600

    def get_daily_forecast(self, city: str = "Jakarta") -> list[DailyForecast]:
        """Fetch and select one temperature per local calendar day."""
        payload = self._client.fetch_forecast(city)
        tz_offset = int(payload.get("city", {}).get("timezone", 0))
        local_tz = timezone(timedelta(seconds=tz_offset))

        slots_by_day: dict[date, list[tuple[datetime, float]]] = defaultdict(list)
        for item in payload["list"]:
            local_dt = self._parse_local_datetime(item, local_tz)
            temp = float(item["main"]["temp"])
            slots_by_day[local_dt.date()].append((local_dt, temp))

        daily: list[DailyForecast] = []
        for day in sorted(slots_by_day):
            _, chosen_temp = min(slots_by_day[day], key=self._distance_to_target_hour)
            daily.append(DailyForecast(forecast_date=day, temperature=chosen_temp))
        return daily

    @staticmethod
    def format_forecast(daily_forecasts: Sequence[DailyForecast]) -> str:
        """Render the daily forecast matching the expected terminal format."""
        lines = ["Weather Forecast:"]
        for entry in daily_forecasts:
            formatted_date = entry.forecast_date.strftime("%a, %d %b %Y")
            lines.append(f"{formatted_date}: {entry.temperature:.2f}°C")
        return "\n".join(lines)

    @staticmethod
    def _parse_local_datetime(item: dict[str, Any], local_tz: timezone) -> datetime:
        if "dt" in item:
            return datetime.fromtimestamp(float(item["dt"]), tz=local_tz)
        utc_dt = datetime.strptime(item["dt_txt"], "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=timezone.utc
        )
        return utc_dt.astimezone(local_tz)

    def _distance_to_target_hour(self, slot: tuple[datetime, float]) -> tuple[int, int]:
        local_dt = slot[0]
        seconds = local_dt.hour * 3600 + local_dt.minute * 60 + local_dt.second
        return (abs(seconds - self._target_seconds), seconds)
