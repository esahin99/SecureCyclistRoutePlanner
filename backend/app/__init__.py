from flask import Flask

# Import blueprints from routes
from app.routes.calculate_duration import bp as calculate_duration_bp
from app.routes.calculate_safety import bp as calculate_safety_bp
from app.routes.shortest_path import bp as shortest_path_bp
from app.routes.simra_incidents import bp as simra_incidents_bp

def create_app():
    app = Flask(__name__)

    # Register blueprints
    app.register_blueprint(calculate_duration_bp)
    app.register_blueprint(calculate_safety_bp)
    app.register_blueprint(shortest_path_bp)
    app.register_blueprint(simra_incidents_bp)

    return app
