from datetime import datetime, timezone
from src.models.financial import FinancialDataResponse
from src.utils import logger
from src.utils.fetch_stock_data_yahoo import fetch_yahoo_data
from src.utils.stock_cache import check_cache, add_cache
from src.utils.indian_mutual_funds import is_indian_mutual_fund
from src.logics.indian_mutual_funds import get_indian_mf_data

from src.logics.utils import format_output

async def get_stock_data(symbol: str, target_dt: datetime, interval: str) -> FinancialDataResponse:
    """
    Main logic function to get stock data.
    """
    # 1. Check Cache
    row = check_cache(symbol, target_dt, interval)
    if row:
        logger.info(f"Cache HIT for {symbol} at {target_dt} ({interval})")
        return format_output(row, True, target_dt, interval)
        
    logger.info(f"Cache MISS for {symbol} at {target_dt} ({interval}). Fetching from Yahoo Finance...")

    # 2. Fetch from Yahoo Finance
    try:
        df = fetch_yahoo_data(symbol, target_dt, interval)
    except Exception as e:
        logger.error(f"Yahoo API failed for {symbol}: {str(e)}")
        raise RuntimeError(f"Failed to fetch data from external provider: {str(e)}")

    if df is None or df.empty:
        raise ValueError(f"No data found for {symbol} near {target_dt.strftime('%Y-%m-%d')}")

    # 3. Store the fetched data in the Cache
    add_cache(symbol, interval, df)

    # 4. Read from cache again to ensure we return the exact format/point we requested
    row = check_cache(symbol, target_dt, interval)
    if row:
        return format_output(row, False, target_dt, interval)
    else:
        raise ValueError(f"Market data not available for exactly {target_dt}")

async def get_mutual_fund_data(symbol: str, target_dt: datetime) -> FinancialDataResponse:
    """
    Unified logic for mutual funds. Automatically detects if it's an Indian Mutual Fund
    by checking the scheme code against mfapi.in, otherwise falls back to Yahoo Finance.
    """
    # Try to see if it's an Indian Mutual Fund first
    if await is_indian_mutual_fund(symbol):
        logger.info(f"Detected Indian Mutual Fund: {symbol}")
        return await get_indian_mf_data(symbol, target_dt)
    
    # Otherwise, treat as a standard US/Global Mutual Fund via Yahoo
    logger.info(f"Treating as Global/Yahoo Mutual Fund: {symbol}")
    return await get_stock_data(symbol, target_dt, interval="1d")
