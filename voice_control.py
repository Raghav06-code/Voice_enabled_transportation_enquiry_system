import sounddevice as sd
import wave
import pyttsx3
import json
import sys
from faster_whisper import WhisperModel

def _safe_stdout_print(*args, **kwargs):
    try:
        print(*args, file=sys.stdout, **kwargs)
    except OSError:
        # Some environments (like Streamlit subprocesses) may have stdout closed.
        pass

# -----------------------------
# Speak Function
# -----------------------------
def speak(text, lang="en", output_file=None):
    """Speak text out loud and optionally save the output as a WAV file."""
    _safe_stdout_print(f"Assistant ({lang}):", text)

    try:
        engine = pyttsx3.init(driverName='sapi5')
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 1.0)

        voices = engine.getProperty('voices')

        # Pick voice based on language
        if lang == "ta":  # Tamil
            for v in voices:
                if "Tamil" in v.name:
                    engine.setProperty('voice', v.id)
                    break
        elif lang == "hi":  # Hindi
            for v in voices:
                if "Hindi" in v.name:
                    engine.setProperty('voice', v.id)
                    break
        else:  # Default English
            engine.setProperty('voice', voices[0].id)

        if output_file:
            engine.save_to_file(text, output_file)
        else:
            engine.say(text)

        engine.runAndWait()

    except Exception as e:
        print(f"TTS error: {e}", file=sys.stderr)

# -----------------------------
# Transport Data
# -----------------------------
transport_data = {
    "buses": {
        "chennai": {"time": "08:00", "platform": "1"},
        "madurai": {"time": "09:30", "platform": "2"}
    },
    "trains": {
        "chennai": {"time": "07:45", "platform": "A"},
        "madurai": {"time": "10:15", "platform": "B"}
    }
}

# -----------------------------
# Responses in Multiple Languages
# -----------------------------
responses = {
    "en": {
        "bus_chennai": "Next bus to Chennai is at 08:00 from platform 1.",
        "bus_madurai": "Next bus to Madurai is at 09:30 from platform 2.",
        "train_chennai": "Next train to Chennai is at 07:45 from platform A.",
        "train_madurai": "Next train to Madurai is at 10:15 from platform B.",
        "not_found": "Sorry, I could not find transport information."
    },
    "ta": {
        "bus_chennai": "சென்னைக்கு அடுத்த பேருந்து காலை 08:00 மணிக்கு பிளாட்பார்ம் 1ல் உள்ளது.",
        "bus_madurai": "மதுரைக்கு அடுத்த பேருந்து காலை 09:30 மணிக்கு பிளாட்பார்ம் 2ல் உள்ளது.",
        "train_chennai": "சென்னைக்கு அடுத்த ரயில் காலை 07:45 மணிக்கு பிளாட்பார்ம் Aல் உள்ளது.",
        "train_madurai": "மதுரைக்கு அடுத்த ரயில் காலை 10:15 மணிக்கு பிளாட்பார்ம் Bல் உள்ளது.",
        "not_found": "மன்னிக்கவும், போக்குவரத்து தகவலைக் கண்டுபிடிக்க முடியவில்லை."
    },
    "hi": {
        "bus_chennai": "चेन्नई के लिए अगली बस सुबह 08:00 बजे प्लेटफॉर्म 1 से है।",
        "bus_madurai": "मदुरै के लिए अगली बस सुबह 09:30 बजे प्लेटफॉर्म 2 से है।",
        "train_chennai": "चेन्नई के लिए अगली ट्रेन सुबह 07:45 बजे प्लेटफॉर्म A से है।",
        "train_madurai": "मदुरै के लिए अगली ट्रेन सुबह 10:15 बजे प्लेटफॉर्म B से है।",
        "not_found": "क्षमा करें, परिवहन जानकारी नहीं मिली।"
    }
}

def transport_query(text, lang="en"):
    # fallback if detected language not in responses
    if lang not in responses:
        lang = "en"

    text = text.lower()
    if "bus" in text or "பேருந்து" in text or "बस" in text:
        if "chennai" in text or "சென்னை" in text or "चेन्नई" in text:
            return responses[lang]["bus_chennai"]
        elif "madurai" in text or "மதுரை" in text or "मदुरै" in text:
            return responses[lang]["bus_madurai"]
        else:
            return responses[lang]["not_found"]
    elif "train" in text or "ரயில்" in text or "ट्रेन" in text:
        if "chennai" in text or "சென்னை" in text or "चेन्नई" in text:
            return responses[lang]["train_chennai"]
        elif "madurai" in text or "மதுரை" in text or "मदुरै" in text:
            return responses[lang]["train_madurai"]
        else:
            return responses[lang]["not_found"]
    else:
        return responses[lang]["not_found"]
# -----------------------------
# Record Audio
# -----------------------------
def record_audio(filename="temp.wav", duration=5, samplerate=16000):
    _safe_stdout_print("Recording... Speak now")
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='int16')
    sd.wait()
    wave_file = wave.open(filename, 'wb')
    wave_file.setnchannels(1)
    wave_file.setsampwidth(2)
    wave_file.setframerate(samplerate)
    wave_file.writeframes(audio.tobytes())
    wave_file.close()
    _safe_stdout_print("Processing...")
    return filename

# -----------------------------
# Faster-Whisper Transcription with Auto Language Detection
# -----------------------------
def transcribe_whisper(filename="temp.wav"):
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, info = model.transcribe(filename)

    text = " ".join([seg.text for seg in segments]).strip()
    lang = info.language

    _safe_stdout_print(f"Faster-Whisper Recognized ({lang}):", text)
    return text, lang

# -----------------------------
# Loop Run Function
# -----------------------------
def run_loop():
    while True:
        filename = record_audio(duration=5)
        text, lang = transcribe_whisper(filename)

        if not text.strip():
            reply = "I didn't catch that. Please try again and speak clearly into the microphone."
            speak(reply, lang=lang)   # speak directly
            continue

        if "stop" in text.lower() or "நிறுத்து" in text.lower() or "रुक" in text.lower():
            reply = "Goodbye!"
            speak(reply, lang=lang)
            break  # exit loop

        # Normal transport query
        reply = transport_query(text, lang=lang)
        speak(reply, lang=lang)   # speak directly

if __name__ == "__main__":
    try:
        run_loop()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)