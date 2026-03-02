import numpy as np

def price_european_option(paths, K, r, T, option_type='call'):
    """
    Prices a European option based on simulated paths.
    
    Parameters:
    - paths: Simulated stock price paths (2D numpy array)
    - K: Strike price
    - r: Risk-free rate
    - T: Time to maturity
    - option_type: 'call' or 'put'
    
    Returns:
    - option_price: The discounted expected payoff
    """
    # Payoff at maturity (last row of paths)
    S_T = paths[-1]
    
    if option_type == 'call':
        payoffs = np.maximum(S_T - K, 0)
    elif option_type == 'put':
        payoffs = np.maximum(K - S_T, 0)
    else:
        raise ValueError("option_type must be 'call' or 'put'")
        
    # Average payoff discounted to present value
    option_price = np.mean(payoffs) * np.exp(-r * T)
    return option_price
