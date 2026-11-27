# Alerts routes - /api/alerts GET /  paginated alerts list PUT /<id>/acknowledge 
# Admin only GET /settings  current thresholds PUT /settings  Admin only; update
# threshold (re-evaluates ale

import json, math, os
from bson import ObjectId
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from backend.db import get_db
from backend.utils import analyst_required, admin_required, paginate_cursor, serialize_doc
from pipeline.alert_engine import evaluate_alerts

alerts_bp = Blueprint("alerts", __name__, url_prefix="/api/alerts")

CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "pipeline", "config.json"
)


@alerts_bp.route("/", methods=["GET"])
@analyst_required
def list_alerts():
    """Paginated alerts list. Query: region, severity, status, page, limit."""
    region   = request.args.get("region", "").strip()
    severity = request.args.get("severity", "").strip().upper()
    status   = request.args.get("status", "").strip().upper()
    try:
        page = max(1, int(request.args.get("page", 1)))
    except (TypeError, ValueError):
        page = 1
    limit = request.args.get("limit", 50)

    query = {}
    if region:
        query["region"] = region
    if severity in ("MODERATE", "HIGH", "CRITICAL"):
        query["severity"] = severity
    if status in ("OPEN", "ACTIVE", "ACKNOWLEDGED"):
        query["status"] = status

    db = get_db()
    items, total, pages = paginate_cursor(
        db["alerts"], query, page, limit, sort_field="date", sort_dir=-1
    )
    return jsonify({"alerts": items, "total": total, "page": int(page), "pages": pages}), 200


@alerts_bp.route("/<alert_id>/acknowledge", methods=["PUT"])
@admin_required
def acknowledge(alert_id):
    """Admin: mark an alert as ACKNOWLEDGED."""
    try:
        oid = ObjectId(alert_id)
    except Exception:
        return jsonify({"error": "Invalid alert id"}), 422

    db = get_db()
    result = db["alerts"].update_one(
        {"_id": oid},
        {"$set": {"status": "ACKNOWLEDGED"}}
    )
    if result.matched_count == 0:
        return jsonify({"error": "Alert not found"}), 404
    return jsonify({"message": "Alert acknowledged", "id": alert_id}), 200


@alerts_bp.route("/settings", methods=["GET"])
@jwt_required()
def get_settings():
    """Return current alert threshold settings."""
    db = get_db()
    docs = list(db["settings"].find({}, {"_id": 0}))
    return jsonify({"settings": docs}), 200


@alerts_bp.route("/settings", methods=["PUT"])
@admin_required
def update_settings():
    """
    Admin: update a threshold.
    Body: { "key": "temperature_max", "value": 40 }
    """
    data = request.get_json(silent=True) or {}
    key   = (data.get("key") or "").strip()
    value = data.get("value")

    if not key or value is None:
        return jsonify({"error": "key and value are required"}), 422

    allowed_keys = {"temperature_max", "temperature_min", "rainfall_max", "co2_max"}
    if key not in allowed_keys:
        return jsonify({"error": f"key must be one of {sorted(allowed_keys)}"}), 422

    try:
        value = float(value)
    except (TypeError, ValueError):
        return jsonify({"error": "value must be a number"}), 422
    if not math.isfinite(value):
        return jsonify({"error": "value must be a finite number"}), 422
    if not -100 <= value <= 5000:
        return jsonify({"error": "value is outside the accepted range"}), 422

    db = get_db()
    result = db["settings"].update_one(
        {"key": key},
        {"$set": {"value": value}},
        upsert=True
    )

    # Sync to config.json (fallback file)
    try:
        cfg = {}
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r") as f:
                cfg = json.load(f)
        cfg[key] = value
        with open(CONFIG_PATH, "w") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass   # config.json sync failure is non-fatal

    # Re-run alert evaluation with the new threshold
    try:
        new_count = evaluate_alerts()
        return jsonify({
            "message": f"Threshold '{key}' updated to {value}",
            "alert_count": new_count
        }), 200
    except Exception as e:
        return jsonify({
            "message": f"Threshold '{key}' updated to {value}",
            "error": "Failed to re-evaluate alerts",
            "alert_count": 0
        }), 200

