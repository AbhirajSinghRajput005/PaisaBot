import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

const api = {
  ingest: (rawText) => axios.post(`${API_URL}/ingest`, { raw_text: rawText }),
  chat: (message) => axios.post(`${API_URL}/chat`, { message }),
  getDashboard: () => axios.get(`${API_URL}/dashboard`),
};

export default api;
