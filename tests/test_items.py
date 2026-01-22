"""
Item API Tests
Tests for item CRUD operations and analytics
"""

import pytest
from httpx import AsyncClient

from app.models.item import Item, ItemStatus, ItemCategory


class TestItemList:
    """Tests for item list endpoint"""
    
    @pytest.mark.asyncio
    async def test_list_items_empty(self, client: AsyncClient) -> None:
        """Test listing items when database is empty"""
        response = await client.get("/api/items")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"] == []
        assert data["pagination"]["total_items"] == 0
    
    @pytest.mark.asyncio
    async def test_list_items_with_data(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test listing items with data"""
        response = await client.get("/api/items")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]) == 5
        assert data["pagination"]["total_items"] == 5
    
    @pytest.mark.asyncio
    async def test_list_items_pagination(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item list pagination"""
        response = await client.get("/api/items?page=1&per_page=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["per_page"] == 2
        assert data["pagination"]["total_pages"] == 3
        assert data["pagination"]["has_next"] is True
        assert data["pagination"]["has_prev"] is False
    
    @pytest.mark.asyncio
    async def test_list_items_filter_by_status(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test filtering items by status"""
        response = await client.get("/api/items?status=active")
        
        assert response.status_code == 200
        data = response.json()
        # Only active items (4 out of 5)
        assert len(data["data"]) == 4
        for item in data["data"]:
            assert item["status"] == "active"
    
    @pytest.mark.asyncio
    async def test_list_items_filter_by_category(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test filtering items by category"""
        response = await client.get("/api/items?category=electronics")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        for item in data["data"]:
            assert item["category"] == "electronics"
    
    @pytest.mark.asyncio
    async def test_list_items_sorting(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item sorting"""
        response = await client.get("/api/items?sort_by=price&sort_order=asc")
        
        assert response.status_code == 200
        data = response.json()
        prices = [item["price"] for item in data["data"]]
        assert prices == sorted(prices)
    
    @pytest.mark.asyncio
    async def test_list_items_sorting_by_name(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item sorting by name"""
        response = await client.get("/api/items?sort_by=name&sort_order=asc")
        
        assert response.status_code == 200
        data = response.json()
        names = [item["name"] for item in data["data"]]
        assert names == sorted(names)
    
    @pytest.mark.asyncio
    async def test_list_items_sorting_desc(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item sorting descending"""
        response = await client.get("/api/items?sort_by=price&sort_order=desc")
        
        assert response.status_code == 200
        data = response.json()
        prices = [item["price"] for item in data["data"]]
        assert prices == sorted(prices, reverse=True)
    
    @pytest.mark.asyncio
    async def test_list_items_pagination_page_2(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item list pagination page 2"""
        response = await client.get("/api/items?page=2&per_page=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["page"] == 2
        assert data["pagination"]["has_next"] is True
        assert data["pagination"]["has_prev"] is True
    
    @pytest.mark.asyncio
    async def test_list_items_pagination_last_page(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item list pagination last page"""
        response = await client.get("/api/items?page=3&per_page=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1  # 5 items, 2 per page, page 3 has 1
        assert data["pagination"]["has_next"] is False
        assert data["pagination"]["has_prev"] is True
    
    @pytest.mark.asyncio
    async def test_list_items_combined_filters(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test filtering items with multiple filters"""
        response = await client.get("/api/items?status=active&category=electronics")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        for item in data["data"]:
            assert item["status"] == "active"
            assert item["category"] == "electronics"


class TestItemCreate:
    """Tests for item creation endpoint"""
    
    @pytest.mark.asyncio
    async def test_create_item_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test successful item creation"""
        response = await client.post(
            "/api/items",
            headers=auth_headers,
            json={
                "name": "New Item",
                "description": "A test item",
                "price": 99.99,
                "status": "active",
                "category": "electronics",
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["name"] == "New Item"
        assert data["data"]["price"] == 99.99
        assert data["data"]["status"] == "active"
        assert data["data"]["category"] == "electronics"
        assert "id" in data["data"]
    
    @pytest.mark.asyncio
    async def test_create_item_unauthorized(self, client: AsyncClient) -> None:
        """Test item creation without authentication fails"""
        response = await client.post(
            "/api/items",
            json={
                "name": "New Item",
                "price": 99.99,
            },
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_create_item_invalid_price(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test item creation with negative price fails"""
        response = await client.post(
            "/api/items",
            headers=auth_headers,
            json={
                "name": "Invalid Item",
                "price": -10.00,
            },
        )
        
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_create_item_missing_required_fields(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test item creation with missing required fields fails"""
        response = await client.post(
            "/api/items",
            headers=auth_headers,
            json={
                "description": "Missing name and price",
            },
        )
        
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_create_item_minimal_fields(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test item creation with only required fields"""
        response = await client.post(
            "/api/items",
            headers=auth_headers,
            json={
                "name": "Minimal Item",
                "price": 10.00,
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["name"] == "Minimal Item"
        assert data["data"]["status"] == "active"  # default
        assert data["data"]["category"] == "other"  # default
    
    @pytest.mark.asyncio
    async def test_create_item_price_rounded(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test item price is rounded to 2 decimal places"""
        response = await client.post(
            "/api/items",
            headers=auth_headers,
            json={
                "name": "Price Test Item",
                "price": 99.999,
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["price"] == 100.0
    
    @pytest.mark.asyncio
    async def test_create_item_with_invalid_token(self, client: AsyncClient) -> None:
        """Test item creation with invalid token fails"""
        response = await client.post(
            "/api/items",
            headers={"Authorization": "Bearer invalid-token"},
            json={
                "name": "Test Item",
                "price": 99.99,
            },
        )
        
        assert response.status_code == 401


class TestItemGet:
    """Tests for getting single item"""
    
    @pytest.mark.asyncio
    async def test_get_item_success(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test getting a single item"""
        item = test_items[0]
        response = await client.get(f"/api/items/{item.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == item.id
        assert data["data"]["name"] == item.name
    
    @pytest.mark.asyncio
    async def test_get_item_not_found(self, client: AsyncClient) -> None:
        """Test getting non-existent item returns 404"""
        response = await client.get("/api/items/00000000-0000-0000-0000-000000000000")
        
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False
        assert data["error"] == "NOT_FOUND"


class TestItemUpdate:
    """Tests for item update endpoint"""
    
    @pytest.mark.asyncio
    async def test_update_item_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_items: list[Item],
    ) -> None:
        """Test successful item update"""
        item = test_items[0]
        response = await client.put(
            f"/api/items/{item.id}",
            headers=auth_headers,
            json={
                "name": "Updated Name",
                "price": 149.99,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["name"] == "Updated Name"
        assert data["data"]["price"] == 149.99
    
    @pytest.mark.asyncio
    async def test_update_item_partial(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_items: list[Item],
    ) -> None:
        """Test partial item update"""
        item = test_items[0]
        original_price = item.price
        
        response = await client.put(
            f"/api/items/{item.id}",
            headers=auth_headers,
            json={
                "name": "Only Name Updated",
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Only Name Updated"
        assert data["data"]["price"] == original_price
    
    @pytest.mark.asyncio
    async def test_update_item_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test updating non-existent item returns 404"""
        response = await client.put(
            "/api/items/00000000-0000-0000-0000-000000000000",
            headers=auth_headers,
            json={"name": "Updated"},
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_update_item_unauthorized(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item update without authentication fails"""
        item = test_items[0]
        response = await client.put(
            f"/api/items/{item.id}",
            json={"name": "Updated"},
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_update_item_status(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_items: list[Item],
    ) -> None:
        """Test updating item status"""
        item = test_items[0]
        response = await client.put(
            f"/api/items/{item.id}",
            headers=auth_headers,
            json={"status": "inactive"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["status"] == "inactive"
    
    @pytest.mark.asyncio
    async def test_update_item_category(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_items: list[Item],
    ) -> None:
        """Test updating item category"""
        item = test_items[0]
        response = await client.put(
            f"/api/items/{item.id}",
            headers=auth_headers,
            json={"category": "books"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["category"] == "books"


class TestItemDelete:
    """Tests for item delete endpoint"""
    
    @pytest.mark.asyncio
    async def test_delete_item_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_items: list[Item],
    ) -> None:
        """Test successful item deletion (soft delete)"""
        item = test_items[0]
        
        # Delete item
        response = await client.delete(
            f"/api/items/{item.id}",
            headers=auth_headers,
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        # Verify item is not returned in list
        list_response = await client.get("/api/items")
        item_ids = [i["id"] for i in list_response.json()["data"]]
        assert item.id not in item_ids
    
    @pytest.mark.asyncio
    async def test_delete_item_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ) -> None:
        """Test deleting non-existent item returns 404"""
        response = await client.delete(
            "/api/items/00000000-0000-0000-0000-000000000000",
            headers=auth_headers,
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_delete_item_unauthorized(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test item deletion without authentication fails"""
        item = test_items[0]
        response = await client.delete(f"/api/items/{item.id}")
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_delete_item_cannot_get_after_delete(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_items: list[Item],
    ) -> None:
        """Test deleted item cannot be retrieved"""
        item = test_items[0]
        
        # Delete item
        await client.delete(
            f"/api/items/{item.id}",
            headers=auth_headers,
        )
        
        # Try to get deleted item
        response = await client.get(f"/api/items/{item.id}")
        
        assert response.status_code == 404


class TestCategoryDensity:
    """Tests for category density analytics endpoint"""
    
    @pytest.mark.asyncio
    async def test_category_density_success(
        self,
        client: AsyncClient,
        test_items: list[Item],
    ) -> None:
        """Test category density analytics"""
        response = await client.get("/api/items/analytics/category-density")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["total_items"] == 5
        assert len(data["data"]["categories"]) > 0
        
        # Verify percentages add up to 100
        total_percentage = sum(
            cat["percentage"] for cat in data["data"]["categories"]
        )
        assert abs(total_percentage - 100.0) < 0.1
    
    @pytest.mark.asyncio
    async def test_category_density_empty(self, client: AsyncClient) -> None:
        """Test category density with no items"""
        response = await client.get("/api/items/analytics/category-density")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["total_items"] == 0
        assert data["data"]["categories"] == []

