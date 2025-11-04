from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Bus(Base):
    __tablename__ = "buses"
    
    id = Column(Integer, primary_key=True, index=True)
    bus_number = Column(String, nullable=False)
    license_plate = Column(String, unique=True, nullable=False)
    capacity = Column(Integer, nullable=False)
    model = Column(String)
    year = Column(Integer)
    is_active = Column(Boolean, default=True)
    current_latitude = Column(Float)
    current_longitude = Column(Float)
    last_location_update = Column(DateTime(timezone=True))
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False)
    attendant_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    school = relationship("School", back_populates="buses")
    attendant = relationship("User", back_populates="bus_assignments")
    routes = relationship("Route", back_populates="bus")
    attendance_logs = relationship("Attendance", back_populates="bus")