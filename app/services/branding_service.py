from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.branding import BrandingConfig
from app.models.user import User, UserRole
from app.schemas.branding import BrandingConfigUpdate
from app.core.dependencies import check_school_access

class BrandingService:
    @staticmethod
    def get_branding_config(db: Session, school_id: int, current_user: User) -> BrandingConfig:
        check_school_access(school_id, current_user)
        
        config = db.query(BrandingConfig).filter(BrandingConfig.school_id == school_id).first()
        if not config:
            # Create default branding config
            config = BrandingConfig(school_id=school_id)
            db.add(config)
            db.commit()
            db.refresh(config)
        
        return config
    
    @staticmethod
    def update_branding_config(
        db: Session, 
        school_id: int, 
        config_data: BrandingConfigUpdate, 
        current_user: User
    ) -> BrandingConfig:
        if current_user.role not in [UserRole.ADMIN, UserRole.SCHOOL_ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        
        check_school_access(school_id, current_user)
        
        config = BrandingService.get_branding_config(db, school_id, current_user)
        
        update_data = config_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(config, field, value)
        
        db.commit()
        db.refresh(config)
        return config