"""
User Service
Business logic for user operations
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserUpdate
from app.utils.exceptions import NotFoundException


class UserService:
    """Service for handling user operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, user_id: str) -> User:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User instance
            
        Raises:
            NotFoundException: If user not found
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise NotFoundException(
                message="User not found",
                details={"user_id": user_id},
            )
        
        return user
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            email: User email
            
        Returns:
            User instance or None
        """
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()
    
    async def update(self, user_id: str, data: UserUpdate) -> User:
        """
        Update user profile.
        
        Args:
            user_id: User ID
            data: Update data
            
        Returns:
            Updated user instance
            
        Raises:
            NotFoundException: If user not found
        """
        user = await self.get_by_id(user_id)
        
        # Update only provided fields
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def deactivate(self, user_id: str) -> User:
        """
        Deactivate user account.
        
        Args:
            user_id: User ID
            
        Returns:
            Deactivated user instance
            
        Raises:
            NotFoundException: If user not found
        """
        user = await self.get_by_id(user_id)
        user.is_active = False
        user.refresh_token = None
        
        await self.db.flush()
        await self.db.refresh(user)
        
        return user

