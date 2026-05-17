from pydantic import BaseModel
from typing import Dict, Any, Optional

class ResourceUsage(BaseModel):
    usage_percent: float

class RAMUsage(BaseModel):
    total_gb: float
    used_gb: float
    available_gb: float
    usage_percent: float

class DiskUsage(BaseModel):
    total_gb: float
    used_gb: float
    free_gb: float
    usage_percent: float

class HealthStatus(BaseModel):
    status: str
    latency_ms: float
    error: Optional[str] = None

class ServerStats(BaseModel):
    cpu: ResourceUsage
    ram: RAMUsage
    disk: DiskUsage
    database: Dict[str, Any] # db_health and redis_health have slightly different structures sometimes
    redis: Dict[str, Any]
