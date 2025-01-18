import requests
import os
from app.utils.database import get_db_connection
from app.config import Config
from psycopg2.extras import RealDictCursor


GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

def calculate_internal_duration(origin, destination):
    """
    Calculate internal duration using bike usage data.
    """
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)  # Ensure we get a dictionary-like result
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
        # Pass coordinates as parameters
        cur.execute(query, (origin.split(",")[1], origin.split(",")[0], destination.split(",")[1], destination.split(",")[0]))
        result = cur.fetchone()

        # Access results as dictionary
        return {
            "internal_duration_minutes": (result["internal_duration"] or 0) / 60,
            "overlap_length": result["total_overlap_length"] or 0,
        }

    except Exception as e:
        print(f"Error in calculate_internal_duration: {e}")
        raise
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()



def compute_duration(origin, destination):
    """
    Combines Google Maps API and internal bike usage data for a hybrid duration calculation.
    """
    try:
        # Step 1: Use Google Maps API
        google_maps_url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            "origin": origin,
            "destination": destination,
            "key": Config.GOOGLE_MAPS_API_KEY,  # Ensure this is correctly set
        }
        google_response = requests.get(google_maps_url, params=params)
        google_response.raise_for_status()  # Raise error for HTTP issues
        google_data = google_response.json()

        if "routes" not in google_data or not google_data["routes"]:
            raise Exception("No routes found from Google Maps")

        google_duration = google_data["routes"][0]["legs"][0]["duration"]["value"]  # in seconds
        google_distance = google_data["routes"][0]["legs"][0]["distance"]["value"]  # in meters

        # Step 2: Calculate internal duration
        internal_data = calculate_internal_duration(origin, destination)

        # Step 3: Combine results
        total_hybrid_duration = internal_data["internal_duration_minutes"] + (
            (google_distance - internal_data["overlap_length"]) / google_distance
        ) * (google_duration / 60)  # Convert to minutes

        return {
            "google_duration_minutes": round(google_duration / 60),
            "google_distance_km": round(google_distance / 1000),
            "internal_duration_minutes": round(internal_data["internal_duration_minutes"]),
            "overlap_length_km": round(internal_data["overlap_length"] / 1000, 2),  # Keep 2 decimals for distance
            "hybrid_duration_minutes": round(total_hybrid_duration),
        }
    except requests.RequestException as e:
        print(f"Request error in compute_duration: {e}")
        raise
    except KeyError as e:
        print(f"Key error in compute_duration: {e}")
        raise
    except Exception as e:
        print(f"Error in compute_duration: {e}")
        raise