import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:5001/api';

export default function PaymentFlow({ user, scheduleId, seatNumbers, onPaymentSuccess, onCancel }) {
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  
  // Base price
  const pricePerSeat = 250;
  const totalAmount = seatNumbers.length * pricePerSeat;

  const handlePay = async () => {
    setLoading(true);
    setErrorMsg('');
    try {
      // Simulate Payment Delay
      await new Promise(r => setTimeout(r, 1500));
      
      const res = await axios.post(`${API_BASE}/confirm-booking`, {
        user_id: user.user_id,
        schedule_id: scheduleId,
        seat_numbers: seatNumbers,
        amount: totalAmount,
        phone: user.phone,
        email: user.email,
        user_name: user.name
      });
      
      if (res.data.success) {
        onPaymentSuccess();
      } else {
        setErrorMsg("Failed to confirm booking.");
      }
    } catch (e) {
      setErrorMsg(e.response?.data?.error || "Payment Gateway Error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-panel" style={{ marginTop: '20px' }}>
      <h2>Payment Details</h2>
      {errorMsg && <div style={{ color: 'red', marginBottom: '10px' }}>{errorMsg}</div>}
      
      <div className="payment-card">
        <div className="payment-row">
          <span>Seats Selected</span>
          <span>{seatNumbers.join(', ')}</span>
        </div>
        <div className="payment-row">
          <span>Price per Seat</span>
          <span>RS {pricePerSeat}</span>
        </div>
        <div className="payment-row total">
          <span>Total Booking Amount</span>
          <span>RS {totalAmount}</span>
        </div>
        
        <div style={{ marginTop: '20px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <button 
            className="btn" 
            style={{ width: '100%', justifyContent: 'center' }}
            onClick={handlePay}
            disabled={loading}
          >
            {loading ? "Processing Secure Payment..." : `Pay RS ${totalAmount} via Secure Gateway`}
          </button>
          <button 
            className="btn" 
            style={{ width: '100%', justifyContent: 'center', background: '#64748b' }}
            onClick={onCancel}
            disabled={loading}
          >
            Cancel Order
          </button>
        </div>
      </div>
    </div>
  );
}
