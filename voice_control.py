import os
import sys
import time
import json
import threading
import string
import re
import mysql.connector
from mysql.connector import pooling
import speech_recognition as sr
from gtts import gTTS
import pygame
import numpy as np
import sounddevice as sd
import queue
from datetime import datetime
from functools import lru_cache

db_config = {
    "host": "localhost",
    "user": "root", 
    "password": "Raghav#7612", 
    "database": "DBMS"
}

SMTP_USER = "pb.kanagasundar@gmail.com" 
SMTP_PASS = "tnqq eysw aont gsbr"   

try:
    connection_pool = pooling.MySQLConnectionPool(pool_name="mypool", pool_size=5, **db_config)
except Exception as e:
    print(f"Database connection error: {e}")
    connection_pool = None

r = sr.Recognizer()
r.dynamic_energy_threshold = True
pygame.mixer.init()

def _safe_stderr_print(*args):
    print(*args, file=sys.stderr)

def format_time_str(t):
    if hasattr(t, 'seconds'):
        hours = t.seconds // 3600
        minutes = (t.seconds % 3600) // 60
        return f"{hours:02d}:{minutes:02d}"
    return str(t)

def login_user(identifier, password):
    """Login using either email or phone."""
    if not connection_pool: return None
    conn = connection_pool.get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM Users WHERE (email = %s OR phone = %s) AND password = %s", (identifier, identifier, password))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

def register_user(name, email, phone, password, lang="en"):
    """Register a new user."""
    if not connection_pool: return False
    conn = connection_pool.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Users (name, email, phone, password, preferred_language) VALUES (%s, %s, %s, %s, %s)", 
                       (name, email, phone, password, lang))
        conn.commit()
        return True
    except Exception as e:
        _safe_stderr_print(f"Registration Error: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def book_ticket(user_id, route_id, schedule_id):
    """Book a new ticket for the user (Synchronized with triple-key schema)."""
    if not connection_pool: return False
    conn = connection_pool.get_connection()
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO Tickets (user_id, route_id, schedule_id, status) VALUES (%s, %s, %s, 'Booked')"
        cursor.execute(sql, (user_id, route_id, schedule_id))
        conn.commit()
        return True
    except Exception as e:
        _safe_stderr_print(f"Booking Error: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def cancel_ticket(ticket_id):
    """Update ticket status to 'Cancelled'."""
    if not connection_pool: return False
    conn = connection_pool.get_connection()
    cursor = conn.cursor()
    try:
        sql = "UPDATE Tickets SET status = 'Cancelled' WHERE ticket_id = %s"
        cursor.execute(sql, (ticket_id,))
        conn.commit()
        return True
    except Exception as e:
        _safe_stderr_print(f"Cancellation Error: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def async_speak(text, lang="en"):
    def run():
        try:
            import tempfile
            import os
            
            tts = gTTS(text=text, lang=lang)
            fd, path = tempfile.mkstemp(suffix=".mp3")
            os.close(fd)
            
            tts.save(path)
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            pygame.mixer.music.unload()
            try:
                os.remove(path)
            except:
                pass
        except Exception as e:
            _safe_stderr_print(f"TTS Error: {e}")
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.say(text)
                engine.runAndWait()
            except ImportError:
                _safe_stderr_print("pyttsx3 not installed. Run `pip install pyttsx3` for offline TTS fallback.")
            except Exception as e2:
                _safe_stderr_print(f"Offline TTS fallback error: {e2}")
    threading.Thread(target=run, daemon=True).start()


def send_ticket_email(to_email: str, user_name: str, ticket_data: dict) -> bool:
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    if not SMTP_USER or not SMTP_PASS:
        _safe_stderr_print("Email: SMTP_USER / SMTP_PASS not configured. Simulating success for demo purposes!")
        return True
    if not to_email:
        _safe_stderr_print("Email: recipient address is empty (user has no email on record).")
        return False

    ticket_id  = ticket_data.get('ticket_id', 'N/A')
    route_name = ticket_data.get('route_name', 'N/A')
    start      = ticket_data.get('start_station', 'N/A')
    end        = ticket_data.get('end_station', 'N/A')
    dept       = format_time_str(ticket_data.get('departure_time', '00:00'))
    seat       = ticket_data.get('seat_number', 'Auto')
    status     = ticket_data.get('status', 'Booked')
    status_color = "#28a745" if status in ('Confirmed', 'Booked') else "#dc3545"

    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background: #f4f6f8; padding: 24px;">
      <div style="max-width:520px; margin:auto; background:#fff; border-radius:16px;
                  box-shadow:0 4px 20px rgba(0,0,0,.08); overflow:hidden;">
        <div style="background:linear-gradient(135deg,#1e88e5,#1565c0); padding:28px 32px;">
          <h2 style="color:#fff; margin:0;">🎫 Ticket Confirmed!</h2>
          <p style="color:#bbdefb; margin:6px 0 0;">Your journey details are below.</p>
        </div>
        <div style="padding:28px 32px;">
          <p style="color:#374151;">Hello <strong>{user_name}</strong>,</p>
          <p style="color:#6b7280;">Your ticket has been successfully booked. Here's a summary:</p>
          <table style="width:100%; border-collapse:collapse; margin-top:16px;">
            <tr style="background:#f0f4ff;">
              <td style="padding:10px 14px; color:#374151; font-weight:600;">Ticket ID</td>
              <td style="padding:10px 14px; color:#1e88e5; font-weight:700;">#{ticket_id}</td>
            </tr>
            <tr>
              <td style="padding:10px 14px; color:#374151; font-weight:600;">Status</td>
              <td style="padding:10px 14px;">
                <span style="background:{status_color}; color:#fff; padding:3px 10px;
                             border-radius:20px; font-size:.85rem;">{status}</span>
              </td>
            </tr>
            <tr style="background:#f0f4ff;">
              <td style="padding:10px 14px; color:#374151; font-weight:600;">Route</td>
              <td style="padding:10px 14px; color:#374151;">{route_name}</td>
            </tr>
            <tr>
              <td style="padding:10px 14px; color:#374151; font-weight:600;">From</td>
              <td style="padding:10px 14px; color:#374151;">{start}</td>
            </tr>
            <tr style="background:#f0f4ff;">
              <td style="padding:10px 14px; color:#374151; font-weight:600;">To</td>
              <td style="padding:10px 14px; color:#374151;">{end}</td>
            </tr>
            <tr>
              <td style="padding:10px 14px; color:#374151; font-weight:600;">Departure</td>
              <td style="padding:10px 14px; color:#374151;">{dept}</td>
            </tr>
            <tr style="background:#f0f4ff;">
              <td style="padding:10px 14px; color:#374151; font-weight:600;">Seat</td>
              <td style="padding:10px 14px; color:#374151;">{seat}</td>
            </tr>
          </table>
          <p style="margin-top:24px; color:#6b7280; font-size:.875rem;">
            Safe travels! 🚌<br>— Voice Transport Enquiry System
          </p>
        </div>
        <div style="background:#f8fafc; padding:14px 32px; font-size:.75rem; color:#9ca3af;">
          This is an automated confirmation. Please do not reply to this email.
        </div>
      </div>
    </body>
    </html>
    """

    text_body = f"Hello {user_name},\n\nYour ticket has been successfully booked.\n\nTicket ID: #{ticket_id}\nStatus: {status}\nRoute: {route_name}\nFrom: {start}\nTo: {end}\nDeparture: {dept}\nSeat: {seat}\n\nSafe travel!\n— Voice Transport Enquiry System"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"\U0001f3ab Ticket #{ticket_id} Confirmed \u2014 {route_name}"
    msg["From"]    = f"Transport Enquiry System <{SMTP_USER}>"
    msg["To"]      = to_email
    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, to_email, msg.as_string())
        _safe_stderr_print(f"Email sent to {to_email} for ticket #{ticket_id}")
        return True
    except smtplib.SMTPAuthenticationError:
        _safe_stderr_print("Email: Authentication failed. Check SMTP_USER and SMTP_PASS.")
        return False
    except Exception as e:
        _safe_stderr_print(f"Email Send Error: {e}")
        return False

_station_cache = []
def get_all_stations():
    global _station_cache
    if _station_cache: return _station_cache
    if not connection_pool: return []
    conn = connection_pool.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT name FROM Stations")
        _station_cache = [r[0] for r in cursor.fetchall()]
        return _station_cache
    except: return []
    finally:
        cursor.close()
        conn.close()

def resolve_station_fuzzy(input_name):
    import difflib
    stations = get_all_stations()
    if not stations: return input_name
    matches = difflib.get_close_matches(input_name.title(), stations, n=1, cutoff=0.6)
    return matches[0] if matches else input_name

def record_audio(filename="temp.wav", duration=15):
    samplerate = 16000
    q = queue.Queue()
    def callback(indata, frames, time, status):
        q.put(indata.copy())
    
    frames = []
    silence_threshold = 100 
    silence_duration = 1.8 
    last_speech_time = time.time()
    start_time = time.time()

    with sd.InputStream(samplerate=samplerate, channels=1, dtype='int16', callback=callback):
        while True:
            try:
                data = q.get(timeout=0.1)
                frames.append(data)
                peak = np.max(np.abs(data))
                if peak > silence_threshold: last_speech_time = time.time()
                current_time = time.time()
                if current_time - start_time > 2.5 and current_time - last_speech_time > silence_duration: break
                if current_time - start_time > duration: break
            except queue.Empty: continue

    import wave
    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samplerate)
        wf.writeframes(np.concatenate(frames).tobytes())
    return filename

def record_and_transcribe():
    filename = record_audio()
    try:
        r = sr.Recognizer() 
        with sr.AudioFile(filename) as source:
            audio = r.record(source)
        text = r.recognize_google(audio)
        return text if text.strip() else ""
    except sr.UnknownValueError:
        _safe_stderr_print("Google Speech: Could not understand audio")
        return ""
    except sr.RequestError as e:
        _safe_stderr_print(f"Google Speech: Request Error; {e}")
        return ""
    except Exception as e:
        _safe_stderr_print(f"Transcription Error: {e}")
        return ""

def format_spoken_reply(results, q, lang="en"):
    if not results:
        return "I'm sorry, I couldn't find any transport information for your query. Please try asking in a different way."
    
    count = len(results)
    desc = "" 
    
    for i, res in enumerate(results[:5]): 
        if "route_name" in res:
            r_name = res.get("route_name", "N/A")
            dept = format_time_str(res.get("departure_time", "N/A"))
            arr = format_time_str(res.get("arrival_time", "N/A"))
            desc += f"Option {i+1} is Route {r_name}, departing at {dept} and arriving at {arr}. "
        elif "registration_number" in res:
            reg = res.get("registration_number", "N/A")
            cap = res.get("capacity", "N/A")
            desc += f"Vehicle {i+1} registration is {reg} with a capacity of {cap}. "
        elif "name" in res and "location" in res:
            s_name = res.get("name", "N/A")
            loc = res.get("location", "N/A")
            city = res.get("city", "N/A")
            desc += f"Station {i+1} is {s_name} located in {loc}, {city}. "
            
    return desc

def log_event(event_type, message):
    if not connection_pool: return
    conn = connection_pool.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Logs (event_type, message) VALUES (%s, %s)", (event_type, message))
        conn.commit()
    except Exception as e:
        _safe_stderr_print(f"Log Error: {e}")
    finally:
        cursor.close()
        conn.close()

@lru_cache(maxsize=128)
def _query_transport_impl(text, lang="en", user_id=None):
    if not connection_pool: return {"spoken_text": "Database not connected."}
    
    text_lower = text.lower().translate(str.maketrans('', '', string.punctuation))
    text_lower = text_lower.replace("'", "''")
    conn = connection_pool.get_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        fast_keywords = ["fastest", "soon", "quickest", "minimum"]
        is_fastest = any(k in text_lower for k in fast_keywords)
        limit = 1 if is_fastest else 5
        order = "ORDER BY TIMEDIFF(s.arrival_time, s.departure_time) ASC" if is_fastest else "ORDER BY s.departure_time ASC"
        results = []

        if "cancel" in text_lower or "delete" in text_lower:
            match_id = re.search(r'(?:ticket|id|number)\s*(\d+)', text_lower)
            if match_id:
                tid = match_id.group(1)
                if cancel_ticket(tid):
                    return {"spoken_text": f"Success! Ticket {tid} has been cancelled."}
                else:
                    return {"spoken_text": f"I couldn't cancel ticket {tid}. Please check if it belongs to you."}
            else:
                return {"spoken_text": "Please provide the ticket ID you wish to cancel (e.g., 'cancel ticket 123')."}

        match_to = re.search(r'(.+)\s+to\s+(.+)', text_lower)
        if match_to:
            origin_raw = match_to.group(1).strip()
            dest_raw = match_to.group(2).strip()
            
            origin_from_match = re.search(r'(?:from|at)\s+(.+)$', origin_raw)
            origin_clean = origin_from_match.group(1) if origin_from_match else origin_raw
            
            noise = r'^(find|show|me|what|is|the|bus|train|route|any|available|book|a|ticket|from|to)\s+'
            origin_clean = re.sub(noise, '', origin_clean).strip()
            
            descriptors = r'\s+(express|superfast|shuttle|intercity|mail|passenger|deluxe|luxury|volvo|ac|non-ac|bus|train|route)$'
            origin_clean = re.sub(descriptors, '', origin_clean, flags=re.IGNORECASE).strip()

            time_suffix = r'\s+(at\s+\d+.*|fastest|soon|quickest|now|in\s+the\s+.*)$'
            dest_clean = re.sub(time_suffix, '', dest_raw, flags=re.IGNORECASE).strip()
            dest_clean = re.sub(noise, '', dest_clean).strip()
            dest_clean = re.sub(descriptors, '', dest_clean, flags=re.IGNORECASE).strip()
            
            origin_clean = resolve_station_fuzzy(origin_clean)
            dest_clean = resolve_station_fuzzy(dest_clean)
            
            time_filter = ""
            if "morning" in text_lower: time_filter = "AND s.departure_time BETWEEN '06:00' AND '11:59'"
            elif "afternoon" in text_lower: time_filter = "AND s.departure_time BETWEEN '12:00' AND '16:59'"
            elif "evening" in text_lower: time_filter = "AND s.departure_time BETWEEN '17:00' AND '21:00'"
            elif "night" in text_lower: time_filter = "AND (s.departure_time >= '21:01' OR s.departure_time <= '05:59')"

            if len(origin_clean) > 2 and len(dest_clean) > 2:
                sql = f"""
                    SELECT r.route_id, s.schedule_id, r.route_name, s.departure_time, s.arrival_time, st1.name as start_station, st2.name as end_station
                    FROM Routes r
                    JOIN Schedules s ON r.route_id = s.route_id
                    JOIN Stations st1 ON r.start_station_id = st1.station_id
                    JOIN Stations st2 ON r.end_station_id = st2.station_id
                    WHERE (st1.name LIKE '%{origin_clean}%' OR st1.city LIKE '%{origin_clean}%')
                      AND (st2.name LIKE '%{dest_clean}%' OR st2.city LIKE '%{dest_clean}%')
                    {time_filter}
                    {order} LIMIT {limit}
                """
                cursor.execute(sql)
                results = cursor.fetchall()
                if results:
                    spoken = format_spoken_reply(results, text_lower, lang)
                    return {"type": "transport", "results": results, "spoken_text": spoken}

        if "ticket" in text_lower and not (" to " in text_lower):
            match_id = re.search(r'(?:ticket|id|number)\s*(\d+)', text_lower)
            if match_id:
                tid = match_id.group(1)
                sql = """
                    SELECT t.ticket_id, t.status, r.route_name, s.departure_time, s.arrival_time, st1.name as start_station, st2.name as end_station
                    FROM Tickets t
                    JOIN Schedules s ON t.schedule_id = s.schedule_id
                    JOIN Routes r ON t.route_id = r.route_id
                    JOIN Stations st1 ON r.start_station_id = st1.station_id
                    JOIN Stations st2 ON r.end_station_id = st2.station_id
                    WHERE t.ticket_id = %s
                """
                params = [tid]
                if user_id:
                    sql += " AND t.user_id = %s"
                    params.append(user_id)
                cursor.execute(sql, params)
                res = cursor.fetchone()
                if res:
                    spoken = f"Ticket {tid} is for {res['route_name']}, departing at {res['departure_time']} from {res['start_station']}."
                    return {"type": "ticket", "results": [res], "spoken_text": spoken}
                else:
                    return {"spoken_text": f"I couldn't find a ticket with ID {tid} assigned to you."}
            else:
                if user_id:
                    sql = """
                        SELECT t.ticket_id, t.status, r.route_name, s.departure_time, s.arrival_time, st1.name as start_station, st2.name as end_station
                        FROM Tickets t
                        JOIN Schedules s ON t.schedule_id = s.schedule_id
                        JOIN Routes r ON t.route_id = r.route_id
                        JOIN Stations st1 ON r.start_station_id = st1.station_id
                        JOIN Stations st2 ON r.end_station_id = st2.station_id
                        WHERE t.user_id = %s LIMIT 5
                    """
                    cursor.execute(sql, (user_id,))
                    res = cursor.fetchall()
                    if res:
                        spoken = f"I found {len(res)} ticket(s) registered to your account."
                        return {"type": "ticket", "results": res, "spoken_text": spoken}
                    else:
                        return {"spoken_text": "You don't have any tickets booked under your account."}
                else:
                    return {"spoken_text": "Please log in to view your personal tickets."}

        if "vehicle" in text_lower or ("bus" in text_lower and "to" not in text_lower) or ("train" in text_lower and "to" not in text_lower):
            cursor.execute("SELECT registration_number, capacity FROM Vehicles LIMIT 5")
            res = cursor.fetchall()
            if res:
                spoken = format_spoken_reply(res, "vehicles", lang)
                return {"type": "vehicle", "results": res, "spoken_text": spoken}

        if "station" in text_lower:
            cursor.execute("SELECT name, location, city FROM Stations LIMIT 5")
            res = cursor.fetchall()
            if res:
                spoken = format_spoken_reply(res, "stations", lang)
                return {"type": "station", "results": res, "spoken_text": spoken}

        if not results:
            stop_words = ["what", "how", "is", "the", "to", "from", "show", "me", "find", "book", "a", "ticket"] + fast_keywords
            words = [w for w in text_lower.split() if w not in stop_words and len(w) > 2]
            
            fuzzy_words = []
            for w in words:
                fuzzy_words.append(resolve_station_fuzzy(w))
            words_str = " ".join(fuzzy_words)
            
            if fuzzy_words:
                try:
                    sql = f"""
                        SELECT r.route_id, s.schedule_id, r.route_name, s.departure_time, s.arrival_time, 
                               st1.name as start_station, st2.name as end_station, v.type as vehicle_type_name
                        FROM Routes r
                        JOIN Schedules s ON r.route_id = s.route_id
                        JOIN Vehicles v ON s.vehicle_id = v.vehicle_id
                        JOIN Stations st1 ON r.start_station_id = st1.station_id
                        JOIN Stations st2 ON r.end_station_id = st2.station_id
                        WHERE (MATCH(r.route_name) AGAINST('{words_str}' IN NATURAL LANGUAGE MODE) 
                           OR MATCH(st1.name, st1.location, st1.city) AGAINST('{words_str}' IN NATURAL LANGUAGE MODE))
                        {order} LIMIT {limit}
                    """
                    cursor.execute(sql)
                    results = cursor.fetchall()
                except:
                    likes = " OR ".join([f"r.route_name LIKE '%{w}%' OR st1.name LIKE '%{w}%' OR st2.name LIKE '%{w}%'" for w in fuzzy_words])
                    sql = f"SELECT r.route_id, s.schedule_id, r.route_name, s.departure_time, s.arrival_time, st1.name as start_station, st2.name as end_station, v.type as vehicle_type_name " \
                          f"FROM Routes r JOIN Schedules s ON r.route_id = s.route_id " \
                          f"JOIN Vehicles v ON s.vehicle_id = v.vehicle_id " \
                          f"JOIN Stations st1 ON r.start_station_id = st1.station_id " \
                          f"JOIN Stations st2 ON r.end_station_id = st2.station_id " \
                          f"WHERE {likes} {order} LIMIT {limit}"
                    cursor.execute(sql)
                    results = cursor.fetchall()

        if not results:
            try:
                from pinecone_client import query_pinecone
                rag_text = query_pinecone(text_lower, namespace=lang)
                if rag_text:
                    return {"type": "info", "results": [], "spoken_text": rag_text}
            except:
                pass

            polite_map = {
                "en": {
                    "thanks": ["thank you", "thanks", "thx", "appreciate"],
                    "hello": ["hello", "hi", "hey", "good morning", "good evening"],
                    "status": ["how are you", "what's up"]
                },
                "ta": {
                    "thanks": ["நன்றி", "மிக்க நன்றி"],
                    "hello": ["வணக்கம்", "ஹலோ"],
                    "status": ["எப்படி இருக்கிறீர்கள்"]
                },
                "hi": {
                    "thanks": ["धन्यवाद", "थैंक यू", "शुक्रिया"],
                    "hello": ["नमस्ते", "हलो", "नमस्कार"],
                    "status": ["कैसे हैं"]
                }
            }
            
            p = polite_map.get(lang, polite_map["en"])
            if any(k in text_lower for k in p["thanks"]):
                res_txt = {
                    "en": "You're very welcome! I'm happy to help. Is there anything else you'd like to know about routes or tickets?",
                    "ta": "உங்களுக்கு மிக்க மகிழ்ச்சி! நான் உங்களுக்கு உதவ முடிந்ததில் மகிழ்ச்சி. வழிகள் அல்லது டிக்கெட்டுகள் பற்றி வேறு ஏதேனும் அறிய வேண்டுமா?",
                    "hi": "आपका बहुत-बहुत स्वागत है! मुझे आपकी मदद करके खुशी हुई। क्या आप रूट या टिकट के बारे में कुछ और जानना चाहते हैं?"
                }.get(lang, "You're welcome!")
                return {"type": "info", "results": [], "spoken_text": res_txt}
                
            if any(k in text_lower for k in p["hello"]):
                res_txt = {
                    "en": "Hello! I'm your Transport Assistant. How can I help you with travel information today?",
                    "ta": "வணக்கம்! நான் உங்கள் போக்குவரத்து உதவியாளர். இன்று பயணத் தகவலுக்கு நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?",
                    "hi": "नमस्ते! मैं आपका परिवहन सहायक हूँ। आज मैं आपकी यात्रा की जानकारी में कैसे मदद कर सकता हूँ?"
                }.get(lang, "Hello!")
                return {"type": "info", "results": [], "spoken_text": res_txt}

            transport_keywords = ["bus", "train", "route", "time", "station", "stop", "ticket", "from", "to", "at", "when", "how", "fastest"]
            if any(k in text_lower for k in transport_keywords):
                cursor.execute(f"SELECT r.route_id, s.schedule_id, r.route_name, s.departure_time, s.arrival_time, st1.name as start_station, st2.name as end_station, v.type as vehicle_type_name FROM Routes r JOIN Schedules s ON r.route_id = s.route_id JOIN Vehicles v ON s.vehicle_id = v.vehicle_id JOIN Stations st1 ON r.start_station_id = st1.station_id JOIN Stations st2 ON r.end_station_id = st2.station_id {order} LIMIT 5")
                results = cursor.fetchall()
            else:
                return {"type": "info", "results": [], "spoken_text": "I'm sorry, I am a specialized Transport Assistant and I don't have information on that topic. Please ask about routes, bus/train timings, or tickets."}

        spoken = format_spoken_reply(results, text_lower, lang)
        return {"type": "transport", "results": results, "spoken_text": spoken}

    except Exception as e:
        _safe_stderr_print(f"Query Error: {e}")
        return {"spoken_text": "I encountered an error while searching. Please try again."}
    finally:
        cursor.close()
        conn.close()

def query_transport(text, lang="en", user_id=None):
    reply = _query_transport_impl(text, lang, user_id)
    if not reply: reply = {"spoken_text": ""}
    
    if connection_pool:
        conn = connection_pool.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Enquiries (user_id, query_text, response_text, language_detected) VALUES (%s, %s, %s, %s)", 
                           (user_id, text, reply.get("spoken_text", ""), lang))
            conn.commit()
        except Exception as e:
            _safe_stderr_print(f"Enquiry Log Error: {e}")
        finally:
            cursor.close()
            conn.close()
    return reply