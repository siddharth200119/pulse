from fastapi import Query
from src.models import Route, APIOutput
from src.logics.indian_mutual_funds import search_indian_mutual_funds

from src.models.financial import SchemeSearchResult
from typing import List

async def search_indian_mf(
    query: str = Query(..., description="e.g. HDFC, SBI"),
):
    """
    Search for Indian mutual fund schemes by name.
    """
    try:
        data = await search_indian_mutual_funds(query=query)
        return APIOutput.success(data=data, message="Search results retrieved successfully")
    except Exception as e:
        return APIOutput.failure(status_code=500, message=f"Internal server error: {str(e)}")

route = Route(
    function=search_indian_mf,
    method="GET",
    summary="Search Indian mutual funds",
    description="Search for Indian mutual fund schemes by name",
    response_model=APIOutput[List[SchemeSearchResult]]
)
