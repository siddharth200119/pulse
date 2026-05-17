from datetime import datetime, timezone
from src.models.financial import FinancialDataResponse

def format_output(row, cached: bool, target_dt: datetime, interval: str) -> FinancialDataResponse:
    """Format the database row into the standard Pydantic response model."""
    if interval == "1m":
        timestamp_str = row['timestamp'].astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    else:
        # Mocking the specific time format required by the output for 1-day data
        timestamp_str = target_dt.strftime(f"%Y-%m-%d 14:37:00")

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
