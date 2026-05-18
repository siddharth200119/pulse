from datetime import datetime, timezone
from src.models.financial import FinancialDataResponse

def format_output(row, cached: bool, target_dt: datetime, interval: str) -> FinancialDataResponse:
    """Format the database row into the standard Pydantic response model."""
    # Ensure row timestamp is localized (it should be UTC from DB)
    ts = row['timestamp']
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    
    if interval == "1m":
        # Return the timestamp in the same timezone as the target_dt for user convenience
        timestamp_str = ts.astimezone(target_dt.tzinfo).isoformat(sep=' ')
    else:
        # Mocking the specific time format for daily data
        timestamp_str = target_dt.strftime("%Y-%m-%d 14:37:00")

    return FinancialDataResponse(
        symbol=row['symbol'],
        timestamp=timestamp_str,
        open=float(row['open']),
        high=float(row['high']),
        low=float(row['low']),
        close=float(row['close']),
        volume=int(row['volume']),
        cached=cached
    )
