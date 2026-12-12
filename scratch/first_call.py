import requests

url = "https://api.open-meteo.com/v1/forecast"
params = {"latitude": 28.61, "longitude": 77.21, "current_weather": True}

response = requests.get(url, params=params,timeout=10)
print(response.status_code)
data = response.json()
print(data)
print(data["current_weather"]["temperature"])