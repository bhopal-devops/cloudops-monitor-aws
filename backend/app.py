from flask import Flask, jsonify, request
from datetime import datetime

app = Flask(__name__)

# Temporary in-memory incident list (in Phase2 we can connect this to a real database!)
incidents =[
    {"id": 101, "service": "prod-web-01 (PHP-FPM)", "severity": "P1", "status": "Open", "time": "10:15 AM"},
    {"id": 102, "service": "rds-mysql-primary", "severity": "P2", "status": "Resolved", "time": "09:40 AM"},
]

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy", "service": "cloudops-backend-api"}), 200

@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    return jsonify(incidents), 200

@app.route("/api/incidents", methods=["POST"])
def create_incident():
    data = request.get_json()
    new_incident = {
        "id": incidents[-1]["id"] + 1 if incidents else 101,
        "service": data.get("service", "unkown-service"),
        "severity": data.get("severity", "P2"),
        "status": "Open",
        "time": datetime.now().strftime("%I:%M %p")
    }
    incidents.append(new_incident)
    return jsonify(new_incident), 201

if __name__ == "__main__":
    # host="0.0.0.0" is REQUIRED inside Docker
    app.run(host="0.0.0.0", port=5000)