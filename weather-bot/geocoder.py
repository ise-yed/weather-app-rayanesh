from dataclasses import dataclass
from typing import Optional

import requests

from config import NOMINATIM_URL, REQUEST_TIMEOUT, USER_AGENT


@dataclass(frozen=True)
class Location:
    name: str
    latitude: float
    longitude: float


class GeocodingError(RuntimeError):
    pass


def get_coordinates(city_name: str) -> Location:
    city_name = city_name.strip()
    if not city_name:
        raise GeocodingError("نام شهر نمی‌تواند خالی باشد.")

    response = requests.get(
        NOMINATIM_URL,
        params={
            "q": city_name,
            "format": "jsonv2",
            "limit": 1,
        },
        headers={"User-Agent": USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()

    results = response.json()
    if not results:
        raise GeocodingError("شهر موردنظر پیدا نشد.")

    item = results[0]
    display_name: Optional[str] = item.get("display_name")
    latitude = float(item["lat"])
    longitude = float(item["lon"])

    return Location(
        name=display_name or city_name,
        latitude=latitude,
        longitude=longitude,
    )
