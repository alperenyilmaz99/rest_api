"""
Service Layer Tests
Tests for business logic services
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.item import Item, ItemStatus, ItemCategory
from app.services.user import UserService
from app.services.item import ItemService
from app.services.auth import AuthService
from app.schemas.user import UserUpdate
from app.schemas.item import ItemCreate, ItemUpdate
from app.utils.exceptions import NotFoundException, DuplicateException, AuthenticationException


class TestUserService:
    """Tests for UserService"""
    
    @pytest.mark.asyncio
    async def test_get_by_id_success(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test getting user by ID"""
        service = UserService(db_session)
        user = await service.get_by_id(test_user.id)
        
        assert user.id == test_user.id
        assert user.email == test_user.email
    
    @pytest.mark.asyncio
    async def test_get_by_id_not_found(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test getting non-existent user raises exception"""
        service = UserService(db_session)
        
        with pytest.raises(NotFoundException) as exc_info:
            await service.get_by_id("00000000-0000-0000-0000-000000000000")
        
        assert "User not found" in str(exc_info.value.message)
    
    @pytest.mark.asyncio
    async def test_get_by_email_success(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test getting user by email"""
        service = UserService(db_session)
        user = await service.get_by_email(test_user.email)
        
        assert user is not None
        assert user.email == test_user.email
    
    @pytest.mark.asyncio
    async def test_get_by_email_not_found(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test getting non-existent email returns None"""
        service = UserService(db_session)
        user = await service.get_by_email("nonexistent@example.com")
        
        assert user is None
    
    @pytest.mark.asyncio
    async def test_update_user(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test updating user profile"""
        service = UserService(db_session)
        update_data = UserUpdate(first_name="Updated", last_name="Name")
        
        updated_user = await service.update(test_user.id, update_data)
        
        assert updated_user.first_name == "Updated"
        assert updated_user.last_name == "Name"
    
    @pytest.mark.asyncio
    async def test_deactivate_user(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test deactivating user account"""
        service = UserService(db_session)
        
        deactivated_user = await service.deactivate(test_user.id)
        
        assert deactivated_user.is_active is False
        assert deactivated_user.refresh_token is None


class TestAuthService:
    """Tests for AuthService"""
    
    @pytest.mark.asyncio
    async def test_register_success(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test successful user registration"""
        service = AuthService(db_session)
        
        user = await service.register(
            email="newuser@example.com",
            password="SecurePass@123",
            first_name="New",
            last_name="User",
        )
        
        assert user.email == "newuser@example.com"
        assert user.first_name == "New"
        assert user.hashed_password != "SecurePass@123"
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test registration with existing email raises exception"""
        service = AuthService(db_session)
        
        with pytest.raises(DuplicateException) as exc_info:
            await service.register(
                email=test_user.email,
                password="SecurePass@123",
                first_name="Another",
                last_name="User",
            )
        
        assert "already exists" in str(exc_info.value.message)
    
    @pytest.mark.asyncio
    async def test_authenticate_success(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test successful authentication"""
        service = AuthService(db_session)
        
        user, tokens = await service.authenticate(
            email=test_user.email,
            password="Test@123!",
        )
        
        assert user.email == test_user.email
        assert tokens.access_token is not None
        assert tokens.refresh_token is not None
    
    @pytest.mark.asyncio
    async def test_authenticate_invalid_password(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test authentication with wrong password fails"""
        service = AuthService(db_session)
        
        with pytest.raises(AuthenticationException):
            await service.authenticate(
                email=test_user.email,
                password="WrongPassword@123",
            )
    
    @pytest.mark.asyncio
    async def test_authenticate_inactive_user(
        self,
        db_session: AsyncSession,
        inactive_user: User,
    ) -> None:
        """Test authentication with inactive user fails"""
        service = AuthService(db_session)
        
        with pytest.raises(AuthenticationException) as exc_info:
            await service.authenticate(
                email=inactive_user.email,
                password="Test@123!",
            )
        
        assert "deactivated" in str(exc_info.value.message)
    
    @pytest.mark.asyncio
    async def test_logout(
        self,
        db_session: AsyncSession,
        test_user: User,
    ) -> None:
        """Test logout clears refresh token"""
        service = AuthService(db_session)
        
        # First authenticate to set refresh token
        await service.authenticate(
            email=test_user.email,
            password="Test@123!",
        )
        
        # Logout
        await service.logout(test_user.id)
        
        # Verify refresh token is cleared
        await db_session.refresh(test_user)
        assert test_user.refresh_token is None


class TestItemService:
    """Tests for ItemService"""
    
    @pytest.mark.asyncio
    async def test_create_item(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test creating a new item"""
        service = ItemService(db_session)
        item_data = ItemCreate(
            name="Test Item",
            description="A test item",
            price=99.99,
            status=ItemStatus.ACTIVE,
            category=ItemCategory.ELECTRONICS,
        )
        
        item = await service.create(item_data)
        
        assert item.name == "Test Item"
        assert item.price == 99.99
        assert item.status == ItemStatus.ACTIVE
    
    @pytest.mark.asyncio
    async def test_get_by_id_success(
        self,
        db_session: AsyncSession,
        test_items: list[Item],
    ) -> None:
        """Test getting item by ID"""
        service = ItemService(db_session)
        item = await service.get_by_id(test_items[0].id)
        
        assert item.id == test_items[0].id
    
    @pytest.mark.asyncio
    async def test_get_by_id_not_found(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test getting non-existent item raises exception"""
        service = ItemService(db_session)
        
        with pytest.raises(NotFoundException):
            await service.get_by_id("00000000-0000-0000-0000-000000000000")
    
    @pytest.mark.asyncio
    async def test_list_items(
        self,
        db_session: AsyncSession,
        test_items: list[Item],
    ) -> None:
        """Test listing items with pagination"""
        service = ItemService(db_session)
        items, total = await service.list(page=1, per_page=10)
        
        assert len(items) == 5
        assert total == 5
    
    @pytest.mark.asyncio
    async def test_list_items_with_filter(
        self,
        db_session: AsyncSession,
        test_items: list[Item],
    ) -> None:
        """Test listing items with status filter"""
        service = ItemService(db_session)
        items, total = await service.list(
            page=1,
            per_page=10,
            status=ItemStatus.ACTIVE,
        )
        
        assert total == 4  # 4 active items out of 5
        for item in items:
            assert item.status == ItemStatus.ACTIVE
    
    @pytest.mark.asyncio
    async def test_update_item(
        self,
        db_session: AsyncSession,
        test_items: list[Item],
    ) -> None:
        """Test updating an item"""
        service = ItemService(db_session)
        update_data = ItemUpdate(name="Updated Name", price=199.99)
        
        updated_item = await service.update(test_items[0].id, update_data)
        
        assert updated_item.name == "Updated Name"
        assert updated_item.price == 199.99
    
    @pytest.mark.asyncio
    async def test_delete_item(
        self,
        db_session: AsyncSession,
        test_items: list[Item],
    ) -> None:
        """Test soft deleting an item"""
        service = ItemService(db_session)
        item_id = test_items[0].id
        
        await service.delete(item_id)
        
        # Item should not be found anymore (soft deleted)
        with pytest.raises(NotFoundException):
            await service.get_by_id(item_id)
    
    @pytest.mark.asyncio
    async def test_get_category_density(
        self,
        db_session: AsyncSession,
        test_items: list[Item],
    ) -> None:
        """Test category density analytics"""
        service = ItemService(db_session)
        
        analytics = await service.get_category_density()
        
        assert analytics.total_items == 5
        assert len(analytics.categories) > 0
        
        # Verify percentages add up to 100
        total_percentage = sum(cat.percentage for cat in analytics.categories)
        assert abs(total_percentage - 100.0) < 0.1
    
    @pytest.mark.asyncio
    async def test_get_category_density_empty(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Test category density with no items"""
        service = ItemService(db_session)
        
        analytics = await service.get_category_density()
        
        assert analytics.total_items == 0
        assert analytics.categories == []
