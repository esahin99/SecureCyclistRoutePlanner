import psycopg2
from psycopg2.extras import RealDictCursor
from app.config import Config

def get_db_connection():
    try:
        conn = psycopg2.connect(Config.DATABASE_URL)
        return conn
    except Exception as e:
        raise Exception(f"Database connection failed: {e}")

def get_party_contribution(origin, destination):
    """
    Calculate weighted contributions of involved parties for incidents along the route.
    """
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
        matched_incidents AS (
            SELECT 
                si.id AS incident_id,
                si.geom,
                si.incident_type_id
            FROM 
                simra_incidents si
            WHERE 
                ST_Intersects(si.geom, (SELECT geom FROM buffered_user_route))
        ),
        weighted_contributions AS (
            SELECT 
                mi.incident_id,
                pt.party_type,
                CASE pt.party_type
                    WHEN 'Delivery van' THEN 0.8
                    WHEN 'Passenger car' THEN 0.6
                    WHEN 'Truck' THEN 1.0
                    WHEN 'Bus' THEN 0.9
                    WHEN 'Other' THEN 0.5
                    WHEN 'Bicycle' THEN 0.3
                    WHEN 'Pedestrian' THEN 0.2
                    ELSE 0.0
                END AS party_weight
            FROM 
                matched_incidents mi
            LEFT JOIN 
                party_types pt ON mi.incident_id = pt.incident_id
        )
        SELECT 
            incident_id,
            SUM(party_weight) AS total_party_contribution
        FROM 
            weighted_contributions
        GROUP BY 
            incident_id;
        """

        cur.execute(query, (
            origin.split(",")[1], origin.split(",")[0],  # Longitude, Latitude of origin
            destination.split(",")[1], destination.split(",")[0]  # Longitude, Latitude of destination
        ))
        return cur.fetchall()

    except Exception as e:
        print(f"Error fetching party contributions: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def get_simra_incidents():
    """
    Calculate weighted contributions of involved parties for incidents along the route.
    """
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)

        query = """
        SELECT id, geom, "timestamp", bike_type_id, incident_type, scary, description, i.incident_type_id
        FROM public.simra_incidents as i, public.incident_types as t where i.incident_type_id = t.incident_type_id 
        """

        cur.execute(query)
        return cur.fetchall()

    except Exception as e:
        print(f"Error fetching simra incidents: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
