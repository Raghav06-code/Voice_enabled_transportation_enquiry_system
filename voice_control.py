import sounddevice as sd
import wave
import whisper
import pyttsx3
import json

# -----------------------------
# Speak Function
# -----------------------------
def speak(text, lang="en"):
    print(f"🔊 Assistant ({lang}):", text)
    engine = pyttsx3.init(driverName='sapi5')
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    engine.say(text)
    engine.runAndWait()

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
    print("🎤 Recording... Speak now")
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='int16')
    sd.wait()
    wave_file = wave.open(filename, 'wb')
    wave_file.setnchannels(1)
    wave_file.setsampwidth(2)
    wave_file.setframerate(samplerate)
    wave_file.writeframes(audio.tobytes())
    wave_file.close()
    print("⏳ Processing...")
    return filename

# -----------------------------
# Whisper Transcription with Auto Language Detection
# -----------------------------
def transcribe_whisper(filename="temp.wav"):
    model = whisper.load_model("small")
    result = model.transcribe(filename, fp16=False)  # auto-detect language
    text = result["text"].strip()
    lang = result.get("language", "en")  # detected language
    print(f"📝 Whisper Recognized ({lang}):", text)
    return text, lang

# -----------------------------
# Single Run Function (for Node.js or Flask)
# -----------------------------
def run_once():
    filename = record_audio(duration=5)
    text, lang = transcribe_whisper(filename)
    if "stop" in text.lower() or "நிறுத்து" in text.lower() or "रुक" in text.lower():
        reply = "Goodbye!"
    else:
        reply = transport_query(text, lang=lang)
    return text, lang, reply

if __name__ == "__main__":
    text, lang, reply = run_once()
    print(json.dumps({"text": text, "lang": lang, "reply": reply}))