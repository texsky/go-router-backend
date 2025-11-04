from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_school_access
from app.schemas.route import RouteCreate, RouteUpdate, RouteResponse, RouteStopCreate, RouteStopResponse
from app.services.route_service import RouteService

router = APIRouter()

@router.get("/", response_model=List[RouteResponse])
async def get_routes(
    school_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Get all routes"""
    return RouteService.get_routes(db, current_user, school_id=school_id, skip=skip, limit=limit)

@router.get("/{route_id}", response_model=RouteResponse)
async def get_route(
    route_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Get a specific route"""
    return RouteService.get_route(db, route_id, current_user)

@router.post("/", response_model=RouteResponse)
async def create_route(
    route_data: RouteCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Create a new route with stops"""
    return RouteService.create_route(db, route_data, current_user)

@router.put("/{route_id}", response_model=RouteResponse)
async def update_route(
    route_id: int,
    route_data: RouteUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Update a route"""
    return RouteService.update_route(db, route_id, route_data, current_user)

@router.post("/stops", response_model=RouteStopResponse)
async def create_route_stop(
    stop_data: RouteStopCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Add a stop to a route"""
    return RouteService.create_route_stop(db, stop_data, current_user)

@router.delete("/{route_id}")
async def delete_route(
    route_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Delete a route"""
    RouteService.delete_route(db, route_id, current_user)
    return {"message": "Route deleted successfully"}