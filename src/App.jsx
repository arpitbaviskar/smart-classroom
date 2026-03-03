import React, { useState } from "react";
import LiveWebcam from "./components/LiveWebcam";

export default function App() {
  const [result, setResult] = useState(null);

  return (
    <div style={{ padding: 20, fontFamily: "sans-serif" }}>
      <h1>Smart Classroom – Live Engagement Tracker</h1>

      <LiveWebcam onResult={setResult} />

      <h2>Result</h2>
      <pre style={{ background: "#eee", padding: 10, borderRadius: 6 }}>
        {result ? JSON.stringify(result, null, 2) : "No data yet"}
      </pre>
    </div>
  );
}
