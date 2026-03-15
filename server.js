const express = require("express");
const { spawn } = require("child_process");
const cors = require("cors");

const app = express();
app.use(cors());

app.post("/query", (req, res) => {
  const python = spawn("python3", ["voice_control.py"]);
  let output = "";

  python.stdout.on("data", (data) => {
    output += data.toString();
  });

  python.stderr.on("data", (data) => {
    console.error("Python error:", data.toString());
  });

  python.on("close", () => {
    output = output.trim();
    try {
      const result = JSON.parse(output);
      res.json(result);
    } catch (err) {
      res.status(500).json({ error: "Invalid response from Python", raw: output });
    }
  });
});

app.get("/", (req, res) => {
  res.send("Backend is running. Use POST /query.");
});

app.listen(5000, () => console.log("Node server running at http://localhost:5000"));