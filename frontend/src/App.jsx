import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import SeatMap from './components/SeatMap';
import PaymentFlow from './components/PaymentFlow';
import './index.css';

const API_BASE = 'http://localhost:5001/api';

function App() {
  const [user, setUser] = useState(null);
  const [authMode, setAuthMode] = useState('login'); // 'login' or 'signup'
  
  // Form States
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  
  const [messages, setMessages] = useState([]);
  const [inputVal, setInputVal] = useState('');
  const [loading, setLoading] = useState(false);
  
  // Voice & UI Controls
  const [language, setLanguage] = useState('en');
  const [recording, setRecording] = useState(false);
  const [continuousMode, setContinuousMode] = useState(false);
  
  const endRef = useRef(null);

  // Booking Flow State
  const [activeBooking, setActiveBooking] = useState(null); 
  const [paymentSeats, setPaymentSeats] = useState(null); // array of locked seat numbers

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API_BASE}/login`, { identifier: email, password });
      if (res.data.success) {
        setUser(res.data.user);
        setLanguage(res.data.user.preferred_language || 'en');
        setMessages([{ role: 'bot', text: `Welcome back, ${res.data.user.name}! How can I assist with your transport today?` }]);
      }
    } catch (e) {
      alert("Invalid credentials.");
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API_BASE}/register`, { name, email, phone, password, lang: language });
      if (res.data.success) {
        alert("Account created! Please login.");
        setAuthMode('login');
      }
    } catch (e) {
      alert("Registration failed. Email/Phone might be taken.");
    }
  };

  const executeQuery = async (text) => {
    setLoading(true);
    setMessages(prev => [...prev, { role: 'user', text }]);
    try {
      const res = await axios.post(`${API_BASE}/query`, {
        text,
        user_id: user.user_id,
        lang: language
      });
      setMessages(prev => [...prev, { role: 'bot', text: res.data.spoken_text, results: res.data.results }]);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'bot', text: "Error reaching the backend." }]);
    } finally {
      setLoading(false);
    }
  };

  const handleMic = async () => {
    setRecording(true);
    try {
      const res = await axios.post(`${API_BASE}/record`);
      if (res.data.text) {
        await executeQuery(res.data.text);
      } else {
        setContinuousMode(false);
      }
    } catch(e) {}
    setRecording(false);
  };

  const handleStopAudio = async () => {
    setContinuousMode(false);
    await axios.post(`${API_BASE}/stop-audio`);
  };

  useEffect(() => {
    let active = true;
    const loop = async () => {
      if (!continuousMode || !active) return;
      setRecording(true);
      try {
        const res = await axios.post(`${API_BASE}/record`);
        if (res.data.text && active) {
          await executeQuery(res.data.text);
          if (active && continuousMode) setTimeout(loop, 1000);
        } else if (active) {
          setContinuousMode(false);
        }
      } catch(e) {
        if(active) setContinuousMode(false);
      }
      if(active) setRecording(false);
    };

    if (continuousMode && !recording) {
      loop();
    }
    return () => { active = false; };
  }, [continuousMode]);

  const handleSend = () => {
    if (!inputVal.trim()) return;
    const txt = inputVal;
    setInputVal('');
    executeQuery(txt);
  };

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  if (!user) {
    return (
      <div className="auth-wrapper">
        <div className="auth-branding">
          <div className="auth-brand-content">
             <h1 style={{color: 'white', fontSize: '3rem', fontWeight: 800}}>Travel Beyond<br/>Boundaries.</h1>
             <p style={{color: 'rgba(255,255,255,0.8)', fontSize: '1.2rem', marginTop: '1rem'}}>
               Experience the future of transport enquiry with our voice-enabled intelligent assistant.
             </p>
          </div>
        </div>
        <div className="auth-form-side">
          <div className="auth-card">
            <div className="auth-tabs">
               <div className={`auth-tab ${authMode === 'login' ? 'active' : ''}`} onClick={() => setAuthMode('login')}>Login</div>
               <div className={`auth-tab ${authMode === 'signup' ? 'active' : ''}`} onClick={() => setAuthMode('signup')}>Sign Up</div>
            </div>

            {authMode === 'login' ? (
              <form onSubmit={handleLogin}>
                <div className="form-group">
                  <span className="form-icon">✉️</span>
                  <input className="input-field input-with-icon" type="text" placeholder="Email or Phone" value={email} onChange={e=>setEmail(e.target.value)} required />
                </div>
                <div className="form-group">
                  <span className="form-icon">🔒</span>
                  <input className="input-field input-with-icon" type="password" placeholder="Password" value={password} onChange={e=>setPassword(e.target.value)} required />
                </div>
                <button type="submit" className="btn" style={{width:'100%', justifyContent: 'center', marginTop: '1rem'}}>Sign In to Dashboard</button>
              </form>
            ) : (
              <form onSubmit={handleRegister}>
                <div className="form-group">
                  <span className="form-icon">👤</span>
                  <input className="input-field input-with-icon" type="text" placeholder="Full Name" value={name} onChange={e=>setName(e.target.value)} required />
                </div>
                <div className="form-group">
                  <span className="form-icon">✉️</span>
                  <input className="input-field input-with-icon" type="email" placeholder="Email Address" value={email} onChange={e=>setEmail(e.target.value)} required />
                </div>
                <div className="form-group">
                  <span className="form-icon">📞</span>
                  <input className="input-field input-with-icon" type="text" placeholder="Phone Number" value={phone} onChange={e=>setPhone(e.target.value)} required />
                </div>
                <div className="form-group">
                  <span className="form-icon">🔒</span>
                  <input className="input-field input-with-icon" type="password" placeholder="Create Password" value={password} onChange={e=>setPassword(e.target.value)} required />
                </div>
                <button type="submit" className="btn" style={{width:'100%', justifyContent: 'center', marginTop: '1rem'}}>Create My Account</button>
              </form>
            )}
          </div>
        </div>
      </div>
    );
  }

  // Formatting Departure time
  const formatDeparture = (timeStr) => {
    if (!timeStr) return '';
    // timeStr might be "14:30:00"
    return timeStr.substring(0, 5);
  };

  // Duration & Icon Helpers
  const calcDuration = (dep, arr) => {
    if(!dep || !arr) return '4h 30m';
    const [h1, m1] = dep.split(':').map(Number);
    const [h2, m2] = arr.split(':').map(Number);
    let diff = (h2 * 60 + m2) - (h1 * 60 + m1);
    if (diff < 0) diff += 24 * 60;
    const h = Math.floor(diff / 60);
    const m = diff % 60;
    return `${h}h ${m}m`;
  };

  return (
    <div className="app-container">
      <div className="header" style={{display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom: '3rem'}}>
        <div>
          <h1>Voice Transport Enquiry</h1>
          <p>Your interactive travel companion</p>
        </div>
        <div style={{display:'flex', gap:'10px', alignItems:'center'}}>
           <select className="select-field" value={language} onChange={e=>setLanguage(e.target.value)}>
             <option value="en">English</option>
             <option value="ta">Tamil</option>
             <option value="hi">Hindi</option>
           </select>
           <button className="btn" style={{background:'#64748b'}} onClick={() => setMessages([])}>Clear Chat</button>
           <button className="btn" style={{background:'#ef4444'}} onClick={() => {setUser(null); setMessages([]);}}>Logout</button>
        </div>
      </div>

      <div className="glass-panel" style={{padding: '0'}}>
        <div className="chat-window">
          {messages.map((msg, idx) => (
             <div key={idx} style={{display:'flex', flexDirection:'column', width: '100%'}}>
               <div className={`message ${msg.role}`}>{msg.text}</div>
               
               {msg.results && msg.results.length > 0 && (
                 <div style={{display:'flex', flexDirection:'column', gap:'15px', padding:'1rem'}}>
                   {msg.results.map((res, ridx) => {
                     const isTrain = res.route_name?.toLowerCase().includes('express') || res.route_name?.toLowerCase().includes('train');
                     const typeInfo = res.vehicle_type_name || 'Non-AC Seater';
                     
                     return (
                      <div key={ridx} className={`ticket-card ${isTrain?'train':''}`}>
                        <div className="ticket-header">
                           <div style={{display:'flex', gap:'10px', alignItems:'center'}}>
                              <span style={{fontSize:'1.5rem'}}>{isTrain ? '🚄' : '🚌'}</span>
                              <div>
                                <h4 style={{margin:0}}>{res.route_name}</h4>
                                <span style={{fontSize:'0.75rem', color:'#64748b'}}>{res.registration_number || 'ST-2024'}</span>
                              </div>
                           </div>
                           <div style={{display:'flex', gap:'5px'}}>
                              <span className={`service-badge ${typeInfo.includes('AC')?'badge-ac':'badge-nonac'}`}>
                                {typeInfo.includes('AC') ? 'AC' : 'Non-AC'}
                              </span>
                              {typeInfo.includes('Sleeper') && <span className="service-badge badge-sleeper">Sleeper</span>}
                           </div>
                        </div>

                        <div className="route-timeline">
                           <div className="time-node">
                              <span className="time-val">{formatDeparture(res.departure_time)}</span>
                              <span className="city-val">{res.start_station}</span>
                           </div>
                           <div className="timeline-line">
                              <div style={{position:'absolute', width:'100%', textAlign:'center', top:'8px', fontSize:'0.7rem', color:'#94a3b8'}}>
                                {calcDuration(res.departure_time, res.arrival_time)}
                              </div>
                           </div>
                           <div className="time-node">
                              <span className="time-val">{formatDeparture(res.arrival_time)}</span>
                              <span className="city-val">{res.end_station}</span>
                           </div>
                        </div>
                        
                        <div style={{display:'flex', justifyContent:'space-between', alignItems:'center', borderTop:'1px dashed #e2e8f0', paddingTop:'1rem'}}>
                           <div style={{fontWeight:700, color:isTrain?'#f58220':'#d84e55', fontSize:'1.1rem'}}>
                              RS 450.00
                           </div>
                           
                           {res.schedule_id && (
                              <button 
                                className="btn" 
                                style={{background:isTrain?'var(--train-orange)':'var(--primary)', padding:'8px 20px'}}
                                onClick={() => {
                                  setActiveBooking({
                                    routeId: res.route_id,
                                    scheduleId: res.schedule_id,
                                    gender: user.gender,
                                    age: user.age
                                  });
                                  setPaymentSeats(null);
                                }}
                              >
                                Select {isTrain ? 'Berth' : 'Seats'}
                              </button>
                           )}

                           {res.ticket_id && res.status === 'Booked' && (
                             <div className="service-badge badge-ac" style={{background:'#dcfce7', color:'#15803d'}}>✓ Confirmed</div>
                           )}
                        </div>
                      </div>
                     );
                   })}
                 </div>
               )}
             </div>
          ))}
          {loading && <div className="message bot">Generating response...</div>}
          <div ref={endRef} />
        </div>
        
        <div className="chat-input-area">
          <input 
            className="input-field" 
            placeholder="Search for routes, e.g., show me bus to chennai" 
            value={inputVal} 
            onChange={e=>setInputVal(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()} 
          />
          <button className="btn" onClick={handleSend} disabled={loading || recording}>Search</button>
          <button className="btn" onClick={handleStopAudio} style={{background:'#ef4444'}}>⏹️ Stop</button>
          <button className="btn" onClick={handleMic} disabled={loading || recording}>{recording ? "🎙️ Listening..." : "🎙️ Mic"}</button>
          <button className="btn" onClick={() => setContinuousMode(!continuousMode)} style={{background: continuousMode ? '#22c55e' : '#2563eb'}}>
            {continuousMode ? "⏺️ Active" : "🔄 Loop"}
          </button>
        </div>
      </div>

      {activeBooking && !paymentSeats && (
        <SeatMap 
          scheduleId={activeBooking.scheduleId}
          routeId={activeBooking.routeId}
          userId={user.user_id}
          gender={user.gender || 'M'} // Fallback if missing
          age={user.age || 25} // Fallback if missing
          onComplete={(seats) => setPaymentSeats(seats)}
          onCancel={() => setActiveBooking(null)}
        />
      )}

      {activeBooking && paymentSeats && (
        <PaymentFlow 
          user={user}
          scheduleId={activeBooking.scheduleId}
          seatNumbers={paymentSeats}
          onPaymentSuccess={() => {
             alert('Booking Confrimed Successfully & Ticket Sent Via Email/SMS!');
             setActiveBooking(null);
             setPaymentSeats(null);
             setMessages(prev => [...prev, {role:'bot', text: 'Payment successful. Ticket has been dispatched via Email and SMS.'}]);
          }}
          onCancel={async () => {
             // Unlock all seats that were selected
             for (const s of paymentSeats) {
               await axios.post(`${API_BASE}/lock-seat`, {
                 schedule_id: activeBooking.scheduleId,
                 seat_number: s,
                 action: 'unlock'
               });
             }
             setActiveBooking(null);
             setPaymentSeats(null);
          }}
        />
      )}
    </div>
  );
}

export default App;
