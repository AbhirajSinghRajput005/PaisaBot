import React, { useState } from 'react';
import Ingest from './components/Ingest';
import Dashboard from './components/Dashboard';
import Chat from './components/Chat';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <div className="app-container">
      <header style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>💸 Personal Finance Copilot</h1>
        <p style={{ color: 'rgba(255,255,255,0.6)', fontWeight: 500 }}>
          Next-Gen AI Financial Manager
        </p>
      </header>

      <nav style={{ display: 'flex', justifyContent: 'center', marginBottom: '2rem' }}>
        <div className="tab-nav">
          <button 
            className={`tab-btn ${activeTab === 'ingest' ? 'active' : ''}`}
            onClick={() => setActiveTab('ingest')}
          >
            📱 Ingest
          </button>
          <button 
            className={`tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            📊 Dashboard
          </button>
          <button 
            className={`tab-btn ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            💬 Copilot
          </button>
        </div>
      </nav>

      <main className="fade-in">
        {activeTab === 'ingest' && <Ingest />}
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'chat' && <Chat />}
      </main>

      <style>{`
        .app-container {
          min-height: 100vh;
        }
        .fade-in {
          animation: fadeIn 0.4s ease-out;
        }
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>
    </div>
  );
}

export default App;
