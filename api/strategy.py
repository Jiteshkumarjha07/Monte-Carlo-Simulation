import numpy as np

def calculate_risk_strategy(paths, S0, K):
    """
    Calculates entry/exit points for a minimum risk strategy.
    
    Parameters:
    - paths: Simulated stock price paths
    - S0: Current stock price
    - K: Strike price
    
    Returns:
    - strategy: Dictionary with entry/exit recommendations
    """
    final_prices = paths[-1]
    
    # 1. Expected Price at Maturity (Mean)
    expected_price = np.mean(final_prices)
    
    # 2. Risk Metrics
    # Value at Risk (VaR) at 95% confidence (5th percentile)
    var_95 = np.percentile(final_prices, 5)
    
    # 3. Entry Advice
    # A conservative entry is if current price S0 is below the median of simulations
    median_price = np.median(final_prices)
    entry_signal = "BUY/ENTER" if S0 < median_price else "WAIT/CAUTION"
    
    # 4. Exit Advice (Minimum Risk)
    # Target: Median simulated price (50% probability of reaching)
    # Stop Loss: 5th percentile (protect against tail risk)
    profit_target = median_price
    stop_loss = var_95
    
    return {
        'Entry Signal': entry_signal,
        'Recommended Entry Price': round(S0, 2),
        'Profit Target (Exit)': round(profit_target, 2),
        'Stop Loss (Exit)': round(stop_loss, 2),
        'Expected Return (%)': round(((expected_price / S0) - 1) * 100, 2),
        'Win Probability (%)': round(np.mean(final_prices > S0) * 100, 2)
    }
