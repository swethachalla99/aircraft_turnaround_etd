import { useState, useEffect } from 'react';
import { 
  LayoutDashboard, 
  PlaneTakeoff, 
  BrainCircuit, 
  Building2, 
  History, 
  AlertTriangle, 
  Clock, 
  TrendingUp, 
  Heart,
  Search,
  Users
} from 'lucide-react';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer, 
  PieChart, 
  Pie, 
  Cell,
  Legend,
  AreaChart,
  Area
} from 'recharts';

// API Configurations
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Type Interfaces
interface FlightRecord {
  flight_id: string;
  flight_date: string;
  tail_number: string;
  airline: string;
  origin_airport: string;
  destination_airport: string;
  inbound_arrival_scheduled: string;
  inbound_arrival_actual: string;
  next_departure_scheduled: string;
  aircraft_type: string;
  gate_id: string;
  airport_congestion_score: number;
  scheduled_turnaround_minutes: number;
  passenger_count: number;
  baggage_volume: number;
  cleaning_required: string;
  catering_required: string;
  maintenance_required: string;
  crew_available_time: string;
  crew_leg_count_today: number;
  crew_duty_minutes_used: number;
  weather_delay_minutes: number;
  late_aircraft_delay_minutes: number;
  previous_tail_avg_turnaround_minutes: number;
  previous_tail_delay_rate: number;
}

interface PredictionResult {
  flight_id: string;
  tail_number: string;
  origin_airport: string;
  destination_airport: string;
  inbound_arrival_actual: string;
  next_departure_scheduled: string;
  predicted_ATT: number;
  predicted_ETD: string;
  departure_delay_minutes: number;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH';
}

interface AirportMetric {
  origin_airport: string;
  average_congestion_score: number;
  average_delay_minutes: number;
  flight_count: number;
}

interface TailMetric {
  tail_number: string;
  previous_tail_avg_turnaround_minutes: number;
  previous_tail_delay_rate: number;
  predicted_delay_minutes_avg: number;
  flight_count: number;
}

interface CrewMetric {
  high_risk_count: number;
  total_crews: number;
  airline_risk: Array<{
    airline: string;
    total_flights: number;
    high_risk_flights: number;
    avg_duty_minutes: number;
  }>;
}

function App() {
  // Navigation State
  const [activeTab, setActiveTab] = useState<'dashboard' | 'flights' | 'predictions' | 'airports' | 'tails'>('dashboard');
  
  // Data States
  const [flights, setFlights] = useState<FlightRecord[]>([]);
  const [predictions, setPredictions] = useState<PredictionResult[]>([]);
  const [airports, setAirports] = useState<AirportMetric[]>([]);
  const [tails, setTails] = useState<TailMetric[]>([]);
  const [crew, setCrew] = useState<CrewMetric | null>(null);
  
  // Loading & Error States
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Filtering States
  const [searchQuery, setSearchQuery] = useState('');
  const [airlineFilter, setAirlineFilter] = useState('');
  const [airportFilter, setAirportFilter] = useState('');

  // Fetch API Data
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Fetch health status first
        const healthRes = await fetch(`${API_BASE}/api/health`);
        const health = await healthRes.json();
        if (health.status !== 'healthy') {
          throw new Error('API reported unhealthy status: ' + (health.errors?.[0] || 'Unknown error'));
        }

        // Parallel requests
        const [flightsRes, predictionsRes, airportsRes, tailsRes, crewRes] = await Promise.all([
          fetch(`${API_BASE}/api/flights`),
          fetch(`${API_BASE}/api/predictions`),
          fetch(`${API_BASE}/api/analytics/airports`),
          fetch(`${API_BASE}/api/analytics/tails`),
          fetch(`${API_BASE}/api/analytics/crew`)
        ]);

        if (!flightsRes.ok || !predictionsRes.ok || !airportsRes.ok || !tailsRes.ok || !crewRes.ok) {
          throw new Error('One or more backend API calls failed');
        }

        const flightsData = await flightsRes.json();
        const predictionsData = await predictionsRes.json();
        const airportsData = await airportsRes.json();
        const tailsData = await tailsRes.json();
        const crewData = await crewRes.json();

        setFlights(flightsData);
        setPredictions(predictionsData);
        setAirports(airportsData);
        setTails(tailsData);
        setCrew(crewData);
        
      } catch (err: any) {
        console.error('Fetch error:', err);
        setError(err.message || 'Failed to connect to the backend server. Make sure it is running at ' + API_BASE);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // Filtered Flights and Predictions
  const filteredFlights = flights.filter(f => {
    const matchesSearch = f.flight_id.toLowerCase().includes(searchQuery.toLowerCase()) || 
                          f.tail_number.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesAirline = airlineFilter ? f.airline === airlineFilter : true;
    const matchesAirport = airportFilter ? f.origin_airport === airportFilter : true;
    return matchesSearch && matchesAirline && matchesAirport;
  });

  const filteredPredictions = predictions.filter(p => {
    const matchesSearch = p.flight_id.toLowerCase().includes(searchQuery.toLowerCase()) || 
                          p.tail_number.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesAirport = airportFilter ? p.origin_airport === airportFilter : true;
    return matchesSearch && matchesAirport;
  });

  // Unique airlines and airports list for dropdowns
  const uniqueAirlines = Array.from(new Set(flights.map(f => f.airline)));
  const uniqueAirports = Array.from(new Set(flights.map(f => f.origin_airport)));

  // Analytics helper calculations
  const totalFlights = predictions.length;
  const highRiskFlights = predictions.filter(p => p.risk_level === 'HIGH').length;
  const totalDelayMinutes = predictions.reduce((sum, p) => sum + p.departure_delay_minutes, 0);
  const avgDelay = totalFlights > 0 ? (totalDelayMinutes / totalFlights).toFixed(1) : '0';

  // Pie chart data
  const riskCounts = predictions.reduce((acc, curr) => {
    acc[curr.risk_level] = (acc[curr.risk_level] || 0) + 1;
    return acc;
  }, { LOW: 0, MEDIUM: 0, HIGH: 0 } as Record<string, number>);

  const riskPieData = [
    { name: 'Low Risk', value: riskCounts.LOW, color: '#10b981' },
    { name: 'Medium Risk', value: riskCounts.MEDIUM, color: '#f59e0b' },
    { name: 'High Risk', value: riskCounts.HIGH, color: '#ef4444' }
  ].filter(d => d.value > 0);

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <aside className="sidebar">
        <div className="logo-section">
          <div className="logo-icon">
            <PlaneTakeoff size={22} color="#fff" />
          </div>
          <span className="logo-text">Turnaround ETD</span>
        </div>

        <nav className="nav-links">
          <div 
            className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <LayoutDashboard size={20} />
            Dashboard
          </div>
          <div 
            className={`nav-item ${activeTab === 'flights' ? 'active' : ''}`}
            onClick={() => setActiveTab('flights')}
          >
            <PlaneTakeoff size={20} />
            Flights Database
          </div>
          <div 
            className={`nav-item ${activeTab === 'predictions' ? 'active' : ''}`}
            onClick={() => setActiveTab('predictions')}
          >
            <BrainCircuit size={20} />
            Prediction Engine
          </div>
          <div 
            className={`nav-item ${activeTab === 'airports' ? 'active' : ''}`}
            onClick={() => setActiveTab('airports')}
          >
            <Building2 size={20} />
            Airport Congestion
          </div>
          <div 
            className={`nav-item ${activeTab === 'tails' ? 'active' : ''}`}
            onClick={() => setActiveTab('tails')}
          >
            <History size={20} />
            Tail History
          </div>
        </nav>

        <div className="sidebar-footer">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Heart size={14} color={error ? '#ef4444' : '#10b981'} />
            <span>API: {error ? 'Offline' : 'Online'}</span>
          </div>
          <span>v1.0.0 &bull; Rule-based</span>
        </div>
      </aside>

      {/* Main Content Pane */}
      <main className="main-content">
        {error && (
          <div className="error-banner">
            <AlertTriangle size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
            {error}
          </div>
        )}

        {loading ? (
          <div className="loader-wrapper">
            <div className="spinner"></div>
            <div className="loader-text">Analyzing airport operational pipelines...</div>
          </div>
        ) : (
          <>
            {/* 1. DASHBOARD VIEW */}
            {activeTab === 'dashboard' && (
              <div>
                <header className="page-header">
                  <h1 className="page-title">Operations Control Dashboard</h1>
                  <p className="page-description">Real-time aircraft turnaround forecasting and delay prediction models.</p>
                </header>

                {/* Dashboard KPI cards */}
                <div className="metrics-grid">
                  <div className="card metric-card">
                    <div className="metric-info">
                      <span className="metric-label">Total Monitored Flights</span>
                      <span className="metric-value">{totalFlights}</span>
                      <span className="metric-subtext">Active operational turnaround pipeline</span>
                    </div>
                    <div className="metric-icon-wrapper primary">
                      <PlaneTakeoff size={24} />
                    </div>
                  </div>

                  <div className="card metric-card">
                    <div className="metric-info">
                      <span className="metric-label">Average Predicted Delay</span>
                      <span className="metric-value">{avgDelay} min</span>
                      <span className="metric-subtext">Across all active arrivals</span>
                    </div>
                    <div className="metric-icon-wrapper warning">
                      <Clock size={24} />
                    </div>
                  </div>

                  <div className="card metric-card">
                    <div className="metric-info">
                      <span className="metric-label">High Risk Disruptions</span>
                      <span className="metric-value">{highRiskFlights}</span>
                      <span className="metric-subtext">ETD delayed by &gt; 20 minutes</span>
                    </div>
                    <div className="metric-icon-wrapper danger">
                      <AlertTriangle size={24} />
                    </div>
                  </div>

                  <div className="card metric-card">
                    <div className="metric-info">
                      <span className="metric-label">High Risk Crew Schedule</span>
                      <span className="metric-value">{crew?.high_risk_count || 0}</span>
                      <span className="metric-subtext">Crews under duty time pressures</span>
                    </div>
                    <div className="metric-icon-wrapper success">
                      <Users size={24} />
                    </div>
                  </div>
                </div>

                {/* Dashboard Charts */}
                <div className="charts-grid">
                  {/* Chart 1: Predicted Delays by Flight */}
                  <div className="card">
                    <div className="chart-header">
                      <h3 className="chart-title">Predicted Departure Delay Minutes</h3>
                      <TrendingUp size={16} color="#6366f1" />
                    </div>
                    <div style={{ width: '100%', height: 300 }}>
                      <ResponsiveContainer>
                        <AreaChart
                          data={predictions}
                          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                        >
                          <defs>
                            <linearGradient id="colorDelay" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4}/>
                              <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="flight_id" stroke="#94a3b8" />
                          <YAxis stroke="#94a3b8" />
                          <Tooltip 
                            contentStyle={{ background: '#1e293b', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                          />
                          <Area type="monotone" dataKey="departure_delay_minutes" stroke="#6366f1" strokeWidth={2} fillOpacity={1} fill="url(#colorDelay)" name="Delay (min)" />
                        </AreaChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  {/* Chart 2: Turnaround Risk Breakdown */}
                  <div className="card">
                    <div className="chart-header">
                      <h3 className="chart-title">Turnaround Disruption Risk Profile</h3>
                    </div>
                    <div style={{ width: '100%', height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                      {riskPieData.length > 0 ? (
                        <ResponsiveContainer>
                          <PieChart>
                            <Pie
                              data={riskPieData}
                              cx="50%"
                              cy="50%"
                              innerRadius={60}
                              outerRadius={90}
                              paddingAngle={5}
                              dataKey="value"
                            >
                              {riskPieData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                            <Tooltip 
                              contentStyle={{ background: '#1e293b', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                            />
                            <Legend verticalAlign="bottom" height={36} />
                          </PieChart>
                        </ResponsiveContainer>
                      ) : (
                        <div style={{ color: '#94a3b8' }}>No data available</div>
                      )}
                    </div>
                  </div>
                </div>

                {/* Quick List: Disruptive Predictions */}
                <div className="card">
                  <div className="chart-header">
                    <h3 className="chart-title">Action Required: Predicted Departures Delayed &gt; 15 mins</h3>
                  </div>
                  <div className="table-container">
                    <table className="premium-table">
                      <thead>
                        <tr>
                          <th>Flight</th>
                          <th>Tail Number</th>
                          <th>Airport</th>
                          <th>Actual Arrival</th>
                          <th>Scheduled Dep</th>
                          <th>Predicted ATT</th>
                          <th>Predicted ETD</th>
                          <th>Delay</th>
                          <th>Risk</th>
                        </tr>
                      </thead>
                      <tbody>
                        {predictions.filter(p => p.departure_delay_minutes > 15).map(p => (
                          <tr key={p.flight_id}>
                            <td style={{ fontWeight: 'bold', color: '#fff' }}>{p.flight_id}</td>
                            <td>{p.tail_number}</td>
                            <td>{p.origin_airport}</td>
                            <td>{p.inbound_arrival_actual}</td>
                            <td>{p.next_departure_scheduled}</td>
                            <td>{p.predicted_ATT} min</td>
                            <td style={{ color: '#fbbf24' }}>{p.predicted_ETD}</td>
                            <td style={{ color: '#f87171', fontWeight: 'bold' }}>{p.departure_delay_minutes} min</td>
                            <td>
                              <span className={`badge ${p.risk_level.toLowerCase()}`}>{p.risk_level}</span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}

            {/* 2. FLIGHTS DATABASE VIEW */}
            {activeTab === 'flights' && (
              <div>
                <header className="page-header">
                  <h1 className="page-title">Flight Ground Schedule Database</h1>
                  <p className="page-description">Raw records parsed from turnaround sample logs, containing telemetry, servicing requirements, and history.</p>
                </header>

                {/* Filter and Search Bar */}
                <div className="filter-bar">
                  <div style={{ position: 'relative', display: 'flex', alignItems: 'center' }}>
                    <Search size={16} color="#64748b" style={{ position: 'absolute', left: '14px' }} />
                    <input 
                      type="text" 
                      placeholder="Search flight or tail..." 
                      className="search-input"
                      style={{ paddingLeft: '40px' }}
                      value={searchQuery}
                      onChange={e => setSearchQuery(e.target.value)}
                    />
                  </div>

                  <select 
                    className="select-input"
                    value={airlineFilter}
                    onChange={e => setAirlineFilter(e.target.value)}
                  >
                    <option value="">All Airlines</option>
                    {uniqueAirlines.map(a => <option key={a} value={a}>{a}</option>)}
                  </select>

                  <select 
                    className="select-input"
                    value={airportFilter}
                    onChange={e => setAirportFilter(e.target.value)}
                  >
                    <option value="">All Airports</option>
                    {uniqueAirports.map(a => <option key={a} value={a}>{a}</option>)}
                  </select>
                </div>

                <div className="table-container">
                  <table className="premium-table">
                    <thead>
                      <tr>
                        <th>Flight ID</th>
                        <th>Tail</th>
                        <th>Carrier</th>
                        <th>Route</th>
                        <th>Gate</th>
                        <th>Sch. Turnaround</th>
                        <th>Pax</th>
                        <th>Baggage</th>
                        <th>Cleaning</th>
                        <th>Catering</th>
                        <th>Maint</th>
                        <th>Crew Available</th>
                        <th>Weather Delay</th>
                        <th>Late Arrival</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredFlights.length > 0 ? (
                        filteredFlights.map(f => (
                          <tr key={f.flight_id}>
                            <td style={{ fontWeight: 'bold', color: '#fff' }}>{f.flight_id}</td>
                            <td>{f.tail_number}</td>
                            <td>{f.airline}</td>
                            <td>{f.origin_airport} &rarr; {f.destination_airport}</td>
                            <td>{f.gate_id}</td>
                            <td>{f.scheduled_turnaround_minutes} min</td>
                            <td>{f.passenger_count}</td>
                            <td>{f.baggage_volume} bags</td>
                            <td>{f.cleaning_required}</td>
                            <td>{f.catering_required}</td>
                            <td>{f.maintenance_required}</td>
                            <td>{f.crew_available_time}</td>
                            <td>{f.weather_delay_minutes} min</td>
                            <td>{f.late_aircraft_delay_minutes} min</td>
                          </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={14} style={{ textAlign: 'center', padding: '40px 0', color: 'var(--text-secondary)' }}>
                        No flights match the filter criteria.
                      </td>
                    </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* 3. PREDICTIONS VIEW */}
            {activeTab === 'predictions' && (
              <div>
                <header className="page-header">
                  <h1 className="page-title">ETD Prediction Engine</h1>
                  <p className="page-description">Deterministic rule-based forecast for Actual Turnaround Time (ATT) and departure delays.</p>
                </header>

                <div className="filter-bar">
                  <div style={{ position: 'relative', display: 'flex', alignItems: 'center' }}>
                    <Search size={16} color="#64748b" style={{ position: 'absolute', left: '14px' }} />
                    <input 
                      type="text" 
                      placeholder="Search flight or tail..." 
                      className="search-input"
                      style={{ paddingLeft: '40px' }}
                      value={searchQuery}
                      onChange={e => setSearchQuery(e.target.value)}
                    />
                  </div>

                  <select 
                    className="select-input"
                    value={airportFilter}
                    onChange={e => setAirportFilter(e.target.value)}
                  >
                    <option value="">All Airports</option>
                    {uniqueAirports.map(a => <option key={a} value={a}>{a}</option>)}
                  </select>
                </div>

                <div className="prediction-cards-container">
                  {filteredPredictions.length > 0 ? (
                    filteredPredictions.map(p => (
                      <div className="card pred-card" key={p.flight_id}>
                        <div className="pred-header">
                          <div>
                            <h3 className="flight-number">{p.flight_id}</h3>
                            <span className="route-text">{p.origin_airport} &rarr; {p.destination_airport} | Tail: {p.tail_number}</span>
                          </div>
                          <span className={`badge ${p.risk_level.toLowerCase()}`}>{p.risk_level} Risk</span>
                        </div>

                        <div className="pred-details-grid">
                          <div className="detail-item">
                            <span className="detail-label">Actual Arrival</span>
                            <span className="detail-value">{p.inbound_arrival_actual}</span>
                          </div>

                          <div className="detail-item">
                            <span className="detail-label">Scheduled Departure</span>
                            <span className="detail-value">{p.next_departure_scheduled}</span>
                          </div>

                          <div className="detail-item">
                            <span className="detail-label">Predicted ATT</span>
                            <span className="detail-value">{p.predicted_ATT} min</span>
                          </div>

                          <div className="detail-item">
                            <span className="detail-label">Predicted ETD</span>
                            <span className="detail-value">{p.predicted_ETD}</span>
                          </div>

                          <div className="detail-item" style={{ gridColumn: 'span 2' }}>
                            <span className="detail-label">Predicted Departure Delay</span>
                            <span className={`detail-value ${p.departure_delay_minutes > 15 ? 'delay-alert' : p.departure_delay_minutes > 0 ? 'delay-warning' : 'on-time'}`}>
                              {p.departure_delay_minutes > 0 ? `${p.departure_delay_minutes} minutes` : 'On-Time (0 min)'}
                            </span>
                          </div>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div style={{ color: '#94a3b8', gridColumn: 'span 3', textAlign: 'center', padding: '40px 0' }}>
                      No prediction records match the criteria.
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* 4. AIRPORT ANALYTICS VIEW */}
            {activeTab === 'airports' && (
              <div>
                <header className="page-header">
                  <h1 className="page-title">Airport Congestion Analytics</h1>
                  <p className="page-description">Aggregated infrastructure metrics showing congestion score impact on aircraft turnaround times.</p>
                </header>

                <div className="charts-grid">
                  {/* Airport Congestion Score */}
                  <div className="card">
                    <div className="chart-header">
                      <h3 className="chart-title">Avg Airport Congestion Index</h3>
                    </div>
                    <div style={{ width: '100%', height: 300 }}>
                      <ResponsiveContainer>
                        <BarChart
                          data={airports}
                          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="origin_airport" stroke="#94a3b8" />
                          <YAxis stroke="#94a3b8" domain={[0, 100]} />
                          <Tooltip 
                            contentStyle={{ background: '#1e293b', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                          />
                          <Bar dataKey="average_congestion_score" fill="#a855f7" radius={[6, 6, 0, 0]} name="Congestion score" />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  {/* Airport Turnaround Delay */}
                  <div className="card">
                    <div className="chart-header">
                      <h3 className="chart-title">Avg Turnaround Delay by Airport</h3>
                    </div>
                    <div style={{ width: '100%', height: 300 }}>
                      <ResponsiveContainer>
                        <BarChart
                          data={airports}
                          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="origin_airport" stroke="#94a3b8" />
                          <YAxis stroke="#94a3b8" />
                          <Tooltip 
                            contentStyle={{ background: '#1e293b', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                          />
                          <Bar dataKey="average_delay_minutes" fill="#ef4444" radius={[6, 6, 0, 0]} name="Avg Delay (min)" />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </div>

                <div className="card">
                  <div className="chart-header">
                    <h3 className="chart-title">Airport Congestion Metrics Table</h3>
                  </div>
                  <div className="table-container">
                    <table className="premium-table">
                      <thead>
                        <tr>
                          <th>Airport</th>
                          <th>Avg Congestion Index</th>
                          <th>Avg Predicted Delay</th>
                          <th>Total Flights</th>
                          <th>Status</th>
                        </tr>
                      </thead>
                      <tbody>
                        {airports.map(a => (
                          <tr key={a.origin_airport}>
                            <td style={{ fontWeight: 'bold', color: '#fff' }}>{a.origin_airport}</td>
                            <td>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                <span>{a.average_congestion_score}</span>
                                <div className="progress-bar-bg" style={{ width: '120px' }}>
                                  <div 
                                    className={`progress-bar-fill ${a.average_congestion_score > 75 ? 'high' : a.average_congestion_score > 50 ? 'medium' : 'low'}`}
                                    style={{ width: `${a.average_congestion_score}%` }}
                                  ></div>
                                </div>
                              </div>
                            </td>
                            <td style={{ color: a.average_delay_minutes > 15 ? '#ef4444' : '#34d399', fontWeight: 'bold' }}>{a.average_delay_minutes} min</td>
                            <td>{a.flight_count} flights</td>
                            <td>
                              <span className={`badge ${a.average_congestion_score > 75 ? 'high' : a.average_congestion_score > 50 ? 'medium' : 'low'}`}>
                                {a.average_congestion_score > 75 ? 'High Congestion' : a.average_congestion_score > 50 ? 'Medium' : 'Low Congestion'}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}

            {/* 5. TAIL HISTORY ANALYTICS VIEW */}
            {activeTab === 'tails' && (
              <div>
                <header className="page-header">
                  <h1 className="page-title">Tail-Number History Analytics</h1>
                  <p className="page-description">Aggregated historical metrics by aircraft tail number, showing avg turnaround times and previous delay rates.</p>
                </header>

                <div className="charts-grid">
                  {/* Tail Turnaround Time */}
                  <div className="card">
                    <div className="chart-header">
                      <h3 className="chart-title">Avg Historical Turnaround Time (min)</h3>
                    </div>
                    <div style={{ width: '100%', height: 300 }}>
                      <ResponsiveContainer>
                        <BarChart
                          data={tails}
                          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="tail_number" stroke="#94a3b8" />
                          <YAxis stroke="#94a3b8" />
                          <Tooltip 
                            contentStyle={{ background: '#1e293b', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                          />
                          <Bar dataKey="previous_tail_avg_turnaround_minutes" fill="#10b981" radius={[6, 6, 0, 0]} name="Avg Turnaround (min)" />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  {/* Tail Historical Delay Rate */}
                  <div className="card">
                    <div className="chart-header">
                      <h3 className="chart-title">Historical Delay Rate per Tail Number</h3>
                    </div>
                    <div style={{ width: '100%', height: 300 }}>
                      <ResponsiveContainer>
                        <BarChart
                          data={tails}
                          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="tail_number" stroke="#94a3b8" />
                          <YAxis stroke="#94a3b8" />
                          <Tooltip 
                            contentStyle={{ background: '#1e293b', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                          />
                          <Bar dataKey="previous_tail_delay_rate" fill="#f59e0b" radius={[6, 6, 0, 0]} name="Delay Rate" />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </div>

                <div className="card">
                  <div className="chart-header">
                    <h3 className="chart-title">Aircraft Tail Number History</h3>
                  </div>
                  <div className="table-container">
                    <table className="premium-table">
                      <thead>
                        <tr>
                          <th>Tail Number</th>
                          <th>Hist. Avg Turnaround</th>
                          <th>Hist. Delay Rate</th>
                          <th>Predicted Avg Delay</th>
                          <th>Total Flights</th>
                        </tr>
                      </thead>
                      <tbody>
                        {tails.map(t => (
                          <tr key={t.tail_number}>
                            <td style={{ fontWeight: 'bold', color: '#fff' }}>{t.tail_number}</td>
                            <td>{t.previous_tail_avg_turnaround_minutes} min</td>
                            <td>{(t.previous_tail_delay_rate * 100).toFixed(1)}%</td>
                            <td style={{ color: t.predicted_delay_minutes_avg > 15 ? '#ef4444' : '#34d399', fontWeight: 'bold' }}>{t.predicted_delay_minutes_avg} min</td>
                            <td>{t.flight_count}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}

export default App;
