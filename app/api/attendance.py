from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.attendance import AttendanceCreate, AttendanceResponse
from app.schemas.student import StudentResponse
from app.services.attendance_service import AttendanceService

router = APIRouter()

@router.get("/", response_model=List[AttendanceResponse])
async def get_attendance_logs(
    student_id: Optional[int] = Query(None),
    bus_id: Optional[int] = Query(None),
    date_filter: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get attendance logs with optional filters"""
    return AttendanceService.get_attendance_logs(
        db, current_user, student_id=student_id, bus_id=bus_id, 
        date_filter=date_filter, skip=skip, limit=limit
    )

@router.get("/{attendance_id}", response_model=AttendanceResponse)
async def get_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific attendance record"""
    return AttendanceService.get_attendance(db, attendance_id, current_user)

@router.post("/", response_model=AttendanceResponse)
async def create_attendance(
    attendance_data: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Record student attendance"""
    return AttendanceService.create_attendance(db, attendance_data, current_user)

@router.post("/verify-qr/{qr_code}", response_model=StudentResponse)
async def verify_qr_code(
    qr_code: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Verify QR code and return student information"""
    return AttendanceService.verify_qr_code(db, qr_code, current_user)