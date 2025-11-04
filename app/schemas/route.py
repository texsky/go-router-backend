from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, time
from app.models.route import RouteType

class RouteStopBase(BaseModel):
    name: str
    latitude: float
    longitude: float
    estimated_time: Optional[time] = None
    stop_order: int

class RouteStopCreate(RouteStopBase):
    route_id: int

class RouteStopResponse(RouteStopBase):
    id: int
    route_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class RouteBase(BaseModel):
    name: str
    route_type: RouteType
    start_time: Optional[time] = None
    end_time: Optional[time] = None

class RouteCreate(RouteBase):
    school_id: int
    bus_id: Optional[int] = None
    stops: List[RouteStopBase] = []

class RouteUpdate(BaseModel):
    name: Optional[str] = None
    route_type: Optional[RouteType] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    bus_id: Optional[int] = None

class RouteResponse(RouteBase):
    id: int
    school_id: int
    bus_id: Optional[int] = None
    stops: List[RouteStopResponse] = []
    created_at: datetime
    
    class Config:
        from_attributes = True