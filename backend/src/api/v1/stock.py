from fastapi import Query
from src.models import Route, APIOutput
from src.logics.get_stock_data import get_stock_data
from datetime import datetime, timezone

from src.models.financial import FinancialDataResponse

async def get_stock(
    symbol: str = Query(..., description="e.g. AAPL, RELIANCE.NS"),
    datetime_str: str = Query(..., alias="datetime", description="Format: YYYY-MM-DD HH:MM:SS (e.g. 2026-05-13 14:37:00). If no offset, exchange local time is assumed.")
):
    """
    Get stock data for a given symbol and datetime.
    Supports ISO 8601 strings. If no timezone is provided, it will be localized 
    based on the stock's exchange timezone.
    """
    try:
        # datetime.fromisoformat handles space as separator and timezone offsets
        dt = datetime.fromisoformat(datetime_str)
    except ValueError:
        return APIOutput.failure(
            status_code=400, 
            message="Invalid datetime format. Use YYYY-MM-DD HH:MM:SS or ISO 8601 with offset."
        )
        
    try:
        data = await get_stock_data(symbol=symbol, target_dt=dt, interval="1m")
        return APIOutput.success(data=data, message="Stock data retrieved successfully")
    except ValueError as e:
        return APIOutput.failure(status_code=400, message=str(e))
    except RuntimeError as e:
        return APIOutput.failure(status_code=500, message=str(e))
    except Exception as e:
        return APIOutput.failure(status_code=500, message=f"Internal server error: {str(e)}")

route = Route(
    function=get_stock,
    method="GET",
    summary="Get stock data",
    description="Returns stock data for a given symbol and datetime",
    response_model=APIOutput[FinancialDataResponse]
)
