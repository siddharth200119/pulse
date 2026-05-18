import pandas as pd
from datetime import datetime, timezone
from src.utils.database import get_db_cursor
from src.utils import logger

def check_cache(symbol: str, target_dt: datetime, interval: str):
    """Query the PostgreSQL cache for the requested symbol, target datetime, and interval."""
    try:
        with get_db_cursor() as cur:
            if interval == "1m":
                # Fuzzy match for 1m data within 5 minutes
                cur.execute("""
                    SELECT symbol, interval, timestamp, open, high, low, close, volume, fetched_at 
                    FROM stock_price_cache 
                    WHERE symbol = %s AND interval = %s 
                    AND timestamp >= %s - INTERVAL '5 minutes'
                    AND timestamp <= %s + INTERVAL '5 minutes'
                    ORDER BY ABS(EXTRACT(EPOCH FROM (timestamp - %s)))
                    LIMIT 1
                """, (symbol, interval, target_dt, target_dt, target_dt))
                return cur.fetchone()
            else:
                # For 1d data, match by date. Using UTC date as a safer default than hardcoded New York.
                cur.execute("""
                    SELECT symbol, interval, timestamp, open, high, low, close, volume, fetched_at 
                    FROM stock_price_cache 
                    WHERE symbol = %s AND interval = %s 
                    AND timestamp::date = %s
                """, (symbol, interval, target_dt.date()))
                return cur.fetchone()
    except Exception as e:
        logger.warning(f"Failed to check cache (DB might be down): {str(e)}")
        return None

from psycopg2.extras import execute_values

def add_cache(symbol: str, interval: str, df: pd.DataFrame):
    """Store the fetched pandas DataFrame in the Cache using high-performance batch inserts."""
    now = datetime.now(timezone.utc)
    data_to_insert = []
    
    for idx, pd_row in df.iterrows():
        # Skip invalid rows
        if pd.isna(pd_row.get('Open')) or pd.isna(pd_row.get('Close')):
            continue
        
        # Make sure the Pandas index is converted to a timezone-aware UTC datetime
        try:
            if not hasattr(idx, 'tzinfo') or idx.tzinfo is None:
                ts = pd.Timestamp(idx).tz_localize('UTC').to_pydatetime()
            else:
                ts = idx.astimezone(timezone.utc).to_pydatetime()
        except Exception:
            try:
                ts = idx.to_pydatetime().replace(tzinfo=timezone.utc)
            except Exception:
                ts = pd.Timestamp(idx).to_pydatetime().replace(tzinfo=timezone.utc)
            
        data_to_insert.append((
            symbol, 
            interval, 
            ts, 
            float(pd_row['Open']), 
            float(pd_row['High']), 
            float(pd_row['Low']), 
            float(pd_row['Close']), 
            int(pd_row['Volume']), 
            now
        ))

    if not data_to_insert:
        return

    try:
        with get_db_cursor() as cur:
            # Access the underlying raw cursor because execute_values 
            # doesn't work with our LoggingCursor wrapper
            raw_cur = cur._cursor
            execute_values(raw_cur, """
                INSERT INTO stock_price_cache (symbol, interval, timestamp, open, high, low, close, volume, fetched_at)
                VALUES %s
                ON CONFLICT (symbol, interval, timestamp) DO NOTHING
            """, data_to_insert)
            logger.info(f"Batched {len(data_to_insert)} rows into cache for {symbol}")
    except Exception as e:
        logger.warning(f"Failed to store fetched data in cache: {str(e)}")
