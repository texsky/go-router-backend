from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin, require_school_admin
from app.schemas.school import SchoolCreate, SchoolUpdate, SchoolResponse
from app.services.school_service import SchoolService

router = APIRouter()

@router.get("/", response_model=List[SchoolResponse])
async def get_schools(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get all schools (admin) or user's school"""
    return SchoolService.get_schools(db, current_user, skip=skip, limit=limit)

@router.get("/{school_id}", response_model=SchoolResponse)
async def get_school(
    school_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific school"""
    return SchoolService.get_school(db, school_id, current_user)

@router.post("/", response_model=SchoolResponse)
async def create_school(
    school_data: SchoolCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin())
):
    """Create a new school (admin only)"""
    return SchoolService.create_school(db, school_data)

@router.put("/{school_id}", response_model=SchoolResponse)
async def update_school(
    school_id: int,
    school_data: SchoolUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Update a school"""
    return SchoolService.update_school(db, school_id, school_data, current_user)

@router.delete("/{school_id}")
async def delete_school(
    school_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin())
):
    """Delete a school (admin only)"""
    SchoolService.delete_school(db, school_id, current_user)
    return {"message": "School deleted successfully"}