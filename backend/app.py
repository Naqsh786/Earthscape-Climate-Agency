# Flask app for EarthScape. API on http://localhost:5000, React dev server on 5173.

import os
import sys

# Ensure project root is on sys.path so "backend.xxx" imports work
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

# Load .env FIRST (must happen before any db import)
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from backend.routes.auth        import auth_bp
from backend.routes.climate     import climate_bp
from backend.routes.ml          import ml_bp
from backend.routes.alerts      import alerts_bp
from backend.routes.feedback    import feedback_bp
from backend.routes.performance import performance_bp


def create_app():
    app = Flask(__name__)

    # ------------------------------------------------------------------ #
    # Configuration                                                        #
    # ------------------------------------------------------------------ #
    jwt_secret = os.environ.get("JWT_SECRET_KEY")
    if not jwt_secret:
        raise RuntimeError(
            "JWT_SECRET_KEY is not set in .env — please add it and restart."
        )
    app.config["JWT_SECRET_KEY"] = jwt_secret
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 60 * 60 * 8   # 8 hours

    # ------------------------------------------------------------------ #
    # Extensions                                                           #
    # ------------------------------------------------------------------ #
    # Allow requests from the Vite dev server and the production build
    CORS(app, resources={r"/api/*": {"origins": [
        "http://localhost:5173",   # Vite dev
        "http://127.0.0.1:5173",
        "http://localhost:3000",   # fallback CRA
    ]}}, supports_credentials=True)

    jwt = JWTManager(app)

    # ------------------------------------------------------------------ #
    # Blueprints                                                           #
    # ------------------------------------------------------------------ #
    app.register_blueprint(auth_bp)
    app.register_blueprint(climate_bp)
    app.register_blueprint(ml_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(performance_bp)

    # ------------------------------------------------------------------ #
    # Health-check                                                         #
    # ------------------------------------------------------------------ #
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "app": "EarthScape Climate Agency"}), 200

    # ------------------------------------------------------------------ #
    # Centralised error handlers                                           #
    # ------------------------------------------------------------------ #
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad request", "detail": str(e)}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"error": "Unauthorized — valid JWT required"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "Forbidden — insufficient role"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify({"error": "Unprocessable entity", "detail": str(e)}), 422

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error"}), 500

    # MongoDB connection failure handler (never leaks connection string or stack trace)
    from pymongo.errors import PyMongoError
    @app.errorhandler(PyMongoError)
    def database_error(e):
        return jsonify({"error": "Database service unavailable. Please check cluster connectivity."}), 503

    # JWT-specific error handlers
    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({"error": "Missing or invalid token", "reason": reason}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({"error": "Invalid token", "reason": reason}), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({"error": "Token has expired"}), 401

    return app


if __name__ == "__main__":
    app = create_app()
    print("  EarthScape Climate Agency — Flask API")
    print("  Listening on http://localhost:5000")
    print("  Press Ctrl+C to stop")
    # debug=False by default; set FLASK_DEBUG=1 in .env only for development
    debug_mode = os.environ.get("FLASK_DEBUG", "0").strip().lower() in ("1", "true", "yes")
    api_host = os.environ.get("API_HOST", "127.0.0.1").strip()
    app.run(host=api_host, port=5000, debug=debug_mode, use_reloader=False)

