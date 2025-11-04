from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from typing import Optional
import os
import shutil
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_school_admin
from app.core.config import settings
from app.schemas.branding import BrandingConfigUpdate, BrandingConfigResponse
from app.services.branding_service import BrandingService

router = APIRouter()

@router.get("/{school_id}", response_model=BrandingConfigResponse)
async def get_branding_config(
    school_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get branding configuration for a school"""
    return BrandingService.get_branding_config(db, school_id, current_user)

@router.put("/{school_id}", response_model=BrandingConfigResponse)
async def update_branding_config(
    school_id: int,
    config_data: BrandingConfigUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Update branding configuration"""
    return BrandingService.update_branding_config(db, school_id, config_data, current_user)

@router.post("/{school_id}/logo")
async def upload_logo(
    school_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(require_school_admin())
):
    """Upload school logo"""
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Validate file size
    if file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")
    
    # Create filename
    file_extension = file.filename.split('.')[-1]
    filename = f"school_{school_id}_logo.{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, "logos", filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Update branding config
    logo_url = f"/uploads/logos/{filename}"
    config_data = BrandingConfigUpdate(logo_url=logo_url)
    
    config = BrandingService.update_branding_config(db, school_id, config_data, current_user)
    
    return {
        "message": "Logo uploaded successfully",
        "logo_url": logo_url
    }