from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.notification import NotificationCreate, NotificationResponse
from app.services.notification_service import NotificationService

router = APIRouter()

@router.get("/", response_model=List[NotificationResponse])
async def get_notifications(
    recipient_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get notifications"""
    return NotificationService.get_notifications(
        db, current_user, recipient_id=recipient_id, skip=skip, limit=limit
    )

@router.post("/", response_model=NotificationResponse)
async def create_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Send a notification"""
    return NotificationService.create_notification(db, notification_data, current_user)

@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Mark notification as read"""
    return NotificationService.mark_as_read(db, notification_id, current_user)

@router.post("/broadcast", response_model=List[NotificationResponse])
async def send_broadcast_notification(
    title: str = Query(...),
    message: str = Query(...),
    notification_type: str = Query("announcement"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Send broadcast notification to all users in school"""
    return NotificationService.send_broadcast_notification(
        db, title, message, notification_type, current_user
    )