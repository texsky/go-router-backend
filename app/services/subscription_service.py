from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List
from app.models.subscription import Subscription
from app.models.user import User, UserRole
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate

class SubscriptionService:
    @staticmethod
    def get_subscription(db: Session, school_id: int, current_user: User) -> Subscription:
        if current_user.role != UserRole.ADMIN and current_user.school_id != school_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        subscription = db.query(Subscription).filter(Subscription.school_id == school_id).first()
        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subscription not found"
            )
        
        return subscription
    
    @staticmethod
    def get_subscriptions(db: Session, current_user: User, skip: int = 0, limit: int = 100) -> List[Subscription]:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only administrators can view all subscriptions"
            )
        
        return db.query(Subscription).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_subscription(db: Session, subscription_data: SubscriptionCreate, current_user: User) -> Subscription:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only administrators can create subscriptions"
            )
        
        # Check if subscription already exists
        if db.query(Subscription).filter(Subscription.school_id == subscription_data.school_id).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subscription already exists for this school"
            )
        
        db_subscription = Subscription(**subscription_data.dict())
        db.add(db_subscription)
        db.commit()
        db.refresh(db_subscription)
        return db_subscription
    
    @staticmethod
    def update_subscription(
        db: Session, 
        school_id: int, 
        subscription_data: SubscriptionUpdate, 
        current_user: User
    ) -> Subscription:
        subscription = SubscriptionService.get_subscription(db, school_id, current_user)
        
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only administrators can update subscriptions"
            )
        
        update_data = subscription_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(subscription, field, value)
        
        db.commit()
        db.refresh(subscription)
        return subscription