from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.attendance import AttendanceStatus, AttendanceType

class AttendanceBase(BaseModel):
    student_id: int
    bus_id: int
    route_id: int
    status: AttendanceStatus
    attendance_type: AttendanceType
    location_latitude: Optional[str] = None
    location_longitude: Optional[str] = None
    notes: Optional[str] = None
    qr_code_used: bool = False

class AttendanceCreate(AttendanceBase):
    pass

class AttendanceResponse(AttendanceBase):
    id: int
    attendant_id: int
    timestamp: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True