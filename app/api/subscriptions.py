from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse
from app.services.subscription_service import SubscriptionService

router = APIRouter()

@router.get("/", response_model=List[SubscriptionResponse])
async def get_subscriptions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin())
):
    """Get all subscriptions (admin only)"""
    return SubscriptionService.get_subscriptions(db, current_user, skip=skip, limit=limit)

@router.get("/{school_id}", response_model=SubscriptionResponse)
async def get_subscription(
    school_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get subscription for a specific school"""
    return SubscriptionService.get_subscription(db, school_id, current_user)

@router.post("/", response_model=SubscriptionResponse)
async def create_subscription(
    subscription_data: SubscriptionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin())
):
    """Create a new subscription (admin only)"""
    return SubscriptionService.create_subscription(db, subscription_data, current_user)

@router.put("/{school_id}", response_model=SubscriptionResponse)
async def update_subscription(
    school_id: int,
    subscription_data: SubscriptionUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin())
):
    """Update a subscription (admin only)"""
    return SubscriptionService.update_subscription(db, school_id, subscription_data, current_user)