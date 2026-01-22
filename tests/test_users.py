"""
User API Tests
Tests for user registration, authentication, and profile management
"""

import pytest
from httpx import AsyncClient

from app.models.user import User


class TestUserRegistration:
    """Tests for user registration endpoint"""
    
    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient) -> None:
        """Test successful user registration"""
        response = await client.post(
            "/api/users/register",
            json={
                "email": "newuser@example.com",
                "password": "SecurePass@123",
                "first_name": "New",
                "last_name": "User",
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["email"] == "newuser@example.com"
        assert data["data"]["first_name"] == "New"
        assert data["data"]["last_name"] == "User"
        assert "id" in data["data"]
        assert "hashed_password" not in data["data"]
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(
        self,
        client: AsyncClient,
        test_user: User,
    ) -> None:
        """Test registration with existing email fails"""
        response = await client.post(
            "/api/users/register",
            json={
                "email": test_user.email,
                "password": "SecurePass@123",
                "first_name": "Another",
                "last_name": "User",
            },
        )
        
        assert response.status_code == 409
        data = response.json()
        assert data["success"] is False
        assert data["error"] == "DUPLICATE_ERROR"
    
    @pytest.mark.asyncio
    async def test_register_invalid_email(self, client: AsyncClient) -> None:
        """Test registration with invalid email fails"""
        response = await client.post(
            "/api/users/register",
            json={
                "email": "invalid-email",
                "password": "SecurePass@123",
                "first_name": "Test",
                "last_name": "User",
            },
        )
        
        assert response.status_code == 400
        data = response.json()
        assert data["success"] is False
        assert data["error"] == "VALIDATION_ERROR"
    
    @pytest.mark.asyncio
    async def test_register_weak_password(self, client: AsyncClient) -> None:
        """Test registration with weak password fails"""
        response = await client.post(
            "/api/users/register",
            json={
                "email": "test@example.com",
                "password": "weak",
                "first_name": "Test",
                "last_name": "User",
            },
        )
        
        assert response.status_code == 400
        data = response.json()
        assert data["success"] is False
    
    @pytest.mark.asyncio
    async def test_register_missing_fields(self, client: AsyncClient) -> None:
        """Test registration with missing required fields"""
        response = await client.post(
            "/api/users/register",
            json={
                "email": "test@example.com",
            },
        )
        
        assert response.status_code == 400


class TestUserLogin:
    """Tests for user login endpoint"""
    
    @pytest.mark.asyncio
    async def test_login_success(
        self,
        client: AsyncClient,
        test_user: User,
    ) -> None:
        """Test successful login"""
        response = await client.post(
            "/api/users/login",
            json={
                "email": test_user.email,
                "password": "Test@123!",
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "tokens" in data["data"]
        assert "access_token" in data["data"]["tokens"]
        assert "refresh_token" in data["data"]["tokens"]
        assert data["data"]["tokens"]["token_type"] == "bearer"
    
    @pytest.mark.asyncio
    async def test_login_case_insensitive_email(
        self,
        client: AsyncClient,
        test_user: User,
    ) -> None:
        """Test login with different email case works"""
        response = await client.post(
            "/api/users/login",
            json={
                "email": test_user.email.upper(),
                "password": "Test@123!",
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    @pytest.mark.asyncio
    async def test_login_invalid_password(
        self,
        client: AsyncClient,
        test_user: User,
    ) -> None:
        """Test login with wrong password fails"""
        response = await client.post(
            "/api/users/login",
            json={
                "email": test_user.email,
                "password": "WrongPassword@123",
            },
        )
        
        assert response.status_code == 401
        data = response.json()
        assert data["success"] is False
        assert data["error"] == "AUTHENTICATION_ERROR"
    
    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient) -> None:
        """Test login with non-existent email fails"""
        response = await client.post(
            "/api/users/login",
            json={
                "email": "nonexistent@example.com",
                "password": "Test@123!",
            },
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_login_inactive_user(
        self,
        client: AsyncClient,
        inactive_user: User,
    ) -> None:
        """Test login with inactive user fails"""
        response = await client.post(
            "/api/users/login",
            json={
                "email": inactive_user.email,
                "password": "Test@123!",
            },
        )
        
        assert response.status_code == 401
        data = response.json()
        assert data["success"] is False
        assert data["error"] == "AUTHENTICATION_ERROR"


class TestUserProfile:
    """Tests for user profile endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_profile_success(
        self,
        client: AsyncClient,
        test_user: User,
        auth_headers: dict,
    ) -> None:
        """Test getting user profile"""
        response = await client.get(
            "/api/users/profile",
            headers=auth_headers,
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["email"] == test_user.email
        assert data["data"]["first_name"] == test_user.first_name
    
    @pytest.mark.asyncio
    async def test_get_profile_unauthorized(self, client: AsyncClient) -> None:
        """Test getting profile without authentication fails"""
        response = await client.get("/api/users/profile")
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_update_profile_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test updating user profile"""
        response = await client.put(
            "/api/users/profile",
            headers=auth_headers,
            json={
                "first_name": "Updated",
                "last_name": "Name",
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["first_name"] == "Updated"
        assert data["data"]["last_name"] == "Name"
    
    @pytest.mark.asyncio
    async def test_update_profile_partial(
        self,
        client: AsyncClient,
        test_user: User,
        auth_headers: dict,
    ) -> None:
        """Test partial profile update"""
        response = await client.put(
            "/api/users/profile",
            headers=auth_headers,
            json={
                "first_name": "OnlyFirst",
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["first_name"] == "OnlyFirst"
        assert data["data"]["last_name"] == test_user.last_name


class TestTokenRefresh:
    """Tests for token refresh endpoint"""
    
    @pytest.mark.asyncio
    async def test_refresh_token_success(
        self,
        client: AsyncClient,
        test_user: User,
    ) -> None:
        """Test refreshing tokens"""
        # First login to get tokens
        login_response = await client.post(
            "/api/users/login",
            json={
                "email": test_user.email,
                "password": "Test@123!",
            },
        )
        
        refresh_token = login_response.json()["data"]["tokens"]["refresh_token"]
        
        # Refresh tokens
        response = await client.post(
            "/api/users/refresh",
            json={"refresh_token": refresh_token},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]
    
    @pytest.mark.asyncio
    async def test_refresh_token_invalid(self, client: AsyncClient) -> None:
        """Test refresh with invalid token fails"""
        response = await client.post(
            "/api/users/refresh",
            json={"refresh_token": "invalid-token"},
        )
        
        assert response.status_code == 401
    
class TestUserLogout:
    """Tests for user logout endpoint"""
    
    @pytest.mark.asyncio
    async def test_logout_success(
        self,
        client: AsyncClient,
        test_user: User,
        auth_headers: dict,
    ) -> None:
        """Test successful logout"""
        response = await client.post(
            "/api/users/logout",
            headers=auth_headers,
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Logged out successfully"
    
    @pytest.mark.asyncio
    async def test_logout_unauthorized(self, client: AsyncClient) -> None:
        """Test logout without authentication fails"""
        response = await client.post("/api/users/logout")
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_logout_invalidates_refresh_token(
        self,
        client: AsyncClient,
        test_user: User,
    ) -> None:
        """Test logout invalidates refresh token"""
        # Login to get tokens
        login_response = await client.post(
            "/api/users/login",
            json={
                "email": test_user.email,
                "password": "Test@123!",
            },
        )
        tokens = login_response.json()["data"]["tokens"]
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]
        
        # Logout
        await client.post(
            "/api/users/logout",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        
        # Try to refresh with old refresh token
        response = await client.post(
            "/api/users/refresh",
            json={"refresh_token": refresh_token},
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_logout_with_invalid_token(self, client: AsyncClient) -> None:
        """Test logout with invalid token fails"""
        response = await client.post(
            "/api/users/logout",
            headers={"Authorization": "Bearer invalid-token"},
        )
        
        assert response.status_code == 401

