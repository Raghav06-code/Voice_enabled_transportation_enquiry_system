const express = require("express");
const { spawn } = require("child_process");
const app = express();

app.post("/query", (req, res) => {
  // Run Python script
  const python = spawn("python", ["voice_control.py"]);

  let output = "";
  python.stdout.on("data", (data) => {
    output += data.toString();
  });

  python.stderr.on("data", (data) => {
    console.error("Python error:", data.toString());
  });

  python.on("close", () => {
    try {
      // Expect Python to print JSON like {"text":"bus to chennai","lang":"en","reply":"Next bus..."}
      const result = JSON.parse(output);
      res.json(result);
    } catch (err) {
      res.status(500).json({ error: "Invalid response from Python", raw: output });
    }
  });
});

app.listen(5000, () => console.log("Node server running at http://localhost:5000"));