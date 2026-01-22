"""
Exception Tests
Tests for custom exception classes
"""

import pytest

from app.utils.exceptions import (
    APIException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    NotFoundException,
    DuplicateException,
    InternalServerException,
)


class TestAPIException:
    """Tests for base APIException"""
    
    def test_api_exception_basic(self) -> None:
        """Test basic APIException creation"""
        exc = APIException(
            error_code="TEST_ERROR",
            message="Test error message",
            status_code=400,
        )
        
        assert exc.error_code == "TEST_ERROR"
        assert exc.message == "Test error message"
        assert exc.status_code == 400
        assert exc.details is None
    
    def test_api_exception_with_details(self) -> None:
        """Test APIException with details"""
        exc = APIException(
            error_code="TEST_ERROR",
            message="Test error",
            status_code=400,
            details={"field": "value"},
        )
        
        assert exc.details == {"field": "value"}
    
    def test_api_exception_str(self) -> None:
        """Test APIException string representation"""
        exc = APIException(
            error_code="TEST_ERROR",
            message="Test error message",
            status_code=400,
        )
        
        assert str(exc) == "Test error message"


class TestValidationException:
    """Tests for ValidationException"""
    
    def test_validation_exception_defaults(self) -> None:
        """Test ValidationException default values"""
        exc = ValidationException()
        
        assert exc.error_code == "VALIDATION_ERROR"
        assert exc.message == "Validation error"
        assert exc.status_code == 400
    
    def test_validation_exception_custom_message(self) -> None:
        """Test ValidationException with custom message"""
        exc = ValidationException(
            message="Custom validation error",
            details={"field": "email", "error": "invalid format"},
        )
        
        assert exc.message == "Custom validation error"
        assert exc.details["field"] == "email"


class TestAuthenticationException:
    """Tests for AuthenticationException"""
    
    def test_authentication_exception_defaults(self) -> None:
        """Test AuthenticationException default values"""
        exc = AuthenticationException()
        
        assert exc.error_code == "AUTHENTICATION_ERROR"
        assert exc.message == "Authentication failed"
        assert exc.status_code == 401
    
    def test_authentication_exception_custom(self) -> None:
        """Test AuthenticationException with custom values"""
        exc = AuthenticationException(
            message="Invalid token",
            details={"reason": "expired"},
        )
        
        assert exc.message == "Invalid token"
        assert exc.details["reason"] == "expired"


class TestAuthorizationException:
    """Tests for AuthorizationException"""
    
    def test_authorization_exception_defaults(self) -> None:
        """Test AuthorizationException default values"""
        exc = AuthorizationException()
        
        assert exc.error_code == "AUTHORIZATION_ERROR"
        assert exc.message == "Access denied"
        assert exc.status_code == 403
    
    def test_authorization_exception_custom(self) -> None:
        """Test AuthorizationException with custom message"""
        exc = AuthorizationException(
            message="Insufficient permissions",
        )
        
        assert exc.message == "Insufficient permissions"


class TestNotFoundException:
    """Tests for NotFoundException"""
    
    def test_not_found_exception_defaults(self) -> None:
        """Test NotFoundException default values"""
        exc = NotFoundException()
        
        assert exc.error_code == "NOT_FOUND"
        assert exc.message == "Resource not found"
        assert exc.status_code == 404
    
    def test_not_found_exception_with_resource(self) -> None:
        """Test NotFoundException with resource details"""
        exc = NotFoundException(
            message="User not found",
            details={"user_id": "12345"},
        )
        
        assert exc.message == "User not found"
        assert exc.details["user_id"] == "12345"


class TestDuplicateException:
    """Tests for DuplicateException"""
    
    def test_duplicate_exception_defaults(self) -> None:
        """Test DuplicateException default values"""
        exc = DuplicateException()
        
        assert exc.error_code == "DUPLICATE_ERROR"
        assert exc.message == "Resource already exists"
        assert exc.status_code == 409
    
    def test_duplicate_exception_with_field(self) -> None:
        """Test DuplicateException with field details"""
        exc = DuplicateException(
            message="Email already registered",
            details={"email": "test@example.com"},
        )
        
        assert exc.message == "Email already registered"
        assert exc.details["email"] == "test@example.com"


class TestInternalServerException:
    """Tests for InternalServerException"""
    
    def test_internal_server_exception_defaults(self) -> None:
        """Test InternalServerException default values"""
        exc = InternalServerException()
        
        assert exc.error_code == "INTERNAL_ERROR"
        assert exc.message == "Internal server error"
        assert exc.status_code == 500
    
    def test_internal_server_exception_with_error(self) -> None:
        """Test InternalServerException with error details"""
        exc = InternalServerException(
            message="Database connection failed",
            details={"error": "Connection refused"},
        )
        
        assert exc.message == "Database connection failed"
        assert exc.details["error"] == "Connection refused"
