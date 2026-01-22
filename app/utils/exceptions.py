"""
Custom Exception Classes
Defines custom exceptions for consistent error handling
"""

from typing import Any, Optional


class APIException(Exception):
    """Base exception for API errors"""
    
    def __init__(
        self,
        error_code: str,
        message: str,
        status_code: int = 400,
        details: Optional[dict[str, Any]] = None,
    ):
        self.error_code = error_code
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class ValidationException(APIException):
    """Exception for validation errors"""
    
    def __init__(
        self,
        message: str = "Validation error",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            error_code="VALIDATION_ERROR",
            message=message,
            status_code=400,
            details=details,
        )


class AuthenticationException(APIException):
    """Exception for authentication errors"""
    
    def __init__(
        self,
        message: str = "Authentication failed",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            error_code="AUTHENTICATION_ERROR",
            message=message,
            status_code=401,
            details=details,
        )


class AuthorizationException(APIException):
    """Exception for authorization errors"""
    
    def __init__(
        self,
        message: str = "Access denied",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            error_code="AUTHORIZATION_ERROR",
            message=message,
            status_code=403,
            details=details,
        )


class NotFoundException(APIException):
    """Exception for not found errors"""
    
    def __init__(
        self,
        message: str = "Resource not found",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            error_code="NOT_FOUND",
            message=message,
            status_code=404,
            details=details,
        )


class DuplicateException(APIException):
    """Exception for duplicate resource errors"""
    
    def __init__(
        self,
        message: str = "Resource already exists",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            error_code="DUPLICATE_ERROR",
            message=message,
            status_code=409,
            details=details,
        )


class InternalServerException(APIException):
    """Exception for internal server errors"""
    
    def __init__(
        self,
        message: str = "Internal server error",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            error_code="INTERNAL_ERROR",
            message=message,
            status_code=500,
            details=details,
        )

