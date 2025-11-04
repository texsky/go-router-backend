from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.notification import NotificationType, NotificationStatus

class NotificationBase(BaseModel):
    title: str
    message: str
    notification_type: NotificationType
    recipient_id: Optional[int] = None
    student_id: Optional[int] = None
    bus_id: Optional[int] = None
    route_id: Optional[int] = None

class NotificationCreate(NotificationBase):
    pass

class NotificationResponse(NotificationBase):
    id: int
    school_id: int
    sender_id: int
    status: NotificationStatus
    read_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True