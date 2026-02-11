import cv2
import time
import sqlite3
from datetime import datetime

from metrics import compute_mei, compute_sad, compute_tcs, compute_rbp

DB_NAME = "fish_feeding.db"
VIDEO_SOURCE = "../videos/dev/dev1.mov"
FRAME_SKIP = 3
INSERT_INTERVAL = 5  # seconds


def vision_loop():
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print("❌ Cannot open video source")
        return

    print("✅ Vision engine running (metrics only)")

    prev_gray = None
    last_insert = time.time()

    mei_vals, sad_vals, tcs_vals, rbp_vals = [], [], [], []
    mei_history = []

    session_start = datetime.now()

    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        if int(cap.get(cv2.CAP_PROP_POS_FRAMES)) % FRAME_SKIP != 0:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if prev_gray is None:
            prev_gray = gray
            continue

        diff = cv2.absdiff(gray, prev_gray)

        mei = compute_mei(gray, prev_gray)
        sad = compute_sad(diff)

        mei_history.append(mei)
        if len(mei_history) > 15:
            mei_history.pop(0)

        tcs = compute_tcs(mei_history)
        rbp = compute_rbp(mei, sad, tcs)

        mei_vals.append(mei)
        sad_vals.append(sad)
        tcs_vals.append(tcs)
        rbp_vals.append(rbp)

        prev_gray = gray

        if time.time() - last_insert >= INSERT_INTERVAL:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO feeding_sessions
                (date, start_time, end_time,
                 avg_mei, avg_sad, avg_tcs, avg_rbp, final_decision)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_start.strftime("%Y-%m-%d"),
                session_start.strftime("%H:%M:%S"),
                datetime.now().strftime("%H:%M:%S"),
                round(sum(mei_vals)/len(mei_vals), 2),
                round(sum(sad_vals)/len(sad_vals), 2),
                round(sum(tcs_vals)/len(tcs_vals), 2),
                round(sum(rbp_vals)/len(rbp_vals), 2),
                "AUTO"
            ))

            conn.commit()
            conn.close()

            print(f"📊 Metrics inserted | RBP={sum(rbp_vals)/len(rbp_vals):.2f}")

            mei_vals.clear()
            sad_vals.clear()
            tcs_vals.clear()
            rbp_vals.clear()
            last_insert = time.time()

    cap.release()


if __name__ == "__main__":
    vision_loop()
