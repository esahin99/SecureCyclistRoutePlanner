from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Load Google Maps API key
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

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

@app.route('/routes', methods=['GET'])
def get_routes():
    """
    Retrieve all routes with their geometry, intensity, and relative speed.
    """
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("SELECT id, ST_AsGeoJSON(geometry) AS geometry, intensity, speed_rel FROM routes")
        rows = cur.fetchall()
        return jsonify(rows)
    except Exception as e:
        print(f"Error retrieving routes: {e}")
        return jsonify({"error": "Failed to retrieve routes"}), 500
    finally:
        cur.close()
        conn.close()

@app.route('/routes/filter', methods=['GET'])
def filter_routes():
    """
    Filter routes based on intensity or speed_rel.
    Query parameters: intensity, speed_rel
    """
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    intensity = request.args.get("intensity", type=int)
    speed_rel = request.args.get("speed_rel", type=float)

    query = "SELECT id, ST_AsGeoJSON(geometry) AS geometry, intensity, speed_rel FROM routes WHERE TRUE"
    params = []

    if intensity is not None:
        query += " AND intensity >= %s"
        params.append(intensity)
    if speed_rel is not None:
        query += " AND speed_rel <= %s"
        params.append(speed_rel)

    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        return jsonify(rows)
    except Exception as e:
        print(f"Error filtering routes: {e}")
        return jsonify({"error": "Failed to filter routes"}), 500
    finally:
        cur.close()
        conn.close()

@app.route('/routes/<int:route_id>', methods=['GET'])
def get_route_by_id(route_id):
    """
    Retrieve a specific route by its ID.
    """
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("SELECT id, ST_AsGeoJSON(geometry) AS geometry, intensity, speed_rel FROM routes WHERE id = %s", (route_id,))
        row = cur.fetchone()
        if not row:
            return jsonify({"error": f"Route with ID {route_id} not found"}), 404
        return jsonify(row)
    except Exception as e:
        print(f"Error retrieving route by ID: {e}")
        return jsonify({"error": "Failed to retrieve route"}), 500
    finally:
        cur.close()
        conn.close()

@app.route('/calculate_route', methods=['POST'])
def calculate_route():
    """
    Calculate route using both Google Maps API and internal logic.
    """
    data = request.json
    origin = data.get("origin")  # Format: "latitude,longitude"
    destination = data.get("destination")  # Format: "latitude,longitude"

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        # Step 1: Use Google Maps API for overall duration and distance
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

        # Step 2: Calculate internal duration using bike usage data
        internal_data = calculate_internal_duration(origin, destination)

        # Step 3: Combine the results for hybrid duration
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
        return jsonify({"error": "An error occurred during route calculation"}), 500

def calculate_internal_duration(origin, destination):
    """
    Calculate duration using the bike usage dataset.
    """
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # SQL query for hybrid calculation
        query = """
        WITH buffered_user_route AS (
            SELECT 
                ST_Buffer(ST_MakeLine(
                    ST_MakePoint(%s, %s), 
                    ST_MakePoint(%s, %s)
                )::geography, 10)::geometry AS geom  -- 10-meter buffer
        ),
        matched_segments AS (
            SELECT 
                b.id1,
                (20 * b.speed_rel) / 3.6 AS actual_speed_mps,  -- Convert speed_rel to m/s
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

        # Execute the query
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

@app.route('/calculate_duration', methods=['POST'])
def calculate_duration():
    """
    Calculate route duration using hybrid logic (Google Maps + internal data).
    """
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    try:
        # Google Maps API for overall duration and distance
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

        # Internal duration using bike usage data
        internal_data = calculate_internal_duration(origin, destination)

        # Hybrid duration calculation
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
        print(f"Error in duration calculation: {e}")
        return jsonify({"error": "An error occurred during duration calculation"}), 500


@app.route('/calculate_safety', methods=['POST'])
def calculate_safety():
    """
    Calculate safety score based on route data and external factors.
    """
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    # TODO: Add logic for safety score calculation
    # Example: Query simra_incidents, osm_lines, etc., and integrate external API data    
    try:
        # Step 1: Query database for SimRa incidents and OSM features
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        query = """
        WITH buffered_user_route AS (
            SELECT 
                ST_Buffer(ST_MakeLine(
                    ST_MakePoint(%s, %s), 
                    ST_MakePoint(%s, %s)
                )::geography, 10)::geometry AS geom  -- 10-meter buffer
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

        # Step 2: Integrate traffic and weather data
        traffic_score = get_traffic_score(origin, destination)
        weather_score = get_weather_score()

        # Step 3: Compute the safety score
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



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

