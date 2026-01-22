"""
Item Routes
Endpoints for item CRUD operations and analytics
"""

import logging
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.item import ItemStatus, ItemCategory
from app.schemas.item import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    ItemListResponse,
    CategoryDensityResponse,
)
from app.schemas.common import SuccessResponse
from app.services.item import ItemService


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/items", tags=["Items"])


@router.get(
    "",
    response_model=ItemListResponse,
    summary="List items",
    description="Get paginated list of items with optional filtering and sorting",
)
async def list_items(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number"),
    per_page: int = Query(default=10, ge=1, le=100, description="Items per page"),
    status: Optional[ItemStatus] = Query(default=None, description="Filter by status"),
    category: Optional[ItemCategory] = Query(default=None, description="Filter by category"),
    sort_by: str = Query(
        default="created_at",
        description="Sort field (created_at, name, price)",
    ),
    sort_order: str = Query(
        default="desc",
        description="Sort order (asc, desc)",
    ),
) -> ItemListResponse:
    """
    List all items with pagination.
    
    - **page**: Page number (starts from 1)
    - **per_page**: Number of items per page (1-100)
    - **status**: Filter by item status (active, inactive, pending, archived)
    - **category**: Filter by category (electronics, clothing, books, home, sports, other)
    - **sort_by**: Sort by field (created_at, name, price)
    - **sort_order**: Sort direction (asc, desc)
    """
    item_service = ItemService(db)
    
    items, total = await item_service.list(
        page=page,
        per_page=per_page,
        status=status,
        category=category,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    total_pages = (total + per_page - 1) // per_page
    
    return ItemListResponse(
        data=[ItemResponse.model_validate(item) for item in items],
        pagination={
            "page": page,
            "per_page": per_page,
            "total_items": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
    )


@router.post(
    "",
    response_model=SuccessResponse[ItemResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create item",
    description="Create a new item",
)
async def create_item(
    data: ItemCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[ItemResponse]:
    """
    Create a new item.
    
    Requires authentication.
    
    - **name**: Item name (required)
    - **description**: Item description (optional)
    - **price**: Item price (required, must be >= 0)
    - **status**: Item status (default: active)
    - **category**: Item category (default: other)
    """
    item_service = ItemService(db)
    
    item = await item_service.create(data)
    
    logger.info(f"Item created: {item.id} by user {current_user.email}")
    
    return SuccessResponse(
        data=ItemResponse.model_validate(item),
        message="Item created successfully",
    )


@router.get(
    "/analytics/category-density",
    response_model=CategoryDensityResponse,
    summary="Category density analytics",
    description="Get item count and percentage distribution by category",
)
async def get_category_density(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CategoryDensityResponse:
    """
    Get category density analytics.
    
    Returns total item count and breakdown by category with counts and percentages.
    Results are cached for 5 minutes.
    """
    item_service = ItemService(db)
    
    analytics = await item_service.get_category_density()
    
    return CategoryDensityResponse(data=analytics)


@router.get(
    "/{item_id}",
    response_model=SuccessResponse[ItemResponse],
    summary="Get item",
    description="Get a single item by ID",
)
async def get_item(
    item_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[ItemResponse]:
    """
    Get a single item by its ID.
    
    - **item_id**: UUID of the item
    """
    item_service = ItemService(db)
    
    item = await item_service.get_by_id(item_id)
    
    return SuccessResponse(
        data=ItemResponse.model_validate(item),
    )


@router.put(
    "/{item_id}",
    response_model=SuccessResponse[ItemResponse],
    summary="Update item",
    description="Update an existing item",
)
async def update_item(
    item_id: str,
    data: ItemUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[ItemResponse]:
    """
    Update an existing item.
    
    Requires authentication. Only provided fields will be updated.
    
    - **item_id**: UUID of the item to update
    """
    item_service = ItemService(db)
    
    item = await item_service.update(item_id, data)
    
    logger.info(f"Item updated: {item.id} by user {current_user.email}")
    
    return SuccessResponse(
        data=ItemResponse.model_validate(item),
        message="Item updated successfully",
    )


@router.delete(
    "/{item_id}",
    response_model=SuccessResponse[None],
    summary="Delete item",
    description="Soft delete an item",
)
async def delete_item(
    item_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse[None]:
    """
    Delete an item (soft delete).
    
    Requires authentication. The item will be marked as deleted but not removed from the database.
    
    - **item_id**: UUID of the item to delete
    """
    item_service = ItemService(db)
    
    await item_service.delete(item_id)
    
    logger.info(f"Item deleted: {item_id} by user {current_user.email}")
    
    return SuccessResponse(
        data=None,
        message="Item deleted successfully",
    )

