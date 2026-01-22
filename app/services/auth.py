"""
Authentication Service
Handles user authentication, token generation and validation
"""

from datetime import timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User
from app.schemas.user import TokenResponse
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
    verify_token,
)
from app.utils.exceptions import AuthenticationException, DuplicateException


class AuthService:
    """Service for handling authentication operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
    ) -> User:
        """
        Register a new user.
        
        Args:
            email: User email
            password: Plain text password
            first_name: User first name
            last_name: User last name
            
        Returns:
            Created user instance
            
        Raises:
            DuplicateException: If email already exists
        """
        # Check for existing user
        existing = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        if existing.scalar_one_or_none():
            raise DuplicateException(
                message="A user with this email already exists",
                details={"email": email},
            )
        
        # Create new user
        user = User(
            email=email.lower(),
            hashed_password=hash_password(password),
            first_name=first_name,
            last_name=last_name,
        )
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def authenticate(
        self,
        email: str,
        password: str,
    ) -> tuple[User, TokenResponse]:
        """
        Authenticate user and generate tokens.
        
        Args:
            email: User email
            password: Plain text password
            
        Returns:
            Tuple of (user, token_response)
            
        Raises:
            AuthenticationException: If credentials are invalid
        """
        # Find user
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        user = result.scalar_one_or_none()
        
        if not user or not verify_password(password, user.hashed_password):
            raise AuthenticationException(
                message="Invalid email or password",
            )
        
        if not user.is_active:
            raise AuthenticationException(
                message="Account is deactivated",
            )
        
        # Generate tokens
        tokens = self._generate_tokens(user)
        
        # Store refresh token
        user.refresh_token = tokens.refresh_token
        await self.db.flush()
        
        return user, tokens
    
    async def refresh_tokens(
        self,
        refresh_token: str,
    ) -> tuple[User, TokenResponse]:
        """
        Refresh access token using refresh token.
        
        Args:
            refresh_token: JWT refresh token
            
        Returns:
            Tuple of (user, new_token_response)
            
        Raises:
            AuthenticationException: If refresh token is invalid
        """
        # Verify refresh token
        payload = verify_token(refresh_token, token_type="refresh")
        user_id = payload.get("sub")
        
        if not user_id:
            raise AuthenticationException(
                message="Invalid refresh token",
            )
        
        # Find user and verify stored refresh token
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise AuthenticationException(
                message="User not found",
            )
        
        if user.refresh_token != refresh_token:
            raise AuthenticationException(
                message="Refresh token has been revoked",
            )
        
        if not user.is_active:
            raise AuthenticationException(
                message="Account is deactivated",
            )
        
        # Generate new tokens
        tokens = self._generate_tokens(user)
        
        # Update stored refresh token
        user.refresh_token = tokens.refresh_token
        await self.db.flush()
        
        return user, tokens
    
    async def logout(self, user_id: str) -> None:
        """
        Logout user by invalidating refresh token.
        
        Args:
            user_id: User ID
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            user.refresh_token = None
            await self.db.flush()
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User instance or None
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    def _generate_tokens(self, user: User) -> TokenResponse:
        """
        Generate access and refresh tokens for user.
        
        Args:
            user: User instance
            
        Returns:
            TokenResponse with access and refresh tokens
        """
        token_data = {"sub": user.id, "email": user.email}
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

