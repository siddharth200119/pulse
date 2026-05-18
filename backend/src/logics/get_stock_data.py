import pandas as pd
import yfinance as yf
from datetime import datetime, timezone, timedelta
try:
    import zoneinfo
except ImportError:
    from backports import zoneinfo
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
    Used as a fallback when the DB is down or for exact matching issues.
    """
    if df is None or df.empty:
        return None

    # Ensure target_dt is UTC for comparison
    target_dt_utc = target_dt.astimezone(timezone.utc)

    if interval == "1m":
        # Ensure index is UTC
        if df.index.tz is None:
            # Assume naive is UTC if it comes from a source we trust, or localize then convert
            # But yfinance usually returns localized.
            idx_utc = df.index.tz_localize(timezone.utc)
        else:
            idx_utc = df.index.tz_convert(timezone.utc)

        # Find closest match within 5 minutes
        idx_pos = idx_utc.get_indexer([target_dt_utc], method='nearest')[0]
        if idx_pos != -1:
            closest_ts = idx_utc[idx_pos]
            diff = abs((closest_ts - target_dt_utc).total_seconds())
            if diff <= 300: # 5 minutes tolerance
                row = df.iloc[idx_pos]
                return {
                    "symbol": "", # Placeholder
                    "timestamp": closest_ts,
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                }
    else:
        # For 1d, we look for the date match
        for idx, row in df.iterrows():
            # Handle both date and datetime indices
            idx_date = idx.date() if hasattr(idx, 'date') else idx
            if idx_date == target_dt.date():
                return {
                    "symbol": "",
                    "timestamp": target_dt,
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                }
    return None

async def get_stock_data(symbol: str, target_dt: datetime, interval: str) -> FinancialDataResponse:
    """
    Main logic function to get stock data.
    """
    # 0. Smart Localization: If naive, localize to ticker's exchange timezone
    display_dt = target_dt
    if target_dt.tzinfo is None:
        try:
            ticker = yf.Ticker(symbol)
            tz_name = ticker.fast_info.get('timezone')
            if tz_name:
                display_dt = target_dt.replace(tzinfo=zoneinfo.ZoneInfo(tz_name))
                target_dt = display_dt.astimezone(timezone.utc)
                logger.info(f"Localized naive timestamp to {tz_name} -> {target_dt}")
            else:
                target_dt = target_dt.replace(tzinfo=timezone.utc)
                display_dt = target_dt
                logger.warning(f"Could not find timezone for {symbol}, defaulting to UTC")
        except Exception as e:
            target_dt = target_dt.replace(tzinfo=timezone.utc)
            display_dt = target_dt
            logger.warning(f"Error detecting timezone for {symbol}, defaulting to UTC: {e}")
    else:
        # Ensure it's in UTC for internal logic
        target_dt = target_dt.astimezone(timezone.utc)
        display_dt = target_dt

    # 1. Check Cache (Resilient to DB failure)
    row = check_cache(symbol, target_dt, interval)
    if row:
        logger.info(f"Cache HIT for {symbol} at {target_dt} ({interval})")
        return format_output(row, True, display_dt, interval)
        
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
        return format_output(row, False, display_dt, interval)
    
    # 5. Fallback: If DB is down and we couldn't read back, extract from the DF we just fetched
    fallback_row = find_closest_row(df, target_dt, interval)
    if fallback_row:
        fallback_row["symbol"] = symbol
        return format_output(fallback_row, False, display_dt, interval)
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
