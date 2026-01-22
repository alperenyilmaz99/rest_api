"""
Authentication Tests
Tests for JWT token validation and security functions
"""

import pytest
from datetime import timedelta

from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.utils.exceptions import AuthenticationException


class TestPasswordHashing:
    """Tests for password hashing functions"""
    
    def test_hash_password(self) -> None:
        """Test password hashing produces different hash"""
        password = "TestPassword@123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_hash_password_unique(self) -> None:
        """Test same password produces different hashes (salt)"""
        password = "TestPassword@123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        assert hash1 != hash2
    
    def test_verify_password_correct(self) -> None:
        """Test password verification with correct password"""
        password = "TestPassword@123"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self) -> None:
        """Test password verification with incorrect password"""
        password = "TestPassword@123"
        hashed = hash_password(password)
        
        assert verify_password("WrongPassword", hashed) is False


class TestJWTTokens:
    """Tests for JWT token functions"""
    
    def test_create_access_token(self) -> None:
        """Test access token creation"""
        data = {"sub": "user-123", "email": "test@example.com"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_refresh_token(self) -> None:
        """Test refresh token creation"""
        data = {"sub": "user-123", "email": "test@example.com"}
        token = create_refresh_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_verify_access_token(self) -> None:
        """Test access token verification"""
        data = {"sub": "user-123", "email": "test@example.com"}
        token = create_access_token(data)
        
        payload = verify_token(token, token_type="access")
        
        assert payload["sub"] == "user-123"
        assert payload["email"] == "test@example.com"
        assert payload["type"] == "access"
    
    def test_verify_refresh_token(self) -> None:
        """Test refresh token verification"""
        data = {"sub": "user-123", "email": "test@example.com"}
        token = create_refresh_token(data)
        
        payload = verify_token(token, token_type="refresh")
        
        assert payload["sub"] == "user-123"
        assert payload["type"] == "refresh"
    
    def test_verify_token_wrong_type(self) -> None:
        """Test token verification with wrong type fails"""
        data = {"sub": "user-123"}
        access_token = create_access_token(data)
        
        with pytest.raises(AuthenticationException) as exc_info:
            verify_token(access_token, token_type="refresh")
        
        assert "Invalid token type" in str(exc_info.value.message)
    
    def test_verify_token_invalid(self) -> None:
        """Test verification of invalid token fails"""
        with pytest.raises(AuthenticationException) as exc_info:
            verify_token("invalid-token", token_type="access")
        
        assert "Invalid or expired token" in str(exc_info.value.message)
    
    def test_token_expiration(self) -> None:
        """Test token with custom expiration"""
        data = {"sub": "user-123"}
        token = create_access_token(
            data,
            expires_delta=timedelta(hours=2),
        )
        
        payload = verify_token(token, token_type="access")
        assert payload["sub"] == "user-123"

