import cv2
import os
import numpy as np
from collections import deque
from datetime import datetime

from metrics import compute_mei, compute_sad, compute_tcs, compute_rbp
from feeding_logic import feeding_decision
from database import init_db, log_feeding_session

# ===============================
# INITIALISE DATABASE
# ===============================

init_db()

# ===============================
# CONFIGURATION
# ===============================

VIDEO_FOLDER = "../videos/dev"
VIDEO_NAME = "dev1.mov"

TARGET_WIDTH = 960
FRAME_SKIP = 3
DIFF_THRESHOLD = 25

TCS_WINDOW_SIZE = 15
RBP_WINDOW_SIZE = 20

VIDEO_PATH = os.path.join(VIDEO_FOLDER, VIDEO_NAME)

# ===============================
# OPEN VIDEO
# ===============================

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Error: Cannot open video:", VIDEO_PATH)
    exit()

prev_gray = None
frame_count = 0

mei_history = deque(maxlen=TCS_WINDOW_SIZE)
rbp_history = deque(maxlen=RBP_WINDOW_SIZE)

# Store session values
mei_values = []
sad_values = []
tcs_values = []
rbp_values = []

session_start = datetime.now().strftime("%H:%M:%S")

print("\n--- FEEDING SESSION STARTED ---\n")

# ===============================
# PROCESS VIDEO
# ===============================

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1
    if frame_count % FRAME_SKIP != 0:
        continue

    # Resize
    h, w = frame.shape[:2]
    scale = TARGET_WIDTH / w
    frame = cv2.resize(frame, (TARGET_WIDTH, int(h * scale)))

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    if prev_gray is None:
        prev_gray = gray
        continue

    diff = cv2.absdiff(gray, prev_gray)
    _, motion_mask = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)

    mei = compute_mei(gray, prev_gray)
    sad = compute_sad(motion_mask)

    mei_history.append(mei)
    tcs = compute_tcs(list(mei_history))

    rbp = compute_rbp(mei, sad, tcs)
    rbp_history.append(rbp)

    decision = feeding_decision(list(rbp_history), tcs)

    mei_values.append(mei)
    sad_values.append(sad)
    tcs_values.append(tcs)
    rbp_values.append(rbp)

    timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0

    print(
        f"Time: {timestamp:6.2f}s | "
        f"RBP: {rbp:7.2f} | "
        f"TCS: {tcs:4.2f} | "
        f"DECISION: {decision}"
    )

    cv2.imshow("Live Video (Context)", frame)

    prev_gray = gray

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

session_end = datetime.now().strftime("%H:%M:%S")

# ===============================
# STORE SESSION SUMMARY
# ===============================

log_feeding_session(
    session_start,
    session_end,
    np.mean(mei_values),
    np.mean(sad_values),
    np.mean(tcs_values),
    np.mean(rbp_values),
    decision
)

print("\n--- FEEDING SESSION STORED IN DATABASE ---\n")
