from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Enum as SQLEnum, Time
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
from app.core.database import Base

class RouteType(str, Enum):
    MORNING = "morning"
    EVENING = "evening"

class Route(Base):
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    route_type = Column(SQLEnum(RouteType), nullable=False)
    start_time = Column(Time)
    end_time = Column(Time)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False)
    bus_id = Column(Integer, ForeignKey("buses.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    school = relationship("School", back_populates="routes")
    bus = relationship("Bus", back_populates="routes")
    stops = relationship("RouteStop", back_populates="route", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="route")

class RouteStop(Base):
    __tablename__ = "route_stops"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    estimated_time = Column(Time)
    stop_order = Column(Integer, nullable=False)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    route = relationship("Route", back_populates="stops")