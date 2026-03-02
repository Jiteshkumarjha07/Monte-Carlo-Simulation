import numpy as np

def simulate_paths(S0, r, sigma, T, dt, num_paths):
    """
    Simulates stock price paths using Geometric Brownian Motion.
    
    Parameters:
    - S0: Initial stock price
    - r: Risk-free rate (drift in risk-neutral measure)
    - sigma: Volatility
    - T: Time to maturity
    - dt: Time step size
    - num_paths: Number of simulation paths
    
    Returns:
    - paths: A 2D numpy array of shape (num_steps + 1, num_paths)
    """
    num_steps = int(T / dt)
    # Initialize paths array
    paths = np.zeros((num_steps + 1, num_paths))
    paths[0] = S0
    
    # Generate random shocks
    shocks = np.random.standard_normal((num_steps, num_paths))
    
    # Calculate paths using vectorized operations
    # S(t + dt) = S(t) * exp((r - 0.5 * sigma**2) * dt + sigma * sqrt(dt) * Z)
    for t in range(1, num_steps + 1):
        paths[t] = paths[t-1] * np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * shocks[t-1])
        
    return paths
