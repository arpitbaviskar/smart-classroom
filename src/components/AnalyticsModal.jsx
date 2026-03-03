import React from "react";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS } from "chart.js/auto";

export default function AnalyticsModal({ open, onClose, logs }) {
  if (!open) return null;

  const labels = logs.map((l) => l.time);
  const studyingData = logs.map((l) => l.studying);
  const notStudyingData = logs.map((l) => l.notStudying);
  const shallowData = logs.map((l) => l.shallow);
  const distractedData = logs.map((l) => l.distracted);

  const totalStudying = studyingData.reduce((a, b) => a + b, 0);
  const total = logs.length || 1;
  const efficiency = ((totalStudying / total) * 100).toFixed(1);

  const chartData = {
    labels,
    datasets: [
      {
        label: "Studying",
        data: studyingData,
        borderColor: "#27ae60",
        tension: 0.3,
        fill: false
      },
      {
        label: "Not Studying (events)",
        data: notStudyingData,
        borderColor: "#e74c3c",
        tension: 0.3,
        fill: false
      },
      {
        label: "Shallow Learning",
        data: shallowData,
        borderColor: "#f1c40f",
        tension: 0.3,
        fill: false
      },
      {
        label: "Distracted",
        data: distractedData,
        borderColor: "#8e44ad",
        tension: 0.3,
        fill: false
      }
    ]
  };

  return (
    <div style={{
      position: "fixed",
      inset: 0,
      background: "rgba(0,0,0,0.6)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      zIndex: 9999
    }}>
      <div style={{
        width: 800,
        maxWidth: "95%",
        padding: 20,
        background: "white",
        borderRadius: 12,
      }}>
        <h2 style={{ marginTop: 0 }}>Engagement Analytics</h2>
        <p><b>Efficiency Score:</b> {efficiency}% ({totalStudying}/{total})</p>

        <div style={{ height: 320 }}>
          <Line data={chartData} />
        </div>

        <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
          <button
            onClick={onClose}
            style={{
              padding: "10px 18px",
              borderRadius: 8,
              border: "none",
              background: "#333",
              color: "white",
              cursor: "pointer"
            }}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
