"""
User Routes
Endpoints for user registration, authentication, and profile management
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
    TokenResponse,
    TokenRefresh,
)
from app.schemas.common import SuccessResponse
from app.services.auth import AuthService
from app.services.user import UserService


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post(
    "/register",
    response_model=SuccessResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account with email and password",
)
async def register(
    data: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[UserResponse]:
    """
    Register a new user.
    
    - **email**: Valid email address (must be unique)
    - **password**: Minimum 8 characters with uppercase, lowercase, digit, and special character
    - **first_name**: User's first name (2-100 characters)
    - **last_name**: User's last name (2-100 characters)
    """
    auth_service = AuthService(db)
    
    user = await auth_service.register(
        email=data.email,
        password=data.password,
        first_name=data.first_name,
        last_name=data.last_name,
    )
    
    logger.info(f"User registered: {user.email}")
    
    return SuccessResponse(
        data=UserResponse.model_validate(user),
        message="User registered successfully",
    )


@router.post(
    "/login",
    response_model=SuccessResponse[dict],
    summary="User login",
    description="Authenticate user and return JWT tokens",
)
async def login(
    data: UserLogin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[dict]:
    """
    Authenticate user with email and password.
    
    Returns access token (1 hour validity) and refresh token (7 days validity).
    """
    auth_service = AuthService(db)
    
    user, tokens = await auth_service.authenticate(
        email=data.email,
        password=data.password,
    )
    
    logger.info(f"User logged in: {user.email}")
    
    return SuccessResponse(
        data={
            "user": UserResponse.model_validate(user).model_dump(),
            "tokens": tokens.model_dump(),
        },
        message="Login successful",
    )


@router.post(
    "/refresh",
    response_model=SuccessResponse[TokenResponse],
    summary="Refresh tokens",
    description="Get new access token using refresh token",
)
async def refresh_token(
    data: TokenRefresh,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[TokenResponse]:
    """
    Refresh access token using a valid refresh token.
    
    Both access and refresh tokens will be renewed.
    """
    auth_service = AuthService(db)
    
    _, tokens = await auth_service.refresh_tokens(data.refresh_token)
    
    return SuccessResponse(
        data=tokens,
        message="Tokens refreshed successfully",
    )


@router.get(
    "/profile",
    response_model=SuccessResponse[UserResponse],
    summary="Get user profile",
    description="Get current authenticated user's profile",
)
async def get_profile(
    current_user: Annotated[User, Depends(get_current_user)],
) -> SuccessResponse[UserResponse]:
    """
    Get the profile of the currently authenticated user.
    
    Requires valid JWT access token in Authorization header.
    """
    return SuccessResponse(
        data=UserResponse.model_validate(current_user),
    )


@router.put(
    "/profile",
    response_model=SuccessResponse[UserResponse],
    summary="Update user profile",
    description="Update current user's profile information",
)
async def update_profile(
    data: UserUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[UserResponse]:
    """
    Update the profile of the currently authenticated user.
    
    Only provided fields will be updated.
    
    - **first_name**: New first name (optional)
    - **last_name**: New last name (optional)
    """
    user_service = UserService(db)
    
    updated_user = await user_service.update(current_user.id, data)
    
    logger.info(f"User profile updated: {updated_user.email}")
    
    return SuccessResponse(
        data=UserResponse.model_validate(updated_user),
        message="Profile updated successfully",
    )


@router.post(
    "/logout",
    response_model=SuccessResponse[None],
    summary="User logout",
    description="Logout user and invalidate refresh token",
)
async def logout(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[None]:
    """
    Logout the current user.
    
    This will invalidate the refresh token.
    """
    auth_service = AuthService(db)
    
    await auth_service.logout(current_user.id)
    
    logger.info(f"User logged out: {current_user.email}")
    
    return SuccessResponse(
        data=None,
        message="Logged out successfully",
    )

