from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, unique=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    date_of_birth = Column(Date)
    grade = Column(String)
    emergency_contact = Column(String)
    is_active = Column(Boolean, default=True)
    qr_code = Column(String, unique=True)  # For QR-based attendance
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    school = relationship("School", back_populates="students")
    parent = relationship("User", back_populates="children")
    route = relationship("Route", back_populates="students")
    attendance_logs = relationship("Attendance", back_populates="student")
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"