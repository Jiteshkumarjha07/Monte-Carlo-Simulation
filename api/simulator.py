import numpy as np

def simulate_paths(S0, r, sigma, T, dt, num_paths):
    """
    Simulates stock price paths using Geometric Brownian Motion (LEGACY/FALLBACK).
    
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


def simulate_paths_markov(S0, regime_params, transition_matrix, T, dt, num_paths, initial_regime=None):
    """
    Simulates stock price paths using a Markov Chain Regime-Switching model.
    
    At each time step, the active regime is sampled from the transition matrix,
    and the step uses regime-specific drift (mu) and volatility (sigma).
    This produces path-dependent, correlated trajectories that capture
    real-world volatility clustering and momentum effects.

    Parameters:
    - S0: Initial stock price
    - regime_params: dict {regime_id: {mu, sigma, name}} from calibrate_regimes()
    - transition_matrix: (n_regimes x n_regimes) transition probability matrix
    - T: Time to maturity (years)
    - dt: Time step size (1/252 for daily)
    - num_paths: Number of simulation paths
    - initial_regime: Starting regime (int), defaults to middle regime (Sideways)

    Returns:
    - paths: A 2D numpy array of shape (num_steps + 1, num_paths)
    - regime_history: A 2D numpy array of shape (num_steps + 1, num_paths) with regime IDs
    """
    n_regimes = len(regime_params)
    num_steps = int(T / dt)
    
    # Initialize paths and regime tracking
    paths = np.zeros((num_steps + 1, num_paths))
    paths[0] = S0
    regime_history = np.zeros((num_steps + 1, num_paths), dtype=int)
    
    # Set initial regime for all paths
    if initial_regime is None:
        initial_regime = 1  # Default to Sideways (middle regime)
    regime_history[0] = initial_regime

    # Pre-extract regime parameters into arrays for fast lookup
    mu_arr = np.array([regime_params[i]["mu"] for i in range(n_regimes)])
    sigma_arr = np.array([regime_params[i]["sigma"] for i in range(n_regimes)])

    # Pre-compute cumulative transition probabilities for fast sampling
    cum_trans = np.cumsum(transition_matrix, axis=1)

    # Generate all random numbers upfront for performance
    shocks = np.random.standard_normal((num_steps, num_paths))
    uniform_samples = np.random.uniform(0, 1, (num_steps, num_paths))

    print(f"[MARKOV-MC] Simulating {num_paths} paths × {num_steps} steps with {n_regimes} regimes...")

    for t in range(1, num_steps + 1):
        current_regimes = regime_history[t - 1]

        # Vectorized regime transition: sample next regime for all paths simultaneously
        next_regimes = np.zeros(num_paths, dtype=int)
        for regime_id in range(n_regimes):
            mask = current_regimes == regime_id
            if mask.sum() == 0:
                continue
            # Use cumulative probabilities to sample next regime
            u = uniform_samples[t - 1, mask]
            cum_probs = cum_trans[regime_id]
            # np.searchsorted finds the bin each uniform sample falls into
            next_regimes[mask] = np.searchsorted(cum_probs, u)

        regime_history[t] = next_regimes

        # Look up regime-specific parameters for each path
        mu_t = mu_arr[next_regimes]
        sigma_t = sigma_arr[next_regimes]

        # GBM step with regime-specific parameters
        paths[t] = paths[t - 1] * np.exp(
            (mu_t - 0.5 * sigma_t**2) * dt + sigma_t * np.sqrt(dt) * shocks[t - 1]
        )

    # Summary statistics
    regime_counts = np.bincount(regime_history[-1], minlength=n_regimes)
    for i in range(n_regimes):
        pct = regime_counts[i] / num_paths * 100
        print(f"[MARKOV-MC] Final regime distribution: {regime_params[i]['name']} = {pct:.1f}%")

    return paths, regime_history
