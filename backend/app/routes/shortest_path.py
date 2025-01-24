from flask import Blueprint, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from flask import Blueprint, jsonify,request
from sqlalchemy.sql import text
import json
import os
import requests
import polyline
from flask_cors import CORS, cross_origin

# Blueprint setup
bp = Blueprint("shortest_path", __name__)
# Load environment variables from .env file
load_dotenv()

# Access the Google Maps API key from the .env file
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

def get_google_maps_route(start_point, end_point):
    url = f"https://maps.googleapis.com/maps/api/directions/json"
    params = {
        'origin': f"{start_point[1]},{start_point[0]}",  # lat, lng format
        'destination': f"{end_point[1]},{end_point[0]}",  # lat, lng format
        'mode': 'bicycling',  # Specify that it's a cycling route
        'key': GOOGLE_MAPS_API_KEY,
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        directions = response.json()
        if directions["status"] == "OK":
            route = directions["routes"][0]["legs"][0]
            polyline = directions["routes"][0]["overview_polyline"]["points"]
            return {
                "distance": route["distance"]["text"],
                "duration": route["duration"]["text"],
                "steps": [{"instruction": step["html_instructions"], "distance": step["distance"]["text"]} for step in route["steps"]],
                "polyline": polyline  # Add polyline data to the response
            }
    return None

@bp.route("/shortest_path", methods=["POST"])
@cross_origin()
def shortest_path():
    data = request.get_json()
    start_point = data.get("start_point")  # Expected format: [lng, lat]
    end_point = data.get("end_point")      # Expected format: [lng, lat]

    if not start_point or not end_point:
        return jsonify({"error": "Start and end points are required."}), 400
    

    # Use the Google Maps API directly to find the route
    google_route = get_google_maps_route(start_point, end_point)
    print(google_route)
    if google_route:
        return jsonify({
            "message": "Route found using Google Maps",
            "route": google_route
        })
    else:
        return jsonify({"error": "No route found from Google Maps."}), 404
