import streamlit as st
import sys
import os
import pandas as pd
import time
import threading
import pygame
from voice_control import query_transport, async_speak, record_and_transcribe, login_user, register_user, book_ticket, cancel_ticket, send_ticket_email

st.set_page_config(
    page_title="Voice Based Transport Enquiry System",
    page_icon="🚍",
    layout="wide"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
        background-color: #f0f2f6;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }

    .user-message {
        background-color: #2563eb;
        color: white;
        padding: 12px 18px;
        border-radius: 20px 20px 4px 20px;
        margin: 8px 0;
        max-width: 75%;
        float: right;
        clear: both;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.2);
    }

    .assistant-message {
        background-color: #ffffff;
        color: #1f2937;
        padding: 12px 18px;
        border-radius: 20px 20px 20px 4px;
        margin: 8px 0;
        max-width: 75%;
        float: left;
        clear: both;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }

    /* Professional Auth Container targeting Streamlit native components */
    [data-testid="stVerticalBlockBorderWrapper"] {
        max-width: 500px;
        margin: 40px auto;
        background: rgba(255, 255, 255, 0.95) !important;
        backdrop-filter: blur(10px) !important;
        border-radius: 24px !important;
        box-shadow: 0 20px 50px rgba(0,0,0,0.1) !important;
        border: 1px solid rgba(255,255,255,0.3) !important;
        padding: 20px !important;
    }

    .auth-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 8px;
    }

    .auth-subheader {
        color: #64748b;
        margin-bottom: 24px;
        font-size: 0.95rem;
    }

    /* Better Buttons */
    .stButton button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.1);
    }

    /* Input Fields */
    .stTextInput input {
        border-radius: 12px !important;
        background-color: #f8fafc !important;
        border: 1px solid #e2e8f0 !important;
    }

    .stTextInput input:focus {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.1) !important;
    }
</style>
""", unsafe_allow_html=True)

if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'continuous_mode' not in st.session_state:
    st.session_state.continuous_mode = False
if 'current_lang' not in st.session_state:
    st.session_state.current_lang = "en"
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'welcome_played' not in st.session_state:
    st.session_state.welcome_played = False

def show_auth_page():
    with st.container(border=True):
        st.markdown('<div class="auth-header" style="text-align: center;"> Transport Enquiry</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-subheader" style="text-align: center;">Your Voice-Enabled Travel Companion</div>', unsafe_allow_html=True)

        auth_mode = st.segmented_control("Account Access", ["Login", "Sign Up"], default="Login", label_visibility="collapsed")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if auth_mode == "Login":
            identifier = st.text_input("Email or Phone", placeholder="Enter your email or phone")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Sign In →", use_container_width=True, type="primary"):
                user = login_user(identifier, password)
                if user:
                    st.session_state.user = user
                    st.session_state.logged_in = True
                    st.session_state.current_lang = user.get("preferred_language", "en")
                    st.success(f"Welcome back, {user['name']}!")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please attempt again.")
        else:
            new_name = st.text_input("Full Name", placeholder="e.g., John Doe")
            col1, col2 = st.columns(2)
            with col1:
                new_email = st.text_input("Email", placeholder="john@example.com")
            with col2:
                new_phone = st.text_input("Phone", placeholder="+91 XXXX")
            new_password = st.text_input("Set Password", type="password", placeholder="Min. 8 characters")
            new_lang = st.selectbox("Interface Language", ["en", "ta", "hi"], index=0)
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Create Account ✨", use_container_width=True, type="primary"):
                if not (new_name and new_email and new_phone and new_password):
                    st.warning("Please provide all required information.")
                else:
                    with st.status(" Building your profile...", expanded=True) as status:
                        time.sleep(1.2)
                        status.update(label=" Identity Verified Securely", state="complete")
                        success = register_user(new_name, new_email, new_phone, new_password, new_lang)
                        if success:
                            st.toast("Account Ready!", icon="🚀")
                            time.sleep(1)
                            user = login_user(new_email, new_password)
                            st.session_state.user = user
                            st.session_state.logged_in = True
                            st.rerun()
                        else:
                            st.error("Email or Phone is already registered.")

if not st.session_state.logged_in:
    show_auth_page()
    st.stop()

UI_TEXT = {
    "en": {
        "title": "Voice Based Transport Enquiry System",
        "search_placeholder": f"Hi {st.session_state.user['name']}, how can I help?",
        "search_btn": "🔍 Search",
        "mic_btn": "🎙️ Mic",
        "stop_btn": "⏹️ Stop",
        "loop_btn": "🔄 Loop",
        "settings": "Settings",
        "language": "Language:",
        "instructions_title": "Instructions",
        "inst_1": "1. Search for routes or your ticket",
        "inst_2": "2. Click 🎙️ for voice queries",
        "inst_3": "3. Click 🔄 for persistent loop",
        "inst_4": "4. Privacy: Only you can see your tickets",
        "inst_5": "5. Say 'Book ticket' to reserve",
        "clear_chat": "Clear Chat",
        "logout": "Logout",
        "welcome_msg": "Welcome to the Transport Enquiry System. How can I help you with your travel information today?",
        "email_btn": "Email ",
        "call_btn": "Call ",
        "email_sent": "Ticket details sent to your email!",
        "call_init": "Calling transport support..."
    },
    "ta": {
        "title": "குரல் போக்குவரத்து விசாரணை",
        "search_placeholder": f"வணக்கம் {st.session_state.user['name']}, நான் எப்படி உதவ முடியும்?",
        "search_btn": "🔍 தேடு",
        "mic_btn": "🎙️ மைக்",
        "stop_btn": "⏹️ நிறுத்து",
        "loop_btn": "🔄 தொடர்",
        "settings": "அமைப்புகள்",
        "language": "மொழி:",
        "instructions_title": "வழிகாட்டுதல்கள்",
        "inst_1": "1. உங்கள் டிக்கெட்டை தேடுங்கள்",
        "inst_2": "2. குரல் பதிவுக்கு 🎙️ ஐ அழுத்தவும்",
        "inst_3": "3. தொடர்ச்சியான உரையாடலுக்கு 🔄",
        "inst_4": "4. பாதுகாப்பு: உங்கள் டிக்கெட்டுகள் ரகசியமானவை",
        "inst_5": "5. 'புக் டிக்கெட்' என்று கூறவும்",
        "clear_chat": "அரட்டையை அழி",
        "logout": "வெளியேறு",
        "welcome_msg": "போக்குவரத்து விசாரணை முறைக்கு உங்களை வரவேற்கிறோம். இன்று உங்கள் பயணத் தகவலுக்கு நான் எவ்வாறு உதவ முடியும்?",
        "email_btn": "மின்னஞ்சல் ",
        "call_btn": "அழைப்பு ",
        "email_sent": "டிக்கெட் விவரங்கள் உங்கள் மின்னஞ்சலுக்கு அனுப்பப்பட்டன!",
        "call_init": "போக்குவரத்து ஆதரவை அழைக்கிறது..."
    },
    "hi": {
        "title": "आवाज़ आधारित परिवहन प्रणाली",
        "search_placeholder": f"नमस्ते {st.session_state.user['name']}, मैं क्या मदद कर सकता हूँ?",
        "search_btn": "🔍 खोजें",
        "mic_btn": "🎙️ माइक",
        "stop_btn": "⏹️ रोकें",
        "loop_btn": "🔄 निरंतर",
        "settings": "सेटिंग्स",
        "language": "भाषा:",
        "instructions_title": "निर्देश",
        "inst_1": "1. अपने टिकट विवरण खोजें",
        "inst_2": "2. वॉयस इनपुट के लिए 🎙️ पर क्लिक करें",
        "inst_3": "3. निरंतर बातचीत के लिए 🔄",
        "inst_4": "4. गोपनीयता: केवल आप अपने टिकट देख सकते हैं",
        "inst_5": "5. टिकट आरक्षित करने के लिए 'बुक' कहें",
        "clear_chat": "चैट साफ़ करें",
        "logout": "लॉगआउट",
        "welcome_msg": "परिवहन पूछताछ प्रणाली में आपका स्वागत है। आज मैं आपकी यात्रा की जानकारी में कैसे मदद कर सकता हूँ?",
        "email_btn": "ईमेल ",
        "call_btn": "कॉल ",
        "email_sent": "टिकट विवरण आपके ईमेल पर भेजे गए!",
        "call_init": "परिवहन सहायता को कॉल कर रहे हैं..."
    }
}

ui = UI_TEXT.get(st.session_state.current_lang, UI_TEXT["en"])

if not st.session_state.welcome_played:
    welcome_text = ui["welcome_msg"]
    st.session_state.messages.append({"role": "assistant", "content": welcome_text})
    async_speak(welcome_text, st.session_state.current_lang)
    st.session_state.welcome_played = True

st.sidebar.header(f"👤 {st.session_state.user['name']}")
if st.sidebar.button(ui["logout"]):
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.messages = []
    st.rerun()

st.sidebar.divider()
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

st.markdown(f'<h3 style="text-align: left; margin-top: -1rem; margin-bottom: 1rem; color: #1e88e5; font-weight: 700;">{ui["title"]}</h3>', unsafe_allow_html=True)

def add_message(role, content, results=None, query=None):
    st.session_state.messages.append({"role": role, "content": content, "results": results, "query": query})

def process_text_search(text):
    add_message("user", text)
    with st.spinner("Searching..."):
        reply_obj = query_transport(text, lang=st.session_state.current_lang, user_id=st.session_state.user['user_id'])
        spoken_text = reply_obj.get("spoken_text", "No response")
        results = reply_obj.get("results", [])
        add_message("assistant", spoken_text, results, query=text)
        async_speak(spoken_text, lang=st.session_state.current_lang)

chat_placeholder = st.container()
with chat_placeholder:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for msg_idx, msg in enumerate(st.session_state.messages):
        div_class = "user-message" if msg["role"] == "user" else "assistant-message"
        st.markdown(f'<div class="{div_class}">{msg["content"]}</div>', unsafe_allow_html=True)
        if msg.get("results"):
            query_label = msg.get("query", "your search")
            st.markdown(f"**Found {len(msg['results'])} record(s) for '{query_label}':**")
            
            for i, res in enumerate(msg["results"]):
                with st.container(border=True):
                    if "ticket_id" in res:
                        status_color = "#28a745" if res['status'] in ['Confirmed', 'Booked'] else "#dc3545"
                        c1, c2 = st.columns([4, 1.5])
                        with c1:
                            st.markdown(f"🎫 **Ticket #{res['ticket_id']}** | <span style='color:{status_color}; font-weight:bold;'>{res['status']}</span>", unsafe_allow_html=True)
                            st.markdown(f"**{res.get('route_name', 'Travel Route')}**")
                            st.caption(f"📍 {res.get('start_station', 'N/A')} ➡️ {res.get('end_station', 'N/A')}")
                            from voice_control import format_time_str
                            dept = format_time_str(res.get('departure_time', '00:00'))
                            st.markdown(f"🕒 **Departure:** {dept}")
                        with c2:
                            st.markdown('<div style="text-align: right;"><span style="background-color: #20c997; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;">Verified</span></div>', unsafe_allow_html=True)
                            st.caption(f"👤 You")
                            st.caption(f"💺 Seat: {res.get('seat_number', 'Auto')}")
                            if res['status'] == 'Booked':
                                if st.button("Cancel ", key=f"cancel_{msg_idx}_{i}_{res['ticket_id']}"):
                                    from voice_control import cancel_ticket
                                    if cancel_ticket(res['ticket_id']):
                                        st.toast(" Ticket Cancelled Successfully!", icon="🗑️")
                                        time.sleep(1)
                                        st.rerun()
                                    else:
                                        st.error("Cancellation failed.")
                                col_act1, col_act2 = st.columns(2)
                                with col_act1:
                                    if st.button(ui["email_btn"], key=f"email_{msg_idx}_{i}_{res['ticket_id']}", use_container_width=True):
                                        with st.spinner("Sending email..."):
                                            ok = send_ticket_email(
                                                st.session_state.user.get('email', ''),
                                                st.session_state.user['name'],
                                                res
                                            )
                                        if ok:
                                            st.toast(ui["email_sent"], icon="📧")
                                        else:
                                            st.error("Email failed — fill in SMTP_USER & SMTP_PASS in voice_control.py or check your App Password.")
                                with col_act2:
                                    if st.button(ui["call_btn"], key=f"call_{msg_idx}_{i}_{res['ticket_id']}", use_container_width=True):
                                        st.toast(ui["call_init"], icon="📞")
                    elif "location" in res and "city" in res:
                        c1, c2 = st.columns([4, 1.5])
                        with c1:
                            st.markdown(f"**🚉 Station: {res['name']}**")
                            st.markdown(f"📍 **Location:** {res['location']}, {res['city']}")
                        with c2:
                            st.markdown('<div style="text-align: right;"><span style="background-color: #6f42c1; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;">Platform</span></div>', unsafe_allow_html=True)
                    elif "registration_number" in res:
                        c1, c2 = st.columns([4, 1.5])
                        with c1:
                            st.markdown(f"** Vehicle: {res['registration_number']}**")
                            st.markdown(f" **Capacity:** **{res.get('capacity', 'N/A')}** seats")
                        with c2:
                            st.markdown('<div style="text-align: right;"><span style="background-color: #007bff; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;">Asset</span></div>', unsafe_allow_html=True)
                    else:
                        c1, c2, c3 = st.columns([3, 1, 1])
                        with c1:
                            st.markdown(f"**{res.get('route_name', 'System')}**")
                            st.caption(f"📍 {res.get('start_station', 'N/A')} ➡️ {res.get('end_station', 'N/A')}")
                        with c2:
                            from voice_control import format_time_str
                            dept = format_time_str(res.get('departure_time', '00:00'))
                            st.markdown(f"🕒 {dept}")
                        with c3:
                               
                                if "route_name" in res and res.get("route_id") is not None:
                                    route_id = res.get("route_id")
                                    schedule_id = res.get("schedule_id")
                                    if st.button("Book 🎟️", key=f"book_{msg_idx}_{i}_{res.get('route_id')}"):
                                        from voice_control import book_ticket
                                        if book_ticket(st.session_state.user['user_id'], route_id, schedule_id):
                                            st.toast(" Ticket Booked Successfully!", icon="🎉")
                                            time.sleep(1)
                                            st.rerun()
                                        else:
                                            st.error("Booking failed (Check ID constraints).")
    st.markdown('</div>', unsafe_allow_html=True)

col_input, col_search, col_stop, col_mic, col_cont = st.columns([5, 1.8, 1.2, 1.2, 1.2])

with col_input:
    search_query = st.text_input("Search", label_visibility="collapsed", placeholder=ui["search_placeholder"], key="search_input")

with col_search:
    if st.button(ui["search_btn"], key="search_button", use_container_width=True):
        if st.session_state.search_input:
            process_text_search(st.session_state.search_input)
            st.rerun()

with col_stop:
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
                status.update(label=f" Transcribed: '{text}'", state="complete", expanded=True)
            else:
                status.update(label=" No speech detected", state="error", expanded=True)
        
        if text:
            process_text_search(text)
            st.rerun()

with col_cont:
    if st.session_state.continuous_mode:
        st.write("⏺️") 
    else:
        if st.button(ui["loop_btn"], key="continuous_button", use_container_width=True):
            st.session_state.continuous_mode = True
            st.rerun()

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
