from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List
from app.models.route import Route, RouteStop
from app.models.user import User, UserRole
from app.schemas.route import RouteCreate, RouteUpdate, RouteStopCreate
from app.core.dependencies import check_school_access

class RouteService:
    @staticmethod
    def get_route(db: Session, route_id: int, current_user: User) -> Route:
        route = db.query(Route).filter(Route.id == route_id).first()
        if not route:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Route not found"
            )
        
        check_school_access(route.school_id, current_user)
        return route
    
    @staticmethod
    def get_routes(db: Session, current_user: User, school_id: int = None, skip: int = 0, limit: int = 100) -> List[Route]:
        query = db.query(Route)
        
        # Filter by school for non-admin users
        if current_user.role != UserRole.ADMIN:
            query = query.filter(Route.school_id == current_user.school_id)
        elif school_id:
            query = query.filter(Route.school_id == school_id)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def create_route(db: Session, route_data: RouteCreate, current_user: User) -> Route:
        # Check school access
        if current_user.role != UserRole.ADMIN:
            check_school_access(route_data.school_id, current_user)
        
        # Create route
        route_dict = route_data.dict()
        stops_data = route_dict.pop('stops', [])
        
        db_route = Route(**route_dict)
        db.add(db_route)
        db.commit()
        db.refresh(db_route)
        
        # Create stops
        for stop_data in stops_data:
            stop_data['route_id'] = db_route.id
            db_stop = RouteStop(**stop_data)
            db.add(db_stop)
        
        db.commit()
        db.refresh(db_route)
        return db_route
    
    @staticmethod
    def update_route(db: Session, route_id: int, route_data: RouteUpdate, current_user: User) -> Route:
        route = RouteService.get_route(db, route_id, current_user)
        
        update_data = route_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(route, field, value)
        
        db.commit()
        db.refresh(route)
        return route
    
    @staticmethod
    def create_route_stop(db: Session, stop_data: RouteStopCreate, current_user: User) -> RouteStop:
        # Verify route access
        route = RouteService.get_route(db, stop_data.route_id, current_user)
        
        db_stop = RouteStop(**stop_data.dict())
        db.add(db_stop)
        db.commit()
        db.refresh(db_stop)
        return db_stop
    
    @staticmethod
    def delete_route(db: Session, route_id: int, current_user: User) -> bool:
        route = RouteService.get_route(db, route_id, current_user)
        
        if current_user.role not in [UserRole.ADMIN, UserRole.SCHOOL_ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        
        db.delete(route)
        db.commit()
        return True