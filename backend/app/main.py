from flask import Flask
from app import create_app
from app.routes.calculate_duration import bp as calculate_duration_bp
from app.routes.calculate_safety import bp as calculate_safety_bp
from app.routes.shortest_path import bp as shortest_path_bp
from app.routes.simra_incidents import bp as simra_incidents_bp
from flask_cors import CORS



def create_app():
    app = Flask(__name__)
    CORS(app, support_credentials=True,resources={r"/*": {"origins": "http://localhost:3000"}})

    # Register Blueprints
    app.register_blueprint(calculate_safety_bp, url_prefix="/api")
    app.register_blueprint(calculate_duration_bp, url_prefix="/api")
    app.register_blueprint(shortest_path_bp, url_prefix="/api")
    app.register_blueprint(simra_incidents_bp, url_prefix="/api")
    
    return app
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
