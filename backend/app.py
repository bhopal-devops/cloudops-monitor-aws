import os
from datetime import datetime
from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "postgres-db"),
        database=os.environ.get("POSTGRES_DB", "cloudops"),
        user=os.environ.get("POSTGRES_USER", "cloudops_admin"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
    )


def init_db():
    """Create the incidents table if it does not exist and seed initial rows."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS incidents (
            id SERIAL PRIMARY KEY,
            service VARCHAR(120) NOT NULL,
            severity VARCHAR(10) NOT NULL,
            status VARCHAR(20) NOT NULL,
            time VARCHAR(20) NOT NULL
        );
        """
    )
    cur.execute("SELECT COUNT(*) FROM incidents;")
    if cur.fetchone()[0] == 0:
        cur.execute(
            """
            INSERT INTO incidents (service, severity, status, time) VALUES
            ('prod-web-01 (PHP-FPM)', 'P1', 'Open', '10:15 AM'),
            ('rds-mysql-primary', 'P2', 'Resolved', '09:40 AM');
            """
        )
    conn.commit()
    cur.close()
    conn.close()


# Initialize database table on startup
init_db()


@app.route("/api/health", methods=["GET"])
def health_check():
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({"status": "healthy", "service": "cloudops-backend-api", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500


@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT id, service, severity, status, time FROM incidents ORDER BY id ASC;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows), 200


@app.route("/api/incidents", methods=["POST"])
def create_incident():
    data = request.get_json() or {}
    service = data.get("service", "unknown-service")
    severity = data.get("severity", "P2")
    status = "Open"
    current_time = datetime.now().strftime("%I:%M %p")

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(
        """
        INSERT INTO incidents (service, severity, status, time)
        VALUES (%s, %s, %s, %s)
        RETURNING id, service, severity, status, time;
        """,
        (service, severity, status, current_time),
    )
    new_incident = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return jsonify(new_incident), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)