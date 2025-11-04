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
async def get_parents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Get all parents"""
    query = db.query(User).filter(User.role == UserRole.PARENT)
    
    # Filter by school for non-admin users
    if current_user.role != UserRole.ADMIN:
        query = query.filter(User.school_id == current_user.school_id)
    
    return query.offset(skip).limit(limit).all()

@router.get("/{parent_id}", response_model=UserResponse)
async def get_parent(
    parent_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Get a specific parent"""
    parent = db.query(User).filter(
        User.id == parent_id,
        User.role == UserRole.PARENT
    ).first()
    
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    
    # Check school access
    if current_user.role != UserRole.ADMIN and parent.school_id != current_user.school_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return parent

@router.post("/", response_model=UserResponse)
async def create_parent(
    parent_data: RegisterRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Create a new parent"""
    # Ensure role is set to PARENT
    parent_data.role = UserRole.PARENT
    
    # Set school_id for non-admin users
    if current_user.role != UserRole.ADMIN:
        parent_data.school_id = current_user.school_id
    
    return AuthService.create_user(db, parent_data)

@router.put("/{parent_id}", response_model=UserResponse)
async def update_parent(
    parent_id: int,
    parent_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Update a parent"""
    parent = db.query(User).filter(
        User.id == parent_id,
        User.role == UserRole.PARENT
    ).first()
    
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    
    # Check school access
    if current_user.role != UserRole.ADMIN and parent.school_id != current_user.school_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = parent_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(parent, field, value)
    
    db.commit()
    db.refresh(parent)
    return parent

@router.delete("/{parent_id}")
async def delete_parent(
    parent_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Delete a parent"""
    parent = db.query(User).filter(
        User.id == parent_id,
        User.role == UserRole.PARENT
    ).first()
    
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    
    # Check school access
    if current_user.role != UserRole.ADMIN and parent.school_id != current_user.school_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    db.delete(parent)
    db.commit()
    return {"message": "Parent deleted successfully"}