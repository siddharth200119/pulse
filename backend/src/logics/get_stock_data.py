import pandas as pd
from datetime import datetime, timezone, timedelta
from src.models.financial import FinancialDataResponse
from src.utils import logger
from src.utils.fetch_stock_data_yahoo import fetch_yahoo_data
from src.utils.stock_cache import check_cache, add_cache
from src.utils.indian_mutual_funds import is_indian_mutual_fund
from src.logics.indian_mutual_funds import get_indian_mf_data
from src.logics.utils import format_output

def find_closest_row(df: pd.DataFrame, target_dt: datetime, interval: str):
    """
    Finds the row in a DataFrame that matches the target_dt.
    Used as a fallback when the DB is down.
    """
    if interval == "1m":
        # For 1m, we look for an exact match or very close
        if target_dt in df.index:
            row = df.loc[target_dt]
            return {
                "symbol": "", # Placeholder
                "timestamp": target_dt,
                "open": row["Open"],
                "high": row["High"],
                "low": row["Low"],
                "close": row["Close"],
                "volume": row["Volume"]
            }
    else:
        # For 1d, we look for the date match
        for idx, row in df.iterrows():
            if idx.date() == target_dt.date():
                return {
                    "symbol": "",
                    "timestamp": target_dt,
                    "open": row["Open"],
                    "high": row["High"],
                    "low": row["Low"],
                    "close": row["Close"],
                    "volume": row["Volume"]
                }
    return None

async def get_stock_data(symbol: str, target_dt: datetime, interval: str) -> FinancialDataResponse:
    """
    Main logic function to get stock data.
    """
    # 1. Check Cache (Resilient to DB failure)
    row = check_cache(symbol, target_dt, interval)
    if row:
        logger.info(f"Cache HIT for {symbol} at {target_dt} ({interval})")
        return format_output(row, True, target_dt, interval)
        
    logger.info(f"Cache MISS or DB DOWN for {symbol} at {target_dt} ({interval}). Fetching from Yahoo Finance...")

    # 2. Fetch from Yahoo Finance
    try:
        df = fetch_yahoo_data(symbol, target_dt, interval)
    except Exception as e:
        logger.error(f"Yahoo API failed for {symbol}: {str(e)}")
        raise RuntimeError(f"Failed to fetch data from external provider: {str(e)}")

    if df is None or df.empty:
        raise ValueError(f"No data found for {symbol} near {target_dt.strftime('%Y-%m-%d')}")

    # 3. Store the fetched data in the Cache (Already in try-except)
    add_cache(symbol, interval, df)

    # 4. Read from cache again (Resilient)
    row = check_cache(symbol, target_dt, interval)
    if row:
        return format_output(row, False, target_dt, interval)
    
    # 5. Fallback: If DB is down and we couldn't read back, extract from the DF we just fetched
    fallback_row = find_closest_row(df, target_dt, interval)
    if fallback_row:
        fallback_row["symbol"] = symbol
        return format_output(fallback_row, False, target_dt, interval)
    else:
        raise ValueError(f"Market data not available for exactly {target_dt}")

async def get_mutual_fund_data(symbol: str, target_dt: datetime) -> FinancialDataResponse:
    """
    Unified logic for mutual funds.
    """
    if await is_indian_mutual_fund(symbol):
        logger.info(f"Detected Indian Mutual Fund: {symbol}")
        return await get_indian_mf_data(symbol, target_dt)
    
    logger.info(f"Treating as Global/Yahoo Mutual Fund: {symbol}")
    return await get_stock_data(symbol, target_dt, interval="1d")
