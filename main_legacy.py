import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from scipy.stats import norm
from simulator import simulate_paths
from pricing import price_european_option
from data_utils import get_stock_data, estimate_parameters, resolve_ticker
from logger import log_simulation
from strategy import calculate_risk_strategy
from dashboard_ui import display_dashboard, display_audit_report, console

def black_scholes_price(S0, K, r, sigma, T, option_type='call'):
    """Analytical Black-Scholes price for a European option."""
    if sigma <= 0 or T <= 0:
        return 0.0
    d1 = (np.log(S0 / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    if option_type == 'call':
        return S0 * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:
        return K * np.exp(-r * T) * norm.cdf(-d2) - S0 * norm.cdf(-d1)

def run_simulation():
    # 0. Display Dashboard
    display_dashboard()
    
    # 1. User Input (Global Company Name or Ticker)
    user_query = console.input("[bold white]🔎 Enter Company Name or Ticker (Global Search): [/bold white]").strip()
    if not user_query: user_query = "Apple"
        
    try:
        # 1b. Resolve Ticker
        ticker, official_name = resolve_ticker(user_query)
        
        # 2. Fetch Data and Estimate Parameters
        df = get_stock_data(ticker)
        S0, sigma = estimate_parameters(df)
        
        console.print(f"\n[bold green]✔️ Data Found for {official_name}[/bold green]")
        console.print(f"Price: ${S0:.2f} | Volatility: {sigma*100:.2f}%\n")
        
        # 3. Dynamic Inputs
        strike_pct = console.input("[bold white]🎯 Enter Strike Price % (default 105): [/bold white]")
        strike_pct = float(strike_pct) if strike_pct else 105.0
        K = S0 * (strike_pct / 100.0)
        
        r = 0.05        
        T = 1.0         
        dt = 1/252      
        num_paths = 10000 # SCALED TO 10,000 PATHS
        
        # 4. Simulate Paths
        with console.status("[bold blue]🚀 Running 10,000 Simulations...[/bold blue]", spinner="dots"):
            paths = simulate_paths(S0, r, sigma, T, dt, num_paths)
        
        # 5. Risk Strategy
        strategy = calculate_risk_strategy(paths, S0, K)
        
        # 6. Pricing
        mc_call = price_european_option(paths, K, r, T, option_type='call')
        bs_call = black_scholes_price(S0, K, r, sigma, T, option_type='call')
        
        # 7. Clean Output Report
        display_audit_report(strategy, ticker, official_name)
        
        # 8. 3D Waterfall Visualization (Real-Time)
        console.print(f"\n[bold magenta]🎨 Rendering Real-Time 3D Waterfall Model...[/bold magenta]")
        plt.ion()
        fig = plt.figure(figsize=(15, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        # 3D setup
        viz_paths = 150 # Number of paths to show in 3D for performance
        x = np.arange(paths.shape[0])
        
        ax.set_title(f"3D Waterfall Model: {official_name}", fontsize=16, fontweight='bold')
        ax.set_xlabel("Days to Maturity")
        ax.set_ylabel("Simulation Path Index")
        ax.set_zlabel("Stock Price ($)")
        
        # Real-time build loop for 3D
        colors = plt.cm.plasma(np.linspace(0, 1, viz_paths))
        for i in range(viz_paths):
            # Plot each path as a 3D line at its own Y coordinate
            ax.plot(x, [i] * len(x), paths[:, i], color=colors[i], alpha=0.6, linewidth=1)
            
            # Update the view every 5 paths for a "forming" effect
            if i % 5 == 0:
                plt.pause(0.01)
        
        # Final surface for that professional look (optional, but paths look cleaner for animation)
        ax.view_init(elev=30, azim=-60)
        plt.show()

        # 9. Final Distribution Profile
        console.print("[bold yellow]📊 Calculating probability density...[/bold yellow]")
        fig2, ax2 = plt.subplots(figsize=(12, 7))
        ax2.set_facecolor('#fefefe')
        ax2.hist(paths[-1], bins=100, density=True, alpha=0.6, color='#2c3e50', edgecolor='white')
        
        # Vertical lines for strategy
        ax2.axvline(K, color='red', linestyle='--', linewidth=2, label=f'Strike (${K:.2f})')
        ax2.axvline(strategy['Profit Target (Exit)'], color='green', linestyle='-', linewidth=3, label=f'Target (${strategy["Profit Target (Exit)"]})')
        ax2.axvline(strategy['Stop Loss (Exit)'], color='orange', linestyle='-', linewidth=3, label=f'Stop (${strategy["Stop Loss (Exit)"]})')
        
        ax2.set_title(f"Risk Profile: {official_name}", fontsize=14)
        ax2.set_xlabel("Price ($)")
        ax2.set_ylabel("Density")
        ax2.legend()
        ax2.grid(alpha=0.1)
        
        # 10. Log
        log_simulation(ticker, S0, K, sigma, r, T, mc_call, bs_call, 0, 0)
        
        console.print(f"\n[bold green]✅ Success![/bold green] Analysis complete.")
        console.print("[bold white]Check the 3D model and Risk Profile windows.[/bold white]")
        console.print("[italic yellow]Press Enter to close all windows and exit the App.[/italic yellow]")
        
        plt.ioff()
        plt.show(block=True)

    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}")

if __name__ == "__main__":
    run_simulation()
