import yfinance as yf
import pandas as pd
import numpy as np

def get_stock_data(ticker, period="1y"):
    """
    Downloads historical stock data using yfinance.
    """
    print(f"\n[DATA] Fetching data for {ticker}...")
    stock = yf.Ticker(ticker)
    df = stock.history(period=period)
    if df.empty:
        raise ValueError(f"No data found for ticker {ticker}")
    return df

def resolve_ticker(query):
    """
    Resolves a company name or query to its most likely ticker symbol.
    """
    print(f"[SEARCH] Resolving '{query}' to ticker...")
    try:
        search = yf.Search(query, max_results=1)
        if search.quotes:
            best_match = search.quotes[0]
            ticker = best_match['symbol']
            company_name = best_match.get('longname', best_match.get('shortname', query))
            print(f"[SEARCH] Match found: {company_name} ({ticker})")
            return ticker, company_name
    except Exception as e:
        print(f"[SEARCH] Error during resolution: {e}")
    
    # Fallback to query if search fails
    return query, query

def estimate_parameters(df):
    """
    Estimates S0 (current price) and volatility (annualized sigma) 
    from historical data.
    """
    # Current stock price (last close)
    S0 = df['Close'].iloc[-1]
    
    # Calculate daily log-returns
    log_returns = np.log(df['Close'] / df['Close'].shift(1)).dropna()
    
    # Estimate daily volatility (standard deviation of log-returns)
    daily_vol = log_returns.std()
    
    # Annualize volatility (assuming 252 trading days)
    sigma = daily_vol * np.sqrt(252)
    
    return S0, sigma
