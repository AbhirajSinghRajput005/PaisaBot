import React, { useState, useRef, useEffect } from 'react';
import api from '../api';

const Chat = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMsg = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setLoading(true);

    try {
      const res = await api.chat(userMsg);
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', content: "Error: " + err.message }]);
    }
    setLoading(false);
  };

  return (
    <div className="chat-view">
      <div className="glass-card" style={{ height: '70vh', display: 'flex', flexDirection: 'column' }}>
        <div style={{ marginBottom: '1rem' }}>
          <h2>💬 Financial Copilot</h2>
          <p style={{ color: 'rgba(255,255,255,0.6)', fontSize: '0.9rem' }}>Ask anything about your stored transactions.</p>
        </div>

        <div 
          ref={scrollRef}
          style={{ 
            flex: 1, 
            overflowY: 'auto', 
            marginBottom: '1rem', 
            padding: '1rem',
            background: 'rgba(0,0,0,0.2)',
            borderRadius: '12px',
            display: 'flex',
            flexDirection: 'column',
            gap: '1rem'
          }}
        >
          {messages.length === 0 && (
            <div style={{ textAlign: 'center', marginTop: '20%', color: 'rgba(255,255,255,0.3)' }}>
              <i>Try asking: "How much did I spend in April?"</i>
            </div>
          )}
          {messages.map((m, i) => (
            <div 
              key={i} 
              style={{ 
                alignSelf: m.role === 'user' ? 'flex-end' : 'flex-start',
                maxWidth: '80%',
                padding: '0.75rem 1rem',
                borderRadius: '16px',
                background: m.role === 'user' ? 'linear-gradient(135deg, #6366f1, #4f46e5)' : 'rgba(255,255,255,0.1)',
                color: 'white',
                boxShadow: '0 4px 6px -1px rgba(0,0,0,0.1)'
              }}
            >
              <div style={{ fontSize: '0.7rem', opacity: 0.6, marginBottom: '2px' }}>{m.role === 'user' ? 'You' : 'Copilot'}</div>
              <div style={{ whiteSpace: 'pre-wrap' }}>{m.content}</div>
            </div>
          ))}
          {loading && (
            <div style={{ alignSelf: 'flex-start', background: 'rgba(255,255,255,0.05)', padding: '0.75rem 1rem', borderRadius: '16px' }}>
              <span className="dot-pulse">Thinking...</span>
            </div>
          )}
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <input 
            className="input-field" 
            placeholder="Type your question..." 
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          />
          <button className="primary-btn" onClick={handleSend} disabled={loading || !input.trim()}>Send</button>
        </div>
      </div>
      <style>{`
        .dot-pulse { font-style: italic; color: #8b5cf6; animation: pulse 1.5s infinite; }
        @keyframes pulse { 0% { opacity: 0.4; } 50% { opacity: 1; } 100% { opacity: 0.4; } }
      `}</style>
    </div>
  );
};

export default Chat;
