"""
Improved Emotion Detection Module
- Smooth transitions
- Smile stability check
- Reduced false positives
"""

import cv2
import numpy as np

# Haar models
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades +
                                     "haarcascade_frontalface_default.xml")
smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades +
                                      "haarcascade_smile.xml")

# --------- State Memory ---------
prev_emotion = "Unknown"
smile_frames = 0
neutral_frames = 0

# Thresholds
SMILE_STABLE_FRAMES = 4     # must smile 4 frames before "Happy"
NEUTRAL_STABLE_FRAMES = 6   # must be neutral 6 frames before "Neutral"


def detect_emotion_frame(frame):
    global prev_emotion, smile_frames, neutral_frames

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray, 1.2, 6)
    if len(faces) == 0:
        return {"emotion": "No Face", "smile_count": 0}

    (x, y, w, h) = faces[0]
    roi_gray = gray[y:y+h, x:x+w]

    smiles = smile_cascade.detectMultiScale(
        roi_gray,
        scaleFactor=1.6,
        minNeighbors=20,
        minSize=(40, 40)
    )

    # ---- Smile Detected ----
    if len(smiles) > 0:
        smile_frames += 1
        neutral_frames = 0

        if smile_frames >= SMILE_STABLE_FRAMES:
            prev_emotion = "Happy"

    # ---- No Smile ----
    else:
        neutral_frames += 1
        smile_frames = 0

        if neutral_frames >= NEUTRAL_STABLE_FRAMES:
            prev_emotion = "Neutral/Sad"

    return {
        "emotion": prev_emotion,
        "smile_count": len(smiles)
    }


# -------- Main Camera Test --------
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)

    print("Starting Emotion Detection... Press ESC to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        out = detect_emotion_frame(frame)

        cv2.putText(frame, f"Emotion: {out['emotion']}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 255, 0), 2)

        cv2.imshow("Emotion Detection", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Starting Emotion Detection... Press ESC to quit.")