import pandas as pd
from datetime import datetime, timezone
from typing import Dict, Any, List
from src.models.financial import FinancialDataResponse
from src.utils import logger
from src.utils.indian_mutual_funds import search_indian_mutual_funds_token, fetch_indian_mutual_funds_data
from src.utils.stock_cache import check_cache, add_cache
from src.logics.utils import format_output

async def search_indian_mutual_funds(query: str) -> List[Dict[str, Any]]:
    """
    Search for mutual fund schemes by name.
    """
    return await search_indian_mutual_funds_token(query)

async def get_indian_mf_data(scheme_code: str, target_dt: datetime) -> FinancialDataResponse:
    """
    Get Indian Mutual Fund NAV data.
    Checks cache first, falls back to API, stores result in cache, and handles errors.
    The response format is kept consistent with Yahoo data by mapping NAV to OHLC.
    """
    symbol = str(scheme_code)
    interval = "1d"
    
    # 1. Check Cache
    row = check_cache(symbol, target_dt, interval)
    if row:
        logger.info(f"Cache HIT for Indian MF {symbol} at {target_dt}")
        return format_output(row, True, target_dt, interval)
        
    logger.info(f"Cache MISS for Indian MF {symbol} at {target_dt}. Fetching from MFAPI...")

    # 2. Fetch from mfapi.in
    try:
        api_data = await fetch_indian_mutual_funds_data(scheme_code)
    except Exception as e:
        logger.error(f"Indian MF API failed for {symbol}: {str(e)}")
        raise RuntimeError(f"Failed to fetch data from external provider: {str(e)}")

    if not api_data or not api_data.get('data'):
        raise ValueError(f"No data found for {symbol} near {target_dt.strftime('%Y-%m-%d')}")

    # 3. Store the fetched data in the Cache
    # We must construct a DataFrame matching the Yahoo format for `add_cache`
    rows = []
    for item in api_data.get('data', []):
        try:
            # The API returns date as DD-MM-YYYY
            dt = datetime.strptime(item['date'], "%d-%m-%Y")
            nav = float(item['nav'])
            rows.append({
                "Date": dt,
                "Open": nav,
                "High": nav,
                "Low": nav,
                "Close": nav,
                "Volume": 0
            })
        except Exception:
            continue
            
    df = pd.DataFrame(rows)
    if not df.empty:
        df.set_index("Date", inplace=True)
        add_cache(symbol, interval, df)

    # 4. Read from cache again to ensure we return the exact format/point we requested
    row = check_cache(symbol, target_dt, interval)
    if row:
        return format_output(row, False, target_dt, interval)
    else:
        raise ValueError(f"Market data not available for exactly {target_dt}")
