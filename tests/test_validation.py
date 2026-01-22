"""
Validation Tests
Tests for Pydantic schema validation
"""

import pytest
from pydantic import ValidationError

from app.schemas.user import UserCreate, UserUpdate
from app.schemas.item import ItemCreate, ItemUpdate
from app.models.item import ItemStatus, ItemCategory


class TestUserValidation:
    """Tests for user schema validation"""
    
    def test_user_create_valid(self) -> None:
        """Test valid user creation data"""
        user = UserCreate(
            email="test@example.com",
            password="SecurePass@123",
            first_name="Test",
            last_name="User",
        )
        
        assert user.email == "test@example.com"
        assert user.first_name == "Test"
    
    def test_user_create_invalid_email(self) -> None:
        """Test user creation with invalid email fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="invalid-email",
                password="SecurePass@123",
                first_name="Test",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"][0] == "email" for e in errors)
    
    def test_user_create_weak_password_too_short(self) -> None:
        """Test user creation with short password fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="Short1!",
                first_name="Test",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("password" in str(e) for e in errors)
    
    def test_user_create_password_no_uppercase(self) -> None:
        """Test password without uppercase fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="lowercase123!",
                first_name="Test",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("uppercase" in str(e).lower() for e in errors)
    
    def test_user_create_password_no_special(self) -> None:
        """Test password without special character fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="NoSpecial123",
                first_name="Test",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("special" in str(e).lower() for e in errors)
    
    def test_user_create_name_with_numbers(self) -> None:
        """Test name with numbers fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="SecurePass@123",
                first_name="Test123",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("first_name" in str(e) for e in errors)
    
    def test_user_create_name_trimmed(self) -> None:
        """Test name is trimmed"""
        user = UserCreate(
            email="test@example.com",
            password="SecurePass@123",
            first_name="  Test  ",
            last_name="  User  ",
        )
        
        assert user.first_name == "Test"
        assert user.last_name == "User"
    
    def test_user_update_partial(self) -> None:
        """Test partial user update"""
        update = UserUpdate(first_name="NewName")
        
        assert update.first_name == "NewName"
        assert update.last_name is None
    
    def test_user_create_password_no_lowercase(self) -> None:
        """Test password without lowercase fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="UPPERCASE123!",
                first_name="Test",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("lowercase" in str(e).lower() for e in errors)
    
    def test_user_create_password_no_digit(self) -> None:
        """Test password without digit fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="NoDigitsHere!",
                first_name="Test",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("digit" in str(e).lower() for e in errors)
    
    def test_user_create_first_name_too_short(self) -> None:
        """Test first name too short fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="SecurePass@123",
                first_name="A",
                last_name="User",
            )
        
        errors = exc_info.value.errors()
        assert any("first_name" in str(e) for e in errors)
    
    def test_user_create_last_name_with_special_chars(self) -> None:
        """Test last name with special characters fails"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                password="SecurePass@123",
                first_name="Test",
                last_name="User@123",
            )
        
        errors = exc_info.value.errors()
        assert any("last_name" in str(e) for e in errors)
    
    def test_user_update_name_trimmed(self) -> None:
        """Test user update name is trimmed"""
        update = UserUpdate(first_name="  Updated  ")
        
        assert update.first_name == "Updated"
    
    def test_user_update_empty_valid(self) -> None:
        """Test empty user update is valid"""
        update = UserUpdate()
        
        assert update.first_name is None
        assert update.last_name is None


class TestItemValidation:
    """Tests for item schema validation"""
    
    def test_item_create_valid(self) -> None:
        """Test valid item creation data"""
        item = ItemCreate(
            name="Test Item",
            description="A test item",
            price=99.99,
            status=ItemStatus.ACTIVE,
            category=ItemCategory.ELECTRONICS,
        )
        
        assert item.name == "Test Item"
        assert item.price == 99.99
    
    def test_item_create_minimal(self) -> None:
        """Test item creation with minimal required fields"""
        item = ItemCreate(
            name="Test Item",
            price=9.99,
        )
        
        assert item.name == "Test Item"
        assert item.status == ItemStatus.ACTIVE
        assert item.category == ItemCategory.OTHER
    
    def test_item_create_negative_price(self) -> None:
        """Test item creation with negative price fails"""
        with pytest.raises(ValidationError) as exc_info:
            ItemCreate(
                name="Test Item",
                price=-10.00,
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"][0] == "price" for e in errors)
    
    def test_item_create_empty_name(self) -> None:
        """Test item creation with empty name fails"""
        with pytest.raises(ValidationError) as exc_info:
            ItemCreate(
                name="",
                price=9.99,
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"][0] == "name" for e in errors)
    
    def test_item_create_price_rounded(self) -> None:
        """Test price is rounded to 2 decimal places"""
        item = ItemCreate(
            name="Test Item",
            price=99.999,
        )
        
        assert item.price == 100.0
    
    def test_item_create_name_trimmed(self) -> None:
        """Test item name is trimmed"""
        item = ItemCreate(
            name="  Test Item  ",
            price=9.99,
        )
        
        assert item.name == "Test Item"
    
    def test_item_update_partial(self) -> None:
        """Test partial item update"""
        update = ItemUpdate(name="Updated Name")
        
        assert update.name == "Updated Name"
        assert update.price is None
        assert update.status is None
    
    def test_item_update_status(self) -> None:
        """Test updating item status"""
        update = ItemUpdate(status=ItemStatus.INACTIVE)
        
        assert update.status == ItemStatus.INACTIVE
    
    def test_item_invalid_status(self) -> None:
        """Test invalid status value fails"""
        with pytest.raises(ValidationError):
            ItemCreate(
                name="Test",
                price=9.99,
                status="invalid_status",  # type: ignore
            )
    
    def test_item_invalid_category(self) -> None:
        """Test invalid category value fails"""
        with pytest.raises(ValidationError):
            ItemCreate(
                name="Test",
                price=9.99,
                category="invalid_category",  # type: ignore
            )
    
    def test_item_create_zero_price(self) -> None:
        """Test item creation with zero price is valid"""
        item = ItemCreate(
            name="Free Item",
            price=0.0,
        )
        
        assert item.price == 0.0
    
    def test_item_create_long_description(self) -> None:
        """Test item creation with long description"""
        long_desc = "A" * 2000
        item = ItemCreate(
            name="Test Item",
            price=9.99,
            description=long_desc,
        )
        
        assert len(item.description) == 2000
    
    def test_item_create_description_too_long(self) -> None:
        """Test item creation with description too long fails"""
        with pytest.raises(ValidationError) as exc_info:
            ItemCreate(
                name="Test Item",
                price=9.99,
                description="A" * 2001,
            )
        
        errors = exc_info.value.errors()
        assert any("description" in str(e) for e in errors)
    
    def test_item_create_name_too_long(self) -> None:
        """Test item creation with name too long fails"""
        with pytest.raises(ValidationError) as exc_info:
            ItemCreate(
                name="A" * 256,
                price=9.99,
            )
        
        errors = exc_info.value.errors()
        assert any("name" in str(e) for e in errors)
    
    def test_item_update_price_rounded(self) -> None:
        """Test item update price is rounded"""
        update = ItemUpdate(price=49.999)
        
        assert update.price == 50.0
    
    def test_item_update_name_trimmed(self) -> None:
        """Test item update name is trimmed"""
        update = ItemUpdate(name="  Updated Name  ")
        
        assert update.name == "Updated Name"
    
    def test_item_update_all_fields(self) -> None:
        """Test item update with all fields"""
        update = ItemUpdate(
            name="Updated",
            description="Updated description",
            price=199.99,
            status=ItemStatus.ARCHIVED,
            category=ItemCategory.SPORTS,
        )
        
        assert update.name == "Updated"
        assert update.description == "Updated description"
        assert update.price == 199.99
        assert update.status == ItemStatus.ARCHIVED
        assert update.category == ItemCategory.SPORTS
    
    def test_item_all_statuses(self) -> None:
        """Test all item status values are valid"""
        for status in ItemStatus:
            item = ItemCreate(
                name="Test",
                price=9.99,
                status=status,
            )
            assert item.status == status
    
    def test_item_all_categories(self) -> None:
        """Test all item category values are valid"""
        for category in ItemCategory:
            item = ItemCreate(
                name="Test",
                price=9.99,
                category=category,
            )
            assert item.category == category

