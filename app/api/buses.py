from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_school_access
from app.schemas.bus import BusCreate, BusUpdate, BusResponse, BusLocationUpdate
from app.services.bus_service import BusService

router = APIRouter()

@router.get("/", response_model=List[BusResponse])
async def get_buses(
    school_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Get all buses"""
    return BusService.get_buses(db, current_user, school_id=school_id, skip=skip, limit=limit)

@router.get("/{bus_id}", response_model=BusResponse)
async def get_bus(
    bus_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Get a specific bus"""
    return BusService.get_bus(db, bus_id, current_user)

@router.post("/", response_model=BusResponse)
async def create_bus(
    bus_data: BusCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Create a new bus"""
    return BusService.create_bus(db, bus_data, current_user)

@router.put("/{bus_id}", response_model=BusResponse)
async def update_bus(
    bus_id: int,
    bus_data: BusUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Update a bus"""
    return BusService.update_bus(db, bus_id, bus_data, current_user)

@router.patch("/{bus_id}/location", response_model=BusResponse)
async def update_bus_location(
    bus_id: int,
    location_data: BusLocationUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Update bus location (real-time tracking)"""
    return BusService.update_bus_location(db, bus_id, location_data, current_user)

@router.delete("/{bus_id}")
async def delete_bus(
    bus_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_access())
):
    """Delete a bus"""
    BusService.delete_bus(db, bus_id, current_user)
    return {"message": "Bus deleted successfully"}