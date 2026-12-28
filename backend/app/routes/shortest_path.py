import html
import os

import requests
from dotenv import load_dotenv
from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

load_dotenv()

bp = Blueprint("shortest_path", __name__)

ORS_URL = "https://api.heigit.org/openrouteservice/v2/directions/cycling-regular"


class RoutingError(Exception):
    """The routing service could not be used (bad key, limit reached, no connection)."""


def format_distance(meters):
    return f"{meters / 1000:.1f} km" if meters >= 1000 else f"{round(meters)} m"


def format_duration(seconds):
    minutes = max(1, round(seconds / 60))
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes} min" if hours else f"{minutes} min"


def get_cycling_route(start_point, end_point):
    """
    Get a cycling route from openrouteservice. Points are [lng, lat].
    Returns None if there is no route between the two points.
    """
    api_key = os.getenv("ORS_API_KEY")
    if not api_key:
        raise RoutingError("ORS_API_KEY is missing from .env")

    try:
        response = requests.post(
            ORS_URL,
            json={"coordinates": [start_point, end_point]},
            headers={"Authorization": api_key},
            timeout=15,
        )
    except requests.RequestException as e:
        raise RoutingError(f"Could not reach openrouteservice: {type(e).__name__}")

    if response.status_code == 404:
        return None
    if response.status_code != 200:
        raise RoutingError(
            f"openrouteservice returned {response.status_code}: {response.text[:300]}"
        )

    route = response.json()["routes"][0]
    summary = route["summary"]
    steps = [step for segment in route["segments"] for step in segment["steps"]]

    return {
        "distance": format_distance(summary.get("distance", 0)),
        "duration": format_duration(summary.get("duration", 0)),
        "steps": [
            {
                # The frontend renders instructions as HTML, so escape them here
                "instruction": html.escape(step["instruction"]),
                "distance": format_distance(step["distance"]),
            }
            for step in steps
        ],
        "polyline": route["geometry"],  # Encoded polyline, decoded in the frontend
    }


@bp.route("/shortest_path", methods=["POST"])
@cross_origin()
def shortest_path():
    data = request.get_json()
    start_point = data.get("start_point")  # Expected format: [lng, lat]
    end_point = data.get("end_point")      # Expected format: [lng, lat]

    if not start_point or not end_point:
        return jsonify({"error": "Start and end points are required."}), 400

    try:
        route = get_cycling_route(start_point, end_point)
    except RoutingError as e:
        print(f"Routing error: {e}")
        return jsonify({"error": "The routing service is unavailable."}), 502

    if not route:
        return jsonify({"error": "No cycling route found between these points."}), 404

    return jsonify({"message": "Route found using openrouteservice", "route": route})
