// @ts-nocheck
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Search, User, History, Activity, TrendingUp, ShieldAlert, CheckCircle } from 'lucide-react';
// @ts-ignore
import Waterfall3D from './components/Waterfall3D';

const App = () => {
    const [query, setQuery] = useState('');
    const [loading, setLoading] = useState(false);
    const [showMetrics, setShowMetrics] = useState(false);
    const [dashboardData, setDashboardData] = useState({ account: {}, history: [] });
    const [simulationResult, setSimulationResult] = useState(null);

    useEffect(() => {
        fetchDashboard();
    }, []);

    const fetchDashboard = async () => {
        try {
            const res = await axios.get('/api/dashboard');
            setDashboardData(res.data);
        } catch (e) { console.error(e); }
    };

    const handleSimulate = async () => {
        if (!query) return;
        setLoading(true);
        setShowMetrics(false);
        setSimulationResult(null);
        try {
            const res = await axios.post('/api/simulate', { query });
            setSimulationResult(res.data);
            fetchDashboard();
        } catch (e) {
            const errorMsg = e.response?.data?.detail || e.message || "Unknown error";
            alert(`Simulation Failed: ${errorMsg}`);
        }
        setLoading(false);
    };

    const handleAnimationComplete = () => {
        setShowMetrics(true);
    };

    return (
        <div className="dashboard-container">
            {/* Sidebar */}
            <aside className="sidebar">
                <div>
                    <h1 className="title">QUANTS PRO</h1>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem' }}>Jarvis OS Integrated</p>
                </div>

                <div className="glass-panel">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem', color: 'var(--accent-color)' }}>
                        <User size={18} />
                        <span style={{ fontWeight: 600 }}>System Status</span>
                    </div>
                    <div className="stat-item">
                        <span className="stat-label">Net Equity</span>
                        <span className="stat-value">${dashboardData.account.balance?.toLocaleString()}</span>
                    </div>
                    <div className="stat-item">
                        <span className="stat-label">Core Load</span>
                        <span className="stat-value" style={{ color: 'var(--success)' }}>STABLE</span>
                    </div>
                    <div className="stat-item">
                        <span className="stat-label">Protocol</span>
                        <span className="stat-value">MK-XLIV</span>
                    </div>
                </div>

                <div className="glass-panel" style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem', color: 'var(--warning)' }}>
                        <History size={18} />
                        <span style={{ fontWeight: 600 }}>Intel Log</span>
                    </div>
                    <div style={{ flex: 1, overflowY: 'auto' }}>
                        {dashboardData.history.map((h, i) => (
                            <div key={i} className="stat-item" style={{ fontSize: '0.8rem' }}>
                                <span>{h.Ticker}</span>
                                <span style={{ color: 'var(--success)' }}>${h.S0?.toFixed(2)}</span>
                            </div>
                        ))}
                    </div>
                </div>
            </aside>

            {/* Main Content */}
            <main className="main-content">
                <header className="glass-panel search-bar">
                    <div style={{ position: 'relative', flex: 1 }}>
                        <Search size={20} style={{ position: 'absolute', left: '12px', top: '12px', color: 'var(--text-secondary)' }} />
                        <input
                            className="search-input"
                            style={{ paddingLeft: '40px' }}
                            placeholder="Deploy Jarvis Simulation (e.g. Google, Tesla, NVDA)..."
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleSimulate()}
                        />
                    </div>
                    <button className="button-primary" onClick={handleSimulate} disabled={loading}>
                        {loading ? "Initializing..." : "Engage Projection"}
                    </button>
                </header>

                {simulationResult ? (
                    <>
                        {/* 1/2 Screen Jarvis Waterfall */}
                        <section className="glass-panel waterfall-container" style={{ borderColor: 'var(--accent-color)', boxShadow: '0 0 20px rgba(0, 255, 255, 0.1)' }}>
                            <div style={{ position: 'absolute', top: '10px', right: '20px', zIndex: 20 }}>
                                <span className="jarvis-glow" style={{ fontSize: '0.7rem', color: 'var(--accent-color)', letterSpacing: '2px' }}>PROJECTION ACTIVE: {simulationResult.name}</span>
                            </div>
                            <Waterfall3D
                                paths={simulationResult.paths}
                                ticker={simulationResult.ticker}
                                onComplete={handleAnimationComplete}
                            />
                        </section>

                        {/* Sequential Reveal Metrics */}
                        <section className={`glass-panel audit-card ${showMetrics ? 'fade-in' : ''}`} style={{ opacity: showMetrics ? 1 : 0.3, transition: 'opacity 0.5s ease-in-out' }}>
                            {!showMetrics ? (
                                <div style={{ gridColumn: '1 / -1', textAlign: 'center', padding: '1rem' }}>
                                    <p className="jarvis-glow" style={{ letterSpacing: '5px', animation: 'pulse 1.5s infinite' }}>ANALYZING DATASTREAM...</p>
                                </div>
                            ) : (
                                <>
                                    {simulationResult?.live_intel && (
                                        <div className="audit-metric" style={{ gridColumn: '1 / -1', borderTop: '1px solid var(--border-color)', paddingTop: '1rem' }}>
                                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px' }}>
                                                <Activity size={16} color="var(--success)" style={{ animation: 'pulse 1s infinite' }} />
                                                <span style={{ fontSize: '0.7rem', color: 'var(--success)', letterSpacing: '2px', fontWeight: 600 }}>MARKOV CHAIN REGIME-SWITCHING MC · LIVE INTEL INTEGRATED</span>
                                            </div>
                                        </div>
                                    )}
                                    {/* Markov Regime Indicator */}
                                    {simulationResult?.regime && (
                                        <div style={{
                                            gridColumn: '1 / -1', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.6rem 1rem', borderRadius: '6px', border: '1px solid', marginTop: '0.5rem',
                                            borderColor: simulationResult.regime.current_regime === 'BULL' ? 'rgba(63, 185, 80, 0.4)' : simulationResult.regime.current_regime === 'BEAR' ? 'rgba(248, 81, 73, 0.4)' : 'rgba(210, 153, 34, 0.4)',
                                            background: simulationResult.regime.current_regime === 'BULL' ? 'rgba(63, 185, 80, 0.08)' : simulationResult.regime.current_regime === 'BEAR' ? 'rgba(248, 81, 73, 0.08)' : 'rgba(210, 153, 34, 0.08)'
                                        }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                                <ShieldAlert size={16} color={simulationResult.regime.current_regime === 'BULL' ? 'var(--success)' : simulationResult.regime.current_regime === 'BEAR' ? 'var(--error)' : 'var(--warning)'} />
                                                <span style={{
                                                    fontSize: '0.7rem', letterSpacing: '2px', fontWeight: 700,
                                                    color: simulationResult.regime.current_regime === 'BULL' ? 'var(--success)' : simulationResult.regime.current_regime === 'BEAR' ? 'var(--error)' : 'var(--warning)'
                                                }}>
                                                    REGIME: {simulationResult.regime.current_regime}
                                                </span>
                                            </div>
                                            <div style={{ display: 'flex', gap: '1.2rem', fontSize: '0.6rem', color: 'var(--text-secondary)' }}>
                                                {Object.entries(simulationResult.regime.regimes).map(([id, r]) => (
                                                    <span key={id} style={{ opacity: r.name === simulationResult.regime.current_regime ? 1 : 0.5 }}>
                                                        <strong style={{ color: r.name === 'BULL' ? 'var(--success)' : r.name === 'BEAR' ? 'var(--error)' : 'var(--warning)' }}>{r.name}</strong>
                                                        {' '}μ={r.mu} σ={r.sigma}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                    {/* Unified 5-Module Telemetry Grid */}
                                    <div className="metrics-protocol-grid" style={{ gridColumn: '1 / -1' }}>
                                        <div className="audit-metric" style={{ background: 'rgba(248, 81, 73, 0.05)', border: '1px solid rgba(248, 81, 73, 0.2)', padding: '0.5rem', borderRadius: '4px' }}>
                                            <p className="metric-label" style={{ color: 'var(--error)' }}>RISK FACTOR</p>
                                            <p className="metric-value jarvis-glow" style={{ color: 'var(--error)' }}>
                                                ${(simulationResult.S0 - (simulationResult.strategy?.['Stop Loss (Exit)'] || 0)).toFixed(2)}
                                            </p>
                                        </div>
                                        <div className="audit-metric" style={{ background: 'rgba(88, 166, 255, 0.05)', border: '1px solid rgba(88, 166, 255, 0.1)', padding: '0.5rem', borderRadius: '4px' }}>
                                            <p className="metric-label">Entry Price</p>
                                            <p className="metric-value jarvis-glow" style={{ color: 'var(--accent-color)' }}>${simulationResult.S0.toFixed(2)}</p>
                                        </div>
                                        <div className="audit-metric" style={{ background: 'rgba(63, 185, 80, 0.05)', border: '1px solid rgba(63, 185, 80, 0.1)', padding: '0.5rem', borderRadius: '4px' }}>
                                            <p className="metric-label">Target Exit</p>
                                            <p className="metric-value jarvis-glow" style={{ color: 'var(--success)' }}>${Number(simulationResult.strategy?.['Profit Target (Exit)']).toFixed(2)}</p>
                                        </div>
                                        <div className="audit-metric" style={{ background: 'rgba(248, 81, 73, 0.05)', border: '1px solid rgba(248, 81, 73, 0.1)', padding: '0.5rem', borderRadius: '4px' }}>
                                            <p className="metric-label">Stop Exit</p>
                                            <p className="metric-value jarvis-glow" style={{ color: 'var(--error)' }}>${Number(simulationResult.strategy?.['Stop Loss (Exit)']).toFixed(2)}</p>
                                        </div>
                                        <div className="audit-metric" style={{ background: 'rgba(63, 185, 80, 0.15)', border: '1px solid rgba(63, 185, 80, 0.3)', padding: '0.5rem', borderRadius: '4px' }}>
                                            <p className="metric-label" style={{ color: 'var(--success)' }}>WIN PROB.</p>
                                            <p className="metric-value jarvis-glow" style={{ color: 'var(--success)' }}>
                                                {simulationResult.strategy?.['Win Probability (%)']}%
                                            </p>
                                        </div>
                                    </div>

                                    {/* Compact Global Intelligence Strip */}
                                    <div className="glass-panel" style={{ gridColumn: '1 / -1', marginTop: '0.5rem', padding: '0.75rem', border: '1px dashed var(--accent-color)', background: 'rgba(88, 166, 255, 0.05)' }}>
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.7rem' }}>
                                            <span className="jarvis-glow" style={{ color: 'var(--accent-color)', letterSpacing: '1px' }}>GLOBAL INTEL: {simulationResult.company_details.exchange}</span>
                                            <div style={{ display: 'flex', gap: '1.5rem' }}>
                                                <span><strong style={{ color: 'var(--text-secondary)' }}>SECTOR:</strong> {simulationResult.company_details.sector}</span>
                                                <span><strong style={{ color: 'var(--text-secondary)' }}>INDUSTRY:</strong> {simulationResult.company_details.industry}</span>
                                                <span className="jarvis-glow" style={{ color: 'var(--success)' }}>{simulationResult.company_details.currency}</span>
                                            </div>
                                        </div>
                                    </div>
                                </>
                            )}
                        </section>
                    </>
                ) : (
                    <div className="glass-panel" style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: 'var(--text-secondary)' }}>
                        <Activity size={64} style={{ marginBottom: '1rem', opacity: 0.1 }} />
                        <p className="jarvis-glow" style={{ letterSpacing: '2px' }}>AWAITING INTEL DEPLOYMENT</p>
                    </div>
                )}
            </main>
        </div>
    );
};

export default App;
