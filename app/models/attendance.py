from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
from app.core.database import Base

class AttendanceStatus(str, Enum):
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"

class AttendanceType(str, Enum):
    BOARDING = "boarding"
    ALIGHTING = "alighting"

class Attendance(Base):
    __tablename__ = "attendance"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    bus_id = Column(Integer, ForeignKey("buses.id"), nullable=False)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    attendant_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(AttendanceStatus), nullable=False)
    attendance_type = Column(SQLEnum(AttendanceType), nullable=False)
    location_latitude = Column(String)
    location_longitude = Column(String)
    notes = Column(String)
    qr_code_used = Column(Boolean, default=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    student = relationship("Student", back_populates="attendance_logs")
    bus = relationship("Bus", back_populates="attendance_logs")
    route = relationship("Route")
    attendant = relationship("User")