import pytest
from fastapi.testclient import TestClient

def test_login_success(client, test_admin_user):
    response = client.post("/api/auth/login", json={
        "email": "admin@test.com",
        "password": "testpass"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(client):
    response = client.post("/api/auth/login", json={
        "email": "wrong@test.com",
        "password": "wrongpass"
    })
    
    assert response.status_code == 401

def test_register_success(client, test_school):
    response = client.post("/api/auth/register", json={
        "email": "newuser@test.com",
        "password": "newpass123",
        "first_name": "New",
        "last_name": "User",
        "role": "parent",
        "school_id": test_school.id
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "newuser@test.com"
    assert data["role"] == "parent"

def test_register_duplicate_email(client, test_admin_user, test_school):
    response = client.post("/api/auth/register", json={
        "email": "admin@test.com",  # Already exists
        "password": "newpass123",
        "first_name": "New",
        "last_name": "User",
        "role": "parent",
        "school_id": test_school.id
    })
    
    assert response.status_code == 400

def test_get_current_user(client, admin_token):
    response = client.get("/api/auth/me", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "admin@test.com"
    assert data["role"] == "admin"

def test_get_current_user_unauthorized(client):
    response = client.get("/api/auth/me")
    
    assert response.status_code == 401