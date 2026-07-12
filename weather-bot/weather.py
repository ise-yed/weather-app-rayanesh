from dataclasses import dataclass

import requests

from config import OPEN_METEO_URL, REQUEST_TIMEOUT


WEATHER_CODES = {
    0: "آسمان صاف",
    1: "عمدتاً صاف",
    2: "نیمه‌ابری",
    3: "ابری",
    45: "مه",
    48: "مه یخ‌زده",
    51: "نم‌نم باران سبک",
    53: "نم‌نم باران متوسط",
    55: "نم‌نم باران شدید",
    56: "نم‌نم یخ‌زده سبک",
    57: "نم‌نم یخ‌زده شدید",
    61: "باران خفیف",
    63: "باران متوسط",
    65: "باران شدید",
    66: "باران یخ‌زده سبک",
    67: "باران یخ‌زده شدید",
    71: "برف خفیف",
    73: "برف متوسط",
    75: "برف شدید",
    77: "دانه برف",
    80: "رگبار خفیف",
    81: "رگبار متوسط",
    82: "رگبار شدید",
    85: "رگبار برفی خفیف",
    86: "رگبار برفی شدید",
    95: "رعدوبرق",
    96: "رعدوبرق همراه تگرگ خفیف",
    99: "رعدوبرق همراه تگرگ شدید",
}


@dataclass(frozen=True)
class WeatherData:
    temperature: float
    humidity: float
    wind_speed: float
    weather_code: int
    description: str


class WeatherError(RuntimeError):
    pass


def get_current_weather(latitude: float, longitude: float) -> WeatherData:
    response = requests.get(
        OPEN_METEO_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
        },
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()

    payload = response.json()
    current = payload.get("current")
    if not current:
        raise WeatherError("اطلاعات آب‌وهوا در دسترس نیست.")

    weather_code = int(current.get("weather_code", -1))
    return WeatherData(
        temperature=float(current["temperature_2m"]),
        humidity=float(current["relative_humidity_2m"]),
        wind_speed=float(current["wind_speed_10m"]),
        weather_code=weather_code,
        description=WEATHER_CODES.get(weather_code, "نامشخص"),
    )
