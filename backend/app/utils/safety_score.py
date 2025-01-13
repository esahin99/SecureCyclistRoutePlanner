from app.utils.database import get_db_connection, get_party_contribution
from psycopg2.extras import RealDictCursor
from datetime import datetime


def compute_safety_score(origin, destination, weather_data, traffic_data):
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Check if it's dark based on sunrise and sunset
        current_time = datetime.utcnow().timestamp()
        is_dark = current_time < weather_data.get("sunrise", 0) or current_time > weather_data.get("sunset", 0)

        # Query incidents and their properties along the route
        query = """
        WITH buffered_user_route AS (
            SELECT 
                ST_Buffer(ST_MakeLine(
                    ST_MakePoint(%s, %s), 
                    ST_MakePoint(%s, %s)
                )::geography, 10)::geometry AS geom
        )
        SELECT 
            si.id AS incident_id,
            si.incident_type_id,
            si.scary,
            it.severity_weight,
            ol.road_category,
            rw.weight AS road_weight,
            ST_Length(ST_Intersection(ol.geom, (SELECT geom FROM buffered_user_route))::geography) AS road_length,
            CASE 
                WHEN ol.other_tags->>'lit' = 'yes' THEN 1
                ELSE 0
            END AS is_lit
        FROM 
            simra_incidents si
        JOIN 
            incident_types it ON si.incident_type_id = it.incident_type_id
        LEFT JOIN 
            osm_lines ol ON ST_Intersects(si.geom, ST_Buffer(ol.geom::geography, 10)::geometry)
        LEFT JOIN 
            road_weights rw ON (
                CASE
                    WHEN ol.road_category = 'Motorway' THEN 'On motorways/freeways'
                    WHEN ol.road_category = 'Rural' THEN 'Outside built-up areas (excl. motorways/freeways)'
                    WHEN ol.road_category = 'Urban' THEN 'Inside built-up areas'
                    ELSE NULL
                END
            ) = rw.area_type
            AND rw.month = EXTRACT(MONTH FROM CURRENT_DATE)
        WHERE 
            ST_Intersects(si.geom, (SELECT geom FROM buffered_user_route));
        """

        cur.execute(query, (
            float(origin.split(",")[1]),  # Longitude of origin
            float(origin.split(",")[0]),  # Latitude of origin
            float(destination.split(",")[1]),  # Longitude of destination
            float(destination.split(",")[0])  # Latitude of destination
        ))
        incidents = cur.fetchall()

        road_types = {row["road_category"] for row in incidents if row["road_category"]} 
        is_urban = "Urban" in road_types
        # Fetch involved party contributions
        party_contributions = get_party_contribution(origin, destination)
        party_contribution_dict = {row["incident_id"]: float(row["total_party_contribution"]) for row in party_contributions}

        # Calculate total route length
        route_length_query = """
        WITH buffered_user_route AS (
            SELECT 
                ST_Buffer(ST_MakeLine(
                    ST_MakePoint(%s, %s), 
                    ST_MakePoint(%s, %s)
                )::geography, 20)::geometry AS geom
        )
        SELECT ST_Length((SELECT geom FROM buffered_user_route)::geography) AS route_length;
        """
        cur.execute(route_length_query, (
            float(origin.split(",")[1]), float(origin.split(",")[0]),
            float(destination.split(",")[1]), float(destination.split(",")[0])
        ))
        route_length = max(float(cur.fetchone()["route_length"] or 1), 1)  # Avoid zero values
        print(f"Route Length: {route_length}")

        # Factors and weights
        weather_penalty = float(weather_data.get("rain", 0) * 0.2 + weather_data.get("wind_speed", 0) * 0.1)
        traffic_penalty = float(traffic_data.get("volume", 0) * 0.1)

        # Initialize scores
        incident_score = 0
        road_penalty = 0
        darkness_penalty = 0
        max_road_weight = 0

        # Compute penalties and bonuses
        for row in incidents:
            severity_penalty = float(row["severity_weight"] or 0)
            scary_multiplier = 1.5 if row["scary"] else 1.0
            party_penalty = party_contribution_dict.get(row["incident_id"], 0)

            road_weight = float(row["road_weight"] or 1)
            max_road_weight = max(max_road_weight, road_weight)
            road_penalty += road_weight * float((row["road_length"] or 0))

            if is_dark and row["is_lit"] == 0:
                darkness_penalty += 0.1 * float((row["road_length"] or 0))

            incident_score += (severity_penalty * scary_multiplier) + party_penalty
        
        road_penalty = min(road_penalty, route_length * max_road_weight * 2)  # Bound at twice the expected max


        # Dynamic normalization for some_max_penalty
        normalized_incident_score = incident_score / route_length
        normalized_road_penalty = road_penalty / max(route_length * max_road_weight, 1) # Avoid division by zero
        normalized_darkness_penalty = darkness_penalty / route_length

        max_incident_penalty = max(
            [float(row["severity_weight"] or 0) * 1.5 for row in incidents] or [1]
        ) * route_length

        max_road_penalty = max_road_weight * route_length
        max_darkness_penalty = 0.1 * route_length
        max_weather_penalty = max(weather_data.get("rain", 0) * 0.2, weather_data.get("wind_speed", 0) * 0.1)
        max_traffic_penalty = max(traffic_data.get("volume", 0) * 0.1, 1)

        some_max_penalty = max([
            max_incident_penalty,
            max_road_penalty,
            max_darkness_penalty,
            max_weather_penalty,
            max_traffic_penalty
        ]) * 1.5  # Scale factor to better match high penalties


        print(f"Some Max Penalty: {some_max_penalty}")

        # Total penalty
        total_penalty = (
            normalized_incident_score +
            normalized_road_penalty +
            normalized_darkness_penalty +
            weather_penalty +
            traffic_penalty
        )

        # Compute safety score (range 0–100)
        normalized_penalty = total_penalty / some_max_penalty if some_max_penalty else 1
        safety_score = max(0, min(100, round(100 - (normalized_penalty * 100), 2)))

        # Debugging
        print("Normalized Scores:", normalized_incident_score, normalized_road_penalty, normalized_darkness_penalty)
        print("Max Penalties:", max_incident_penalty, max_darkness_penalty, max_weather_penalty, max_traffic_penalty)
        print("Some Max Penalty:", some_max_penalty)
        print("Total Penalty:", total_penalty)
        print("Safety Score:", safety_score)

        return {
            "incident_score": round(normalized_incident_score, 2),
            "road_penalty": round(normalized_road_penalty, 2),
            "darkness_penalty": round(normalized_darkness_penalty, 2),
            "weather_penalty": round(weather_penalty, 2),
            "traffic_penalty": round(traffic_penalty, 2),
            "safety_score": round(safety_score, 2),
            "is_urban": is_urban,
            "is_dark" : is_dark
        }

    except Exception as e:
        print(f"Error computing safety score: {e}")
        raise
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

