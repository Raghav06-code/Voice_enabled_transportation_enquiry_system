import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:5001/api';

export default function SeatMap({ scheduleId, routeId, userId, gender, age, onComplete, onCancel }) {
  const [capacity, setCapacity] = useState(0);
  const [vehicleType, setVehicleType] = useState('Bus');
  const [bookedSeats, setBookedSeats] = useState([]);
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');
  const [timer, setTimer] = useState(0);
  const [trainPreference, setTrainPreference] = useState('Lower');

  const fetchSeats = useCallback(async () => {
    try {
      const res = await axios.get(`${API_BASE}/seats/${scheduleId}`);
      setCapacity(res.data.capacity || 40);
      setVehicleType(res.data.vehicle_type);
      setBookedSeats(res.data.booked_seats || []);
      setLoading(false);
    } catch (e) {
      setErrorMsg("Failed to load seats");
      setLoading(false);
    }
  }, [scheduleId]);

  useEffect(() => {
    fetchSeats();
    const interval = setInterval(fetchSeats, 5000); // Polling for locks
    return () => clearInterval(interval);
  }, [fetchSeats]);

  // Handle countdown
  useEffect(() => {
    let t;
    if (timer > 0) {
      t = setInterval(() => setTimer(z => z - 1), 1000);
    } else if (timer === 0 && selectedSeats.length > 0) {
      // time expired
      selectedSeats.forEach(s => unlockSeat(s));
      setSelectedSeats([]);
    }
    return () => clearInterval(t);
  }, [timer, selectedSeats]);

  const unlockSeat = async (seatNum) => {
    try {
       await axios.post(`${API_BASE}/lock-seat`, {
         schedule_id: scheduleId,
         seat_number: seatNum,
         action: 'unlock'
       });
       fetchSeats();
    } catch (e) {}
  };

  const handleSeatClick = async (seatNum) => {
    setErrorMsg('');
    if (selectedSeats.includes(seatNum.toString())) {
       // Unlock it
       await unlockSeat(seatNum.toString());
       setSelectedSeats(prev => prev.filter(s => s !== seatNum.toString()));
       return;
    }
    try {
      const res = await axios.post(`${API_BASE}/lock-seat`, {
        user_id: userId,
        route_id: routeId,
        schedule_id: scheduleId,
        seat_number: seatNum.toString(),
        gender,
        age,
        action: 'lock'
      });
      if (res.data.success) {
        setSelectedSeats(prev => [...prev, seatNum.toString()]);
        setTimer(300); // Reset timer to 5 mins
        fetchSeats();
      }
    } catch (e) {
      setErrorMsg(e.response?.data?.message || "Error locking seat");
    }
  };

  const handleTrainBook = async () => {
    setErrorMsg('');
    try {
      const res = await axios.post(`${API_BASE}/lock-seat`, {
        user_id: userId,
        route_id: routeId,
        schedule_id: scheduleId,
        seat_number: 'Auto',
        preference: trainPreference,
        gender,
        age,
        action: 'lock'
      });
      if (res.data.success) {
        setSelectedSeats(prev => [...prev, res.data.assigned_seat.toString()]);
        setTimer(300);
        fetchSeats();
      }
    } catch (e) {
      setErrorMsg(e.response?.data?.message || "Error generating train seat");
    }
  };

  const formatTime = (secs) => `${Math.floor(secs/60)}:${(secs%60).toString().padStart(2, '0')}`;

  if (loading) return <div>Loading seating layout...</div>;

  const seats = [];
  for (let i = 1; i <= capacity; i++) seats.push(i);

  const isBookedOrLocked = (num) => {
    return bookedSeats.find(s => s.seat_number === num.toString() && (s.status === 'Booked' || s.status === 'Completed' || (s.status === 'Locked' && !selectedSeats.includes(num.toString()))));
  };

  const renderBusGrid = () => {
    const rows = [];
    for (let i = 1; i <= capacity; i += 4) {
      rows.push(
        <React.Fragment key={i}>
          <SeatItem num={i} />
          <SeatItem num={i + 1} />
          <div className="bus-aisle-gap" />
          <SeatItem num={i + 2} />
          <SeatItem num={i + 3} />
        </React.Fragment>
      );
    }
    return rows;
  };

  const SeatItem = ({ num }) => {
    if (num > capacity) return <div />;
    const bookedObj = isBookedOrLocked(num);
    let className = "seat ";
    if (bookedObj) className += bookedObj.status === 'Locked' ? 'locked ' : 'booked ';
    if (selectedSeats.includes(num.toString())) className += 'selected ';

    return (
      <div 
        className={className} 
        onClick={() => (!bookedObj || selectedSeats.includes(num.toString())) && handleSeatClick(num)}
      >
        {num}
      </div>
    );
  };

  return (
    <div className="glass-panel" style={{ marginTop: '20px', maxWidth: '600px', margin: '20px auto' }}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.5rem'}}>
        <h2 style={{fontSize:'1.2rem'}}>Select {vehicleType === 'Bus' ? 'Seats' : 'Berth Preference'}</h2>
        {selectedSeats.length > 0 && (
          <span style={{fontSize:'1.1rem', fontWeight:800, color:'var(--primary)'}}>
            ⏱ {formatTime(timer)}
          </span>
        )}
      </div>

      {errorMsg && <div style={{ color: '#ef4444', background: '#fee2e2', padding: '10px', borderRadius: '8px', marginBottom: '15px', fontSize: '0.9rem' }}>{errorMsg}</div>}
      
      {vehicleType === 'Bus' ? (
        <div className="seat-bus-container">
          <div className="bus-dashboard">
             <span className="driver-icon">🎡</span>
          </div>
          <div className="seat-grid-bus">
            {renderBusGrid()}
          </div>
        </div>
      ) : (
        <div className="berth-v-picker">
          {[
            { id: 'Lower', icon: 'line-lower', desc: 'Preferred by Senior Citizens' },
            { id: 'Middle', icon: 'line-middle', desc: 'Secure & Balanced' },
            { id: 'Upper', icon: 'line-upper', desc: 'Privacy & View' }
          ].map(opt => (
            <div 
              key={opt.id} 
              className={`berth-option ${trainPreference === opt.id ? 'active' : ''}`}
              onClick={() => setTrainPreference(opt.id)}
            >
              <div className="berth-icon-box">
                 <div className={`berth-line ${opt.icon}`} />
              </div>
              <div style={{flex:1}}>
                 <div style={{fontWeight:700}}>{opt.id} Berth</div>
                 <div style={{fontSize:'0.75rem', color:'#64748b'}}>{opt.desc}</div>
              </div>
              {trainPreference === opt.id && <span style={{color:'var(--train-orange)'}}>✓</span>}
            </div>
          ))}
          <button className="btn" style={{background:'var(--train-orange)', marginTop:'10px'}} onClick={handleTrainBook}>
             Confirm & Lock {trainPreference} Berth
          </button>
        </div>
      )}

      <div className="seat-legend" style={{flexWrap: 'wrap'}}>
        <div className="legend-item"><div className="legend-box" style={{background: 'var(--seat-avail)', border:'1px solid #cbd5e1'}}></div> Available</div>
        <div className="legend-item"><div className="legend-box" style={{background: 'var(--seat-selected)'}}></div> Selected</div>
        <div className="legend-item"><div className="legend-box" style={{background: 'var(--seat-locked)'}}></div> Locked</div>
        <div className="legend-item"><div className="legend-box" style={{background: 'var(--seat-booked)'}}></div> Occupied</div>
      </div>

      <div style={{ marginTop: '2rem', display: 'flex', gap: '10px' }}>
        <button className="btn" style={{ background: '#f1f5f9', color: '#475569', flex: 1 }} onClick={() => {
          if (selectedSeats.length > 0) selectedSeats.forEach(s => unlockSeat(s));
          onCancel();
        }}>Go Back</button>
        {selectedSeats.length > 0 && (
          <button className="btn" style={{flex: 1.5}} onClick={() => onComplete(selectedSeats)}>
            Proceed to Payment ({selectedSeats.length} Seats)
          </button>
        )}
      </div>
    </div>
  );
}
