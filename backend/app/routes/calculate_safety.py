from flask import Blueprint, request, jsonify
from app.utils.safety_score import compute_safety_score
from app.utils.external_apis import get_weather_data, get_traffic_data

bp = Blueprint("calculate_safety", __name__)

@bp.route('/calculate_safety', methods=['POST'])
def calculate_safety():
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        # Fetch external data
        weather_data = get_weather_data(origin)
        traffic_data = get_traffic_data(origin, destination)

        # Compute safety score
        safety_score = compute_safety_score(origin, destination, weather_data, traffic_data)

        return jsonify({
            "safety_score": safety_score,
            "weather_data": weather_data,
            "traffic_data": traffic_data,
            "traffic_delay_minutes": traffic_data["traffic_delay_minutes"]
        })
    except Exception as e:
        print(f"Error in safety score calculation: {e}")
        return jsonify({"error": "An error occurred"}), 500
