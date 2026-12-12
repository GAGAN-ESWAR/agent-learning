import requests

def get_temperature(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": lat, "longitude": lon, "current_weather": True}

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

    if response.status_code != 200:
        print(f"Bad status code: {response.status_code}")
        return None

    data = response.json()
    return data["current_weather"]["temperature"]


def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1}

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

    if response.status_code != 200:
        print(f"Bad status code: {response.status_code}")
        return None

    data = response.json()
    if "results" not in data:
        print(f"City not found: {city}")
        return None
    result = data["results"][0]
    return result["latitude"], result["longitude"]


def get_temperature_by_city(city):
    coords = get_coordinates(city)
    if coords is None:
        return None
    lat, lon = coords
    return get_temperature(lat, lon)


if __name__ == "__main__":
    for city in ["Visakhapatnam", "Bengaluru", "Delhi"]:
        print(city, get_temperature_by_city(city))