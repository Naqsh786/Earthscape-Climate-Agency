# Climate routes - /api/climate GET /regions GET /data?region=X&year=Y&page=1&limit=100
# GET /aggregates?region=X&year=Y GET /live GET /stats

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from backend.db import get_db
from backend.utils import analyst_required, paginate_cursor, serialize_docs

climate_bp = Blueprint("climate", __name__, url_prefix="/api/climate")


@climate_bp.route("/regions", methods=["GET"])
@jwt_required()
def regions():
    """Return the list of unique regions in climate_readings."""
    db = get_db()
    region_list = db["climate_readings"].distinct("region")
    return jsonify({"regions": sorted(region_list)}), 200


@climate_bp.route("/data", methods=["GET"])
@analyst_required
def data():
    """
    Paginated climate readings.
    Query params: region, year, page (default 1), limit (default 100, max 500)
    """
    region = request.args.get("region", "").strip()
    year   = request.args.get("year", "").strip()
    try:
        page = max(1, int(request.args.get("page", 1)))
    except (TypeError, ValueError):
        page = 1
    try:
        limit = max(1, min(int(request.args.get("limit", 100)), 500))
    except (ValueError, TypeError):
        limit = 100

    query = {}
    if region:
        query["region"] = region
    if year:
        try:
            y = int(year)
            query["date"] = {"$regex": f"^{y}-"}
        except ValueError:
            return jsonify({"error": "year must be an integer"}), 422

    db = get_db()
    items, total, pages = paginate_cursor(
        db["climate_readings"], query, page, limit, sort_field="date", sort_dir=1
    )
    return jsonify({
        "data": items,
        "total": total,
        "page": int(page),
        "pages": pages,
        "limit": int(limit)
    }), 200


@climate_bp.route("/aggregates", methods=["GET"])
@analyst_required
def aggregates():
    """Monthly aggregates. Query params: region, year."""
    region = request.args.get("region", "").strip()
    year   = request.args.get("year", "").strip()

    query = {}
    if region:
        query["region"] = region
    if year:
        try:
            y = int(year)
            query["year_month"] = {"$regex": f"^{y}-"}
        except ValueError:
            return jsonify({"error": "year must be an integer"}), 422

    db = get_db()
    docs = list(db["aggregates"].find(query, {"_id": 0}).sort("year_month", 1).limit(500))
    return jsonify({"aggregates": docs, "count": len(docs)}), 200


@climate_bp.route("/live", methods=["GET"])
@jwt_required()
def live():
    """Return the 20 most recent live telemetry readings."""
    db = get_db()
    docs = list(
        db["live_readings"]
        .find({}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(20)
    )
    # Convert datetime objects to ISO string for JSON
    for doc in docs:
        if "timestamp" in doc and hasattr(doc["timestamp"], "isoformat"):
            doc["timestamp"] = doc["timestamp"].isoformat()
    return jsonify({"live": docs, "count": len(docs)}), 200


@climate_bp.route("/stats", methods=["GET"])
@analyst_required
def stats():
    """
    Summary statistics using MongoDB aggregation pipeline.
    Optional query param: region
    """
    region = request.args.get("region", "").strip()
    db = get_db()

    match_stage = {}
    if region:
        match_stage["region"] = region

    pipeline = [
        {"$match": match_stage} if match_stage else {"$match": {}},
        {"$group": {
            "_id": None,
            "avg_temperature": {"$avg": "$temperature"},
            "max_temperature": {"$max": "$temperature"},
            "min_temperature": {"$min": "$temperature"},
            "avg_rainfall":    {"$avg": "$rainfall"},
            "max_rainfall":    {"$max": "$rainfall"},
            "avg_co2":         {"$avg": "$co2"},
            "max_co2":         {"$max": "$co2"},
            "total_records":   {"$sum": 1},
        }}
    ]

    result = list(db["climate_readings"].aggregate(pipeline))
    if result:
        stat = result[0]
        stat.pop("_id", None)
        # Round to 2 decimal places
        for k, v in stat.items():
            if isinstance(v, float):
                stat[k] = round(v, 2)
    else:
        stat = {}

    return jsonify({"stats": stat, "region_filter": region or "all"}), 200

