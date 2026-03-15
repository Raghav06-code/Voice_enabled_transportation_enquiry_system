import React, { useState } from "react";

function App() {
  const [recognized, setRecognized] = useState("");
  const [reply, setReply] = useState("");
  const [loading, setLoading] = useState(false);

  const handleQuery = async () => {
    setLoading(true);
    setRecognized("");
    setReply("");
    try {
      const res = await fetch("http://localhost:5000/query", { method: "POST" });
      const data = await res.json();
      setRecognized(`📝 Recognized (${data.lang}): ${data.text}`);
      setReply(`🔊 Assistant: ${data.reply}`);
    } catch (err) {
      setReply("Error: " + err.message);
    }
    setLoading(false);
  };

  return (
    <div style={{ fontFamily: "Arial", padding: "20px" }}>
      <h2>🎤 Voice-Based Transport Enquiry Assistant</h2>
      <button
        onClick={handleQuery}
        style={{ fontSize: "16px", padding: "10px" }}
        disabled={loading}
      >
        {loading ? "⏳ Processing..." : "Ask Transport Query"}
      </button>
      <div style={{ marginTop: "20px" }}>
        <p>{recognized}</p>
        <p>{reply}</p>
      </div>
    </div>
  );
}

export default App;