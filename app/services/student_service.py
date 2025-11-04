from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List
import uuid
from app.models.student import Student
from app.models.user import User, UserRole
from app.schemas.student import StudentCreate, StudentUpdate
from app.core.dependencies import check_school_access

class StudentService:
    @staticmethod
    def get_student(db: Session, student_id: int, current_user: User) -> Student:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        
        # Check access permissions
        if current_user.role == UserRole.PARENT:
            if student.parent_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
        else:
            check_school_access(student.school_id, current_user)
        
        return student
    
    @staticmethod
    def get_students(db: Session, current_user: User, school_id: int = None, skip: int = 0, limit: int = 100) -> List[Student]:
        query = db.query(Student)
        
        # Filter based on user role
        if current_user.role == UserRole.PARENT:
            query = query.filter(Student.parent_id == current_user.id)
        elif current_user.role != UserRole.ADMIN:
            query = query.filter(Student.school_id == current_user.school_id)
        elif school_id:
            query = query.filter(Student.school_id == school_id)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def create_student(db: Session, student_data: StudentCreate, current_user: User) -> Student:
        # Check school access
        if current_user.role != UserRole.ADMIN:
            check_school_access(student_data.school_id, current_user)
        
        # Check if student ID already exists
        if db.query(Student).filter(Student.student_id == student_data.student_id).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student ID already exists"
            )
        
        # Generate QR code
        qr_code = str(uuid.uuid4())
        
        db_student = Student(
            **student_data.dict(),
            qr_code=qr_code
        )
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        return db_student
    
    @staticmethod
    def update_student(db: Session, student_id: int, student_data: StudentUpdate, current_user: User) -> Student:
        student = StudentService.get_student(db, student_id, current_user)
        
        # Parents can only update limited fields
        if current_user.role == UserRole.PARENT:
            allowed_fields = {'emergency_contact'}
            update_data = {k: v for k, v in student_data.dict(exclude_unset=True).items() 
                          if k in allowed_fields}
        else:
            update_data = student_data.dict(exclude_unset=True)
        
        # Check student ID uniqueness if being updated
        if 'student_id' in update_data:
            existing_student = db.query(Student).filter(
                Student.student_id == update_data['student_id'],
                Student.id != student_id
            ).first()
            if existing_student:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Student ID already exists"
                )
        
        for field, value in update_data.items():
            setattr(student, field, value)
        
        db.commit()
        db.refresh(student)
        return student
    
    @staticmethod
    def delete_student(db: Session, student_id: int, current_user: User) -> bool:
        student = StudentService.get_student(db, student_id, current_user)
        
        if current_user.role not in [UserRole.ADMIN, UserRole.SCHOOL_ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        
        db.delete(student)
        db.commit()
        return True