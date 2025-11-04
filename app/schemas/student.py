from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date

class StudentBase(BaseModel):
    student_id: str
    first_name: str
    last_name: str
    date_of_birth: Optional[date] = None
    grade: Optional[str] = None
    emergency_contact: Optional[str] = None

class StudentCreate(StudentBase):
    school_id: int
    parent_id: int
    route_id: Optional[int] = None

class StudentUpdate(BaseModel):
    student_id: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    grade: Optional[str] = None
    emergency_contact: Optional[str] = None
    route_id: Optional[int] = None
    is_active: Optional[bool] = None

class StudentResponse(StudentBase):
    id: int
    school_id: int
    parent_id: int
    route_id: Optional[int] = None
    is_active: bool
    qr_code: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True