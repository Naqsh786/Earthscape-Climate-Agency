# ML routes - /api/ml GET /predictions?region=X GET /anomalies?region=X&severity=HIGH
# GET /correlations POST /retrain (Admin only)

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from backend.db import get_db
from backend.utils import analyst_required, admin_required, serialize_docs

ml_bp = Blueprint("ml", __name__, url_prefix="/api/ml")


@ml_bp.route("/predictions", methods=["GET"])
@analyst_required
def predictions():
    """Return trend predictions. Filter by region (optional)."""
    region = request.args.get("region", "").strip()
    query = {"region": region} if region else {}

    db = get_db()
    docs = list(
        db["predictions"]
        .find(query, {"_id": 0})
        .sort("date", 1)
        .limit(1000)   # max 1000 rows per request
    )
    return jsonify({"predictions": docs, "count": len(docs), "region": region or "all"}), 200


@ml_bp.route("/anomalies", methods=["GET"])
@analyst_required
def anomalies():
    """Return detected anomalies. Filter by region and/or severity."""
    region   = request.args.get("region", "").strip()
    severity = request.args.get("severity", "").strip().upper()

    query = {}
    if region:
        query["region"] = region
    if severity in ("LOW", "MODERATE", "HIGH", "CRITICAL"):
        query["severity"] = severity

    db = get_db()
    docs = list(
        db["anomalies"]
        .find(query, {"_id": 0})
        .sort("date", 1)
        .limit(500)
    )
    return jsonify({"anomalies": docs, "count": len(docs)}), 200


@ml_bp.route("/correlations", methods=["GET"])
@analyst_required
def correlations():
    """Return all Pearson correlation records."""
    db = get_db()
    docs = list(db["correlations"].find({}, {"_id": 0}))
    return jsonify({"correlations": docs, "count": len(docs)}), 200


@ml_bp.route("/retrain", methods=["POST"])
@admin_required
def retrain():
    """
    Admin-only: re-run the full ML pipeline (predict + anomalies + correlations).
    This can take 10–30 seconds on first run.
    """
    try:
        import sys
        import os
        # Make sure the project root is on sys.path
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        if project_root not in sys.path:
            sys.path.insert(0, project_root)

        from ml.train_models import train_all_models
        result = train_all_models()
        return jsonify({"message": "Retrain complete", "result": result}), 200
    except Exception as exc:
        return jsonify({"error": "Retrain failed", "detail": str(exc)}), 500

