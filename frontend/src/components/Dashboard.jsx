import React, { useEffect, useState } from 'react';
import api from '../api';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponentFactory from 'react-plotly.js/factory';

const createPlotlyComponent = createPlotlyComponentFactory.default || createPlotlyComponentFactory;
const Plot = createPlotlyComponent(Plotly);

const Dashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await api.getDashboard();
      setData(res.data);
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) return <div className="loading">Updating Dashboard...</div>;

  return (
    <div className="dashboard-view">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <h2>Analytics Dashboard</h2>
        <button className="primary-btn" onClick={fetchData} style={{ fontSize: '0.8rem' }}>Refresh Data</button>
      </div>

      {/* ANOMALIES SECTION */}
      <div className="glass-card" style={{ marginBottom: '2rem', borderLeft: '4px solid #ef4444' }}>
        <h3 style={{ color: '#ef4444', marginBottom: '0.5rem' }}>🚨 Anomaly Alerts</h3>
        {data?.anomalies && data.anomalies.length > 0 ? (
          <ul style={{ paddingLeft: '1.2rem', margin: 0 }}>
            {data.anomalies.map((a, i) => (
              <li key={i} style={{ marginBottom: '0.5rem' }}>
                <strong>{a.transaction.date}</strong>: {a.transaction.amount} @ {a.transaction.entity} | <i>{a.reason}</i>
              </li>
            ))}
          </ul>
        ) : (
          <p style={{ color: '#10b981', margin: 0 }}>✅ All spending looks normal! No anomalies detected.</p>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '1.5rem', marginBottom: '2rem' }}>
        <div className="glass-card">
          {data?.pie_chart ? (
            <Plot
              data={data.pie_chart.data}
              layout={{
                ...data.pie_chart.layout,
                autosize: true,
                margin: { t: 40, b: 10, l: 10, r: 10 },
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: '#fff' }
              }}
              useResizeHandler={true}
              style={{ width: '100%', height: '300px' }}
            />
          ) : <p style={{ textAlign: 'center', opacity: 0.5 }}>No spending distribution data.</p>}
        </div>
        <div className="glass-card">
          {data?.bar_chart ? (
            <Plot
              data={data.bar_chart.data}
              layout={{
                ...data.bar_chart.layout,
                autosize: true,
                margin: { t: 40, b: 40, l: 40, r: 10 },
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: '#fff' }
              }}
              useResizeHandler={true}
              style={{ width: '100%', height: '300px' }}
            />
          ) : <p style={{ textAlign: 'center', opacity: 0.5 }}>No timeline data.</p>}
        </div>
      </div>

      <div className="glass-card">
        <h3 style={{ marginBottom: '1rem' }}>📜 Recent Transactions</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ textAlign: 'left', borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                <th style={{ padding: '0.75rem' }}>Date</th>
                <th style={{ padding: '0.75rem' }}>Entity</th>
                <th style={{ padding: '0.75rem' }}>Amount</th>
                <th style={{ padding: '0.75rem' }}>Type</th>
                <th style={{ padding: '0.75rem' }}>Category</th>
              </tr>
            </thead>
            <tbody>
              {data?.transactions?.map((t, i) => (
                <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                  <td style={{ padding: '0.75rem' }}>{t.date}</td>
                  <td style={{ padding: '0.75rem' }}>{t.entity}</td>
                  <td style={{ padding: '0.75rem' }}>{t.amount}</td>
                  <td style={{ padding: '0.75rem' }}>{t.type}</td>
                  <td style={{ padding: '0.75rem' }}>
                    <span style={{ 
                      background: 'rgba(99, 102, 241, 0.2)', 
                      padding: '2px 8px', 
                      borderRadius: '6px', 
                      fontSize: '0.75rem' 
                    }}>{t.category}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
