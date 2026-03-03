"""
Unified MediaPipe head & eye tracker.

Features:
 - analyze_frame(img) -> dict  (used by FastAPI)
 - run_tracker()               (live camera demo)
 - Shared, consistent state for head turns & shallow learning counts

Recommended: run inside Python 3.10 venv with:
    pip install mediapipe opencv-python numpy
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque

# ---------- CONFIG ----------
FPS = 30
SHALLOW_SECONDS = 1.5
SHALLOW_THRESHOLD = int(FPS * SHALLOW_SECONDS)
DISTRACT_HEAD_TURNS = 3
JITTER_HEAD_PIXELS = 8
GAZE_CHANGE_COOLDOWN_FRAMES = 2
ALLOWED_BOX_SCALE = 0.18  # fraction of width/height for allowed head zone

SAMPLE_DEBUG_IMAGE = "/mnt/data/WIN_20251125_21_14_08_Pro.jpg"  # test image path

# ---------- MediaPipe Setup ----------
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,       # enables iris landmarks
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ---------- Shared state ----------
prev_head_point = None           # (x_px, y_px) previous nose pixel
prev_head_dir = None             # last head direction string
prev_gaze = None                 # last gaze string
prev_gaze_frame_count = 0

prev_nose = None                 # (x, y) used by analyze_frame for movement calc
shallow_frames = 0               # consecutive frames considered still
head_turn_count = 0
head_outside = False             # was head outside allowed box previously
shallow_count = 0                # number of times entered Shallow Learning
was_shallow = False

turn_history = deque(maxlen=FPS * 60)  # optional decay history


# ---------- Helpers ----------
def landmarks_to_px(landmark, w, h):
    return int(landmark.x * w), int(landmark.y * h)


def get_head_direction(landmarks, w, h):
    nose = landmarks[1]
    nx = (nose.x * w - w / 2) / (w / 2)
    ny = (nose.y * h - h / 2) / (h / 2)

    parts = []
    if nx < -0.15:
        parts.append("Left")
    elif nx > 0.15:
        parts.append("Right")

    if ny < -0.12:
        parts.append("Up")
    elif ny > 0.12:
        parts.append("Down")

    return "-".join(parts) if parts else "Center"


def get_gaze_direction(landmarks):
    """
    Returns "Eyes Left" / "Eyes Center" / "Eyes Right" or None on error.
    Uses MediaPipe iris landmarks (requires refine_landmarks=True).
    """
    try:
        left_outer = landmarks[33].x
        left_inner = landmarks[133].x
        left_iris_x = np.mean([landmarks[i].x for i in range(468, 473)])

        right_outer = landmarks[362].x
        right_inner = landmarks[263].x
        right_iris_x = np.mean([landmarks[i].x for i in range(473, 478)])

        left_ratio = (left_iris_x - left_outer) / (left_inner - left_outer + 1e-6)
        right_ratio = (right_iris_x - right_outer) / (right_inner - right_outer + 1e-6)

        avg_ratio = (left_ratio + (1 - right_ratio)) / 2.0

        if avg_ratio < 0.35:
            return "Eyes Left"
        elif avg_ratio > 0.65:
            return "Eyes Right"
        else:
            return "Eyes Center"
    except Exception:
        return None


def classify_state(head_movement_px, gaze_changed):
    """
    Rule-based classification using global counters.
    """
    global shallow_frames, head_turn_count

    if head_movement_px <= JITTER_HEAD_PIXELS and not gaze_changed:
        shallow_frames += 1
    else:
        shallow_frames = 0

    if shallow_frames >= SHALLOW_THRESHOLD:
        return "Shallow Learning"
    if head_turn_count > DISTRACT_HEAD_TURNS:
        return "Not Studying"
    if gaze_changed:
        return "Possibly Distracted"
    return "Studying"


# ---------- Single-frame analyzer (used by backend) ----------
def analyze_frame(frame):
    """
    Input: BGR OpenCV image (np.ndarray)
    Output: dict with keys:
      - state, head_direction, gaze, head_turns, shallow_count,
        nose [x,y], pupils [(lx,ly),(rx,ry)], allowed_box [l,t,r,b]
    This function updates global counters (turns, shallow episodes) so
    keep backend persistent process running to accumulate state.
    """
    global prev_head_point, prev_head_dir, prev_gaze, prev_gaze_frame_count
    global prev_nose, shallow_frames, head_turn_count, head_outside, shallow_count, was_shallow

    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    output = {
        "state": None,
        "head_direction": None,
        "gaze": None,
        "head_turns": head_turn_count,
        "shallow_count": shallow_count,
        "nose": None,
        "pupils": None,
        "allowed_box": None
    }

    # allowed box coords
    box_w = int(w * ALLOWED_BOX_SCALE)
    box_h = int(h * ALLOWED_BOX_SCALE)
    cx = w // 2
    cy = h // 2
    allowed_left = cx - box_w
    allowed_right = cx + box_w
    allowed_top = cy - box_h
    allowed_bottom = cy + box_h
    output["allowed_box"] = [allowed_left, allowed_top, allowed_right, allowed_bottom]

    if not results.multi_face_landmarks:
        output["state"] = "No Face"
        return output

    lm = results.multi_face_landmarks[0].landmark

    # nose px
    nose_x = lm[1].x * w
    nose_y = lm[1].y * h
    output["nose"] = [int(nose_x), int(nose_y)]

    # head direction
    head_dir = get_head_direction(lm, w, h)
    output["head_direction"] = head_dir

    # head movement magnitude (L1)
    head_movement_px = 0
    if prev_head_point is not None:
        head_movement_px = abs(int(nose_x) - prev_head_point[0]) + abs(int(nose_y) - prev_head_point[1])
        if head_movement_px < JITTER_HEAD_PIXELS:
            head_movement_px = 0
    prev_head_point = (int(nose_x), int(nose_y))

    # pupils (iris centers) in pixels
    pupils = None
    try:
        left_iris = np.mean([(lm[i].x * w, lm[i].y * h) for i in range(468, 473)], axis=0)
        right_iris = np.mean([(lm[i].x * w, lm[i].y * h) for i in range(473, 478)], axis=0)
        left_iris = (int(left_iris[0]), int(left_iris[1]))
        right_iris = (int(right_iris[0]), int(right_iris[1]))
        pupils = [left_iris, right_iris]
        output["pupils"] = pupils
    except Exception:
        output["pupils"] = None

    # IN/OUT counting: count only when head goes OUT -> then back IN
    inside_zone = (allowed_left <= nose_x <= allowed_right and allowed_top <= nose_y <= allowed_bottom)
    if not inside_zone:
        head_outside = True
    else:
        if head_outside:
            head_turn_count += 1
            turn_history.append(1)
            head_outside = False
        else:
            turn_history.append(0)

    # gaze detection with cooldown
    gaze_est = get_gaze_direction(lm)
    if gaze_est is None:
        gaze = prev_gaze or "Eyes Center"
    else:
        gaze = gaze_est

    gaze_changed = False
    if prev_gaze is not None and prev_gaze != gaze:
        if prev_gaze_frame_count > GAZE_CHANGE_COOLDOWN_FRAMES:
            gaze_changed = True
            prev_gaze_frame_count = 0
        else:
            prev_gaze_frame_count += 1
            gaze_changed = False
    else:
        prev_gaze_frame_count += 1
        gaze_changed = False

    prev_gaze = gaze
    output["gaze"] = gaze

    # shallow logic (movement-based)
    movement = head_movement_px
    if movement == 0:
        shallow_frames += 1
    else:
        shallow_frames = 0

    if shallow_frames >= SHALLOW_THRESHOLD:
        if not was_shallow:
            shallow_count += 1
            was_shallow = True
        output["state"] = "Shallow Learning"
        output["head_turns"] = head_turn_count
        output["shallow_count"] = shallow_count
        return output
    else:
        was_shallow = False

    # final state
    if head_turn_count > DISTRACT_HEAD_TURNS:
        state = "Not Studying"
    elif gaze != "Eyes Center" and gaze is not None:
        state = "Possibly Distracted"
    else:
        state = "Studying"

    output["state"] = state
    output["head_turns"] = head_turn_count
    output["shallow_count"] = shallow_count

    return output


# ---------- Live camera UI (debug/demo) ----------
def run_tracker():
    """
    Opens webcam and shows the annotated live tracker using the same logic
    as analyze_frame. Press ESC to quit.
    """
    global prev_head_point, prev_head_dir, prev_gaze, prev_gaze_frame_count
    global prev_nose, shallow_frames, head_turn_count, head_outside, shallow_count, was_shallow

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: cannot access camera")
        return

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            h, w = frame.shape[:2]
            info = analyze_frame(frame)  # reuse single-frame analyzer to compute values

            # draw allowed zone
            box_w = int(w * ALLOWED_BOX_SCALE)
            box_h = int(h * ALLOWED_BOX_SCALE)
            cx = w // 2
            cy = h // 2
            allowed_left = cx - box_w
            allowed_right = cx + box_w
            allowed_top = cy - box_h
            allowed_bottom = cy + box_h
            cv2.rectangle(frame, (allowed_left, allowed_top), (allowed_right, allowed_bottom), (0, 180, 255), 2)
            cv2.putText(frame, "Allowed Head Zone", (allowed_left, allowed_top - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 180, 255), 2)

            # draw nose
            if info.get("nose"):
                nx, ny = info["nose"]
                cv2.circle(frame, (nx, ny), 3, (255, 0, 0), -1)

            # draw pupils
            if info.get("pupils"):
                try:
                    cv2.circle(frame, tuple(info["pupils"][0]), 3, (0, 0, 255), -1)
                    cv2.circle(frame, tuple(info["pupils"][1]), 3, (0, 0, 255), -1)
                except Exception:
                    pass

            # overlay texts
            cv2.putText(frame, f"Head: {info.get('head_direction', 'Unknown')}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
            cv2.putText(frame, f"Gaze: {info.get('gaze', 'Unknown')}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)
            cv2.putText(frame, f"Turns: {info.get('head_turns', 0)}", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,200,255), 2)
            cv2.putText(frame, f"Shallow Count: {info.get('shallow_count', 0)}", (20, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0,100,255), 2)
            cv2.putText(frame, f"State: {info.get('state', 'Unknown')}", (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255,0,255), 3)

            cv2.imshow("MediaPipe Engagement Tracker", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        face_mesh.close()


# quick manual test
if __name__ == "__main__":
    print("Starting MediaPipe Engagement Tracker (demo). Press ESC to quit.")
    run_tracker()
