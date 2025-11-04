import pytest
from app.services.auth_service import AuthService
from app.services.school_service import SchoolService
from app.schemas.auth import RegisterRequest
from app.schemas.school import SchoolCreate
from app.models.user import UserRole

def test_auth_service_create_user(db_session, test_school):
    user_data = RegisterRequest(
        email="service@test.com",
        password="testpass",
        first_name="Service",
        last_name="Test",
        role=UserRole.PARENT,
        school_id=test_school.id
    )
    
    user = AuthService.create_user(db_session, user_data)
    
    assert user.email == "service@test.com"
    assert user.role == UserRole.PARENT
    assert user.school_id == test_school.id

def test_auth_service_authenticate_user(db_session, test_admin_user):
    user = AuthService.authenticate_user(db_session, "admin@test.com", "testpass")
    
    assert user.id == test_admin_user.id
    assert user.email == "admin@test.com"

def test_auth_service_authenticate_user_invalid(db_session):
    with pytest.raises(Exception):
        AuthService.authenticate_user(db_session, "wrong@test.com", "wrongpass")

def test_school_service_create_school(db_session):
    school_data = SchoolCreate(
        name="Service Test School",
        address="Service Test Address"
    )
    
    school = SchoolService.create_school(db_session, school_data)
    
    assert school.name == "Service Test School"
    assert school.is_active == True

def test_school_service_get_schools_admin(db_session, test_admin_user, test_school):
    schools = SchoolService.get_schools(db_session, test_admin_user)
    
    assert len(schools) >= 1
    assert any(school.id == test_school.id for school in schools)

def test_school_service_get_schools_school_admin(db_session, test_school_admin_user, test_school):
    schools = SchoolService.get_schools(db_session, test_school_admin_user)
    
    # School admin should only see their own school
    assert len(schools) == 1
    assert schools[0].id == test_school.id