"""
Health Check and Root Endpoint Tests
Tests for application health monitoring endpoints
"""

import pytest
from httpx import AsyncClient


class TestHealthCheck:
    """Tests for health check endpoint"""
    
    @pytest.mark.asyncio
    async def test_health_check_success(self, client: AsyncClient) -> None:
        """Test health check returns healthy status"""
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "version" in data
        assert "checks" in data
        assert "database" in data["checks"]
        assert "redis" in data["checks"]
    
    @pytest.mark.asyncio
    async def test_health_check_database_status(self, client: AsyncClient) -> None:
        """Test health check includes database status"""
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        db_check = data["checks"]["database"]
        assert "status" in db_check
        assert db_check["status"] in ["healthy", "unhealthy", "unknown"]
    
    @pytest.mark.asyncio
    async def test_health_check_redis_status(self, client: AsyncClient) -> None:
        """Test health check includes redis status"""
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        redis_check = data["checks"]["redis"]
        assert "status" in redis_check
        # Redis might be unavailable in test environment
        assert redis_check["status"] in ["healthy", "unhealthy", "unavailable", "unknown"]


class TestRootEndpoint:
    """Tests for root API endpoint"""
    
    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: AsyncClient) -> None:
        """Test root endpoint returns API info"""
        response = await client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data
        assert "redoc" in data
    
    @pytest.mark.asyncio
    async def test_root_endpoint_docs_links(self, client: AsyncClient) -> None:
        """Test root endpoint provides correct documentation links"""
        response = await client.get("/")
        
        data = response.json()
        assert data["docs"] == "/docs"
        assert data["redoc"] == "/redoc"


class TestOpenAPIEndpoints:
    """Tests for OpenAPI documentation endpoints"""
    
    @pytest.mark.asyncio
    async def test_openapi_json(self, client: AsyncClient) -> None:
        """Test OpenAPI JSON schema is accessible"""
        response = await client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert "paths" in data
    
    @pytest.mark.asyncio
    async def test_swagger_ui_accessible(self, client: AsyncClient) -> None:
        """Test Swagger UI is accessible"""
        response = await client.get("/docs")
        
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_redoc_accessible(self, client: AsyncClient) -> None:
        """Test ReDoc is accessible"""
        response = await client.get("/redoc")
        
        assert response.status_code == 200
