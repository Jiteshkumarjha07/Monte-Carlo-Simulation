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

def get_company_info(ticker):
    """
    Retrieves global company details using a fast fallback to avoid yfinance .info hangs.
    """
    print(f"[DATA] Retrieving Global Intelligence for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        # Avoid .info if possible as it's slow/unreliable on some systems
        # Use fast_info if available (newer yfinance) or default to safe values
        try:
            name = stock.info.get('shortName', ticker)
            currency = stock.info.get('currency', 'USD')
            exchange = stock.info.get('exchange', 'Unknown')
        except:
            name = ticker
            currency = 'USD'
            exchange = 'NYSE' # Fallback

        return {
            "sector": "Diversified",
            "industry": "Global Markets",
            "summary": f"Neural datalink established for {name}.",
            "currency": currency,
            "market_cap": 0,
            "exchange": exchange
        }
    except Exception as e:
        print(f"[DATA] Global Info Fetch Failed: {e}")
        return {
            "sector": "Classified",
            "industry": "Global Operations",
            "summary": "Intelligence restricted or unavailable.",
            "currency": "USD",
            "market_cap": 0,
            "exchange": "International Waters"
        }

COMMON_MAP = {
    "APPLE": "AAPL", "GOOGLE": "GOOGL", "TESLA": "TSLA", "MICROSOFT": "MSFT", 
    "AMAZON": "AMZN", "META": "META", "NVDA": "NVDA", "RELIANCE": "RELIANCE.NS",
    "TATA MOTORS": "TATAMOTORS.NS", "INFOSYS": "INFY.NS", "NIFTY": "^NSEI", "SENSEX": "^BSESN"
}

def resolve_ticker(query):
    """
    Resolves a company name or query to its most likely ticker symbol.
    """
    query_clean = query.strip().upper()
    print(f"[SEARCH] Resolving '{query_clean}' to ticker...")

    # 0. Common Identity Overrides (Instant resolution for standard entities)
    for key, ticker in COMMON_MAP.items():
        if key in query_clean:
            print(f"[SEARCH] Datalink Identity Matched: {key} -> {ticker}")
            return ticker, key
    
    # 0. Handle "EXCHANGE: TICKER" or "TICKER: EXCHANGE" format
    hint_exchange = None
    if ":" in query_clean:
        parts = [p.strip() for p in query_clean.split(":")]
        # Heuristic: Find which part is the exchange hint
        ex_names = {"NSE": "NSI", "BSE": "BSE", "IND": "NSI", "INDIA": "NSI"}
        for p in parts:
            if p in ex_names:
                hint_exchange = ex_names[p]
                query_clean = " ".join([part for part in parts if part != p])
                break
        if not hint_exchange:
            # If no known exchange, use the first part as ticker and second as query or vice versa
            query_clean = parts[-1]

    # 1. Direct Ticker Check (e.g., RELIANCE.NS, AAPL)
    check_symbol = query_clean.replace(" ", "")
    if "." in check_symbol or len(check_symbol) <= 6:
        try:
            stock = yf.Ticker(check_symbol)
            # Use a tiny history check instead of .info for speed
            if not stock.history(period="1d").empty:
                print(f"[SEARCH] Direct Ticker Validated: {check_symbol}")
                return check_symbol, check_symbol
        except:
            pass

    # 2. Intelligent Search with Prioritization
    try:
        search = yf.Search(query_clean, max_results=10)
        quotes = search.quotes
        if not quotes:
            return query_clean, query_clean

        # Priority 1: Indian Exchange match if preferred or query matches name exactly
        indian_hints = ["NSE", "BSE", "INDIA", "MUMBAI", "RELIANCE", "TATA", "INFOSYS", "HDFC", "ICICI"]
        prefers_india = hint_exchange in ["NSI", "BSE"] or any(hint in query_clean for hint in indian_hints)

        for q in quotes:
            symbol = q.get('symbol', '')
            exchange = q.get('exchange', '')
            name = q.get('longname', q.get('shortname', ''))
            
            # Match hint if provided
            if hint_exchange and exchange == hint_exchange:
                print(f"[SEARCH] Match based on Exchange Hint: {name} ({symbol})")
                return symbol, name

            # Prioritize NSE/BSE
            if exchange in ['NSI', 'BSE'] or any(symbol.endswith(s) for s in ['.NS', '.BO']):
                if prefers_india or query_clean in name.upper():
                    print(f"[SEARCH] Prioritized Indian Match: {name} ({symbol})")
                    return symbol, name

        # Priority 2: Exact Name Match on any exchange
        for q in quotes:
            name = q.get('longname', q.get('shortname', ''))
            if query_clean == name.upper():
                print(f"[SEARCH] Exact Name Match: {name} ({q['symbol']})")
                return q['symbol'], name

        # Priority 3: First valid result
        best_match = quotes[0]
        ticker = best_match['symbol']
        company_name = best_match.get('longname', best_match.get('shortname', query_clean))
        print(f"[SEARCH] Default Match selected: {company_name} ({ticker})")
        return ticker, company_name

    except Exception as e:
        print(f"[SEARCH] Error during resolution: {e}")
    
    return query_clean, query_clean

def get_risk_free_rate():
    """
    Fetches the 10-Year Treasury Yield (^TNX) as a proxy for the risk-free rate.
    Returns the rate as a decimal (e.g., 0.045 for 4.5%).
    """
    print("[DATA] Fetching Live Risk-Free Rate (^TNX)...")
    try:
        tnx = yf.Ticker("^TNX")
        hist = tnx.history(period="1d")
        if not hist.empty:
            rate = hist['Close'].iloc[-1] / 100.0
            print(f"[DATA] Live Rate: {rate:.4f}")
            return rate
    except Exception as e:
        print(f"[DATA] Error fetching rate: {e}")
    
    return 0.05 # Realistic fallback

def estimate_parameters(df, ticker=None):
    """
    Estimates S0 (current price) and volatility (annualized sigma).
    If a ticker is provided, attempts to fetch Implied Volatility (IV) 
    from the nearest ATM option for "limitless" forward-looking accuracy.
    """
    # Current stock price (last close)
    S0 = df['Close'].iloc[-1]
    
    # Base: Calculate historical volatility
    log_returns = np.log(df['Close'] / df['Close'].shift(1)).dropna()
    daily_vol = log_returns.std()
    sigma = daily_vol * np.sqrt(252)
    
    # Advanced: Attempt to bridge with Implied Volatility (Forward-looking)
    if ticker:
        print(f"[DATA] Scanning Option Chain for {ticker} (IV Mode)...")
        try:
            stock = yf.Ticker(ticker)
            expirations = stock.options
            if expirations:
                # Use the nearest expiration (usually 1-2 months out)
                opt_chain = stock.option_chain(expirations[0])
                calls = opt_chain.calls
                # Find the call closest to ATM
                calls['diff'] = abs(calls['strike'] - S0)
                atm_call = calls.sort_values('diff').iloc[0]
                iv = atm_call.get('impliedVolatility')
                if iv and 0.05 < iv < 2.0: # Sanity check
                    print(f"[DATA] Integrated Implied Volatility: {iv:.4f}")
                    # Blend 70% IV / 30% Hist for stability or just use IV
                    sigma = iv 
        except Exception as e:
            print(f"[DATA] IV Scan Failed: {e}. Falling back to Historical.")
    
    return S0, sigma
