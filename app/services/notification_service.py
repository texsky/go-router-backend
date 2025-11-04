from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.notification import Notification
from app.models.user import User, UserRole
from app.schemas.notification import NotificationCreate
from app.core.dependencies import check_school_access

class NotificationService:
    @staticmethod
    def create_notification(db: Session, notification_data: NotificationCreate, current_user: User) -> Notification:
        db_notification = Notification(
            **notification_data.dict(),
            school_id=current_user.school_id,
            sender_id=current_user.id
        )
        db.add(db_notification)
        db.commit()
        db.refresh(db_notification)
        return db_notification
    
    @staticmethod
    def get_notifications(
        db: Session, 
        current_user: User, 
        recipient_id: Optional[int] = None,
        skip: int = 0, 
        limit: int = 100
    ) -> List[Notification]:
        query = db.query(Notification)
        
        # Filter by role and access
        if current_user.role == UserRole.PARENT:
            # Parents only see notifications sent to them
            query = query.filter(
                (Notification.recipient_id == current_user.id) |
                (Notification.recipient_id.is_(None))  # Broadcast messages
            )
            query = query.filter(Notification.school_id == current_user.school_id)
        elif current_user.role != UserRole.ADMIN:
            # School staff see all notifications in their school
            query = query.filter(Notification.school_id == current_user.school_id)
        
        if recipient_id:
            query = query.filter(Notification.recipient_id == recipient_id)
        
        return query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def mark_as_read(db: Session, notification_id: int, current_user: User) -> Notification:
        notification = db.query(Notification).filter(Notification.id == notification_id).first()
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        # Only recipient can mark as read
        if notification.recipient_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        notification.status = "read"
        notification.read_at = db.execute("SELECT NOW()").scalar()
        db.commit()
        db.refresh(notification)
        return notification
    
    @staticmethod
    def send_broadcast_notification(
        db: Session, 
        title: str, 
        message: str, 
        notification_type: str,
        current_user: User
    ) -> List[Notification]:
        if current_user.role not in [UserRole.ADMIN, UserRole.SCHOOL_ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to send broadcast"
            )
        
        # Get all users in the school
        query = db.query(User).filter(User.school_id == current_user.school_id)
        users = query.all()
        
        notifications = []
        for user in users:
            notification = Notification(
                title=title,
                message=message,
                notification_type=notification_type,
                school_id=current_user.school_id,
                sender_id=current_user.id,
                recipient_id=user.id
            )
            db.add(notification)
            notifications.append(notification)
        
        db.commit()
        return notifications