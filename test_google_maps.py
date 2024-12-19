import requests
import os
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

if not GOOGLE_MAPS_API_KEY:
    print("Error: API key not loaded. Check your .env file.")
    exit(1)

# Test coordinates
origin = "52.406461,9.823062"
destination = "52.415600,9.841200"

# Google Maps Directions API URL
url = "https://maps.googleapis.com/maps/api/directions/json"
params = {
    "origin": origin,
    "destination": destination,
    "key": GOOGLE_MAPS_API_KEY
}

# Make the request
print(f"Sending request to Google Maps API with params: {params}")
response = requests.get(url, params=params)
data = response.json()

# Check response
if response.status_code == 200 and data.get("status") == "OK":
    duration = data["routes"][0]["legs"][0]["duration"]["text"]
    print(f"Success! Duration: {duration}")
else:
    print(f"Error: {data.get('error_message', 'Unknown error')}")
    print(f"Response data: {data}")

