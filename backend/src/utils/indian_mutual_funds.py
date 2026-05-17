import httpx
from typing import List, Dict, Any, Optional
from src.utils import logger

async def search_indian_mutual_funds_token(query: str) -> List[Dict[str, Any]]:
    """
    Search for mutual fund schemes by name.
    """
    url = "https://api.mfapi.in/mf/search"
    params = {"q": query}
    
    logger.info(f"Searching Indian Mutual Funds for query: '{query}'")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return data
    except Exception as e:
        logger.error(f"Error searching Indian Mutual Funds for '{query}': {str(e)}")
        raise RuntimeError(f"Failed to search mutual funds: {str(e)}")

async def is_indian_mutual_fund(scheme_code: str | int) -> bool:
    """
    Checks if a given code is a valid Indian Mutual Fund scheme code.
    """
    url = f"https://api.mfapi.in/mf/{scheme_code}/latest"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            if response.status_code == 200:
                data = response.json()
                return data.get("status") == "SUCCESS"
            return False
    except Exception:
        return False

async def fetch_indian_mutual_funds_data(
    scheme_code: str | int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Retrieve the historical NAV data for a specific scheme.
    """
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    params = {}
    
    if start_date:
        params["startDate"] = start_date
    if end_date:
        params["endDate"] = end_date
        
    logger.info(f"Fetching data for Indian Mutual Fund scheme '{scheme_code}'")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != "SUCCESS":
                raise ValueError(f"API returned non-success status: {data.get('status')}")
                
            return data
    except Exception as e:
        logger.error(f"Error fetching Indian Mutual Funds data for scheme '{scheme_code}': {str(e)}")
        raise RuntimeError(f"Failed to fetch mutual fund data: {str(e)}")
