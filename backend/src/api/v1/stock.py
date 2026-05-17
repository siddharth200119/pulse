from fastapi import Query
from src.models import Route, APIOutput
from src.logics.get_stock_data import get_stock_data
from datetime import datetime, timezone

from src.models.financial import FinancialDataResponse

async def get_stock(
    symbol: str = Query(..., description="e.g. AAPL, TSLA"),
    datetime_str: str = Query(..., alias="datetime", description="Format: YYYY-MM-DD HH:MM:SS (UTC), must be within last 7 days")
):
    """
    Get stock data for a given symbol and datetime.
    """
    try:
        dt = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return APIOutput.failure(status_code=400, message="Invalid datetime format. Must be YYYY-MM-DD HH:MM:SS")
        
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
