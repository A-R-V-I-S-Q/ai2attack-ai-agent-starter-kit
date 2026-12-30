"""
The agent's HANDS.

A "tool" is just a normal Python function that the AI model is allowed to ask
the application to run. The model itself cannot look up live weather — its
knowledge is frozen in time. So we give it a hand: get_weather().

The brain (the LLM) decides WHEN to call this and with WHAT city.
The hand (this function) actually goes to the internet and fetches the answer.
"""

import requests


def get_weather(city: str) -> str:
    """Look up current weather for a city using the free Open-Meteo API.

    No API key needed. Two network calls:
      1. Geocode the city name -> latitude + longitude
      2. Fetch current weather at those coordinates
    """
    if not city or not city.strip():
        return "Please provide a city name."

    city = city.strip()

    # Step 1: city name -> coordinates
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=15,
        )
        geo.raise_for_status()
        results = geo.json().get("results") or []
    except Exception as exc:
        return f"Could not look up '{city}': {exc}"

    if not results:
        return f"I could not find a city called '{city}'."

    place = results[0]
    lat = place["latitude"]
    lon = place["longitude"]
    nice_name = ", ".join(
        p for p in [place.get("name"), place.get("admin1"), place.get("country")] if p
    )

    # Step 2: coordinates -> current weather
    try:
        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                "timezone": "auto",
            },
            timeout=15,
        )
        weather.raise_for_status()
        current = weather.json().get("current", {})
    except Exception as exc:
        return f"Could not fetch weather for {nice_name}: {exc}"

    temperature = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    code = current.get("weather_code")
    description = _weather_code_to_text(code)

    return (
        f"Weather in {nice_name}: {description}, "
        f"{temperature}C, humidity {humidity}%, wind {wind} km/h."
    )


# Open-Meteo weather codes: https://open-meteo.com/en/docs
_WEATHER_CODES = {
    0: "clear sky",
    1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "foggy", 48: "depositing rime fog",
    51: "light drizzle", 53: "moderate drizzle", 55: "dense drizzle",
    61: "light rain", 63: "moderate rain", 65: "heavy rain",
    71: "light snow", 73: "moderate snow", 75: "heavy snow",
    77: "snow grains",
    80: "light rain showers", 81: "moderate rain showers", 82: "violent rain showers",
    85: "light snow showers", 86: "heavy snow showers",
    95: "thunderstorm",
    96: "thunderstorm with light hail", 99: "thunderstorm with heavy hail",
}


def _weather_code_to_text(code):
    try:
        return _WEATHER_CODES.get(int(code), "unknown conditions")
    except (TypeError, ValueError):
        return "unknown conditions"
