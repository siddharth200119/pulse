import pandas as pd
from datetime import datetime, timezone
from src.utils.database import get_db_cursor
from src.utils import logger

def check_cache(symbol: str, target_dt: datetime, interval: str):
    """Query the PostgreSQL cache for the requested symbol, target datetime, and interval."""
    try:
        with get_db_cursor() as cur:
            if interval == "1m":
                cur.execute("""
                    SELECT * FROM stock_price_cache 
                    WHERE symbol = %s AND interval = %s AND timestamp = %s
                """, (symbol, interval, target_dt))
                return cur.fetchone()
            else:
                # For 1d data, we match the local Eastern Time date.
                cur.execute("""
                    SELECT * FROM stock_price_cache 
                    WHERE symbol = %s AND interval = %s 
                    AND DATE(timestamp AT TIME ZONE 'America/New_York') = %s
                """, (symbol, interval, target_dt.date()))
                return cur.fetchone()
    except Exception as e:
        logger.warning(f"Failed to check cache (DB might be down): {str(e)}")
        return None

def add_cache(symbol: str, interval: str, df: pd.DataFrame):
    """Store the fetched pandas DataFrame in the Cache."""
    now = datetime.now(timezone.utc)
    try:
        with get_db_cursor() as cur:
            for idx, pd_row in df.iterrows():
                # Skip invalid rows
                if pd.isna(pd_row.get('Open')) or pd.isna(pd_row.get('Close')):
                    continue
                
                # Make sure the Pandas index is converted to a timezone-aware UTC datetime
                try:
                    if idx.tzinfo is None:
                        ts = idx.tz_localize('America/New_York').astimezone(timezone.utc).to_pydatetime()
                    else:
                        ts = idx.astimezone(timezone.utc).to_pydatetime()
                except Exception:
                    ts = idx.to_pydatetime().replace(tzinfo=timezone.utc)
                    
                open_p = float(pd_row['Open'])
                high_p = float(pd_row['High'])
                low_p = float(pd_row['Low'])
                close_p = float(pd_row['Close'])
                vol = int(pd_row['Volume'])
                
                # Upsert into PostgreSQL
                cur.execute("""
                    INSERT INTO stock_price_cache (symbol, interval, timestamp, open, high, low, close, volume, fetched_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (symbol, interval, timestamp) DO NOTHING
                """, (symbol, interval, ts, open_p, high_p, low_p, close_p, vol, now))
    except Exception as e:
        logger.warning(f"Failed to store fetched data in cache: {str(e)}")
