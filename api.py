from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import time
from datetime import datetime, date, timedelta
import mysql.connector

# Import functions from the existing backend
from voice_control import login_user, register_user, connection_pool, book_ticket, cancel_ticket, send_ticket_email, query_transport, record_and_transcribe, async_speak
import pygame

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize pygame mixer for hardware audio playback
try:
    pygame.mixer.init()
except Exception as e:
    print(f"Pygame Mixer Init Error: {e}")

def cleanup_locked_seats():
    """Background task to unlock seats that have been locked for > 5 minutes"""
    while True:
        try:
            if connection_pool:
                conn = connection_pool.get_connection()
                cursor = conn.cursor()
                # Unlocking logic: Status = Locked and locked_at < 5 mins ago
                cursor.execute("""
                    DELETE FROM tickets 
                    WHERE status = 'Locked' 
                    AND locked_at < NOW() - INTERVAL 5 MINUTE
                """)
                conn.commit()
                cursor.close()
                conn.close()
        except Exception as e:
            print(f"Cleanup Error: {e}")
        time.sleep(60)

threading.Thread(target=cleanup_locked_seats, daemon=True).start()

def get_db_connection():
    if not connection_pool: return None
    return connection_pool.get_connection()

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    user = login_user(data.get('identifier'), data.get('password'))
    if user:
        return jsonify({"success": True, "user": user})
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    lang = data.get('lang', 'en')
    success = register_user(name, email, phone, password, lang)
    if success:
        return jsonify({"success": True})
    return jsonify({"success": False, "message": "Already registered"}), 400

def make_json_serializable(obj):
    if isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [make_json_serializable(i) for i in obj]
    elif isinstance(obj, timedelta):
        # Format as HH:MM
        hours = obj.seconds // 3600
        minutes = (obj.seconds % 3600) // 60
        return f"{hours:02d}:{minutes:02d}"
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    return obj

@app.route('/api/query', methods=['POST'])
def api_query():
    data = request.json
    text = data.get('text', '')
    lang = data.get('lang', 'en')
    user_id = data.get('user_id')
    reply = query_transport(text, lang, user_id)
    
    # Speak the response using backend hardware (pygame)
    if reply.get('spoken_text'):
        async_speak(reply['spoken_text'], lang)
        
    return jsonify(make_json_serializable(reply))

@app.route('/api/record', methods=['POST'])
def api_record():
    if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
    text = record_and_transcribe()
    return jsonify({"success": True, "text": text})

@app.route('/api/stop-audio', methods=['POST'])
def api_stop_audio():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()
    return jsonify({"success": True})

@app.route('/api/seats/<int:schedule_id>', methods=['GET'])
def get_seats(schedule_id):
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB missing"}), 500
    cursor = conn.cursor(dictionary=True)
    try:
        # We need vehicle_id to know capacity
        cursor.execute("SELECT vehicle_id FROM schedules WHERE schedule_id = %s", (schedule_id,))
        s_res = cursor.fetchone()
        if not s_res: return jsonify({"error": "Schedule not found"}), 404
        
        cursor.execute("SELECT capacity, vehicle_type FROM vehicles WHERE vehicle_id = %s", (s_res['vehicle_id'],))
        v_res = cursor.fetchone()
        capacity = v_res['capacity']
        v_type = v_res['vehicle_type']
        
        cursor.execute("""
            SELECT seat_number, status, gender, age 
            FROM tickets 
            WHERE schedule_id = %s AND status IN ('Locked', 'Booked', 'Completed')
        """, (schedule_id,))
        booked_seats = cursor.fetchall()
        
        return jsonify({
            "capacity": capacity,
            "vehicle_type": v_type,
            "booked_seats": booked_seats
        })
    finally:
        cursor.close()
        conn.close()

@app.route('/api/lock-seat', methods=['POST'])
def lock_seat():
    data = request.json
    user_id = data.get('user_id')
    route_id = data.get('route_id')
    schedule_id = data.get('schedule_id')
    seat_number = data.get('seat_number')
    gender = data.get('gender')
    age = data.get('age')
    action = data.get('action') # 'lock' or 'unlock'

    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB missing"}), 500
    cursor = conn.cursor(dictionary=True)
    try:
        if action == 'unlock':
            cursor.execute("DELETE FROM tickets WHERE schedule_id=%s AND seat_number=%s AND status='Locked'", (schedule_id, seat_number))
            conn.commit()
            return jsonify({"success": True, "message": "Unlocked"})

        # Check existing
        cursor.execute("SELECT status, gender FROM tickets WHERE schedule_id = %s AND seat_number = %s", (schedule_id, seat_number))
        existing = cursor.fetchone()
        if existing:
            return jsonify({"success": False, "message": "Seat already booked or locked"}), 400

        # Check Bus constraints: Men cannot sit near women
        # Assuming simple seat numbering 1,2,3,4 where 1&2 are adjacent, 3&4 are adjacent.
        cursor.execute("SELECT vehicle_type FROM schedules s JOIN vehicles v ON s.vehicle_id = v.vehicle_id WHERE s.schedule_id = %s", (schedule_id,))
        v_type = cursor.fetchone()['vehicle_type']
        
        try:
            seat_num_int = int(seat_number)
            is_bus = (v_type == 'Bus')
            if is_bus and gender == 'M':
                # Adjacent logic (simplified: if seat is odd, adjacent is +1. If even, adjacent is -1)
                adj = seat_num_int + 1 if seat_num_int % 2 != 0 else seat_num_int - 1
                cursor.execute("SELECT gender FROM tickets WHERE schedule_id=%s AND seat_number=%s", (schedule_id, str(adj)))
                adj_seat = cursor.fetchone()
                if adj_seat and adj_seat['gender'] == 'F':
                    return jsonify({"success": False, "message": "Cannot book next to a female passenger."}), 400
        except ValueError:
            pass # Non-integer seat numbers
            
        # Check Train constraints & auto-assignment
        if v_type == 'Train':
            preference = data.get('preference', 'Lower')
            # age logic: if >= 60, we might force or default to Lower in a real system. 
            # We'll honor their preference but if they requested Lower, we definitely prioritize it.
            
            cursor.execute("SELECT capacity FROM vehicles v JOIN schedules s ON v.vehicle_id = s.vehicle_id WHERE s.schedule_id = %s", (schedule_id,))
            capacity = cursor.fetchone()['capacity']
            
            cursor.execute("SELECT seat_number FROM tickets WHERE schedule_id = %s AND status IN ('Locked', 'Booked', 'Completed')", (schedule_id,))
            taken = [int(r['seat_number']) for r in cursor.fetchall() if r['seat_number'].isdigit()]
            
            assigned = None
            for i in range(1, capacity + 1):
                if i in taken: continue
                # Modulo logic: Lower=1, Middle=2, Upper=0
                mod = i % 3
                if preference == 'Lower' and mod == 1:
                    assigned = i; break
                elif preference == 'Middle' and mod == 2:
                    assigned = i; break
                elif preference == 'Upper' and mod == 0:
                    assigned = i; break
            
            if not assigned:
                # Fallback to any available if preference is full
                for i in range(1, capacity + 1):
                    if i not in taken:
                        assigned = i; break
                        
            if not assigned:
                return jsonify({"success": False, "message": "Train is fully booked."}), 400
            
            seat_number = str(assigned)

        # Insert Lock
        cursor.execute("""
            INSERT INTO tickets (user_id, route_id, schedule_id, seat_number, gender, age, status, locked_at) 
            VALUES (%s, %s, %s, %s, %s, %s, 'Locked', NOW())
        """, (user_id, route_id, schedule_id, seat_number, gender, age))
        conn.commit()
        return jsonify({"success": True, "assigned_seat": seat_number})
    except Exception as e:
        print(f"Lock Error: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/confirm-booking', methods=['POST'])
def confirm_booking():
    data = request.json
    user_id = data.get('user_id')
    schedule_id = data.get('schedule_id')
    seat_numbers = data.get('seat_numbers', [])
    amount = data.get('amount')
    phone = data.get('phone')
    email = data.get('email')
    user_name = data.get('user_name', 'Passenger')

    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB missing"}), 500
    cursor = conn.cursor()
    try:
        # Update tickets to Booked
        placeholders = ','.join(['%s']*len(seat_numbers))
        sql = f"UPDATE tickets SET status='Booked', amount=%s WHERE schedule_id=%s AND user_id=%s AND seat_number IN ({placeholders}) AND status='Locked'"
        cursor.execute(sql, [amount, schedule_id, user_id] + seat_numbers)
        conn.commit()
        
        # Send SMS via free tier API integration (Simulated / Textbelt)
        send_sms_receipt(phone, amount, seat_numbers)
        
        # We need ticket details for email. We'll join all seat numbers.
        seat_str = ", ".join(seat_numbers)
        cursor.execute("""
            SELECT t.ticket_id, t.status, r.route_name, s.departure_time, 
                   st1.name as start_station, st2.name as end_station 
            FROM tickets t 
            JOIN routes r on t.route_id=r.route_id 
            JOIN schedules s on t.schedule_id=s.schedule_id 
            JOIN stations st1 on r.start_station_id=st1.station_id 
            JOIN stations st2 on r.end_station_id=st2.station_id 
            WHERE t.user_id=%s AND t.schedule_id=%s AND t.seat_number=%s 
            LIMIT 1
        """, (user_id, schedule_id, seat_numbers[0]))
        
        ticket_data = cursor.fetchone()
        if ticket_data:
            # Convert to dict for email func
            t_dict = dict(zip(cursor.column_names, ticket_data))
            t_dict['seat_number'] = seat_str # Overwrite with all seats
            send_ticket_email(email, user_name, t_dict)

        return jsonify({"success": True, "message": "Booking Confirmed"})
    except Exception as e:
        print(f"Confirm Error: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

def send_sms_receipt(phone, amount, seats):
    """Integrates with Textbelt API (1 free request per day per IP)"""
    import requests
    if not phone: return
    
    text = f"Transport Enquiry System: Your booking for seats {', '.join(seats)} is confirmed. Total Amount: RS {amount}. Safe travel!"
    print(f"Sending SMS to {phone}: {text}")
    try:
        resp = requests.post('https://textbelt.com/text', {
            'phone': phone,
            'message': text,
            'key': 'textbelt',
        })
        print(f"SMS API Response: {resp.json()}")
    except Exception as e:
        print(f"SMS Integration Error: {e}")

if __name__ == '__main__':
    app.run(port=5001, debug=True)
