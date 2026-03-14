import sounddevice as sd
import wave
import whisper
import pyttsx3
import numpy as np

# -----------------------------
# Speak Function (re-init each time)
# -----------------------------
def speak(text):
    print("🔊 Assistant:", text)
    engine = pyttsx3.init(driverName='sapi5')
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    engine.say(text)
    engine.runAndWait()

# -----------------------------
# Transport Data (Sample)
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

def transport_query(text):
    text = text.lower()
    if "bus" in text:
        for city, info in transport_data["buses"].items():
            if city in text:
                return f"Next bus to {city.title()} is at {info['time']} from platform {info['platform']}."
        return "Sorry, I could not find bus information."
    elif "train" in text:
        for city, info in transport_data["trains"].items():
            if city in text:
                return f"Next train to {city.title()} is at {info['time']} from platform {info['platform']}."
        return "Sorry, I could not find train information."
    else:
        return "Please specify bus or train with destination."

# -----------------------------
# Record Audio to File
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
# Transcribe with Whisper (English forced)
# -----------------------------
def transcribe_audio(filename="temp.wav"):
    model = whisper.load_model("small")  # or "tiny"/"medium"
    result = model.transcribe(filename, fp16=False, language="en")  # force English
    text = result["text"].strip()
    print("📝 Recognized:", text)
    return text

# -----------------------------
# Voice Assistant Loop
# -----------------------------
def voice_assistant():
    speak("Transport enquiry assistant ready. Say 'stop' to exit.")
    while True:
        filename = record_audio(duration=5)
        text = transcribe_audio(filename)
        if text:
            if "stop" in text.lower():
                speak("Goodbye!")
                break
            else:
                response = transport_query(text)
                speak(response)

if __name__ == "__main__":
    voice_assistant()