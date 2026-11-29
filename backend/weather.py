
import json
from urllib.request import urlopen
from urllib.parse import urlencode

def get_coordinates(location: str) -> tuple:
    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    url = (
        "https://geocoding-api.open-meteo.com/v1/search?"
        + urlencode(params)
    )

    with urlopen(url, timeout=10) as res:
        data = json.load(res)

    results = data.get("results")

    if not results:
        raise ValueError(f"Location not found: {location}")

    return results[0]["latitude"], results[0]["longitude"]


def weather_risk(lat: float, lon: float) -> dict:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&hourly=temperature_2m,relative_humidity_2m"
        "&past_days=3&forecast_days=1"
    )

    with urlopen(url, timeout=10) as res:
        hourly = json.load(res)["hourly"]

    readings = [
        (t, h)
        for t, h in zip(
            hourly["temperature_2m"],
            hourly["relative_humidity_2m"]
        )
        if t is not None and h is not None
    ]

    return {
        "late_blight_favourable_hours": sum(
            10 <= t <= 25 and h >= 90 for t, h in readings
        ),
        "early_blight_favourable_hours": sum(
            24 <= t <= 29 and h >= 80 for t, h in readings
        ),
        "hours_checked": len(readings),
    }
