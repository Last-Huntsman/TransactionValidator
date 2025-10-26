export const API_CONFIG = {
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  grafanaURL: import.meta.env.VITE_GRAFANA_URL || 'http://localhost:3000',
  grafanaDashboardId: import.meta.env.VITE_GRAFANA_DASHBOARD_ID || 'your-dashboard-id',
  timeout: 10000,
};

export const ENDPOINTS = {
  dashboard: '/dashboard',
  mlAnalyze: '/transactions/ml_analyze',
  evaluateRules: '/transactions/evaluate-rules',
  submitTransaction: '/transactions/submit',
  generateReport: '/reports/on-demand',
};