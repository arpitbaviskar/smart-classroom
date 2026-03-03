import React, { useEffect, useRef, useState } from "react";
import AnalyticsModal from "./AnalyticsModal";

export default function LiveWebcam({ onResult }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  const [result, setResult] = useState(null);
  const [running, setRunning] = useState(false);
  const [logs, setLogs] = useState([]);
  const [showAnalytics, setShowAnalytics] = useState(false);

  // Counters + refs for synchronous updates
  const rawNotStudyingRef = useRef(0);   // raw frames counter (0..4)
  const notStudyingEventsRef = useRef(0);// events count (increments each 5 raw frames)
  const [notStudyingEventsState, setNotStudyingEventsState] = useState(0); // for UI

  const shallowFramesRef = useRef(0);    // shallow frames (frames with very low movement)
  const [shallowEpisodes, setShallowEpisodes] = useState(0);

  const statusColors = {
    Studying: "#27ae60",
    "Shallow Learning": "#f1c40f",
    "Possibly Distracted": "#9b59b6",
    "Not Studying": "#e74c3c",
    Distracted: "#8e44ad",
    "No Face": "#34495e",
    Unknown: "#7f8c8d"
  };

  // Update logs when result arrives
  useEffect(() => {
    if (!result) return;

    // Use engagement label returned by backend
    let label = result.engagement_summary?.label || "Unknown";

    // Handle raw NotStudying -> events logic
    if (label === "Not Studying") {
      // increment raw frame counter
      rawNotStudyingRef.current += 1;
      if (rawNotStudyingRef.current >= 5) {
        // convert to event
        notStudyingEventsRef.current += 1;
        setNotStudyingEventsState(notStudyingEventsRef.current);
        rawNotStudyingRef.current = 0;
      }
    } else {
      // reset raw counter when user comes back
      rawNotStudyingRef.current = 0;
    }

    // Handle shallow episodes counting (simple)
    if (label === "Shallow Learning") {
      shallowFramesRef.current += 1;
      // we count an episode when shallow frames exceed threshold seconds (approx)
      if (shallowFramesRef.current === 1) {
        // start of an episode - increment episodes count for UI
        setShallowEpisodes(prev => prev + 1);
      }
    } else {
      shallowFramesRef.current = 0;
    }

    // If events >= 6 mark "Distracted"
    if (notStudyingEventsRef.current >= 6) {
      label = "Distracted";
    }

    const logEntry = {
      time: new Date().toLocaleTimeString(),
      studying: label === "Studying" ? 1 : 0,
      notStudying: label === "Not Studying" ? 1 : 0,
      shallow: label === "Shallow Learning" ? 1 : 0,
      distracted: label === "Distracted" ? 1 : 0,
      events: notStudyingEventsRef.current
    };

    setLogs(prev => [...prev.slice(-59), logEntry]); // keep last 60
  }, [result]);

  async function initWebcam() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 }
      });
      videoRef.current.srcObject = stream;
      await videoRef.current.play();
      setRunning(true);
    } catch (err) {
      console.error("Webcam Error:", err);
    }
  }

  async function sendFrameToBackend(blob) {
    try {
      const form = new FormData();
      form.append("file", blob, "frame.jpg");

      const res = await fetch("http://127.0.0.1:8000/analyze", {
        method: "POST",
        body: form
      });

      if (!res.ok) {
        console.error("Backend responded with", res.status);
        return;
      }

      const data = await res.json();
      setResult(data);
      if (onResult) onResult(data);
    } catch (err) {
      console.error("Network error sending frame:", err);
    }
  }

  function processFrame() {
    if (!running) return;
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas) return;

    const ctx = canvas.getContext("2d");
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob((blob) => {
      if (blob) sendFrameToBackend(blob);
    }, "image/jpeg", 0.7);
  }

  useEffect(() => {
    if (running) {
      const interval = setInterval(processFrame, 700); // ~1.4 FPS (tunable)
      return () => clearInterval(interval);
    }
  }, [running]);

  const labelColor =
    statusColors[result?.engagement_summary?.label] || "#7f8c8d";

  return (
    <div style={{ textAlign: "center", marginTop: 20 }}>
      <div style={{
        padding: 12,
        background: labelColor,
        color: "white",
        fontSize: 22,
        borderRadius: 8,
        marginBottom: 20
      }}>
        {result?.engagement_summary?.label || "Live Real-Time Engagement Tracking"}
      </div>

      <div style={{
        display: "inline-block",
        border: `6px solid ${labelColor}`,
        borderRadius: "10px",
        padding: 5
      }}>
        <video ref={videoRef} autoPlay muted style={{ width: 640 }} />
      </div>

      <canvas ref={canvasRef} style={{ display: "none" }} />

      <br /><br />

      {!running && (
        <button
          onClick={initWebcam}
          style={{
            padding: "10px 20px",
            background: "#3498db",
            color: "white",
            borderRadius: 8,
            cursor: "pointer",
            fontSize: 18
          }}
        >
          Start Live Tracking
        </button>
      )}

      <div style={{ marginTop: 14 }}>
        <button
          onClick={() => setShowAnalytics(true)}
          style={{
            padding: "8px 16px",
            background: "#2ecc71",
            color: "white",
            borderRadius: 8,
            cursor: "pointer"
          }}
        >
          Show Analytics
        </button>
      </div>

      <div style={{
        width: 680,
        margin: "20px auto 40px",
        textAlign: "left",
        fontFamily: "monospace",
        background: "#f4f4f4",
        padding: 12,
        borderRadius: 8
      }}>
        <h3 style={{ marginTop: 0 }}>Latest Result:</h3>
        <pre style={{ margin: 0 }}>{JSON.stringify(result, null, 2)}</pre>
        <div style={{ marginTop: 12 }}>
          <strong>NotStudying Events:</strong> {notStudyingEventsState} &nbsp;
          <strong>Shallow Episodes:</strong> {shallowEpisodes}
        </div>
      </div>

      <AnalyticsModal open={showAnalytics} onClose={() => setShowAnalytics(false)} logs={logs} />
    </div>
  );
}
