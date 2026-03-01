"""Weather data via OpenWeatherMap (1000 req/day free). Fallback: wttr.in."""

import logging
import os
import requests

logger = logging.getLogger(__name__)

OWM_BASE = "https://api.openweathermap.org/data/2.5"
CITY = os.getenv("WEATHER_CITY", "Jakarta")


class WeatherFetcher:
    def __init__(self) -> None:
        self._api_key = os.getenv("WEATHER_API_KEY", "")

    def get_current(self) -> dict:
        """Get current weather. Returns dict with temp, description, humidity."""
        if self._api_key:
            return self._get_owm()
        return self._get_wttr()

    def _get_owm(self) -> dict:
        try:
            resp = requests.get(
                f"{OWM_BASE}/weather",
                params={"q": CITY, "appid": self._api_key, "units": "metric"},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            return {
                "city": CITY,
                "temp_c": data["main"]["temp"],
                "feels_like_c": data["main"]["feels_like"],
                "description": data["weather"][0]["description"].capitalize(),
                "humidity": data["main"]["humidity"],
                "source": "OpenWeatherMap",
            }
        except Exception as exc:
            logger.warning("OWM error: %s, falling back to wttr.in", exc)
            return self._get_wttr()

    def _get_wttr(self) -> dict:
        try:
            resp = requests.get(
                f"https://wttr.in/{CITY}?format=j1",
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            current = data["current_condition"][0]
            return {
                "city": CITY,
                "temp_c": float(current["temp_C"]),
                "feels_like_c": float(current["FeelsLikeC"]),
                "description": current["weatherDesc"][0]["value"],
                "humidity": int(current["humidity"]),
                "source": "wttr.in",
            }
        except Exception as exc:
            logger.error("Weather fetch failed: %s", exc)
            return {"city": CITY, "error": str(exc)}

    def format(self, data: dict) -> str:
        if "error" in data:
            return f"🌤 Weather: unavailable"
        return (
            f"🌤 *{data['city']}*: {data['description']}, "
            f"{data['temp_c']:.0f}°C (feels {data['feels_like_c']:.0f}°C), "
            f"Humidity: {data['humidity']}%"
        )
