import numpy as np
import pandas as pd

# Regime labels for interpretability
REGIME_NAMES = {0: "SIDEWAYS", 1: "BULL", 2: "BEAR"}


def calibrate_regimes(df, n_regimes=3, window=10):
    """
    Calibrates market regimes from historical price data using K-Means clustering.
    """
    # Local import to avoid initialization deadlocks at startup
    from sklearn.cluster import KMeans
    
    print(f"[MARKOV] Calibrating {n_regimes} regimes from {len(df)} data points...")

    # 1. Compute log returns
    log_returns = np.log(df['Close'] / df['Close'].shift(1)).dropna()

    # 2. Build feature vectors: (rolling_mean_return, rolling_volatility)
    rolling_mean = log_returns.rolling(window=window).mean().dropna()
    rolling_std = log_returns.rolling(window=window).std().dropna()

    # Align indices
    common_idx = rolling_mean.index.intersection(rolling_std.index)
    features = np.column_stack([
        rolling_mean.loc[common_idx].values,
        rolling_std.loc[common_idx].values
    ])

    # Robustness: Increase threshold for calibration. Small datasets confuse regimes.
    if len(features) < 100:
        print(f"[MARKOV] Dataset small ({len(features)} pts). Bypassing K-Means for stability.")
        return _default_regimes(), _default_transition_matrix(), 0

    # 3. K-Means clustering to identify regimes
    # Windows Stability Patch: n_init=1 and max_iter=50 for small-to-medium datasets
    print("[MARKOV] HEARTBEAT: Starting K-Means Cluster Engine...")
    n_init_val = 1 if len(features) < 300 else 10
    kmeans = KMeans(n_clusters=n_regimes, n_init=n_init_val, max_iter=100, random_state=42)
    labels = kmeans.fit_predict(features)
    print("[MARKOV] HEARTBEAT: Clustering complete.")

    # 4. Compute regime parameters (annualized)
    regime_params = {}
    for regime_id in range(n_regimes):
        mask = labels == regime_id
        if mask.sum() == 0:
            continue
        mu_daily = features[mask, 0].mean()
        sigma_daily = features[mask, 1].mean()
        regime_params[regime_id] = {
            "mu": mu_daily * 252,          # Annualized drift
            "sigma": sigma_daily * np.sqrt(252),  # Annualized volatility
        }

    # 5. Sort regimes by drift: lowest drift = Bear, middle = Sideways, highest = Bull
    sorted_ids = sorted(regime_params.keys(), key=lambda k: regime_params[k]["mu"])
    id_map = {}
    regime_roles = ["BEAR", "SIDEWAYS", "BULL"]
    for new_id, old_id in enumerate(sorted_ids):
        id_map[old_id] = new_id
        regime_params[old_id]["name"] = regime_roles[new_id]

    # Re-map labels to sorted order
    remapped_labels = np.array([id_map[l] for l in labels])

    # Re-build regime_params with sorted keys
    sorted_params = {}
    for old_id, new_id in id_map.items():
        sorted_params[new_id] = regime_params[old_id]
    regime_params = sorted_params

    # 6. Compute Transition Probability Matrix
    transition_matrix = np.zeros((n_regimes, n_regimes))
    for i in range(len(remapped_labels) - 1):
        from_state = remapped_labels[i]
        to_state = remapped_labels[i + 1]
        transition_matrix[from_state, to_state] += 1

    # Normalize rows to probabilities
    row_sums = transition_matrix.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1  # Avoid division by zero
    transition_matrix = transition_matrix / row_sums

    # 7. Current regime = last detected regime
    current_regime = int(remapped_labels[-1])

    # 8. Log results
    for rid, params in regime_params.items():
        print(f"[MARKOV] Regime {rid} ({params['name']}): "
              f"μ={params['mu']:.4f}, σ={params['sigma']:.4f}")
    print(f"[MARKOV] Transition Matrix:\n{np.round(transition_matrix, 3)}")
    print(f"[MARKOV] Current Regime: {current_regime} ({regime_params[current_regime]['name']})")

    return regime_params, transition_matrix, current_regime


def _default_regimes():
    """Fallback regime parameters if calibration fails."""
    return {
        0: {"mu": -0.15, "sigma": 0.35, "name": "BEAR"},
        1: {"mu": 0.02,  "sigma": 0.18, "name": "SIDEWAYS"},
        2: {"mu": 0.12,  "sigma": 0.14, "name": "BULL"},
    }


def _default_transition_matrix():
    """Fallback transition matrix with moderate persistence."""
    return np.array([
        [0.70, 0.25, 0.05],   # Bear -> Bear (persistent), sometimes Sideways
        [0.10, 0.75, 0.15],   # Sideways -> mostly Sideways
        [0.05, 0.20, 0.75],   # Bull -> mostly Bull
    ])
