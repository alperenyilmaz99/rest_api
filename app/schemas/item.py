"""
Item Schemas
Pydantic models for item-related requests and responses
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.models.item import ItemStatus, ItemCategory


class ItemBase(BaseModel):
    """Base item schema with common fields"""
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Item name"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Item description"
    )
    price: float = Field(
        ...,
        ge=0,
        description="Item price (must be positive)"
    )
    status: ItemStatus = Field(
        default=ItemStatus.ACTIVE,
        description="Item status"
    )
    category: ItemCategory = Field(
        default=ItemCategory.OTHER,
        description="Item category"
    )


class ItemCreate(ItemBase):
    """Schema for creating a new item"""
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate and clean item name"""
        return v.strip()
    
    @field_validator("price")
    @classmethod
    def validate_price(cls, v: float) -> float:
        """Validate price has max 2 decimal places"""
        return round(v, 2)


class ItemUpdate(BaseModel):
    """Schema for updating an item"""
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Item name"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Item description"
    )
    price: Optional[float] = Field(
        None,
        ge=0,
        description="Item price"
    )
    status: Optional[ItemStatus] = Field(
        None,
        description="Item status"
    )
    category: Optional[ItemCategory] = Field(
        None,
        description="Item category"
    )
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate and clean item name"""
        if v is None:
            return v
        return v.strip()
    
    @field_validator("price")
    @classmethod
    def validate_price(cls, v: Optional[float]) -> Optional[float]:
        """Validate price has max 2 decimal places"""
        if v is None:
            return v
        return round(v, 2)


class ItemResponse(BaseModel):
    """Schema for item response"""
    id: str
    name: str
    description: Optional[str]
    price: float
    status: ItemStatus
    category: ItemCategory
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ItemListResponse(BaseModel):
    """Schema for paginated item list response"""
    success: bool = True
    data: list[ItemResponse]
    pagination: dict


class CategoryCount(BaseModel):
    """Schema for category count in analytics"""
    category: str
    count: int
    percentage: float


class CategoryDensityData(BaseModel):
    """Schema for category density analytics data"""
    total_items: int
    categories: list[CategoryCount]


class CategoryDensityResponse(BaseModel):
    """Schema for category density analytics response"""
    success: bool = True
    data: CategoryDensityData

