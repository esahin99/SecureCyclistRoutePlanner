from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Load API keys
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
TRAFFIC_API_KEY = os.getenv("TRAFFIC_API_KEY")

# Database connection
def get_db_connection():
    try:
        conn = psycopg2.connect(
            dbname="cyclist_routes",
            user="postgres",
            password="postgres",
            host="db",
            port="5432"
        )
        return conn
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        return None

@app.route('/calculate_duration', methods=['POST'])
def calculate_duration():
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        # Use Google Maps API for overall duration and distance
        google_maps_url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            "origin": origin,
            "destination": destination,
            "key": GOOGLE_MAPS_API_KEY,
        }
        google_response = requests.get(google_maps_url, params=params)
        google_data = google_response.json()

        if "routes" not in google_data or not google_data["routes"]:
            return jsonify({"error": "No routes found from Google Maps"}), 404

        google_duration = google_data["routes"][0]["legs"][0]["duration"]["value"]  # in seconds
        google_distance = google_data["routes"][0]["legs"][0]["distance"]["value"]  # in meters

        # Calculate internal duration using bike usage data
        internal_data = calculate_internal_duration(origin, destination)

        # Combine results for hybrid duration
        total_hybrid_duration = internal_data["internal_duration_minutes"] + (
            (google_distance - internal_data["overlap_length"]) / google_distance
        ) * (google_duration / 60)  # Convert to minutes

        response = {
            "google_duration_minutes": round(google_duration / 60, 2),
            "google_distance_km": round(google_distance / 1000, 2),
            "internal_duration_minutes": round(internal_data["internal_duration_minutes"], 2),
            "overlap_length_km": round(internal_data["overlap_length"] / 1000, 2),
            "hybrid_duration_minutes": round(total_hybrid_duration, 2),
        }

        return jsonify(response)
    except Exception as e:
        print(f"Error in hybrid duration calculation: {e}")
        return jsonify({"error": "An error occurred during duration calculation"}), 500


def calculate_internal_duration(origin, destination):
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        query = """
        WITH buffered_user_route AS (
            SELECT 
                ST_Buffer(ST_MakeLine(
                    ST_MakePoint(%s, %s), 
                    ST_MakePoint(%s, %s)
                )::geography, 10)::geometry AS geom
        ),
        matched_segments AS (
            SELECT 
                b.id1,
                (20 * b.speed_rel) / 3.6 AS actual_speed_mps,
                ST_Length(ST_Intersection(b.geom, bu.geom)::geography) AS overlap_length
            FROM 
                bike_usage b, buffered_user_route bu
            WHERE 
                ST_Intersects(b.geom, bu.geom) AND
                b.month = EXTRACT(MONTH FROM CURRENT_DATE) - 1
        ),
        weighted_segments AS (
            SELECT 
                overlap_length,
                overlap_length / actual_speed_mps AS duration
            FROM 
                matched_segments
            WHERE 
                overlap_length > 0
        )
        SELECT 
            SUM(duration) AS internal_duration,
            COALESCE(SUM(overlap_length), 0) AS total_overlap_length
        FROM 
            weighted_segments;
        """

        cur.execute(query, (origin.split(",")[1], origin.split(",")[0], destination.split(",")[1], destination.split(",")[0]))
        result = cur.fetchone()

        return {
            "internal_duration_minutes": (result["internal_duration"] or 0) / 60,
            "overlap_length": result["total_overlap_length"] or 0,
        }

    except Exception as e:
        print(f"Error in internal duration calculation: {e}")
        raise
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/calculate_safety', methods=['POST'])
def calculate_safety():
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        query = """
        WITH buffered_user_route AS (
            SELECT 
                ST_Buffer(ST_MakeLine(
                    ST_MakePoint(%s, %s), 
                    ST_MakePoint(%s, %s)
                )::geography, 10)::geometry AS geom
        )
        SELECT 
            si.scary,
            si.incident_type_id,
            COUNT(DISTINCT si.incident_id) AS incident_count,
            ol.road_category,
            ol.other_tags
        FROM 
            simra_incidents si
        LEFT JOIN 
            osm_lines ol ON ST_Intersects(si.geom, ST_Buffer(ol.geometry::geography, 10)::geometry)
        WHERE 
            ST_Intersects(si.geom, (SELECT geom FROM buffered_user_route))
        GROUP BY 
            si.scary, si.incident_type_id, ol.road_category, ol.other_tags;
        """

        cur.execute(query, (origin.split(",")[1], origin.split(",")[0], destination.split(",")[1], destination.split(",")[0]))
        route_data = cur.fetchall()

        traffic_score = get_traffic_score(origin, destination)
        weather_score = get_weather_score()

        safety_score = compute_safety_score(route_data, traffic_score, weather_score)

        response = {
            "route_safety_score": safety_score,
            "route_details": route_data,
            "traffic_score": traffic_score,
            "weather_score": weather_score,
        }

        return jsonify(response)
    except Exception as e:
        print(f"Error in safety score calculation: {e}")
        return jsonify({"error": "An error occurred during safety score calculation"}), 500
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def get_traffic_score(origin, destination):
    return 0.8  # Placeholder

def get_weather_score():
    return 0.9  # Placeholder

def compute_safety_score(route_data, traffic_score, weather_score):
    weights = {
        "incident": 0.5,
        "road_category": 0.3,
        "cycleway": 0.1,
        "traffic": 0.05,
        "weather": 0.05,
    }

    score = 0
    for row in route_data:
        incident_penalty = row["incident_count"] * weights["incident"]
        if row["scary"]:
            incident_penalty *= 1.5

        road_penalty = 0
        if row["road_category"] == "Motorway":
            road_penalty = weights["road_category"] * 2
        elif "cycleway" not in (row["other_tags"] or {}):
            road_penalty += weights["cycleway"]

        score += incident_penalty + road_penalty

    score *= traffic_score
    score *= weather_score

    return round(score, 2)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
