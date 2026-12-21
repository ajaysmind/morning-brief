# weather stuff: zip -> location, get forecast, umbrella/jacket rules

import requests

UMBRELLA_RAIN_CHANCE = 50   # percent
JACKET_TEMP = 50            # degrees f


def is_valid_zip(zip_code):
    return len(zip_code) == 5 and zip_code.isdigit()


def get_location(zip_code):
    # zippopotam gives back the lat and long and city for a zip code
    # returns none if the zip doesnt exist or the api is down
    try:
        response = requests.get("https://api.zippopotam.us/us/" + zip_code, timeout=5)
        if response.status_code != 200:
            return None
        place = response.json()["places"][0]
        return {
            "lat": place["latitude"],
            "lon": place["longitude"],
            "city": place["place name"],
            "state": place["state abbreviation"],
        }
    except (requests.RequestException, KeyError, IndexError):
        return None


def get_weather(lat, lon):
    # open meteo doesnt need an api key
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "temperature_unit": "fahrenheit",
        "timezone": "auto",
        "forecast_days": 1,
    }
    try:
        response = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=5)
        data = response.json()
        return {
            "temp": round(data["current"]["temperature_2m"]),
            "high": round(data["daily"]["temperature_2m_max"][0]),
            "low": round(data["daily"]["temperature_2m_min"][0]),
            "rain_chance": data["daily"]["precipitation_probability_max"][0],
        }
    except (requests.RequestException, KeyError, IndexError, TypeError):
        return None


def get_advice(temp, rain_chance):
    umbrella = rain_chance >= UMBRELLA_RAIN_CHANCE
    jacket = temp < JACKET_TEMP

    if umbrella and jacket:
        return "Bring an umbrella and wear a jacket"
    elif umbrella:
        return "Bring an umbrella"
    elif jacket:
        return "Wear a jacket"
    else:
        return "No umbrella or jacket needed today"
