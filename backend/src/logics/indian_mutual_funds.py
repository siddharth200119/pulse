import pandas as pd
from datetime import datetime, timezone
from typing import Dict, Any, List
from src.models.financial import FinancialDataResponse
from src.utils import logger
from src.utils.indian_mutual_funds import search_indian_mutual_funds_token, fetch_indian_mutual_funds_data
from src.utils.stock_cache import check_cache, add_cache
from src.logics.utils import format_output

def find_closest_nav(api_data: Dict[str, Any], target_dt: datetime):
    """Fallback to find the NAV in the raw API response if DB is down."""
    target_date_str = target_dt.strftime("%d-%m-%Y")
    for item in api_data.get('data', []):
        if item['date'] == target_date_str:
            return float(item['nav'])
    return None

async def search_indian_mutual_funds(query: str) -> List[Dict[str, Any]]:
    """
    Search for mutual fund schemes by name.
    """
    return await search_indian_mutual_funds_token(query)

async def get_indian_mf_data(scheme_code: str, target_dt: datetime) -> FinancialDataResponse:
    """
    Get Indian Mutual Fund NAV data.
    """
    symbol = str(scheme_code)
    interval = "1d"
    
    # 1. Check Cache (Resilient)
    row = check_cache(symbol, target_dt, interval)
    if row:
        logger.info(f"Cache HIT for Indian MF {symbol} at {target_dt}")
        return format_output(row, True, target_dt, interval)
        
    logger.info(f"Cache MISS or DB DOWN for Indian MF {symbol} at {target_dt}. Fetching from MFAPI...")

    # 2. Fetch from mfapi.in
    try:
        api_data = await fetch_indian_mutual_funds_data(scheme_code)
    except Exception as e:
        logger.error(f"Indian MF API failed for {symbol}: {str(e)}")
        raise RuntimeError(f"Failed to fetch data from external provider: {str(e)}")

    if not api_data or not api_data.get('data'):
        raise ValueError(f"No data found for {symbol} near {target_dt.strftime('%Y-%m-%d')}")

    # 3. Store in Cache (Try-Except inside add_cache)
    rows = []
    for item in api_data.get('data', []):
        try:
            dt = datetime.strptime(item['date'], "%d-%m-%Y")
            nav = float(item['nav'])
            rows.append({
                "Date": dt, "Open": nav, "High": nav, "Low": nav, "Close": nav, "Volume": 0
            })
        except Exception:
            continue
            
    df = pd.DataFrame(rows)
    if not df.empty:
        df.set_index("Date", inplace=True)
        add_cache(symbol, interval, df)

    # 4. Read from cache again (Resilient)
    row = check_cache(symbol, target_dt, interval)
    if row:
        return format_output(row, False, target_dt, interval)
    
    # 5. Fallback: If DB is down, extract from the API response directly
    nav = find_closest_nav(api_data, target_dt)
    if nav is not None:
        fallback_row = {
            "symbol": symbol,
            "timestamp": target_dt,
            "open": nav, "high": nav, "low": nav, "close": nav,
            "volume": 0
        }
        return format_output(fallback_row, False, target_dt, interval)
    else:
        raise ValueError(f"Market data not available for exactly {target_dt}")
