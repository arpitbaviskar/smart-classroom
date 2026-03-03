export async function analyzeStreamFrame(blob) {
  const form = new FormData();
  form.append("file", blob, "frame.jpg");

  const res = await fetch("http://127.0.0.1:8000/analyze", {
    method: "POST",
    body: form
  });

  return res.json();
}
