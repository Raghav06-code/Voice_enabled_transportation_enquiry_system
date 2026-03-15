import os
import streamlit as st
import json
from typing import Optional

import voice_control

st.title("🎤 Voice-Based Transport Enquiry Assistant")

st.write("Use the buttons below to either speak a query or type it. The assistant will reply in text and play a spoken response.")

# --- Session state for chat history ---
if "history" not in st.session_state:
    st.session_state.history = []

if "last_audio" not in st.session_state:
    st.session_state.last_audio = None

script_dir = os.path.dirname(os.path.abspath(__file__))

# --- Helper to append chat messages and set audio file ---
def add_message(user_text: str, assistant_text: str, audio_path: Optional[str]):
    st.session_state.history.append({"role": "user", "text": user_text})
    st.session_state.history.append({"role": "assistant", "text": assistant_text})
    if audio_path and os.path.exists(audio_path):
        st.session_state.last_audio = audio_path


def live_transcribe(total_duration: int = 5, chunk_seconds: int = 1):
    """Record audio in short chunks and update transcription as we go."""
    transcript = ""
    placeholder = st.empty()

    steps = max(1, total_duration // chunk_seconds)
    for i in range(steps):
        filename = voice_control.record_audio(duration=chunk_seconds)
        text, lang = voice_control.transcribe_whisper(filename)
        if text.strip():
            transcript = (transcript + " " + text).strip()
        placeholder.markdown(f"**Recognizing...** {transcript}")

    return transcript.strip(), lang

# --- Text input mode ---
with st.form(key="text_query_form"):
    text_query = st.text_input("Type your question:")
    submitted = st.form_submit_button("Send")

    if submitted and text_query:
        # Generate a response and produce an audio reply.
        assistant_reply = voice_control.transport_query(text_query)
        voice_control.speak(assistant_reply, output_file=os.path.join(script_dir, "reply.wav"))
        add_message(text_query, assistant_reply, os.path.join(script_dir, "reply.wav"))

# --- Voice input mode ---
if st.button("🎙️ Speak (5s)"):
    with st.spinner("Listening... please speak into your microphone"):
        transcript, lang = live_transcribe(total_duration=5, chunk_seconds=1)

    if not transcript:
        st.error("No speech was detected. Please try again.")
    else:
        assistant_reply = voice_control.transport_query(transcript, lang=lang)
        reply_path = os.path.join(script_dir, "reply.wav")
        voice_control.speak(assistant_reply, lang=lang, output_file=reply_path)
        add_message(transcript, assistant_reply, reply_path)

# --- Display chat history ---
for message in st.session_state.history:
    if message["role"] == "user":
        st.markdown(f":speech_balloon: **You:** {message['text']}")
    else:
        st.markdown(f":robot_face: **Assistant:** {message['text']}")

# --- Audio playback ---
if st.session_state.last_audio:
    st.audio(st.session_state.last_audio, format="audio/wav")
