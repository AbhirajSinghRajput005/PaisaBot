import React, { useState } from 'react';
import api from '../api';

const Ingest = () => {
  const [text, setText] = useState('');
  const [status, setStatus] = useState('');
  const [log, setLog] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleIngest = async () => {
    if (!text.trim()) return;
    setLoading(true);
    setStatus('Processing...');
    try {
      const res = await api.ingest(text);
      setStatus(res.data.status);
      setLog(res.data.log);
      setText('');
    } catch (err) {
      setStatus('Error: ' + (err.response?.data?.detail || err.message));
    }
    setLoading(false);
  };

  return (
    <div className="ingest-view">
      <div className="glass-card">
        <h2>📱 Ingest SMS Data</h2>
        <p style={{ color: 'rgba(255,255,255,0.6)', marginBottom: '1.5rem' }}>
          Paste bank/UPI SMS messages below (one per line).
        </p>
        
        <textarea
          className="input-field"
          style={{ height: '200px', marginBottom: '1rem', resize: 'vertical' }}
          placeholder="Rs.1299 deducted from yours A/c XX9999 towards Amazon..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        
        <button 
          className="primary-btn" 
          onClick={handleIngest} 
          disabled={loading || !text.trim()}
          style={{ width: '100%', marginBottom: '1.5rem' }}
        >
          {loading ? 'Processing...' : 'Process & Store'}
        </button>

        {status && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{ marginBottom: '0.5rem' }}>Status</h4>
            <div className="input-field" style={{ background: 'rgba(255,255,255,0.05)' }}>{status}</div>
          </div>
        )}

        {log.length > 0 && (
          <div>
            <h4 style={{ marginBottom: '0.5rem' }}>Processing Log</h4>
            <div className="input-field" style={{ 
              height: '150px', 
              overflowY: 'auto', 
              fontSize: '0.8rem', 
              background: 'rgba(255,255,255,0.05)',
              whiteSpace: 'pre-wrap'
            }}>
              {log.join('\n')}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Ingest;
