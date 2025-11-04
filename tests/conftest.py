import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db, Base
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.models.school import School

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def test_school(db_session):
    school = School(
        name="Test School",
        address="123 Test St",
        phone_number="+1234567890",
        email="test@school.edu"
    )
    db_session.add(school)
    db_session.commit()
    db_session.refresh(school)
    return school

@pytest.fixture
def test_admin_user(db_session):
    user = User(
        email="admin@test.com",
        hashed_password=get_password_hash("testpass"),
        first_name="Test",
        last_name="Admin",
        role=UserRole.ADMIN
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def test_school_admin_user(db_session, test_school):
    user = User(
        email="schooladmin@test.com",
        hashed_password=get_password_hash("testpass"),
        first_name="School",
        last_name="Admin",
        role=UserRole.SCHOOL_ADMIN,
        school_id=test_school.id
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def admin_token(client, test_admin_user):
    response = client.post("/api/auth/login", json={
        "email": "admin@test.com",
        "password": "testpass"
    })
    return response.json()["access_token"]

@pytest.fixture
def school_admin_token(client, test_school_admin_user):
    response = client.post("/api/auth/login", json={
        "email": "schooladmin@test.com",
        "password": "testpass"
    })
    return response.json()["access_token"]