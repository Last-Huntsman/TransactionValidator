import axios from 'axios';
import { API_CONFIG, ENDPOINTS } from '../config/api';

const api = axios.create({
  baseURL: API_CONFIG.baseURL,
  timeout: API_CONFIG.timeout,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`Making request to: ${config.url}`);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export const apiService = {
  // Dashboard
  getDashboard: () => api.get(ENDPOINTS.dashboard),

  // Transaction Analysis
  analyzeMl: (transaction) => api.post(ENDPOINTS.mlAnalyze, transaction),
  
  evaluateRules: (transaction) => api.post(ENDPOINTS.evaluateRules, transaction),
  
  submitTransaction: (transaction) => api.post(ENDPOINTS.submitTransaction, transaction),

  // Reports
  generateReport: () => api.post(ENDPOINTS.generateReport),
};

export default api;