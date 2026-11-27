# Shared utilities for the EarthScape Flask API. - JWT role decorators (admin_required,
# analyst_required) - Safe MongoDB document serializer - Pagination helper

from functools import wraps
from bson import ObjectId
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt


# Role decorators

def admin_required(fn):
    """Allow only Admin-role JWTs. Returns 403 for Analyst or missing role."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        if claims.get("role") != "Admin":
            return jsonify({"error": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper


def analyst_required(fn):
    """Allow Admin or Analyst JWTs. Returns 403 for unknown roles."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        if claims.get("role") not in ("Admin", "Analyst"):
            return jsonify({"error": "Analyst or Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper


# MongoDB document serializer

def serialize_doc(doc):
    """Convert a single MongoDB document to a JSON-safe dict."""
    if doc is None:
        return None
    result = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, list):
            result[key] = [
                str(v) if isinstance(v, ObjectId) else v for v in value
            ]
        else:
            result[key] = value
    return result


def serialize_docs(docs):
    """Convert a list of MongoDB documents to JSON-safe dicts."""
    return [serialize_doc(d) for d in docs]


# Pagination helper

def paginate_cursor(collection, query_filter, page, limit, sort_field=None, sort_dir=-1, projection=None):
    """
    Returns:
        items  : list of serialized documents
        total  : total matching documents (int)
        pages  : number of pages (int)
    """
    try:
        page = max(1, int(page))
    except (TypeError, ValueError):
        page = 1
    try:
        limit = max(1, min(int(limit), 500))   # hard cap at 500
    except (TypeError, ValueError):
        limit = 100
    skip = (page - 1) * limit

    total = collection.count_documents(query_filter)

    cursor = collection.find(query_filter, projection)
    if sort_field:
        cursor = cursor.sort(sort_field, sort_dir)
    cursor = cursor.skip(skip).limit(limit)

    items = serialize_docs(list(cursor))
    pages = (total + limit - 1) // limit if total > 0 else 0

    return items, total, pages

