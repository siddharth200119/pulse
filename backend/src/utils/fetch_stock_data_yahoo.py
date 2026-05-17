import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from src.utils import logger

def fetch_yahoo_data(symbol: str, target_dt: datetime, interval: str) -> pd.DataFrame:
    """
    Fetches historical data from Yahoo Finance without interacting with the database.
    
    Args:
        symbol: The stock or mutual fund symbol (e.g. 'AAPL', 'VFIAX')
        target_dt: The target datetime around which to fetch data
        interval: The data interval (e.g. '1m', '1d')
        
    Returns:
        A pandas DataFrame containing the OHLCV data.
    """
    logger.info(f"Fetching data from Yahoo Finance for {symbol} at {target_dt} ({interval})")
    
    try:
        ticker = yf.Ticker(symbol)
        
        if interval == "1m":
            # For 1m data, fetch a window around the target date to ensure we get data
            start_date = (target_dt - timedelta(days=2)).strftime("%Y-%m-%d")
            end_date = (target_dt + timedelta(days=2)).strftime("%Y-%m-%d")
        else:
            # For 1d data, fetch a wider window
            start_date = (target_dt - timedelta(days=5)).strftime("%Y-%m-%d")
            end_date = (target_dt + timedelta(days=5)).strftime("%Y-%m-%d")
            
        df = ticker.history(start=start_date, end=end_date, interval=interval)
        return df
        
    except Exception as e:
        logger.error(f"Error fetching from yfinance for {symbol}: {e}")
        raise e
