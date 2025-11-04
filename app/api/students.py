from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_school_access
from app.schemas.student import StudentCreate, StudentUpdate, StudentResponse
from app.services.student_service import StudentService

router = APIRouter()

@router.get("/", response_model=List[StudentResponse])
async def get_students(
    school_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Get all students"""
    return StudentService.get_students(db, current_user, school_id=school_id, skip=skip, limit=limit)

@router.get("/{student_id}", response_model=StudentResponse)
async def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific student"""
    return StudentService.get_student(db, student_id, current_user)

@router.post("/", response_model=StudentResponse)
async def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Create a new student"""
    return StudentService.create_student(db, student_data, current_user)

@router.put("/{student_id}", response_model=StudentResponse)
async def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update a student"""
    return StudentService.update_student(db, student_id, student_data, current_user)

@router.delete("/{student_id}")
async def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Delete a student"""
    StudentService.delete_student(db, student_id, current_user)
    return {"message": "Student deleted successfully"}