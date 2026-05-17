from fastapi import Query
from src.models import Route, APIOutput
from src.logics.get_stock_data import get_mutual_fund_data
from datetime import datetime

from src.models.financial import FinancialDataResponse

async def get_mutual_fund(
    symbol: str = Query(..., description="e.g. VFIAX (Yahoo) or 125497 (Indian)"),
    date: str = Query(..., description="Format: YYYY-MM-DD")
):
    """
    Unified Mutual Fund API. Automatically routes to Yahoo Finance or Indian MFAPI.
    """
    try:
        dt = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return APIOutput.failure(status_code=400, message="Invalid date format. Must be YYYY-MM-DD")
        
    try:
        data = await get_mutual_fund_data(symbol=symbol, target_dt=dt)
        return APIOutput.success(data=data, message="Mutual fund data retrieved successfully")
    except ValueError as e:
        return APIOutput.failure(status_code=400, message=str(e))
    except RuntimeError as e:
        return APIOutput.failure(status_code=500, message=str(e))
    except Exception as e:
        return APIOutput.failure(status_code=500, message=f"Internal server error: {str(e)}")

route = Route(
    function=get_mutual_fund,
    method="GET",
    summary="Unified Mutual Fund API",
    description="Get data for Global (Yahoo) or Indian Mutual Funds",
    response_model=APIOutput[FinancialDataResponse]
)
