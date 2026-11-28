"""HTTP client and API key loader for OpenWeatherMap 5-day forecast."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

HttpGetFn = Callable[[str, float], bytes]


def _default_http_get(url: str, timeout: float) -> bytes:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()


def _load_env_file(env_path: Path) -> None:
    """Load KEY=VALUE lines from .env without overriding existing OS env vars."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        if key and key not in os.environ:
            os.environ[key] = value


class OpenWeatherClient:
    """Fetches 5-day / 3-hour forecast JSON from OpenWeatherMap v2.5."""

    BASE_URL = "https://api.openweathermap.org/data/2.5/forecast"

    def __init__(
        self,
        api_key: str,
        timeout: float = 10.0,
        http_get: HttpGetFn | None = None,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError(
                "OPENWEATHER_API_KEY is not set. Set it in your environment or .env file."
            )
        self._api_key = api_key.strip()
        self._timeout = timeout
        self._http_get: HttpGetFn = http_get if http_get is not None else _default_http_get

    @classmethod
    def from_env(
        cls,
        env_path: Path | None = None,
        http_get: HttpGetFn | None = None,
    ) -> OpenWeatherClient:
        """Create a client using OPENWEATHER_API_KEY from OS env or .env."""
        target_env = env_path or (Path(__file__).resolve().parent.parent / ".env")
        _load_env_file(target_env)
        return cls(
            api_key=os.environ.get("OPENWEATHER_API_KEY", ""),
            http_get=http_get,
        )

    def fetch_forecast(self, city: str = "Jakarta") -> dict[str, Any]:
        """Retrieve raw forecast JSON payload for ``city`` in Celsius."""
        query = urllib.parse.urlencode(
            {"q": city, "units": "metric", "appid": self._api_key}
        )
        url = f"{self.BASE_URL}?{query}"

        try:
            raw_bytes = self._http_get(url, self._timeout)
            payload = json.loads(raw_bytes.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(
                f"OpenWeatherMap API error (HTTP {exc.code}): {self._redact(str(exc.reason))}"
            ) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise RuntimeError(
                f"Failed to reach OpenWeatherMap API: {self._redact(str(exc))}"
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError("Invalid JSON response from OpenWeatherMap API") from exc

        if not isinstance(payload, dict) or not isinstance(payload.get("list"), list):
            raise RuntimeError("Unexpected response format from OpenWeatherMap API")
        return payload

    def _redact(self, text: str) -> str:
        return text.replace(self._api_key, "***")
