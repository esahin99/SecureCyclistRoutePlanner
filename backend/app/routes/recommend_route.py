from flask import Blueprint, request, jsonify
from app.utils.external_apis import fetch_google_directions
from app.utils.safety_score import compute_safety_score
from app.utils.duration import calculate_internal_duration

bp = Blueprint("recommend_route", __name__)

@bp.route('/recommend_route', methods=['POST'])
def recommend_route():
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        # Fetch route details
        google_data = fetch_google_directions(origin, destination)
        safety_score = compute_safety_score(origin, destination)

        return jsonify({
            "fastest_route": google_data["duration"],
            "safest_route": safety_score,
        })
    except Exception as e:
        print(f"Error in recommending route: {e}")
        return jsonify({"error": "An error occurred"}), 500
