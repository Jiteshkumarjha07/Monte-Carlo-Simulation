import os
import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich import print as rprint
from rich.align import Align
from rich.text import Text

console = Console()

def display_dashboard():
    """
    Displays the premium Quants Dashboard.
    """
    console.clear()
    
    # 1. Header
    title = Text("📈 PREMIUM QUANTS SIMULATOR 🚀", style="bold white on blue", justify="center")
    console.print(Panel(title, style="blue"))
    
    # 2. Account Overview (Mock Data)
    account_info = Table.grid(expand=True)
    account_info.add_column(justify="left")
    account_info.add_column(justify="right")
    
    account_info.add_row("[bold cyan]User:[/bold cyan]", "Quants Pro User")
    account_info.add_row("[bold cyan]Account Balance:[/bold cyan]", "$250,540.00")
    account_info.add_row("[bold cyan]Active Positions:[/bold cyan]", "12")
    account_info.add_row("[bold cyan]Risk Profile:[/bold cyan]", "Aggressive Conservative")
    
    account_panel = Panel(account_info, title="[bold green]My Account[/bold green]", border_style="green")
    
    # 3. Recent Simulations (From CSV)
    history_file = 'simulation_history.csv'
    if os.path.exists(history_file):
        df = pd.read_csv(history_file).tail(5) # Show last 5
        history_table = Table(title="[bold yellow]Recent Simulations[/bold yellow]", border_style="yellow")
        history_table.add_column("Ticker", style="cyan")
        history_table.add_column("S0", style="magenta")
        history_table.add_column("Strike", style="magenta")
        history_table.add_column("MC Call", style="green")
        history_table.add_column("Expected Ret", style="white")
        
        # Note: simulation_history.csv might have different columns depending on previous versions
        # Let's be safe and check columns or just show what we have
        for _, row in df.iterrows():
            ticker = str(row.get('Ticker', '-'))
            s0 = f"${row.get('S0', 0):.2f}"
            strike = f"${row.get('Strike', 0):.2f}"
            mc_call = f"${row.get('MC_Call', 0):.2f}"
            
            # Estimate return if possible
            ret = f"{((row.get('MC_Call', 0) / row.get('S0', 1)) * 100):.1f}%" if row.get('S0', 0) else "N/A"
            
            history_table.add_row(ticker, s0, strike, mc_call, ret)
        
        history_panel = Panel(history_table, border_style="yellow")
    else:
        history_panel = Panel("No simulation history found.", title="[bold yellow]Recent Simulations[/bold yellow]", border_style="yellow")
    
    # Arrange Layout
    console.print(account_panel)
    console.print(history_panel)
    console.print("\n")

def display_audit_report(strategy, ticker, official_name):
    """
    Displays a clean, executive audit report for the simulation.
    """
    report_table = Table(title=f"📋 [bold white]AUDIT REPORT:[/bold white] {official_name} ({ticker})", show_header=False, box=None)
    report_table.add_column("Metric", style="bold cyan")
    report_table.add_column("Value", style="bold white")
    
    report_table.add_row("ENTRY SIGNAL:", f"[bold { 'green' if 'BUY' in strategy['Entry Signal'] else 'yellow' }]{strategy['Entry Signal']}[/bold { 'green' if 'BUY' in strategy['Entry Signal'] else 'yellow' }]")
    report_table.add_row("RECOMMENDED ENTRY:", f"[bold cyan]${strategy['Recommended Entry Price']}[/bold cyan]")
    report_table.add_row("PROFIT TARGET (EXIT):", f"[bold green]${strategy['Profit Target (Exit)']}[/bold green]")
    report_table.add_row("STOP LOSS (EXIT):", f"[bold red]${strategy['Stop Loss (Exit)']}[/bold red]")
    report_table.add_row("-" * 20, "-" * 20)
    report_table.add_row("EXPECTED RETURN:", f"{strategy['Expected Return (%)']}%")
    report_table.add_row("WIN PROBABILITY:", f"{strategy['Win Probability (%)']}%")
    
    console.print(Panel(report_table, border_style="white", expand=False))
