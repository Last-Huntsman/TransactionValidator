import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { AlertCircle, TrendingUp, DollarSign, Activity, Filter, Send, BarChart3, RefreshCw, Eye, Settings, Bell } from 'lucide-react';
import { apiService } from './services/api';
import { API_CONFIG } from './config/api';

const API_BASE_URL = API_CONFIG.baseURL;

const COLORS = ['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6'];

export default function FraudDetectionDashboard() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [notification, setNotification] = useState(null);
  const [filters, setFilters] = useState({
    startDate: '',
    endDate: '',
    minAmount: '',
    maxAmount: '',
    fraudType: '',
    location: '',
    transactionType: ''
  });

  // Transaction form state
  const [transaction, setTransaction] = useState({
    transaction_id: '',
    timestamp: new Date().toISOString(),
    sender_account: '',
    receiver_account: '',
    amount: '',
    transaction_type: 'transfer',
    merchant_category: '',
    location: '',
    device_used: 'mobile',
    time_since_last_transaction: '',
    spending_deviation_score: '',
    velocity_score: '',
    geo_anomaly_score: '',
    payment_channel: 'online',
    ip_address: '',
    device_hash: ''
  });

  const [prediction, setPrediction] = useState(null);
  const [rulesResult, setRulesResult] = useState(null);

  useEffect(() => {
    if (activeTab === 'dashboard') {
      fetchDashboardData();
    }
  }, [activeTab]);

  const showNotification = (message, type = 'success') => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 4000);
  };

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const response = await apiService.getDashboard();
      setDashboardData(response.data);
    } catch (error) {
      showNotification('Failed to fetch dashboard data', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleMLAnalyze = async () => {
    setLoading(true);
    try {
      const payload = {
        ...transaction,
        amount: parseFloat(transaction.amount),
        time_since_last_transaction: parseFloat(transaction.time_since_last_transaction) || 0,
        spending_deviation_score: parseFloat(transaction.spending_deviation_score),
        velocity_score: parseFloat(transaction.velocity_score),
        geo_anomaly_score: parseFloat(transaction.geo_anomaly_score)
      };
      const response = await apiService.analyzeMl(payload);
      setPrediction(response.data);
      showNotification('ML Analysis completed');
    } catch (error) {
      showNotification('ML Analysis failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleRulesEvaluate = async () => {
    setLoading(true);
    try {
      const payload = {
        ...transaction,
        amount: parseFloat(transaction.amount),
        time_since_last_transaction: parseFloat(transaction.time_since_last_transaction) || 0,
        spending_deviation_score: parseFloat(transaction.spending_deviation_score),
        velocity_score: parseFloat(transaction.velocity_score),
        geo_anomaly_score: parseFloat(transaction.geo_anomaly_score)
      };
      const response = await apiService.evaluateRules(payload);
      setRulesResult(response.data);
      showNotification('Rules evaluation completed');
    } catch (error) {
      showNotification('Rules evaluation failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitFullCycle = async () => {
    setLoading(true);
    try {
      const payload = {
        ...transaction,
        amount: parseFloat(transaction.amount),
        time_since_last_transaction: parseFloat(transaction.time_since_last_transaction) || 0,
        spending_deviation_score: parseFloat(transaction.spending_deviation_score),
        velocity_score: parseFloat(transaction.velocity_score),
        geo_anomaly_score: parseFloat(transaction.geo_anomaly_score)
      };
      const response = await apiService.submitTransaction(payload);
      showNotification(response.data.message);
    } catch (error) {
      showNotification('Transaction submission failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateReport = async () => {
    setLoading(true);
    try {
      const response = await apiService.generateReport();
      showNotification(response.data.message);
    } catch (error) {
      showNotification('Report generation failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const getChartData = () => {
    if (!dashboardData?.transactions) return [];
    
    const grouped = dashboardData.transactions.reduce((acc, tx) => {
      const date = new Date(tx.timestamp).toLocaleDateString();
      if (!acc[date]) acc[date] = { date, count: 0, amount: 0 };
      acc[date].count += 1;
      acc[date].amount += tx.amount || 0;
      return acc;
    }, {});

    return Object.values(grouped).slice(0, 7);
  };

  const getFraudTypeData = () => {
    if (!dashboardData?.transactions) return [];
    
    const grouped = dashboardData.transactions.reduce((acc, tx) => {
      const type = tx.fraud_type || 'Unknown';
      if (!acc[type]) acc[type] = { name: type, value: 0 };
      acc[type].value += 1;
      return acc;
    }, {});

    return Object.values(grouped);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Notification */}
      {notification && (
        <div className={`fixed top-4 right-4 z-50 px-6 py-3 rounded-lg shadow-lg ${
          notification.type === 'error' ? 'bg-red-500' : 'bg-green-500'
        } text-white animate-slide-in`}>
          {notification.message}
        </div>
      )}

      {/* Header */}
      <header className="bg-black/20 backdrop-blur-md border-b border-white/10">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-purple-600 rounded-lg">
                <AlertCircle className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">Fraud Detection System</h1>
                <p className="text-sm text-purple-300">Real-time Transaction Analysis</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <button className="p-2 hover:bg-white/10 rounded-lg transition">
                <Bell className="w-5 h-5 text-white" />
              </button>
              <button className="p-2 hover:bg-white/10 rounded-lg transition">
                <Settings className="w-5 h-5 text-white" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-black/10 backdrop-blur-md border-b border-white/10">
        <div className="container mx-auto px-6">
          <div className="flex space-x-1">
            {['dashboard', 'analyze', 'monitoring', 'filters'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-3 font-medium transition ${
                  activeTab === tab
                    ? 'text-white border-b-2 border-purple-500'
                    : 'text-purple-300 hover:text-white'
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
              </button>
            ))}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {activeTab === 'dashboard' && (
          <div className="space-y-6">
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-purple-300 text-sm">Recent Fraud Count</p>
                    <p className="text-3xl font-bold text-white mt-2">
                      {dashboardData?.stats?.recent_fraud_count || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-red-500/20 rounded-lg">
                    <AlertCircle className="w-8 h-8 text-red-400" />
                  </div>
                </div>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-purple-300 text-sm">Total Fraud Amount</p>
                    <p className="text-3xl font-bold text-white mt-2">
                      ${dashboardData?.stats?.total_fraud_amount_recent?.toLocaleString() || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-yellow-500/20 rounded-lg">
                    <DollarSign className="w-8 h-8 text-yellow-400" />
                  </div>
                </div>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-purple-300 text-sm">System Status</p>
                    <p className="text-xl font-bold text-green-400 mt-2">Operational</p>
                  </div>
                  <div className="p-3 bg-green-500/20 rounded-lg">
                    <Activity className="w-8 h-8 text-green-400" />
                  </div>
                </div>
              </div>
            </div>

            {/* Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-white">Fraud Trend</h3>
                  <button onClick={fetchDashboardData} className="p-2 hover:bg-white/10 rounded-lg transition">
                    <RefreshCw className="w-4 h-4 text-purple-300" />
                  </button>
                </div>
                <ResponsiveContainer width="100%" height={250}>
                  <LineChart data={getChartData()}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                    <XAxis dataKey="date" stroke="#a78bfa" />
                    <YAxis stroke="#a78bfa" />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#1e1b4b', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '8px' }}
                      labelStyle={{ color: '#a78bfa' }}
                    />
                    <Legend />
                    <Line type="monotone" dataKey="count" stroke="#ef4444" strokeWidth={2} name="Fraud Cases" />
                  </LineChart>
                </ResponsiveContainer>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <h3 className="text-lg font-semibold text-white mb-4">Fraud Types Distribution</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={getFraudTypeData()}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={(entry) => entry.name}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {getFraudTypeData().map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#1e1b4b', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '8px' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Recent Transactions */}
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <h3 className="text-lg font-semibold text-white mb-4">Recent Fraud Transactions</h3>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-white/20">
                      <th className="text-left py-3 px-4 text-purple-300 font-medium">ID</th>
                      <th className="text-left py-3 px-4 text-purple-300 font-medium">Timestamp</th>
                      <th className="text-left py-3 px-4 text-purple-300 font-medium">Amount</th>
                      <th className="text-left py-3 px-4 text-purple-300 font-medium">Type</th>
                      <th className="text-left py-3 px-4 text-purple-300 font-medium">Location</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dashboardData?.transactions?.slice(0, 5).map((tx, idx) => (
                      <tr key={idx} className="border-b border-white/10 hover:bg-white/5 transition">
                        <td className="py-3 px-4 text-white">{tx.transaction_id}</td>
                        <td className="py-3 px-4 text-white">{new Date(tx.timestamp).toLocaleString()}</td>
                        <td className="py-3 px-4 text-white">${tx.amount?.toFixed(2)}</td>
                        <td className="py-3 px-4">
                          <span className="px-2 py-1 bg-red-500/20 text-red-400 rounded text-sm">
                            {tx.fraud_type || 'Unknown'}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-white">{tx.location}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Quick Actions */}
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <h3 className="text-lg font-semibold text-white mb-4">Quick Actions</h3>
              <button
                onClick={handleGenerateReport}
                disabled={loading}
                className="px-6 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition disabled:opacity-50"
              >
                {loading ? 'Processing...' : 'Generate Report'}
              </button>
            </div>
          </div>
        )}

        {activeTab === 'analyze' && (
          <div className="space-y-6">
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <h3 className="text-xl font-semibold text-white mb-6">Transaction Analysis</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-purple-300 text-sm mb-2">Transaction ID</label>
                  <input
                    type="text"
                    value={transaction.transaction_id}
                    onChange={(e) => setTransaction({...transaction, transaction_id: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="TXN-001"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Amount</label>
                  <input
                    type="number"
                    value={transaction.amount}
                    onChange={(e) => setTransaction({...transaction, amount: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="1000.00"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Sender Account</label>
                  <input
                    type="text"
                    value={transaction.sender_account}
                    onChange={(e) => setTransaction({...transaction, sender_account: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="ACC-123456"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Receiver Account</label>
                  <input
                    type="text"
                    value={transaction.receiver_account}
                    onChange={(e) => setTransaction({...transaction, receiver_account: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="ACC-789012"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Location</label>
                  <input
                    type="text"
                    value={transaction.location}
                    onChange={(e) => setTransaction({...transaction, location: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="New York, USA"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Transaction Type</label>
                  <select
                    value={transaction.transaction_type}
                    onChange={(e) => setTransaction({...transaction, transaction_type: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                  >
                    <option value="transfer">Transfer</option>
                    <option value="purchase">Purchase</option>
                    <option value="withdrawal">Withdrawal</option>
                  </select>
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">IP Address</label>
                  <input
                    type="text"
                    value={transaction.ip_address}
                    onChange={(e) => setTransaction({...transaction, ip_address: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="192.168.1.1"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Device Hash</label>
                  <input
                    type="text"
                    value={transaction.device_hash}
                    onChange={(e) => setTransaction({...transaction, device_hash: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="abc123xyz"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Spending Deviation Score</label>
                  <input
                    type="number"
                    step="0.01"
                    value={transaction.spending_deviation_score}
                    onChange={(e) => setTransaction({...transaction, spending_deviation_score: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="0.75"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Velocity Score</label>
                  <input
                    type="number"
                    step="0.01"
                    value={transaction.velocity_score}
                    onChange={(e) => setTransaction({...transaction, velocity_score: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="0.85"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Geo Anomaly Score</label>
                  <input
                    type="number"
                    step="0.01"
                    value={transaction.geo_anomaly_score}
                    onChange={(e) => setTransaction({...transaction, geo_anomaly_score: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="0.65"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Time Since Last Transaction (sec)</label>
                  <input
                    type="number"
                    value={transaction.time_since_last_transaction}
                    onChange={(e) => setTransaction({...transaction, time_since_last_transaction: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="300"
                  />
                </div>
              </div>

              <div className="flex space-x-4 mt-6">
                <button
                  onClick={handleMLAnalyze}
                  disabled={loading}
                  className="flex-1 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition disabled:opacity-50 flex items-center justify-center space-x-2"
                >
                  <TrendingUp className="w-5 h-5" />
                  <span>ML Analysis</span>
                </button>

                <button
                  onClick={handleRulesEvaluate}
                  disabled={loading}
                  className="flex-1 px-6 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition disabled:opacity-50 flex items-center justify-center space-x-2"
                >
                  <Filter className="w-5 h-5" />
                  <span>Rules Check</span>
                </button>

                <button
                  onClick={handleSubmitFullCycle}
                  disabled={loading}
                  className="flex-1 px-6 py-3 bg-green-600 hover:bg-green-700 text-white rounded-lg transition disabled:opacity-50 flex items-center justify-center space-x-2"
                >
                  <Send className="w-5 h-5" />
                  <span>Full Cycle</span>
                </button>
              </div>
            </div>

            {/* Results */}
            {prediction && (
              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <h3 className="text-lg font-semibold text-white mb-4">ML Prediction Result</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-white/5 rounded-lg p-4">
                    <p className="text-purple-300 text-sm">Fraud Probability</p>
                    <p className="text-2xl font-bold text-white mt-2">
                      {(prediction.fraud_probability * 100).toFixed(2)}%
                    </p>
                  </div>
                  <div className="bg-white/5 rounded-lg p-4">
                    <p className="text-purple-300 text-sm">Prediction</p>
                    <p className={`text-2xl font-bold mt-2 ${prediction.predicted_fraud ? 'text-red-400' : 'text-green-400'}`}>
                      {prediction.predicted_fraud ? 'FRAUD' : 'LEGITIMATE'}
                    </p>
                  </div>
                  <div className="bg-white/5 rounded-lg p-4">
                    <p className="text-purple-300 text-sm">Model Version</p>
                    <p className="text-2xl font-bold text-white mt-2">{prediction.model_version}</p>
                  </div>
                </div>
              </div>
            )}

            {rulesResult && (
              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <h3 className="text-lg font-semibold text-white mb-4">Rules Engine Result</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-white/5 rounded-lg p-4">
                    <p className="text-purple-300 text-sm">Status</p>
                    <p className={`text-xl font-bold mt-2 ${rulesResult.success ? 'text-green-400' : 'text-red-400'}`}>
                      {rulesResult.success ? 'PASSED' : 'FAILED'}
                    </p>
                  </div>
                  <div className="bg-white/5 rounded-lg p-4">
                    <p className="text-purple-300 text-sm">Service</p>
                    <p className="text-xl font-bold text-white mt-2">{rulesResult.nameService}</p>
                  </div>
                  <div className="col-span-2 bg-white/5 rounded-lg p-4">
                    <p className="text-purple-300 text-sm">Description</p>
                    <p className="text-white mt-2">{rulesResult.description}</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'monitoring' && (
          <div className="space-y-6">
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-semibold text-white">Grafana Monitoring</h3>
                <BarChart3 className="w-6 h-6 text-purple-400" />
              </div>
              <div className="aspect-video bg-black/20 rounded-lg overflow-hidden">
                <iframe
                  src={`${API_CONFIG.grafanaURL}/d/${API_CONFIG.grafanaDashboardId}`}
                  width="100%"
                  height="100%"
                  frameBorder="0"
                  title="Grafana Dashboard"
                  className="w-full h-full"
                />
              </div>
              <p className="text-purple-300 text-sm mt-4">
                Configure your Grafana dashboard URL in .env file. Current: {API_CONFIG.grafanaURL}
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Service Health</h4>
                <div className="space-y-3">
                  {['Ingestion Service', 'ML Service', 'Rules Engine', 'Reporting Service', 'Elasticsearch'].map((service, idx) => (
                    <div key={idx} className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                      <span className="text-white">{service}</span>
                      <span className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                        <span className="text-green-400 text-sm">Online</span>
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Performance Metrics</h4>
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-purple-300">CPU Usage</span>
                      <span className="text-white">45%</span>
                    </div>
                    <div className="w-full bg-white/10 rounded-full h-2">
                      <div className="bg-blue-500 h-2 rounded-full" style={{width: '45%'}}></div>
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-purple-300">Memory Usage</span>
                      <span className="text-white">62%</span>
                    </div>
                    <div className="w-full bg-white/10 rounded-full h-2">
                      <div className="bg-yellow-500 h-2 rounded-full" style={{width: '62%'}}></div>
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-purple-300">API Latency</span>
                      <span className="text-white">120ms</span>
                    </div>
                    <div className="w-full bg-white/10 rounded-full h-2">
                      <div className="bg-green-500 h-2 rounded-full" style={{width: '30%'}}></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'filters' && (
          <div className="space-y-6">
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <h3 className="text-xl font-semibold text-white mb-6">Advanced Elasticsearch Filters</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <div>
                  <label className="block text-purple-300 text-sm mb-2">Start Date</label>
                  <input
                    type="datetime-local"
                    value={filters.startDate}
                    onChange={(e) => setFilters({...filters, startDate: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">End Date</label>
                  <input
                    type="datetime-local"
                    value={filters.endDate}
                    onChange={(e) => setFilters({...filters, endDate: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Min Amount</label>
                  <input
                    type="number"
                    value={filters.minAmount}
                    onChange={(e) => setFilters({...filters, minAmount: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="0"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Max Amount</label>
                  <input
                    type="number"
                    value={filters.maxAmount}
                    onChange={(e) => setFilters({...filters, maxAmount: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="100000"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Fraud Type</label>
                  <select
                    value={filters.fraudType}
                    onChange={(e) => setFilters({...filters, fraudType: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                  >
                    <option value="">All Types</option>
                    <option value="card_fraud">Card Fraud</option>
                    <option value="identity_theft">Identity Theft</option>
                    <option value="account_takeover">Account Takeover</option>
                    <option value="phishing">Phishing</option>
                    <option value="money_laundering">Money Laundering</option>
                  </select>
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Location</label>
                  <input
                    type="text"
                    value={filters.location}
                    onChange={(e) => setFilters({...filters, location: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                    placeholder="Enter location"
                  />
                </div>

                <div>
                  <label className="block text-purple-300 text-sm mb-2">Transaction Type</label>
                  <select
                    value={filters.transactionType}
                    onChange={(e) => setFilters({...filters, transactionType: e.target.value})}
                    className="w-full bg-white/5 border border-white/20 rounded-lg px-4 py-2 text-white"
                  >
                    <option value="">All Types</option>
                    <option value="transfer">Transfer</option>
                    <option value="purchase">Purchase</option>
                    <option value="withdrawal">Withdrawal</option>
                    <option value="deposit">Deposit</option>
                  </select>
                </div>
              </div>

              <div className="flex space-x-4 mt-6">
                <button
                  onClick={() => {
                    console.log('Applying filters:', filters);
                    showNotification('Filters applied successfully');
                  }}
                  className="px-6 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition flex items-center space-x-2"
                >
                  <Filter className="w-5 h-5" />
                  <span>Apply Filters</span>
                </button>

                <button
                  onClick={() => {
                    setFilters({
                      startDate: '',
                      endDate: '',
                      minAmount: '',
                      maxAmount: '',
                      fraudType: '',
                      location: '',
                      transactionType: ''
                    });
                    showNotification('Filters cleared');
                  }}
                  className="px-6 py-3 bg-white/10 hover:bg-white/20 text-white rounded-lg transition"
                >
                  Clear Filters
                </button>
              </div>
            </div>

            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <h3 className="text-lg font-semibold text-white mb-4">Elasticsearch Query Builder</h3>
              <div className="bg-black/30 rounded-lg p-4 font-mono text-sm text-green-400 overflow-x-auto">
                <pre>{JSON.stringify({
                  query: {
                    bool: {
                      must: [
                        filters.fraudType && { match: { fraud_type: filters.fraudType } },
                        filters.location && { match: { location: filters.location } },
                        filters.transactionType && { match: { transaction_type: filters.transactionType } }
                      ].filter(Boolean),
                      filter: [
                        (filters.minAmount || filters.maxAmount) && {
                          range: {
                            amount: {
                              ...(filters.minAmount && { gte: parseFloat(filters.minAmount) }),
                              ...(filters.maxAmount && { lte: parseFloat(filters.maxAmount) })
                            }
                          }
                        },
                        (filters.startDate || filters.endDate) && {
                          range: {
                            timestamp: {
                              ...(filters.startDate && { gte: filters.startDate }),
                              ...(filters.endDate && { lte: filters.endDate })
                            }
                          }
                        }
                      ].filter(Boolean)
                    }
                  },
                  sort: [{ timestamp: { order: "desc" } }]
                }, null, 2)}</pre>
              </div>
            </div>

            <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
              <h3 className="text-lg font-semibold text-white mb-4">Saved Filter Presets</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <button 
                  onClick={() => {
                    setFilters({...filters, fraudType: 'card_fraud', minAmount: '1000'});
                    showNotification('High-value card fraud preset applied');
                  }}
                  className="p-4 bg-white/5 hover:bg-white/10 rounded-lg border border-white/20 transition text-left"
                >
                  <p className="text-white font-medium">High-Value Card Fraud</p>
                  <p className="text-purple-300 text-sm mt-1">Amount &gt; $1000, Card Fraud</p>
                </button>

                <button 
                  onClick={() => {
                    const today = new Date();
                    const yesterday = new Date(today);
                    yesterday.setDate(yesterday.getDate() - 1);
                    setFilters({
                      ...filters, 
                      startDate: yesterday.toISOString().slice(0, 16),
                      endDate: today.toISOString().slice(0, 16)
                    });
                    showNotification('Last 24 hours preset applied');
                  }}
                  className="p-4 bg-white/5 hover:bg-white/10 rounded-lg border border-white/20 transition text-left"
                >
                  <p className="text-white font-medium">Last 24 Hours</p>
                  <p className="text-purple-300 text-sm mt-1">Recent transactions only</p>
                </button>

                <button 
                  onClick={() => {
                    setFilters({...filters, fraudType: 'identity_theft', location: 'International'});
                    showNotification('International identity theft preset applied');
                  }}
                  className="p-4 bg-white/5 hover:bg-white/10 rounded-lg border border-white/20 transition text-left"
                >
                  <p className="text-white font-medium">International Identity Theft</p>
                  <p className="text-purple-300 text-sm mt-1">Cross-border suspicious activity</p>
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-black/20 backdrop-blur-md border-t border-white/10 mt-12">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between text-sm text-purple-300">
            <p>© 2025 Fraud Detection System. All rights reserved.</p>
            <p>Last updated: {new Date().toLocaleString()}</p>
          </div>
        </div>
      </footer>

      <style jsx>{`
        @keyframes slide-in {
          from {
            transform: translateX(100%);
            opacity: 0;
          }
          to {
            transform: translateX(0);
            opacity: 1;
          }
        }
        .animate-slide-in {
          animation: slide-in 0.3s ease-out;
        }
      `}</style>
    </div>
  );
}