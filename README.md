# Voice Enabled Transportation Enquiry System

A simple voice-based transport enquiry assistant built with Streamlit and OpenAI Whisper for speech-to-text.

## ✅ Setup (Python)

1. **Create / activate a Python environment** (recommended):
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```

2. **Install Python dependencies**:
   ```powershell
   python -m pip install -r requirements.txt
   ```

3. **Run the Streamlit app**:
   ```powershell
   streamlit run app.py
   ```

---

## 🧠 Notes

- The UI button runs `voice_control.py` to record audio, transcribe via Whisper, and return a JSON response.
- If you get errors about missing packages, make sure you installed everything from `requirements.txt`.
- Whisper uses `ffmpeg` under the hood. If transcription fails, ensure `ffmpeg` is available on your PATH (you can use the included `ffmpeg/` folder or install it system-wide).
