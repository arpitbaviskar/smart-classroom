import React, { useState } from "react";
import { analyzeImage } from "./api";

export default function AnalyzePanel() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);

  async function handleAnalyze() {
    if (!selectedFile) return alert("Choose an image!");

    const res = await analyzeImage(selectedFile);
    setResult(res);
  }

  return (
    <div style={{ padding: "20px", maxWidth: "700px", margin: "auto" }}>
      <h2>Analyze Image</h2>

      <input
        type="file"
        accept="image/*"
        onChange={(e) => {
          setSelectedFile(e.target.files[0]);
          setPreview(URL.createObjectURL(e.target.files[0]));
        }}
      />

      {preview && (
        <img
          src={preview}
          alt="preview"
          style={{
            width: "250px",
            marginTop: "20px",
            borderRadius: "8px",
            border: "2px solid #555",
          }}
        />
      )}

      <br />
      <button
        onClick={handleAnalyze}
        style={{
          marginTop: "20px",
          padding: "10px 20px",
          fontSize: "16px",
          background: "#007bff",
          color: "white",
          border: "none",
          borderRadius: "6px",
          cursor: "pointer",
        }}
      >
        Analyze
      </button>

      {result && (
        <div
          style={{
            marginTop: "30px",
            padding: "20px",
            background: "#f5f5f5",
            borderRadius: "8px",
          }}
        >
          <h3>Result</h3>

          <pre
            style={{
              background: "#222",
              color: "white",
              padding: "15px",
              borderRadius: "8px",
              overflowX: "auto",
            }}
          >
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
