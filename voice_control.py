import sounddevice as sd
import numpy as np
import vosk
import pyttsx3
import json

engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen_and_repeat():
    # Load offline Vosk model (download separately)
    model = vosk.Model("model")
    recognizer = vosk.KaldiRecognizer(model, 16000)

    print("🎤 Speak now...")
    duration = 5
    sample_rate = 16000
    audio_data = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
    sd.wait()

    if recognizer.AcceptWaveform(audio_data.tobytes()):
        result = json.loads(recognizer.Result())
        text = result.get("text", "")
        print("You said:", text)
        speak("You said " + text)
    else:
        print("Could not recognize speech.")
        speak("Sorry, I could not understand.")

if __name__ == "__main__":
    listen_and_repeat()