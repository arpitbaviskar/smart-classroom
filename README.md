📚 Smart Classroom Engagement Monitoring System

A vision-based AI system that monitors student engagement, attention, emotions, and behavior in real time using MediaPipe, OpenCV, and Python.

This project provides highly accurate detection of:

🧠 Head + Eye Movement

👀 Gaze Direction

🎯 Allowed Head Movement Zone

🟣 Pupil Tracking (Iris Center)

😵 Shallow Learning Detection

🧭 Distraction / Not-Studying Behavior

🔁 Head Turn Cycle Detection (IN → OUT → IN)

🔍 Emotion Classification (Happy / Neutral / Sad)

⚡ Smooth & Stable Emotion State Transitions

🚀 Features
🔷 1. Head & Eye Tracking (MediaPipe FaceMesh)

Robust real-time head and eye analysis using MediaPipe FaceMesh:

Head Direction Detection

Left / Right / Up / Down / Center

Allowed Head Movement Zone

An on-screen rectangle showing the acceptable range of motion

Leaving and re-entering this zone counts as a distraction event

Gaze Tracking

Eyes Left / Center / Right

Pupil Tracking

Red dots drawn directly on left & right iris centers

Head Turn Cycle Detection

Accurate IN → OUT → IN state change logic

Prevents increment spam across frames

Engagement Classification

Studying

Possibly Distracted

Not Studying

Shallow Learning

🟡 2. Shallow Learning Detection

Detects mind-wandering when:

Head movement is minimal

Gaze does not change

For X seconds (configurable)

System also counts:

How many times the user entered Shallow Learning

💠 3. Emotion Detection (Haar Cascades)

Lightweight, fast detection for:

Happy (based on stable smile detection)

Neutral

Sad/Unengaged

No Face

Stability ensured using:

Rolling frame counters

Anti-flicker smoothing

📈 4. Real-Time Visual Feedback

Each camera frame displays:

Attribute	Example
Head Direction	“Left-Up”
Gaze Direction	“Eyes Center”
Head Turn Count	3
Shallow Learning Count	2
Engagement State	“Studying”
Emotion	“Happy”
Pupil Markers	Red iris dots
🛠️ Tech Stack

Python 3.10 (recommended)

MediaPipe FaceMesh (Iris + Facial Landmarks)

OpenCV

NumPy

📦 Installation
1️⃣ Create and activate Python 3.10 virtual environment:
python3.10 -m venv venv310
venv310\Scripts\activate  # Windows

2️⃣ Install required packages:
pip install mediapipe opencv-python numpy

▶️ Running the Engagement Tracker
python backend/head_tracking.py

▶️ Running the Emotion Detector
python backend/emotion_detection.py

🧩 Project Structure
smart-classroom/
│
├── backend/
│   ├── head_tracking.py       # Engagement + head/eye/gaze tracking
│   ├── emotion_detection.py   # Emotion classification
│   └── ...                    # Future expansion (API, sockets, ML models)
│
├── frontend/                  # Optional UI / dashboard
│   └── ...
│
└── README.md

🎯 Roadmap (Upcoming)

Multi-student tracking (multiple faces)

Engagement score (0–100%)

Emotion classification using ML model (7-class)

Backend API for real-time streaming

WebSocket dashboard for live classroom view

Attendance + behavior analytics

📝 License

This project is part of the Smart Classroom research initiative.
Feel free to fork and experiment.

🙌 Credits

Developed by Arpit Baviskar using Python, MediaPipe, and passion for education & robotics.
