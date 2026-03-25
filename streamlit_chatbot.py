import streamlit as st
import sys
import os
import pandas as pd
import time
import threading
import pygame
from voice_control import query_transport, async_speak, record_and_transcribe

# Set page config
st.set_page_config(
    page_title="Voice Based Transport Enquiry System",
    page_icon="🚍",
    layout="wide"
)

# Custom CSS for Premium Chatbot Appearance
st.markdown("""
<style>
    .user-message {
        background-color: #007bff;
        color: white;
        padding: 10px 15px;
        border-radius: 20px 20px 5px 20px;
        margin: 5px 0;
        max-width: 80%;
        float: right;
        clear: both;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .assistant-message {
        background-color: #e9ecef;
        color: #212529;
        padding: 10px 15px;
        border-radius: 20px 20px 20px 5px;
        margin: 5px 0;
        max-width: 80%;
        float: left;
        clear: both;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        border: 1px solid #ced4da;
    }
    /* Fixed Center-Bottom Control Tray Styling */
    div[data-testid="column"] {
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
    }
    div[data-testid="column"] button {
        width: 100%;
        margin-top: 23px;
        border-radius: 12px !important;
    }
    .stTextInput input {
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session States
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'continuous_mode' not in st.session_state:
    st.session_state.continuous_mode = False
if 'current_lang' not in st.session_state:
    st.session_state.current_lang = "en"

# Localization Dictionary
UI_TEXT = {
    "en": {
        "title": "Voice Based Transport Enquiry System",
        "search_placeholder": "Type a message or search routes...",
        "search_btn": "🔍 Search",
        "mic_btn": "🎙️ Mic",
        "stop_btn": "⏹️ Stop",
        "loop_btn": "🔄 Loop",
        "settings": "Settings",
        "language": "Language:",
        "instructions_title": "Instructions",
        "inst_1": "1. Use the search bar for text queries",
        "inst_2": "2. Click 🎙️ for single voice input",
        "inst_3": "3. Click 🔄 for continuous conversation",
        "inst_4": "4. Say 'stop' to end continuous mode",
        "inst_5": "5. Change language in settings",
        "clear_chat": "Clear Chat"
    },
    "ta": {
        "title": "குரல் போக்குவரத்து விசாரணை",
        "search_placeholder": "வழித்தடங்களை தேடுங்கள்...",
        "search_btn": "🔍 தேடு",
        "mic_btn": "🎙️ மைக்",
        "stop_btn": "⏹️ நிறுத்து",
        "loop_btn": "🔄 தொடர்",
        "settings": "அமைப்புகள்",
        "language": "மொழி:",
        "instructions_title": "வழிகாட்டுதல்கள்",
        "inst_1": "1. செய்திகளுக்கு தேடல் பட்டியைப் பயன்படுத்தவும்",
        "inst_2": "2. குரல் பதிவுக்கு 🎙️ ஐ அழுத்தவும்",
        "inst_3": "3. தொடர்ச்சியான உரையாடலுக்கு 🔄 ஐ அழுத்தவும்",
        "inst_4": "4. நிறுத்த 'ஸ்டாப்' என்று கூறவும்",
        "inst_5": "5. அமைப்புகளில் மொழியை மாற்றவும்",
        "clear_chat": "அரட்டையை அழி"
    },
    "hi": {
        "title": "आवाज़ आधारित परिवहन प्रणाली",
        "search_placeholder": "मार्ग खोजें...",
        "search_btn": "🔍 खोजें",
        "mic_btn": "🎙️ माइक",
        "stop_btn": "⏹️ रोकें",
        "loop_btn": "🔄 निरंतर",
        "settings": "सेटिंग्स",
        "language": "भाषा:",
        "instructions_title": "निर्देश",
        "inst_1": "1. टेक्स्ट के लिए सर्च बार का उपयोग करें",
        "inst_2": "2. वॉयस इनपुट के लिए 🎙️ पर क्लिक करें",
        "inst_3": "3. निरंतर बातचीत के लिए 🔄 पर क्लिक करें",
        "inst_4": "4. रोकने के लिए 'स्टॉप' कहें",
        "inst_5": "5. सेटिंग्स में भाषा बदलें",
        "clear_chat": "चैट साफ़ करें"
    }
}

# Resolve active UI text mapping
ui = UI_TEXT.get(st.session_state.current_lang, UI_TEXT["en"])

# --- Sidebar Controls ---
st.sidebar.header(ui["settings"])
lang_options = {"English": "en", "Tamil": "ta", "Hindi": "hi"}
try:
    lang_index = list(lang_options.values()).index(st.session_state.current_lang)
except ValueError:
    lang_index = 0

selected_lang = st.sidebar.selectbox(ui["language"], options=list(lang_options.keys()), index=lang_index)
if st.session_state.current_lang != lang_options[selected_lang]:
    st.session_state.current_lang = lang_options[selected_lang]
    st.rerun()

st.sidebar.header(ui["instructions_title"])
st.sidebar.markdown(f"{ui['inst_1']}\n{ui['inst_2']}\n{ui['inst_3']}\n{ui['inst_4']}\n{ui['inst_5']}")

if st.sidebar.button(ui["clear_chat"]):
    st.session_state.messages = []
    st.rerun()

# --- Main App Header ---
st.markdown(f'<h3 style="text-align: left; margin-top: -3.5rem; margin-bottom: 0rem; color: #1e88e5; font-weight: 700;">{ui["title"]}</h3>', unsafe_allow_html=True)

# Helper for adding messages
def add_message(role, content, results=None, query=None):
    st.session_state.messages.append({"role": role, "content": content, "results": results, "query": query})

def typewriter_effect(text, placeholder):
    full_text = ""
    for char in text:
        full_text += char
        placeholder.markdown(f'<div class="assistant-message">{full_text}</div>', unsafe_allow_html=True)
        time.sleep(0.02)

def process_text_search(text):
    add_message("user", text)
    with st.spinner("Searching..."):
        reply_obj = query_transport(text, lang=st.session_state.current_lang)
        spoken_text = reply_obj.get("spoken_text", "No response")
        results = reply_obj.get("results", [])
        add_message("assistant", spoken_text, results, query=text) # Pass the original query
        async_speak(spoken_text, lang=st.session_state.current_lang)

# --- Chat Display ---
chat_placeholder = st.container()
with chat_placeholder:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        div_class = "user-message" if msg["role"] == "user" else "assistant-message"
        st.markdown(f'<div class="{div_class}">{msg["content"]}</div>', unsafe_allow_html=True)
        if msg.get("results"):
            query_label = msg.get("query", "your search")
            st.markdown(f"**Found {len(msg['results'])} record(s) for '{query_label}':**")
            df = pd.DataFrame(msg["results"])
            
            # Ensure professional column ordering
            desired_order = ["route_name", "departure_time", "arrival_time", "start_station", "end_station", "name", "location", "city", "registration_no", "capacity"]
            cols = [c for c in desired_order if c in df.columns]
            
            # Formatting for display
            display_df = df[cols].copy()
            for c in ["departure_time", "arrival_time"]:
                if c in display_df.columns:
                    display_df[c] = display_df[c].apply(lambda x: str(x))
            
            st.table(display_df)
    st.markdown('</div>', unsafe_allow_html=True)

# --- Control Tray ---
col_input, col_search, col_stop, col_mic, col_cont = st.columns([5, 1.8, 1.2, 1.2, 1.2])

with col_input:
    search_query = st.text_input("Search", label_visibility="collapsed", placeholder=ui["search_placeholder"], key="search_input")

with col_search:
    if st.button(ui["search_btn"], key="search_button", use_container_width=True):
        if st.session_state.search_input:
            process_text_search(st.session_state.search_input)
            st.rerun()

with col_stop:
    # Always show stop to allow cancelling long searches or silencing playback
    if st.button(ui["stop_btn"], key="global_stop_button", use_container_width=True):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
        if st.session_state.continuous_mode:
            st.session_state.continuous_mode = False
        st.rerun()

with col_mic:
    if st.button(ui["mic_btn"], key="mic_button", use_container_width=True):
        if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        with st.status("🎙️ Recording...", expanded=False) as status:
            text = record_and_transcribe()
            if text:
                status.update(label=f"✅ Transcribed: '{text}'", state="complete", expanded=True)
            else:
                status.update(label="❌ No speech detected", state="error", expanded=True)
        
        if text:
            process_text_search(text)
            st.rerun()

with col_cont:
    if st.session_state.continuous_mode:
        st.write("⏺️") # Indicator that loop is processing
    else:
        if st.button(ui["loop_btn"], key="continuous_button", use_container_width=True):
            st.session_state.continuous_mode = True
            st.rerun()

# Continuous Mode Logic
if st.session_state.continuous_mode:
    st.info("Continuous mode active. Listening...")
    if pygame.mixer.get_init():
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
    time.sleep(0.5)
    text = record_and_transcribe()
    if text:
        process_text_search(text)
        st.rerun()
    else:
        st.session_state.continuous_mode = False
        st.rerun()
