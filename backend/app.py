from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
