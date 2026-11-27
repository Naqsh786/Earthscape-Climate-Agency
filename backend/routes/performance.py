# Performance routes - /api/performance GET /logs?page=1&limit=20  Admin only; job
# execution logs

from flask import Blueprint, request, jsonify
from backend.db import get_db
from backend.utils import admin_required, paginate_cursor

performance_bp = Blueprint("performance", __name__, url_prefix="/api/performance")


@performance_bp.route("/logs", methods=["GET"])
@admin_required
def job_logs():
    """Admin: paginated ML/batch job execution logs."""
    page  = request.args.get("page", 1)
    limit = request.args.get("limit", 20)
    job   = request.args.get("job", "").strip()   # optional filter by job name

    query = {}
    if job:
        query["job"] = {"$regex": job, "$options": "i"}

    db = get_db()
    items, total, pages = paginate_cursor(
        db["job_logs"], query, page, limit, sort_field="timestamp", sort_dir=-1
    )
    return jsonify({"logs": items, "total": total, "page": int(page), "pages": pages}), 200

