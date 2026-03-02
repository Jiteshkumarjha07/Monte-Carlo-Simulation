import os

# CRITICAL: Prevent threading deadlocks on Windows with scikit-learn/joblib
# Must be set BEFORE importing numpy/sklearn
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["LOKY_MAX_CPU_COUNT"] = "1"

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np
import pandas as pd
from datetime import datetime

# Root directory of the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Import existing logic
from simulator import simulate_paths, simulate_paths_markov
from pricing import price_european_option
from data_utils import get_stock_data, estimate_parameters, resolve_ticker, get_company_info, get_risk_free_rate
from strategy import calculate_risk_strategy
from markov_regimes import calibrate_regimes

app = FastAPI()

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationRequest(BaseModel):
    query: str
    strike_pct: float = 105.0

@app.get("/api/dashboard")
def get_dashboard_data():
    """Returns account and history data for the dashboard."""
    history_file = os.path.join(BASE_DIR, 'simulation_history.csv')
    history = []
    if os.path.exists(history_file):
        df = pd.read_csv(history_file)
        history = df.tail(10).to_dict(orient='records')
        
    return {
        "account": {
            "name": "Quants Pro User",
            "balance": 250540.00,
            "active_positions": 12,
            "risk_profile": "Aggressive Conservative"
        },
        "history": history
    }

@app.post("/api/simulate")
def run_simulation(req: SimulationRequest):
    """Runs a Markov Chain Regime-Switching Monte Carlo simulation."""
    print(f"\n[JARVIS] >>> NEW SIMULATION REQUEST: query='{req.query}'")
    try:
        # 1. Resolve Ticker
        ticker, official_name = resolve_ticker(req.query)
        # 7. Global Intelligence Data
        company_details = get_company_info(ticker)
        print(f"[JARVIS] Resolved to: {ticker} ({official_name}) on {company_details['exchange']}")
        
        # 2. Fetch Data
        df = get_stock_data(ticker)
        S0, sigma = estimate_parameters(df, ticker=ticker)
        
        # 3. Calibrate Markov Regimes from historical data
        regime_params, transition_matrix, current_regime = calibrate_regimes(df)
        
        # 4. Parameters
        K = S0 * (req.strike_pct / 100.0)
        r = get_risk_free_rate()
        T = 1.0
        dt = 1/252
        num_paths = 100000
        
        # 5. Markov Chain Regime-Switching Simulation
        paths, regime_history = simulate_paths_markov(
            S0, regime_params, transition_matrix, T, dt, num_paths,
            initial_regime=current_regime
        )
        
        # 6. Analyze
        strategy = calculate_risk_strategy(paths, S0, K)
        mc_call = price_european_option(paths, K, r, T, option_type='call')
        
        # 7. Prepare data for 3D Waterfall
        viz_paths = 5000
        path_data = paths[:, :viz_paths].tolist()
        
        # 8. Calculate P&L metrics
        expected_profit = (np.mean(paths[-1]) - S0)
        profit_pct = (expected_profit / S0) * 100
        
        # 9. Regime metadata for frontend
        regime_names = {0: "BEAR", 1: "SIDEWAYS", 2: "BULL"}
        regime_meta = {
            "current_regime": regime_params[current_regime]["name"],
            "regime_id": current_regime,
            "regimes": {str(k): {"name": v["name"], "mu": round(v["mu"], 4), "sigma": round(v["sigma"], 4)} for k, v in regime_params.items()},
            "transition_matrix": transition_matrix.round(3).tolist()
        }
        
        result = {
            "ticker": ticker,
            "name": official_name,
            "company_details": company_details,
            "S0": S0,
            "sigma": sigma,
            "strike": K,
            "strategy": {
                **strategy,
                "Expected Profit ($)": round(expected_profit, 2),
                "Expected Return (%)": round(profit_pct, 2)
            },
            "mc_call": mc_call,
            "paths": path_data,
            "regime": regime_meta,
            "live_intel": True
        }
        
        # Log result
        from logger import log_simulation
        log_simulation(ticker, S0, K, sigma, r, T, mc_call, 0, 0, 0)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8008))
    # Use 127.0.0.1 for local dev stability; cloud providers map 0.0.0.0 via ENV
    uvicorn.run(app, host="127.0.0.1", port=port)
