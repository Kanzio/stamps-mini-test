"""Unit tests for Task 2 (Jakarta 5-day weather forecast)."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
import urllib.error
import urllib.parse
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

from weather import DailyForecast, OpenWeatherClient, WeatherForecastService


class OpenWeatherClientTests(unittest.TestCase):
    def test_missing_api_key_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ValueError):
                    OpenWeatherClient.from_env(env_path=Path(tmp_dir) / ".env")

    def test_from_env_reads_dotenv_without_overriding_os_env(self) -> None:
        captured_urls: list[str] = []

        def fake_get(url: str, _timeout: float) -> bytes:
            captured_urls.append(url)
            return json.dumps({"list": []}).encode("utf-8")

        with tempfile.TemporaryDirectory() as tmp_dir:
            env_path = Path(tmp_dir) / ".env"
            env_path.write_text('OPENWEATHER_API_KEY="from_dotenv"\n', encoding="utf-8")

            with patch.dict(os.environ, {}, clear=True):
                OpenWeatherClient.from_env(env_path=env_path, http_get=fake_get).fetch_forecast("Jakarta")

            with patch.dict(os.environ, {"OPENWEATHER_API_KEY": "from_os"}, clear=True):
                OpenWeatherClient.from_env(env_path=env_path, http_get=fake_get).fetch_forecast("Jakarta")

        first_appid = urllib.parse.parse_qs(urllib.parse.urlparse(captured_urls[0]).query)["appid"]
        second_appid = urllib.parse.parse_qs(urllib.parse.urlparse(captured_urls[1]).query)["appid"]
        self.assertEqual(first_appid, ["from_dotenv"])
        self.assertEqual(second_appid, ["from_os"])

    def test_fetch_forecast_builds_url_and_redacts_api_key_on_error(self) -> None:
        captured_urls: list[str] = []

        def fake_get(url: str, _timeout: float) -> bytes:
            captured_urls.append(url)
            return json.dumps({"city": {"timezone": 25200}, "list": []}).encode("utf-8")

        client = OpenWeatherClient(api_key="my-secret-key", http_get=fake_get)
        client.fetch_forecast("Jakarta")

        query = urllib.parse.parse_qs(urllib.parse.urlparse(captured_urls[0]).query)
        self.assertEqual(query["q"], ["Jakarta"])
        self.assertEqual(query["units"], ["metric"])
        self.assertEqual(query["appid"], ["my-secret-key"])

        def failing_get(url: str, _timeout: float) -> bytes:
            raise urllib.error.HTTPError(
                url=url,
                code=401,
                msg="Bad key my-secret-key",
                hdrs=None,  # type: ignore[arg-type]
                fp=io.BytesIO(),
            )

        failing_client = OpenWeatherClient(api_key="my-secret-key", http_get=failing_get)
        with self.assertRaises(RuntimeError) as ctx:
            failing_client.fetch_forecast("Jakarta")
        self.assertNotIn("my-secret-key", str(ctx.exception))

    def test_invalid_or_unexpected_response_raises_runtime_error(self) -> None:
        bad_json_client = OpenWeatherClient(
            api_key="dummy-key",
            http_get=lambda _url, _timeout: b"not-json",
        )
        with self.assertRaises(RuntimeError):
            bad_json_client.fetch_forecast("Jakarta")

        missing_list_client = OpenWeatherClient(
            api_key="dummy-key",
            http_get=lambda _url, _timeout: b'{"city": {}}',
        )
        with self.assertRaises(RuntimeError):
            missing_list_client.fetch_forecast("Jakarta")


class WeatherForecastServiceTests(unittest.TestCase):
    def test_selects_one_temperature_per_local_day_and_formats_output(self) -> None:
        payload = {
            "city": {"timezone": 25200},  # UTC+7 (Jakarta)
            "list": [
                # 2021-04-23 11:00 UTC -> 18:00 WIB (23 Apr)
                {"dt": int(datetime(2021, 4, 23, 11, 0, tzinfo=timezone.utc).timestamp()), "main": {"temp": 16.72}},
                # 2021-04-23 14:00 UTC -> 21:00 WIB (23 Apr)
                {"dt": int(datetime(2021, 4, 23, 14, 0, tzinfo=timezone.utc).timestamp()), "main": {"temp": 15.10}},
                # 2021-04-23 23:00 UTC -> 06:00 WIB (24 Apr)
                {"dt": int(datetime(2021, 4, 23, 23, 0, tzinfo=timezone.utc).timestamp()), "main": {"temp": 17.00}},
                # 2021-04-24 05:00 UTC -> 12:00 WIB (24 Apr, closest to 12:00)
                {"dt": int(datetime(2021, 4, 24, 5, 0, tzinfo=timezone.utc).timestamp()), "main": {"temp": 18.57}},
                # 2021-04-25 05:00 UTC -> 12:00 WIB (25 Apr)
                {"dt": int(datetime(2021, 4, 25, 5, 0, tzinfo=timezone.utc).timestamp()), "main": {"temp": 22.35}},
            ],
        }

        client = OpenWeatherClient(
            api_key="dummy-key",
            http_get=lambda _url, _timeout: json.dumps(payload).encode("utf-8"),
        )
        service = WeatherForecastService(client=client, target_hour=12)
        daily = service.get_daily_forecast("Jakarta")

        self.assertEqual(
            daily,
            [
                DailyForecast(date(2021, 4, 23), 16.72),
                DailyForecast(date(2021, 4, 24), 18.57),
                DailyForecast(date(2021, 4, 25), 22.35),
            ],
        )

        rendered = service.format_forecast(daily)
        self.assertEqual(
            rendered,
            "\n".join(
                [
                    "Weather Forecast:",
                    "Fri, 23 Apr 2021: 16.72°C",
                    "Sat, 24 Apr 2021: 18.57°C",
                    "Sun, 25 Apr 2021: 22.35°C",
                ]
            ),
        )

    def test_falls_back_to_dt_txt_when_dt_is_absent(self) -> None:
        payload = {
            "city": {"timezone": 25200},
            "list": [{"dt_txt": "2021-04-23 05:00:00", "main": {"temp": 29.5}}],
        }
        client = OpenWeatherClient(
            api_key="dummy-key",
            http_get=lambda _url, _timeout: json.dumps(payload).encode("utf-8"),
        )
        daily = WeatherForecastService(client=client).get_daily_forecast("Jakarta")
        self.assertEqual(daily, [DailyForecast(date(2021, 4, 23), 29.5)])


if __name__ == "__main__":
    unittest.main()
