
import requests


def get_weather(location):
    """Fetch current weather after validating the requested location."""

    if not isinstance(location, str) or not location.strip():
        return {
            "success": False,
            "error": "Please enter a village, town, or city.",
        }

    location = location.strip()
    parts = [part.strip() for part in location.split(",")]

    # Use the first part as the exact place name.
    search_name = parts[0]

    # Reject incomplete or very short searches.
    if len(search_name) < 4:
        return {
            "success": False,
            "error": (
                "Location name is too short. "
                "Enter the full village or city name."
            ),
        }

    try:
        geo_response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": search_name,
                "count": 10,
                "language": "en",
                "format": "json",
            },
            timeout=10,
        )
        geo_response.raise_for_status()

        places = geo_response.json().get("results", [])

        # Require an exact name match in India.
        matches = [
            place
            for place in places
            if place.get("name", "").strip().casefold()
            == search_name.casefold()
            and place.get("country_code", "").upper() == "IN"
        ]

        # If the user provides extra location details,
        # verify each detail against the geocoding result.
        if len(parts) > 1:
            verified_matches = []

            for place in matches:
                available_details = {
                    str(place.get("admin1", "")).strip().casefold(),
                    str(place.get("admin2", "")).strip().casefold(),
                    str(place.get("country", "")).strip().casefold(),
                    str(place.get("country_code", "")).strip().casefold(),
                }

                requested_details = [
                    part.casefold() for part in parts[1:] if part
                ]

                if all(
                    detail in available_details
                    for detail in requested_details
                ):
                    verified_matches.append(place)

            matches = verified_matches

        if not matches:
            return {
                "success": False,
                "error": (
                    f"Could not verify '{location}' in India. "
                    "Check the spelling and enter the full place name."
                ),
            }

        # Don't guess if multiple places have the same name.
        if len(matches) > 1 and len(parts) == 1:
            return {
                "success": False,
                "error": (
                    f"Multiple places match '{search_name}'. "
                    "Please enter the place name and state, "
                    "for example: Mysuru, Karnataka."
                ),
            }

        place = matches[0]

        weather_response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "timezone": "auto",
            },
            timeout=10,
        )
        weather_response.raise_for_status()

        current = weather_response.json()["current"]
        code = current["weather_code"]

        weather_descriptions = {
            0: "Clear sky",
            1: "Mainly clear, partly cloudy, or overcast",
            2: "Mainly clear, partly cloudy, or overcast",
            3: "Mainly clear, partly cloudy, or overcast",
            45: "Foggy",
            48: "Foggy",
            51: "Drizzle",
            53: "Drizzle",
            55: "Drizzle",
            56: "Drizzle",
            57: "Drizzle",
            61: "Rain",
            63: "Rain",
            65: "Rain",
            66: "Rain",
            67: "Rain",
            71: "Snow",
            73: "Snow",
            75: "Snow",
            77: "Snow",
            80: "Rain showers",
            81: "Rain showers",
            82: "Rain showers",
            85: "Snow showers",
            86: "Snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm",
            99: "Thunderstorm",
        }

        description = weather_descriptions.get(
            code, "Weather conditions unavailable"
        )

        full_location = ", ".join(
            str(value)
            for value in (
                place.get("name"),
                place.get("admin1"),
                place.get("country"),
            )
            if value
        )

        return {
            "success": True,
            "location": full_location,
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "humidity": current["relative_humidity_2m"],
            "precipitation": current["precipitation"],
            "wind_speed": current["wind_speed_10m"],
            "description": description,
            "time": current["time"],
        }

    except requests.RequestException:
        return {
            "success": False,
            "error": (
                "Could not connect to the weather service. "
                "Check your internet and try again."
            ),
        }

    except (KeyError, ValueError, IndexError, TypeError):
        return {
            "success": False,
            "error": "Unexpected weather data received. Please try again.",
        }
