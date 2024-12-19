import requests
import os
from dotenv import load_dotenv

print("Loading environment variables...")
dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
print(f"Loading .env file from: {dotenv_path}")

# Load API key from .env file
load_dotenv()

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
print(f"GOOGLE_MAPS_API_KEY: {GOOGLE_MAPS_API_KEY}")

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

print("Preparing to send request to Google Maps API...")
print(f"URL: {url}")
print(f"Params: {params}")

# Make the request
try:
    response = requests.get(url, params=params)
    print("Request sent. Processing response...")
    print(f"HTTP Status Code: {response.status_code}")
    data = response.json()
    print(f"Response Data: {data}")
except Exception as e:
    print(f"Error while making the request: {e}")
    exit(1)

# Check response
if response.status_code == 200 and data.get("status") == "OK":
    duration = data["routes"][0]["legs"][0]["duration"]["text"]
    print(f"Success! Duration: {duration}")
else:
    print(f"Error: {data.get('error_message', 'Unknown error')}")
    print(f"Full Response: {data}")
