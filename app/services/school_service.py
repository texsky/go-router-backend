from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.school import School
from app.models.user import User, UserRole
from app.schemas.school import SchoolCreate, SchoolUpdate

class SchoolService:
    @staticmethod
    def get_school(db: Session, school_id: int, current_user: User) -> School:
        school = db.query(School).filter(School.id == school_id).first()
        if not school:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="School not found"
            )
        
        # Check access permissions
        if current_user.role != UserRole.ADMIN and current_user.school_id != school_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        return school
    
    @staticmethod
    def get_schools(db: Session, current_user: User, skip: int = 0, limit: int = 100) -> List[School]:
        query = db.query(School)
        
        # Filter by school for non-admin users
        if current_user.role != UserRole.ADMIN:
            query = query.filter(School.id == current_user.school_id)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def create_school(db: Session, school_data: SchoolCreate) -> School:
        db_school = School(**school_data.dict())
        db.add(db_school)
        db.commit()
        db.refresh(db_school)
        return db_school
    
    @staticmethod
    def update_school(db: Session, school_id: int, school_data: SchoolUpdate, current_user: User) -> School:
        school = SchoolService.get_school(db, school_id, current_user)
        
        update_data = school_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(school, field, value)
        
        db.commit()
        db.refresh(school)
        return school
    
    @staticmethod
    def delete_school(db: Session, school_id: int, current_user: User) -> bool:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only administrators can delete schools"
            )
        
        school = db.query(School).filter(School.id == school_id).first()
        if not school:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="School not found"
            )
        
        db.delete(school)
        db.commit()
        return True