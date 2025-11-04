from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class School(Base):
    __tablename__ = "schools"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(Text)
    phone_number = Column(String)
    email = Column(String)
    website = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    users = relationship("User", back_populates="school")
    buses = relationship("Bus", back_populates="school")
    routes = relationship("Route", back_populates="school")
    students = relationship("Student", back_populates="school")
    notifications = relationship("Notification", back_populates="school")
    branding_config = relationship("BrandingConfig", back_populates="school", uselist=False)
    subscription = relationship("Subscription", back_populates="school", uselist=False)