from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List,Optional
from app.models.bus import Bus
from app.models.user import User, UserRole
from app.schemas.bus import BusCreate, BusUpdate, BusLocationUpdate
from app.core.dependencies import check_school_access

class BusService:
    @staticmethod
    def get_bus(db: Session, bus_id: int, current_user: User) -> Bus:
        bus = db.query(Bus).filter(Bus.id == bus_id).first()
        if not bus:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bus not found"
            )
        
        check_school_access(bus.school_id, current_user)
        return bus
    
    @staticmethod
    def get_buses(db: Session, current_user: User, school_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[Bus]:
        query = db.query(Bus)
        
        # Filter by school for non-admin users
        if current_user.role != UserRole.ADMIN:
            query = query.filter(Bus.school_id == current_user.school_id)
        elif school_id:
            query = query.filter(Bus.school_id == school_id)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def create_bus(db: Session, bus_data: BusCreate, current_user: User) -> Bus:
        # Check school access
        if current_user.role != UserRole.ADMIN:
            check_school_access(bus_data.school_id, current_user)
        
        # Check if license plate already exists
        if db.query(Bus).filter(Bus.license_plate == bus_data.license_plate).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License plate already exists"
            )
        
        db_bus = Bus(**bus_data.dict())
        db.add(db_bus)
        db.commit()
        db.refresh(db_bus)
        return db_bus
    
    @staticmethod
    def update_bus(db: Session, bus_id: int, bus_data: BusUpdate, current_user: User) -> Bus:
        bus = BusService.get_bus(db, bus_id, current_user)
        
        update_data = bus_data.dict(exclude_unset=True)
        
        # Check license plate uniqueness if being updated
        if 'license_plate' in update_data:
            existing_bus = db.query(Bus).filter(
                Bus.license_plate == update_data['license_plate'],
                Bus.id != bus_id
            ).first()
            if existing_bus:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="License plate already exists"
                )
        
        for field, value in update_data.items():
            setattr(bus, field, value)
        
        db.commit()
        db.refresh(bus)
        return bus
    
    @staticmethod
    def update_bus_location(db: Session, bus_id: int, location_data: BusLocationUpdate, current_user: User) -> Bus:
        bus = BusService.get_bus(db, bus_id, current_user)
        
        bus.current_latitude = location_data.latitude
        bus.current_longitude = location_data.longitude
        bus.last_location_update = db.execute("SELECT NOW()").scalar()
        
        db.commit()
        db.refresh(bus)
        return bus
    
    @staticmethod
    def delete_bus(db: Session, bus_id: int, current_user: User) -> bool:
        bus = BusService.get_bus(db, bus_id, current_user)
        
        if current_user.role not in [UserRole.ADMIN, UserRole.SCHOOL_ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        
        db.delete(bus)
        db.commit()
        return True