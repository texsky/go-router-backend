from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
from app.core.database import Base

class UserRole(str, Enum):
    ADMIN = "admin"
    SCHOOL_ADMIN = "school_admin"
    BUS_ATTENDANT = "bus_attendant"
    PARENT = "parent"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone_number = Column(String)
    role = Column(SQLEnum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    school = relationship("School", back_populates="users")
    bus_assignments = relationship("Bus", back_populates="attendant")
    children = relationship("Student", back_populates="parent")

    sent_notifications = relationship(
        "Notification",
        foreign_keys="[Notification.sender_id]",
        back_populates="sender"
    )

    received_notifications = relationship(
        "Notification",
        foreign_keys="[Notification.recipient_id]",
        back_populates="recipient"
    )
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
