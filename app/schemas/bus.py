from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BusBase(BaseModel):
    bus_number: str
    license_plate: str
    capacity: int
    model: Optional[str] = None
    year: Optional[int] = None

class BusCreate(BusBase):
    school_id: int
    attendant_id: Optional[int] = None

class BusUpdate(BaseModel):
    bus_number: Optional[str] = None
    license_plate: Optional[str] = None
    capacity: Optional[int] = None
    model: Optional[str] = None
    year: Optional[int] = None
    attendant_id: Optional[int] = None
    is_active: Optional[bool] = None

class BusLocationUpdate(BaseModel):
    latitude: float
    longitude: float

class BusResponse(BusBase):
    id: int
    school_id: int
    attendant_id: Optional[int] = None
    is_active: bool
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    last_location_update: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True