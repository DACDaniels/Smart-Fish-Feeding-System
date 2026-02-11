from flask import Flask, render_template, jsonify, Response
import cv2
import sqlite3

app = Flask(__name__)

DB_NAME = "fish_feeding.db"
VIDEO_SOURCE = "../videos/dev/dev1.mov"

cap = cv2.VideoCapture(VIDEO_SOURCE)

# ===============================
# VIDEO STREAM (MJPEG)
# ===============================
def generate_frames():
    while True:
        success, frame = cap.read()
        if not success:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        ret, buffer = cv2.imencode(".jpg", frame)
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" +
            buffer.tobytes() + b"\r\n"
        )

# ===============================
# DB HELPER
# ===============================
def query_db(query, one=False):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query)

    if query.strip().upper().startswith("SELECT"):
        rows = cur.fetchall()
        conn.close()
        return rows[0] if rows and one else rows
    else:
        conn.commit()
        conn.close()
        return None


# ===============================
# ROUTES
# ===============================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

# ---- FEEDING STATE ----
@app.route("/api/status")
def status():
    row = query_db("SELECT active, updated_at FROM feeding_state LIMIT 1", one=True)

    if not row:
        return jsonify({
            "feeding_active": False,
            "feeding_start_time": None
        })

    return jsonify({
        "feeding_active": bool(row["active"]),
        "feeding_start_time": row["updated_at"]
    })

@app.route("/api/start", methods=["POST"])
def start():
    query_db("UPDATE feeding_state SET active=1, updated_at=datetime('now')")
    return jsonify({"status": "FEEDING_STARTED"})

@app.route("/api/stop", methods=["POST"])
def stop():
    query_db("UPDATE feeding_state SET active=0, updated_at=datetime('now')")
    return jsonify({"status": "FEEDING_STOPPED"})

# ---- METRICS ----
@app.route("/api/latest")
def latest():
    row = query_db(
        "SELECT avg_rbp FROM feeding_sessions ORDER BY id DESC LIMIT 1",
        one=True
    )
    return jsonify({"avg_rbp": row["avg_rbp"] if row else 0})

@app.route("/api/biomass-trend")
def trend():
    rows = query_db("""
        SELECT date, avg_rbp
        FROM feeding_sessions
        ORDER BY id ASC
    """)

    if not rows or len(rows) < 2:
        return jsonify([])

    max_rbp = max(r["avg_rbp"] for r in rows) or 1

    return jsonify([
        {
            "date": r["date"],
            "rbi": round((r["avg_rbp"] / max_rbp) * 100, 1)
        }
        for r in rows
    ])

@app.route("/api/feed-recommendation")
def recommendation():
    row = query_db(
        "SELECT avg_rbp FROM feeding_sessions ORDER BY id DESC LIMIT 1",
        one=True
    )

    if not row:
        return jsonify({"action": "NO DATA", "feed_grams": 0, "message": "No data"})

    rbp = row["avg_rbp"]

    if rbp >= 15:
        return jsonify({"action": "ADD FEED", "feed_grams": 50, "message": "Strong response"})
    elif rbp >= 10:
        return jsonify({"action": "ADD FEED", "feed_grams": 25, "message": "Moderate response"})
    elif rbp >= 7:
        return jsonify({"action": "HOLD", "feed_grams": 0, "message": "Stabilising"})
    else:
        return jsonify({"action": "STOP FEEDING", "feed_grams": 0, "message": "Declining"})

# ===============================
# RUN
# ===============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
