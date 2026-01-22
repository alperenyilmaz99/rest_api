"""
Item Service
Business logic for item operations
"""

from typing import Optional

from sqlalchemy import select, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import Item, ItemStatus, ItemCategory
from app.schemas.item import ItemCreate, ItemUpdate, CategoryCount, CategoryDensityData
from app.services.cache import cache_service
from app.utils.exceptions import NotFoundException


class ItemService:
    """Service for handling item operations"""
    
    CACHE_PREFIX = "items"
    CACHE_TTL = 300  # 5 minutes
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, data: ItemCreate) -> Item:
        """
        Create a new item.
        
        Args:
            data: Item creation data
            
        Returns:
            Created item instance
        """
        item = Item(
            name=data.name,
            description=data.description,
            price=data.price,
            status=data.status,
            category=data.category,
        )
        
        self.db.add(item)
        await self.db.flush()
        await self.db.refresh(item)
        
        # Invalidate list cache
        await cache_service.delete_pattern(f"{self.CACHE_PREFIX}:list:*")
        await cache_service.delete(f"{self.CACHE_PREFIX}:analytics")
        
        return item
    
    async def get_by_id(self, item_id: str) -> Item:
        """
        Get item by ID.
        
        Args:
            item_id: Item ID
            
        Returns:
            Item instance
            
        Raises:
            NotFoundException: If item not found
        """
        result = await self.db.execute(
            select(Item).where(
                Item.id == item_id,
                Item.is_deleted == False,
            )
        )
        item = result.scalar_one_or_none()
        
        if not item:
            raise NotFoundException(
                message="Item not found",
                details={"item_id": item_id},
            )
        
        return item
    
    async def list(
        self,
        page: int = 1,
        per_page: int = 10,
        status: Optional[ItemStatus] = None,
        category: Optional[ItemCategory] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> tuple[list[Item], int]:
        """
        List items with pagination and filtering.
        
        Args:
            page: Page number (1-indexed)
            per_page: Items per page
            status: Optional status filter
            category: Optional category filter
            sort_by: Field to sort by
            sort_order: Sort order (asc/desc)
            
        Returns:
            Tuple of (items, total_count)
        """
        # Build cache key from parameters
        status_val = status.value if status else "all"
        category_val = category.value if category else "all"
        cache_key = f"{self.CACHE_PREFIX}:list:{page}:{per_page}:{status_val}:{category_val}:{sort_by}:{sort_order}"
        
        # Try cache first
        cached = await cache_service.get(cache_key)
        if cached:
            # Reconstruct items from cached data
            cached_items = []
            for item_data in cached["items"]:
                item = Item(
                    id=item_data["id"],
                    name=item_data["name"],
                    description=item_data.get("description"),
                    price=item_data["price"],
                    status=ItemStatus(item_data["status"]),
                    category=ItemCategory(item_data["category"]),
                    is_deleted=item_data["is_deleted"],
                )
                cached_items.append(item)
            return cached_items, cached["total"]
        
        # Build base query
        query = select(Item).where(Item.is_deleted == False)
        count_query = select(func.count(Item.id)).where(Item.is_deleted == False)
        
        # Apply filters
        if status:
            query = query.where(Item.status == status)
            count_query = count_query.where(Item.status == status)
        
        if category:
            query = query.where(Item.category == category)
            count_query = count_query.where(Item.category == category)
        
        # Get total count
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply sorting
        sort_column = getattr(Item, sort_by, Item.created_at)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # Apply pagination
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page)
        
        # Execute query
        result = await self.db.execute(query)
        items = list(result.scalars().all())
        
        # Cache the results
        cache_data = {
            "items": [
                {
                    "id": item.id,
                    "name": item.name,
                    "description": item.description,
                    "price": item.price,
                    "status": item.status.value,
                    "category": item.category.value,
                    "is_deleted": item.is_deleted,
                    "created_at": str(item.created_at),
                    "updated_at": str(item.updated_at),
                }
                for item in items
            ],
            "total": total,
        }
        await cache_service.set(cache_key, cache_data, expire=self.CACHE_TTL)
        
        return items, total
    
    async def update(self, item_id: str, data: ItemUpdate) -> Item:
        """
        Update an item.
        
        Args:
            item_id: Item ID
            data: Update data
            
        Returns:
            Updated item instance
            
        Raises:
            NotFoundException: If item not found
        """
        item = await self.get_by_id(item_id)
        
        # Update only provided fields
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(item, field, value)
        
        await self.db.flush()
        await self.db.refresh(item)
        
        # Invalidate caches
        await cache_service.delete(f"{self.CACHE_PREFIX}:{item_id}")
        await cache_service.delete_pattern(f"{self.CACHE_PREFIX}:list:*")
        await cache_service.delete(f"{self.CACHE_PREFIX}:analytics")
        
        return item
    
    async def delete(self, item_id: str) -> None:
        """
        Soft delete an item.
        
        Args:
            item_id: Item ID
            
        Raises:
            NotFoundException: If item not found
        """
        item = await self.get_by_id(item_id)
        item.is_deleted = True
        
        await self.db.flush()
        
        # Invalidate caches
        await cache_service.delete(f"{self.CACHE_PREFIX}:{item_id}")
        await cache_service.delete_pattern(f"{self.CACHE_PREFIX}:list:*")
        await cache_service.delete(f"{self.CACHE_PREFIX}:analytics")
    
    async def get_category_density(self) -> CategoryDensityData:
        """
        Get category density analytics.
        
        Returns:
            CategoryDensityData with counts and percentages
        """
        # Try cache first
        cache_key = f"{self.CACHE_PREFIX}:analytics"
        cached = await cache_service.get(cache_key)
        
        if cached:
            return CategoryDensityData(**cached)
        
        # Get total count
        total_result = await self.db.execute(
            select(func.count(Item.id)).where(Item.is_deleted == False)
        )
        total_items = total_result.scalar() or 0
        
        # Get counts by category using aggregation
        category_query = (
            select(
                Item.category,
                func.count(Item.id).label("count"),
            )
            .where(Item.is_deleted == False)
            .group_by(Item.category)
            .order_by(desc("count"))
        )
        
        result = await self.db.execute(category_query)
        category_counts = result.all()
        
        # Build response
        categories = []
        for category, count in category_counts:
            percentage = round((count / total_items * 100), 2) if total_items > 0 else 0.0
            categories.append(
                CategoryCount(
                    category=category.value,
                    count=count,
                    percentage=percentage,
                )
            )
        
        data = CategoryDensityData(
            total_items=total_items,
            categories=categories,
        )
        
        # Cache the result
        await cache_service.set(
            cache_key,
            data.model_dump(),
            expire=self.CACHE_TTL,
        )
        
        return data

