
import os
import uuid

from functools import wraps
from datetime import timedelta

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from dotenv import load_dotenv
from supabase import create_client
from werkzeug.security import check_password_hash

load_dotenv()

# ---------------- CONFIGURATION ----------------

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true",
    SESSION_COOKIE_SAMESITE="None",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30)
)

frontend_origin = os.getenv("FRONTEND_ORIGIN")

if not frontend_origin:
    raise RuntimeError("FRONTEND_ORIGIN is missing")

CORS(
    app,
    resources={r"/*": {"origins": [frontend_origin]}},
    supports_credentials=True
)

# ---------------- SUPABASE ----------------

SUPABASE_URL = os.getenv("https://pnqqnmfmfvqqopbkawbd.supabase.co")
SUPABASE_KEY = os.getenv("sb_publishable_ZRGW4WVguAyFYj08Yt0UtA_uNbp6Cm8")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase configuration missing")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# ---------------- ADMIN AUTHENTICATION ----------------

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("is_admin"):
            return jsonify({
                "success": False,
                "error": "Authentication required"
            }), 401

        return function(*args, **kwargs)

    return wrapper


# ---------------- HOME ----------------

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "project": "PHISHLAB",
        "status": "online"
    })


# ---------------- SIMULATION ----------------

@app.route("/submit", methods=["POST"])
def submit():

    data = request.get_json(silent=True) or {}

    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))

    if not username or not password:
        return jsonify({
            "error": "All fields are required"
        }), 400

    if not username.endswith("@phishlab.test"):
        return jsonify({
            "error": "Only synthetic test accounts are accepted"
        }), 403

    if len(username) > 254 or len(password) > 128:
        return jsonify({
            "error": "Input exceeds allowed length"
        }), 400

    simulation_id = str(uuid.uuid4())

    try:

        supabase.table("simulation_submissions").insert({
            "test_username": username,
            "password_length": len(password),
            "session_id": simulation_id
        }).execute()

        return jsonify({
            "success": True,
            "simulation_id": simulation_id
        }), 200

    except Exception:

        app.logger.exception("Supabase insertion failed")

        return jsonify({
            "error": "Database operation failed"
        }), 500


# ---------------- ADMIN LOGIN ----------------

@app.route("/admin-login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True) or {}

    username = str(data.get("username", ""))
    password = str(data.get("password", ""))

    expected_username = os.getenv("ADMIN_USERNAME", "")
    password_hash = os.getenv("ADMIN_PASSWORD_HASH", "")

    if (
        not expected_username
        or not password_hash
        or username != expected_username
        or not check_password_hash(password_hash, password)
    ):

        return jsonify({
            "error": "Invalid username or password"
        }), 401

    session.clear()

    session["is_admin"] = True
    session.permanent = True

    return jsonify({
        "success": True,
        "message": "Authenticated"
    })


# ---------------- DASHBOARD ----------------

@app.route("/dashboard-data", methods=["GET"])
@admin_required
def dashboard_data():

    try:

        response = (
            supabase
            .table("simulation_submissions")
            .select("id, test_username, password_length, submitted_at")
            .order("submitted_at", desc=True)
            .limit(100)
            .execute()
        )

        records = response.data or []

        return jsonify({
            "success": True,
            "total": len(records),
            "submissions": records
        })

    except Exception:

        app.logger.exception("Dashboard query failed")

        return jsonify({
            "error": "Unable to retrieve dashboard records"
        }), 500


# ---------------- LOGOUT ----------------

@app.route("/admin-logout", methods=["POST"])
@admin_required
def admin_logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logged out"
    })


# ---------------- RUN SERVER ----------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=False
    )
