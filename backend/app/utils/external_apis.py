import requests
from app.config import Config

GOOGLE_MAPS_API_KEY = Config.GOOGLE_MAPS_API_KEY

def fetch_google_directions(origin, destination, use_traffic=True):
    """
    Fetch directions and traffic data using Google Maps API.
    """
    url = "https://maps.googleapis.com/maps/api/directions/json"
    params = {
        "origin": origin,
        "destination": destination,
        "key": GOOGLE_MAPS_API_KEY,
        "departure_time": "now" if use_traffic else None,
        "traffic_model": "best_guess" if use_traffic else None,
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        if "routes" not in data or not data["routes"]:
            return None

        return {
            "duration": data["routes"][0]["legs"][0]["duration"]["value"],
            "distance": data["routes"][0]["legs"][0]["distance"]["value"],
            "traffic_duration": data["routes"][0]["legs"][0].get("duration_in_traffic", {}).get("value") if use_traffic else None,
        }
    except requests.RequestException as e:
        print(f"Error fetching Google directions: {e}")
        return None

def get_weather_data(origin):
    """
    Get weather data based on origin coordinates from OpenWeatherMap API, including sunrise and sunset times.
    """
    lat, lon = origin.split(",")
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": Config.WEATHER_API_KEY,
        "units": "metric",
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        # Extract relevant data
        weather_data = {
            "rain": data.get("rain", {}).get("1h", 0),  # Rain in the last hour
            "wind_speed": data.get("wind", {}).get("speed", 0),  # Wind speed in m/s
            "sunrise": data["sys"].get("sunrise"),  # Sunrise time (UNIX timestamp)
            "sunset": data["sys"].get("sunset"),  # Sunset time (UNIX timestamp)
        }
        return weather_data
    except requests.RequestException as e:
        print(f"Error fetching weather data: {e}")
        return {
            "rain": 0,
            "wind_speed": 0,
            "sunrise": None,
            "sunset": None,
        }  # Defaults if API fails


def get_traffic_data(origin, destination):
    """
    Get traffic data between origin and destination using Google Maps API.
    """
    traffic_data = fetch_google_directions(origin, destination, use_traffic=True)
    
    if not traffic_data or "traffic_duration" not in traffic_data:
        return {"volume": 0, "traffic_delay_minutes": 0}

    traffic_duration = traffic_data["traffic_duration"]
    base_duration = traffic_data["duration"]

    # Calculate delay percentage
    delay_percentage = ((traffic_duration - base_duration) / base_duration) * 100 if traffic_duration else 0

    return {
        "volume": round(delay_percentage),  # Use delay percentage as a proxy for traffic volume
        "traffic_delay_minutes": round(traffic_duration / 60) if traffic_duration else 0,
    }