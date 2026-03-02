import pandas as pd
import os
from datetime import datetime

def log_simulation(ticker, S0, K, sigma, r, T, mc_call, bs_call, mc_put, bs_put):
    """
    Logs simulation parameters and results to a CSV file.
    """
    # Root directory of the project
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_file = os.path.join(base_dir, 'simulation_history.csv')
    
    new_data = {
        'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'Ticker': ticker,
        'S0': round(S0, 2),
        'Strike': round(K, 2),
        'Volatility': round(sigma, 4),
        'Rate': r,
        'Maturity': T,
        'MC_Call': round(mc_call, 4),
        'BS_Call': round(bs_call, 4),
        'MC_Put': round(mc_put, 4),
        'BS_Put': round(bs_put, 4)
    }
    
    df_new = pd.DataFrame([new_data])
    
    if os.path.exists(log_file):
        df_history = pd.read_csv(log_file)
        df_history = pd.concat([df_history, df_new], ignore_index=True)
    else:
        df_history = df_new
        
    df_history.to_csv(log_file, index=False)
    print(f"Simulation logged to {log_file}")
