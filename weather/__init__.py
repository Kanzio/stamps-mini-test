"""Task 2 package: OpenWeatherMap client and daily forecast service."""

from weather.client import OpenWeatherClient
from weather.service import DailyForecast, WeatherForecastService

__all__ = ["DailyForecast", "OpenWeatherClient", "WeatherForecastService"]
