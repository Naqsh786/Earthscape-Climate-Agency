# Auth routes - /api/auth POST /signup  creates Analyst account (public) POST /login 
# returns JWT GET /me  returns current user info (JWT required) POST /create-admin 
# creates Admin acco

import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from werkzeug.security import generate_password_hash, check_password_hash
from backend.db import get_db
from backend.utils import admin_required, serialize_doc

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# Simple validators
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def _validate_signup(data):
    errors = []
    username = (data.get("username") or "").strip()
    email    = (data.get("email") or "").strip()
    password = (data.get("password") or "")
    if not username or len(username) < 3 or len(username) > 64:
        errors.append("username must be between 3 and 64 characters")
    if not EMAIL_RE.match(email) or len(email) > 128:
        errors.append("invalid email address (max 128 characters)")
    if len(password) < 6 or len(password) > 128:
        errors.append("password must be between 6 and 128 characters")
    return username, email, password, errors


@auth_bp.route("/signup", methods=["POST"])
def signup():
    """Public signup — always creates Analyst role."""
    data = request.get_json(silent=True) or {}
    username, email, password, errors = _validate_signup(data)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 422

    db = get_db()
    users = db["users"]

    if users.find_one({"$or": [{"username": username}, {"email": email}]}):
        return jsonify({"error": "Username or email already registered"}), 409

    hashed = generate_password_hash(password)   # scrypt by default (Werkzeug 3.0)
    user_doc = {
        "username": username,
        "email": email,
        "password_hash": hashed,
        "role": "Analyst",   # public signup is ALWAYS Analyst
    }
    result = users.insert_one(user_doc)

    token = create_access_token(
        identity=username,
        additional_claims={"role": "Analyst", "user_id": str(result.inserted_id)}
    )
    return jsonify({"message": "Account created", "token": token, "role": "Analyst"}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Login with username + password  JWT."""
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 422

    if len(username) > 64 or len(password) > 128:
        return jsonify({"error": "Invalid username or password length"}), 422

    db = get_db()
    user = db["users"].find_one({"username": username})

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(
        identity=username,
        additional_claims={"role": user["role"], "user_id": str(user["_id"])}
    )
    return jsonify({
        "token": token,
        "username": username,
        "role": user["role"]
    }), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Return current user profile (no password_hash)."""
    username = get_jwt_identity()
    db = get_db()
    user = db["users"].find_one({"username": username}, {"password_hash": 0})
    if not user:
        return jsonify({"error": "User not found"}), 404
    doc = serialize_doc(user)
    return jsonify(doc), 200


@auth_bp.route("/create-admin", methods=["POST"])
@admin_required
def create_admin():
    """Create an Admin account. Only an existing Admin can call this."""
    data = request.get_json(silent=True) or {}
    username, email, password, errors = _validate_signup(data)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 422

    db = get_db()
    users = db["users"]

    if users.find_one({"$or": [{"username": username}, {"email": email}]}):
        return jsonify({"error": "Username or email already registered"}), 409

    hashed = generate_password_hash(password)
    user_doc = {
        "username": username,
        "email": email,
        "password_hash": hashed,
        "role": "Admin",
    }
    result = users.insert_one(user_doc)

    return jsonify({
        "message": f"Admin account '{username}' created",
        "user_id": str(result.inserted_id)
    }), 201

