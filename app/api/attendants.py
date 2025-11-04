from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_school_admin
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.auth import RegisterRequest
from app.services.auth_service import AuthService
from app.models.user import User, UserRole

router = APIRouter()

@router.get("/", response_model=List[UserResponse])
async def get_attendants(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Get all bus attendants"""
    query = db.query(User).filter(User.role == UserRole.BUS_ATTENDANT)
    
    # Filter by school for non-admin users
    if current_user.role != UserRole.ADMIN:
        query = query.filter(User.school_id == current_user.school_id)
    
    return query.offset(skip).limit(limit).all()

@router.get("/{attendant_id}", response_model=UserResponse)
async def get_attendant(
    attendant_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Get a specific bus attendant"""
    attendant = db.query(User).filter(
        User.id == attendant_id,
        User.role == UserRole.BUS_ATTENDANT
    ).first()
    
    if not attendant:
        raise HTTPException(status_code=404, detail="Attendant not found")
    
    # Check school access
    if current_user.role != UserRole.ADMIN and attendant.school_id != current_user.school_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return attendant

@router.post("/", response_model=UserResponse)
async def create_attendant(
    attendant_data: RegisterRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Create a new bus attendant"""
    # Ensure role is set to BUS_ATTENDANT
    attendant_data.role = UserRole.BUS_ATTENDANT
    
    # Set school_id for non-admin users
    if current_user.role != UserRole.ADMIN:
        attendant_data.school_id = current_user.school_id
    
    return AuthService.create_user(db, attendant_data)

@router.put("/{attendant_id}", response_model=UserResponse)
async def update_attendant(
    attendant_id: int,
    attendant_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Update a bus attendant"""
    attendant = db.query(User).filter(
        User.id == attendant_id,
        User.role == UserRole.BUS_ATTENDANT
    ).first()
    
    if not attendant:
        raise HTTPException(status_code=404, detail="Attendant not found")
    
    # Check school access
    if current_user.role != UserRole.ADMIN and attendant.school_id != current_user.school_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = attendant_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(attendant, field, value)
    
    db.commit()
    db.refresh(attendant)
    return attendant

@router.delete("/{attendant_id}")
async def delete_attendant(
    attendant_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Delete a bus attendant"""
    attendant = db.query(User).filter(
        User.id == attendant_id,
        User.role == UserRole.BUS_ATTENDANT
    ).first()
    
    if not attendant:
        raise HTTPException(status_code=404, detail="Attendant not found")
    
    # Check school access
    if current_user.role != UserRole.ADMIN and attendant.school_id != current_user.school_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    db.delete(attendant)
    db.commit()
    return {"message": "Attendant deleted successfully"}