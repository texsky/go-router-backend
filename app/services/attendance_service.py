from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime, date
from app.models.attendance import Attendance
from app.models.user import User, UserRole
from app.models.student import Student
from app.schemas.attendance import AttendanceCreate
from app.core.dependencies import check_school_access

class AttendanceService:
    @staticmethod
    def get_attendance(db: Session, attendance_id: int, current_user: User) -> Attendance:
        attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
        if not attendance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Attendance record not found"
            )
        
        # Check access through student's school
        student = db.query(Student).filter(Student.id == attendance.student_id).first()
        if student:
            check_school_access(student.school_id, current_user)
        
        return attendance
    
    @staticmethod
    def get_attendance_logs(
        db: Session, 
        current_user: User, 
        student_id: Optional[int] = None,
        bus_id: Optional[int] = None,
        date_filter: Optional[date] = None,
        skip: int = 0, 
        limit: int = 100
    ) -> List[Attendance]:
        query = db.query(Attendance)
        
        # Apply filters
        if student_id:
            query = query.filter(Attendance.student_id == student_id)
        
        if bus_id:
            query = query.filter(Attendance.bus_id == bus_id)
        
        if date_filter:
            query = query.filter(Attendance.timestamp >= date_filter)
            query = query.filter(Attendance.timestamp < date_filter + timedelta(days=1))
        
        # Filter by school access for non-admin users
        if current_user.role == UserRole.PARENT:
            # Parents can only see their children's attendance
            student_ids = db.query(Student.id).filter(Student.parent_id == current_user.id).all()
            student_ids = [sid[0] for sid in student_ids]
            query = query.filter(Attendance.student_id.in_(student_ids))
        elif current_user.role != UserRole.ADMIN:
            # School staff can only see their school's attendance
            student_ids = db.query(Student.id).filter(Student.school_id == current_user.school_id).all()
            student_ids = [sid[0] for sid in student_ids]
            query = query.filter(Attendance.student_id.in_(student_ids))
        
        return query.order_by(Attendance.timestamp.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_attendance(db: Session, attendance_data: AttendanceCreate, current_user: User) -> Attendance:
        # Verify student access
        student = db.query(Student).filter(Student.id == attendance_data.student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        
        # Check permissions
        if current_user.role == UserRole.BUS_ATTENDANT:
            # Attendants can only record for buses they're assigned to
            from app.models.bus import Bus
            bus = db.query(Bus).filter(
                Bus.id == attendance_data.bus_id,
                Bus.attendant_id == current_user.id
            ).first()
            if not bus:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied to this bus"
                )
        else:
            check_school_access(student.school_id, current_user)
        
        db_attendance = Attendance(
            **attendance_data.dict(),
            attendant_id=current_user.id
        )
        db.add(db_attendance)
        db.commit()
        db.refresh(db_attendance)
        return db_attendance
    
    @staticmethod
    def verify_qr_code(db: Session, qr_code: str, current_user: User) -> Student:
        student = db.query(Student).filter(Student.qr_code == qr_code).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invalid QR code"
            )
        
        # Check school access
        if current_user.role != UserRole.ADMIN:
            check_school_access(student.school_id, current_user)
        
        return student