from flask import Blueprint, request, jsonify
from app.utils.external_apis import fetch_google_directions
from app.utils.duration import compute_duration

bp = Blueprint("calculate_duration", __name__)

@bp.route('/calculate_duration', methods=['POST'])
def calculate_duration():
    """
    Endpoint to calculate duration using hybrid logic.
    """
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        # Fetch Google Maps data
        google_data = fetch_google_directions(origin, destination)

        if not google_data:
            return jsonify({"error": "No routes found from Google Maps"}), 404

        # Pass origin and destination only to compute_duration
        duration_data = compute_duration(origin, destination)

        return jsonify(duration_data)

    except Exception as e:
        print(f"Error in duration calculation: {e}")
        return jsonify({"error": "An error occurred during duration calculation"}), 500
