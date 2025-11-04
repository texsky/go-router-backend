from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.subscription import PlanType, SubscriptionStatus

class SubscriptionBase(BaseModel):
    plan_type: PlanType
    monthly_price: Decimal
    max_buses: int
    max_students: int
    end_date: Optional[datetime] = None

class SubscriptionCreate(SubscriptionBase):
    school_id: int

class SubscriptionUpdate(BaseModel):
    plan_type: Optional[PlanType] = None
    status: Optional[SubscriptionStatus] = None
    monthly_price: Optional[Decimal] = None
    max_buses: Optional[int] = None
    max_students: Optional[int] = None
    end_date: Optional[datetime] = None

class SubscriptionResponse(SubscriptionBase):
    id: int
    school_id: int
    status: SubscriptionStatus
    start_date: datetime
    last_payment_date: Optional[datetime] = None
    next_payment_date: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True