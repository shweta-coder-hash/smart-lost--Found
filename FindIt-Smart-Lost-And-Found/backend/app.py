import os
import uuid
from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from db import get_db_connection, init_db

load_dotenv()
init_db()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
app.secret_key = os.getenv("SECRET_KEY", "findit-dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB max upload
CORS(app, supports_credentials=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# -------------------- FRONTEND ROUTES --------------------

@app.route("/")
def serve_home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def serve_static(path):
    target = os.path.join(FRONTEND_DIR, path)
    if os.path.isfile(target):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)


# -------------------- AUTH API --------------------

@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or request.form
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""

    if not full_name or not email or not password:
        return jsonify({"success": False, "message": "Name, email, and password are required."}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({"success": False, "message": "Email already registered."}), 409

        password_hash = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (full_name, email, phone, password_hash) VALUES (%s, %s, %s, %s)",
            (full_name, email, phone, password_hash),
        )
        conn.commit()
        user_id = cursor.lastrowid
        session["user_id"] = user_id
        session["user_name"] = full_name

        return jsonify({
            "success": True,
            "message": "Account created successfully!",
            "user": {"id": user_id, "full_name": full_name, "email": email},
        }), 201
    finally:
        cursor.close()
        conn.close()


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or request.form
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"success": False, "message": "Email and password are required."}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"success": False, "message": "Invalid email or password."}), 401

        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]

        return jsonify({
            "success": True,
            "message": "Login successful!",
            "user": {"id": user["id"], "full_name": user["full_name"], "email": user["email"]},
        })
    finally:
        cursor.close()
        conn.close()


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True, "message": "Logged out successfully."})


@app.route("/api/auth/me", methods=["GET"])
def current_user():
    if "user_id" in session:
        return jsonify({
            "authenticated": True,
            "user": {"id": session["user_id"], "full_name": session.get("user_name")},
        })
    return jsonify({"authenticated": False})


# -------------------- ITEMS API --------------------

@app.route("/api/items", methods=["GET"])
def get_items():
    item_type = request.args.get("type", "").strip().lower()
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "open").strip().lower()

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT i.*, 
                   COALESCE(u.full_name, 'FindIt Community Member') AS reporter_name,
                   COALESCE(u.email, 'shweetak878@gmail.com') AS reporter_email,
                   COALESCE(u.phone, '+91 9654556312') AS reporter_phone
            FROM items i
            LEFT JOIN users u ON i.user_id = u.id
            WHERE 1=1
        """
        params = []

        if status in ("open", "claimed", "resolved"):
            query += " AND i.status = %s"
            params.append(status)

        if item_type in ("lost", "found"):
            query += " AND i.item_type = %s"
            params.append(item_type)

        if category:
            query += " AND i.category = %s"
            params.append(category)

        if search:
            query += " AND (i.item_name LIKE %s OR i.location LIKE %s OR i.category LIKE %s OR i.description LIKE %s)"
            like_val = f"%{search}%"
            params.extend([like_val, like_val, like_val, like_val])

        query += " ORDER BY i.created_at DESC"
        cursor.execute(query, tuple(params))
        items = cursor.fetchall()

        for item in items:
            if item.get("event_date"):
                item["event_date"] = item["event_date"].isoformat()
            if item.get("created_at"):
                item["created_at"] = item["created_at"].isoformat()

        return jsonify({"success": True, "items": items})
    finally:
        cursor.close()
        conn.close()


@app.route("/api/items", methods=["POST"])
def create_item():
    item_type = (request.form.get("itemType") or "lost").strip().lower()
    if item_type not in ("lost", "found"):
        item_type = "lost"

    item_name = (request.form.get("itemName") or "").strip()
    category = (request.form.get("category") or "").strip()
    colour = (request.form.get("colour") or "").strip()
    event_date = (request.form.get("lostDate") or request.form.get("eventDate") or "").strip()
    location = (request.form.get("location") or "").strip()
    description = (request.form.get("description") or "").strip()

    if not item_name or not category or not event_date or not location:
        return jsonify({"success": False, "message": "Please fill all required (*) fields."}), 400

    image_url = ""
    photo = request.files.get("itemPhoto")
    if photo and photo.filename:
        if not allowed_file(photo.filename):
            return jsonify({"success": False, "message": "Only PNG, JPG, JPEG, or WEBP images allowed."}), 400
        ext = photo.filename.rsplit(".", 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        save_path = os.path.join(UPLOAD_DIR, secure_filename(unique_name))
        photo.save(save_path)
        image_url = f"/uploads/{unique_name}"

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor()
    try:
        user_id = session.get("user_id")
        cursor.execute(
            """INSERT INTO items
               (user_id, item_type, item_name, category, colour, event_date, location, description, image_url)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (user_id, item_type, item_name, category, colour, event_date, location, description, image_url),
        )
        conn.commit()
        return jsonify({
            "success": True,
            "message": f"{item_type.capitalize()} item reported successfully!",
            "item_id": cursor.lastrowid,
        }), 201
    finally:
        cursor.close()
        conn.close()


# -------------------- CLAIMS & HISTORY API --------------------

@app.route("/api/claims", methods=["GET"])
def get_claims():
    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT c.*, 
                   i.item_name, i.item_type, i.category, i.colour, i.location, i.event_date, i.image_url, i.status AS item_status
            FROM claims c
            JOIN items i ON c.item_id = i.id
            ORDER BY c.created_at DESC
        """)
        claims = cursor.fetchall()
        for c in claims:
            if c.get("event_date"):
                c["event_date"] = c["event_date"].isoformat()
            if c.get("created_at"):
                c["created_at"] = c["created_at"].isoformat()
        return jsonify({"success": True, "claims": claims})
    finally:
        cursor.close()
        conn.close()


@app.route("/api/claims", methods=["POST"])
def create_claim():
    data = request.get_json(silent=True) or request.form
    item_id = data.get("item_id")
    claimer_name = (data.get("claimer_name") or "").strip()
    claimer_email = (data.get("claimer_email") or "").strip()
    claimer_phone = (data.get("claimer_phone") or "").strip()
    message = (data.get("message") or "").strip()

    if not item_id or not claimer_name or not claimer_email or not message:
        return jsonify({"success": False, "message": "Please fill all required (*) fields."}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO claims (item_id, claimer_name, claimer_email, claimer_phone, message)
               VALUES (%s, %s, %s, %s, %s)""",
            (item_id, claimer_name, claimer_email, claimer_phone, message),
        )
        cursor.execute("UPDATE items SET status = 'claimed' WHERE id = %s", (item_id,))
        conn.commit()
        return jsonify({
            "success": True,
            "message": "Item claimed successfully! Moved to Claim History."
        }), 201
    finally:
        cursor.close()
        conn.close()




# -------------------- ANALYTICS DASHBOARD API --------------------

@app.route("/api/dashboard/stats", methods=["GET"])
def get_dashboard_stats():
    period = request.args.get("period", "30d").strip().lower()
    days_map = {"7d": 7, "30d": 30, "90d": 90, "1y": 365}
    days = days_map.get(period)

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "message": "Database connection failed."}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        date_filter_items = ""
        date_filter_claims = ""
        params_items = []
        params_claims = []

        if days:
            date_filter_items = " WHERE created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)"
            date_filter_claims = " WHERE created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)"
            params_items = [days]
            params_claims = [days]

        # Summary KPIs
        cursor.execute(f"""
            SELECT
                COUNT(*) AS total_reported,
                SUM(CASE WHEN item_type = 'lost' THEN 1 ELSE 0 END) AS total_lost,
                SUM(CASE WHEN item_type = 'found' THEN 1 ELSE 0 END) AS total_found,
                SUM(CASE WHEN status IN ('claimed', 'resolved') THEN 1 ELSE 0 END) AS total_claimed_items,
                SUM(CASE WHEN status = 'open' THEN 1 ELSE 0 END) AS active_open
            FROM items
            {date_filter_items}
        """, tuple(params_items))
        kpi = cursor.fetchone() or {}

        cursor.execute(f"""
            SELECT COUNT(*) AS total_claims_received
            FROM claims
            {date_filter_claims}
        """, tuple(params_claims))
        claims_kpi = cursor.fetchone() or {}

        # Time-series trend (grouped by date or month for 1y/all)
        group_expr = "DATE_FORMAT(created_at, '%Y-%m')" if period in ("1y", "all") else "DATE(created_at)"
        cursor.execute(f"""
            SELECT
                {group_expr} AS bucket,
                SUM(CASE WHEN item_type = 'lost' THEN 1 ELSE 0 END) AS lost_count,
                SUM(CASE WHEN item_type = 'found' THEN 1 ELSE 0 END) AS found_count,
                SUM(CASE WHEN status IN ('claimed', 'resolved') THEN 1 ELSE 0 END) AS claimed_count
            FROM items
            {date_filter_items}
            GROUP BY bucket
            ORDER BY bucket ASC
        """, tuple(params_items))
        item_series = cursor.fetchall()

        cursor.execute(f"""
            SELECT
                {group_expr} AS bucket,
                COUNT(*) AS received_claims
            FROM claims
            {date_filter_claims}
            GROUP BY bucket
            ORDER BY bucket ASC
        """, tuple(params_claims))
        claim_series = cursor.fetchall()

        # Merge buckets cleanly
        buckets_map = {}
        for row in item_series:
            b = str(row["bucket"])
            buckets_map[b] = {
                "label": b,
                "lost": int(row["lost_count"] or 0),
                "found": int(row["found_count"] or 0),
                "claimed": int(row["claimed_count"] or 0),
                "received": 0,
            }
        for row in claim_series:
            b = str(row["bucket"])
            if b not in buckets_map:
                buckets_map[b] = {"label": b, "lost": 0, "found": 0, "claimed": 0, "received": 0}
            buckets_map[b]["received"] = int(row["received_claims"] or 0)

        timeline = [buckets_map[k] for k in sorted(buckets_map.keys())]

        # Category Breakdown
        cursor.execute(f"""
            SELECT category, COUNT(*) AS count
            FROM items
            {date_filter_items}
            GROUP BY category
            ORDER BY count DESC
        """, tuple(params_items))
        categories = cursor.fetchall()

        # Top Locations
        cursor.execute(f"""
            SELECT location, COUNT(*) AS count
            FROM items
            {date_filter_items}
            GROUP BY location
            ORDER BY count DESC
            LIMIT 6
        """, tuple(params_items))
        locations = cursor.fetchall()

        # Recent Activity Table
        cursor.execute("""
            SELECT i.id, i.item_name, i.item_type, i.category, i.location, i.status, i.event_date,
                   c.claimer_name, c.created_at AS claimed_at
            FROM items i
            LEFT JOIN claims c ON c.item_id = i.id
            ORDER BY i.created_at DESC
            LIMIT 10
        """)
        recent = cursor.fetchall()
        for r in recent:
            if r.get("event_date"):
                r["event_date"] = r["event_date"].isoformat()
            if r.get("claimed_at"):
                r["claimed_at"] = r["claimed_at"].isoformat()

        total_rep = int(kpi.get("total_reported") or 0)
        total_clm = int(kpi.get("total_claimed_items") or 0)
        recovery_rate = round((total_clm / total_rep) * 100, 1) if total_rep > 0 else 0.0

        return jsonify({
            "success": True,
            "period": period,
            "kpis": {
                "total_reported": total_rep,
                "lost": int(kpi.get("total_lost") or 0),
                "found": int(kpi.get("total_found") or 0),
                "claimed": total_clm,
                "received": int(claims_kpi.get("total_claims_received") or 0),
                "open": int(kpi.get("active_open") or 0),
                "recovery_rate": recovery_rate,
            },
            "timeline": timeline,
            "categories": categories,
            "locations": locations,
            "recent": recent,
        })
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
