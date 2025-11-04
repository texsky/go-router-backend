from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base

class BrandingConfig(Base):
    __tablename__ = "branding_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False, unique=True)
    logo_url = Column(String)
    primary_color = Column(String, default="#2563eb")
    secondary_color = Column(String, default="#64748b")
    accent_color = Column(String, default="#f59e0b")
    app_name = Column(String, default="Bus Tracker")
    features = Column(JSON, default={})  # Feature flags
    
    # Feature flags
    enable_qr_attendance = Column(Boolean, default=True)
    enable_parent_notifications = Column(Boolean, default=True)
    enable_real_time_tracking = Column(Boolean, default=True)
    enable_route_optimization = Column(Boolean, default=False)
    
    # Relationships
    school = relationship("School", back_populates="branding_config")