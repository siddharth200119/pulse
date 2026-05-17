from pydantic import BaseModel

class FinancialDataResponse(BaseModel):
    symbol: str
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    cached: bool

class SchemeSearchResult(BaseModel):
    schemeCode: int
    schemeName: str
