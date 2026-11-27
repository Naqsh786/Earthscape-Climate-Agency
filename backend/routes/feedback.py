# Feedback routes - /api/feedback POST /  any logged-in user; submit feedback GET / 
# Admin only; paginated list PUT /<id>/status  Admin only; update status

from bson import ObjectId
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.db import get_db
from backend.utils import admin_required, paginate_cursor, serialize_doc

feedback_bp = Blueprint("feedback", __name__, url_prefix="/api/feedback")


@feedback_bp.route("/", methods=["POST"])
@jwt_required()
def submit_feedback():
    """Any logged-in user can submit a feedback / support request."""
    data     = request.get_json(silent=True) or {}
    username = get_jwt_identity()

    subject = (data.get("subject") or "").strip()
    message = (data.get("message") or "").strip()
    category = (data.get("category") or "General").strip()[:40]

    if not subject or not message:
        return jsonify({"error": "subject and message are required"}), 422
    if len(subject) > 200:
        return jsonify({"error": "subject too long (max 200 chars)"}), 422
    if len(message) > 2000:
        return jsonify({"error": "message too long (max 2000 chars)"}), 422

    doc = {
        "username": username,
        "subject":  subject,
        "message":  message,
        "category": category,
        "status":   "OPEN",
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }
    db = get_db()
    result = db["feedback"].insert_one(doc)
    return jsonify({"message": "Feedback submitted", "id": str(result.inserted_id)}), 201


@feedback_bp.route("/", methods=["GET"])
@admin_required
def list_feedback():
    """Admin: paginated list of all feedback."""
    try:
        page = max(1, int(request.args.get("page", 1)))
    except (TypeError, ValueError):
        page = 1
    limit  = request.args.get("limit", 20)
    status = request.args.get("status", "").strip().upper()

    query = {}
    if status in ("OPEN", "IN_PROGRESS", "RESOLVED"):
        query["status"] = status

    db = get_db()
    items, total, pages = paginate_cursor(
        db["feedback"], query, page, limit, sort_field="submitted_at", sort_dir=-1
    )
    return jsonify({"feedback": items, "total": total, "page": int(page), "pages": pages}), 200


@feedback_bp.route("/<fb_id>/status", methods=["PUT"])
@admin_required
def update_status(fb_id):
    """Admin: update feedback status (OPEN  IN_PROGRESS  RESOLVED)."""
    try:
        oid = ObjectId(fb_id)
    except Exception:
        return jsonify({"error": "Invalid feedback id"}), 422

    data       = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").strip().upper()

    allowed = {"OPEN", "IN_PROGRESS", "RESOLVED"}
    if new_status not in allowed:
        return jsonify({"error": f"status must be one of {sorted(allowed)}"}), 422

    db = get_db()
    result = db["feedback"].update_one(
        {"_id": oid},
        {"$set": {"status": new_status}}
    )
    if result.matched_count == 0:
        return jsonify({"error": "Feedback not found"}), 404
    return jsonify({"message": f"Status updated to {new_status}", "id": fb_id}), 200

