from backend.emotion_detection import detect_emotion_frame

def analyze_emotion(img):
    try:
        return detect_emotion_frame(img)
    except Exception as e:
        return {"emotion": "Unknown", "error": str(e)}
