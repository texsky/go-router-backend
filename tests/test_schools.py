import pytest

def test_create_school_admin(client, admin_token):
    response = client.post("/api/schools/", 
        json={
            "name": "New Test School",
            "address": "456 New St",
            "phone_number": "+1987654321"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "New Test School"
    assert data["is_active"] == True

def test_create_school_unauthorized(client, school_admin_token):
    response = client.post("/api/schools/", 
        json={
            "name": "Unauthorized School",
            "address": "123 Unauthorized St"
        },
        headers={"Authorization": f"Bearer {school_admin_token}"}
    )
    
    assert response.status_code == 403

def test_get_schools_admin(client, admin_token, test_school):
    response = client.get("/api/schools/", 
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1

def test_get_schools_school_admin(client, school_admin_token, test_school):
    response = client.get("/api/schools/", 
        headers={"Authorization": f"Bearer {school_admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    # School admin should only see their own school
    assert len(data) == 1
    assert data[0]["id"] == test_school.id

def test_get_school_by_id(client, admin_token, test_school):
    response = client.get(f"/api/schools/{test_school.id}", 
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_school.id
    assert data["name"] == "Test School"

def test_update_school(client, admin_token, test_school):
    response = client.put(f"/api/schools/{test_school.id}", 
        json={
            "name": "Updated Test School",
            "address": "789 Updated St"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Test School"
    assert data["address"] == "789 Updated St"

def test_delete_school_admin(client, admin_token, test_school):
    response = client.delete(f"/api/schools/{test_school.id}", 
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200

def test_delete_school_unauthorized(client, school_admin_token, test_school):
    response = client.delete(f"/api/schools/{test_school.id}", 
        headers={"Authorization": f"Bearer {school_admin_token}"}
    )
    
    assert response.status_code == 403