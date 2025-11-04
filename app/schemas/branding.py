from pydantic import BaseModel
from typing import Optional, Dict, Any

class BrandingConfigBase(BaseModel):
    logo_url: Optional[str] = None
    primary_color: str = "#2563eb"
    secondary_color: str = "#64748b"
    accent_color: str = "#f59e0b"
    app_name: str = "Bus Tracker"
    features: Dict[str, Any] = {}
    enable_qr_attendance: bool = True
    enable_parent_notifications: bool = True
    enable_real_time_tracking: bool = True
    enable_route_optimization: bool = False

class BrandingConfigUpdate(BaseModel):
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    accent_color: Optional[str] = None
    app_name: Optional[str] = None
    features: Optional[Dict[str, Any]] = None
    enable_qr_attendance: Optional[bool] = None
    enable_parent_notifications: Optional[bool] = None
    enable_real_time_tracking: Optional[bool] = None
    enable_route_optimization: Optional[bool] = None

class BrandingConfigResponse(BrandingConfigBase):
    id: int
    school_id: int
    
    class Config:
        from_attributes = True