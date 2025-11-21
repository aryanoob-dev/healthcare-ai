"""
Tests for API endpoints
"""
import pytest


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_register_user(self, client, test_user_data):
        """Test user registration"""
        response = client.post("/api/v1/auth/register", json=test_user_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_register_duplicate_user(self, client, test_user_data):
        """Test registering duplicate user fails"""
        # Register first time
        client.post("/api/v1/auth/register", json=test_user_data)
        # Try to register again
        response = client.post("/api/v1/auth/register", json=test_user_data)
        assert response.status_code == 400
    
    def test_login_user(self, client, test_user_data):
        """Test user login"""
        # Register user first
        client.post("/api/v1/auth/register", json=test_user_data)
        # Login
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user_data["email"],
                "password": test_user_data["password"]
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
    
    def test_login_wrong_password(self, client, test_user_data):
        """Test login with wrong password fails"""
        # Register user
        client.post("/api/v1/auth/register", json=test_user_data)
        # Try wrong password
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user_data["email"],
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401


class TestDiagnosisEndpoints:
    """Test diagnosis endpoints"""
    
    def get_auth_token(self, client, test_user_data):
        """Helper to get authentication token"""
        response = client.post("/api/v1/auth/register", json=test_user_data)
        return response.json()["access_token"]
    
    def test_predict_diagnosis_authenticated(self, client, test_user_data, test_diagnosis_data):
        """Test diagnosis prediction with authentication"""
        token = self.get_auth_token(client, test_user_data)
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post(
            "/api/v1/diagnosis/predict",
            json=test_diagnosis_data,
            headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "diagnosis" in data
        assert "confidence" in data
        assert "recommendations" in data
    
    def test_predict_diagnosis_unauthenticated(self, client, test_diagnosis_data):
        """Test diagnosis prediction without authentication fails"""
        response = client.post(
            "/api/v1/diagnosis/predict",
            json=test_diagnosis_data
        )
        assert response.status_code == 401
    
    def test_get_history_authenticated(self, client, test_user_data):
        """Test getting consultation history"""
        token = self.get_auth_token(client, test_user_data)
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.get(
            "/api/v1/diagnosis/history",
            headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_history_unauthenticated(self, client):
        """Test getting history without authentication fails"""
        response = client.get("/api/v1/diagnosis/history")
        assert response.status_code == 401
    
    def test_diagnosis_creates_history_entry(self, client, test_user_data, test_diagnosis_data):
        """Test that diagnosis creates a history entry"""
        token = self.get_auth_token(client, test_user_data)
        headers = {"Authorization": f"Bearer {token}"}
        
        # Make diagnosis
        client.post(
            "/api/v1/diagnosis/predict",
            json=test_diagnosis_data,
            headers=headers
        )
        
        # Check history
        response = client.get(
            "/api/v1/diagnosis/history",
            headers=headers
        )
        data = response.json()
        assert len(data) == 1
        assert data[0]["problem"] == test_diagnosis_data["problem"]


class TestRootEndpoint:
    """Test root endpoint"""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns welcome message"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
