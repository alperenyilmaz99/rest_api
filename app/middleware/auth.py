"""
Authentication Middleware
JWT token validation and user extraction
"""

from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.services.auth import AuthService
from app.utils.security import verify_token
from app.utils.exceptions import AuthenticationException


# HTTP Bearer scheme for JWT
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Dependency to get current authenticated user from JWT token.
    
    Args:
        credentials: HTTP Bearer credentials
        db: Database session
        
    Returns:
        Authenticated user instance
        
    Raises:
        HTTPException: If authentication fails
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": "AUTHENTICATION_ERROR",
                "message": "Authentication required. Please provide a valid token.",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Verify token
        payload = verify_token(credentials.credentials, token_type="access")
        user_id = payload.get("sub")
        
        if not user_id:
            raise AuthenticationException(message="Invalid token payload")
        
        # Get user from database
        auth_service = AuthService(db)
        user = await auth_service.get_user_by_id(user_id)
        
        if not user:
            raise AuthenticationException(message="User not found")
        
        if not user.is_active:
            raise AuthenticationException(message="User account is deactivated")
        
        return user
        
    except AuthenticationException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": e.error_code,
                "message": e.message,
                "details": e.details,
            },
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """
    Dependency to optionally get current user from JWT token.
    Returns None if no token provided or token is invalid.
    
    Args:
        credentials: Optional HTTP Bearer credentials
        db: Database session
        
    Returns:
        User instance or None
    """
    if not credentials:
        return None
    
    try:
        payload = verify_token(credentials.credentials, token_type="access")
        user_id = payload.get("sub")
        
        if not user_id:
            return None
        
        auth_service = AuthService(db)
        user = await auth_service.get_user_by_id(user_id)
        
        if not user or not user.is_active:
            return None
        
        return user
        
    except AuthenticationException:
        return None

