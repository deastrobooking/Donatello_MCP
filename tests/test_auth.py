"""
Tests for authentication endpoints (registration and login)
"""
import pytest
from fastapi.testclient import TestClient

def test_register_success(client: TestClient):
    """Test successful user registration"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert data["role"] == "collector"
    assert "id" in data
    assert "password" not in data

def test_register_duplicate_username(client: TestClient):
    """Test registration with duplicate username"""
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test1@example.com",
            "password": "password123",
            "full_name": "Test User 1"
        }
    )
    
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test2@example.com",
            "password": "password123",
            "full_name": "Test User 2"
        }
    )
    
    assert response.status_code == 400
    assert "Username already taken" in response.json()["detail"]

def test_register_duplicate_email(client: TestClient):
    """Test registration with duplicate email"""
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser1",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User 1"
        }
    )
    
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser2",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User 2"
        }
    )
    
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]

def test_register_missing_fields(client: TestClient):
    """Test registration with missing required fields"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com"
        }
    )
    
    assert response.status_code == 422

def test_register_invalid_email(client: TestClient):
    """Test registration with invalid email format"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "not-an-email",
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    assert response.status_code == 422

def test_login_success(client: TestClient):
    """Test successful login"""
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "user" in data
    assert data["user"]["email"] == "test@example.com"
    assert data["user"]["username"] == "testuser"

def test_login_wrong_password(client: TestClient):
    """Test login with incorrect password"""
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]

def test_login_nonexistent_user(client: TestClient):
    """Test login with non-existent user"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "password123"
        }
    )
    
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]

def test_login_inactive_user(client: TestClient, test_db):
    """Test login with inactive user account"""
    from backend.models.user import User
    
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "inactiveuser",
            "email": "inactive@example.com",
            "password": "password123",
            "full_name": "Inactive User"
        }
    )
    
    user = test_db.query(User).filter(User.email == "inactive@example.com").first()
    user.is_active = False
    test_db.commit()
    
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "inactive@example.com",
            "password": "password123"
        }
    )
    
    assert response.status_code == 403
    assert "Account is inactive" in response.json()["detail"]

def test_get_current_user(client: TestClient):
    """Test getting current user with valid token"""
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"

def test_get_current_user_no_token(client: TestClient):
    """Test getting current user without token"""
    response = client.get("/api/v1/auth/me")
    
    assert response.status_code == 403

def test_get_current_user_invalid_token(client: TestClient):
    """Test getting current user with invalid token"""
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid_token"}
    )
    
    assert response.status_code == 401
