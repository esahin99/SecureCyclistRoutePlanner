from flask import Flask
from app import create_app
from app.routes.calculate_duration import bp as calculate_duration_bp
from app.routes.calculate_safety import bp as calculate_safety_bp


def create_app():
    app = Flask(__name__)
    
    # Register Blueprints
    app.register_blueprint(calculate_safety_bp, url_prefix="/api")
    app.register_blueprint(calculate_duration_bp, url_prefix="/api")
    
    return app
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
