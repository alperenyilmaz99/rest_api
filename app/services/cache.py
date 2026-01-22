"""
Cache Service
Redis-based caching with fallback for when Redis is unavailable
"""

import json
import logging
from typing import Any, Optional

import redis.asyncio as redis

from app.config import settings


logger = logging.getLogger(__name__)


class CacheService:
    """Redis cache service with automatic serialization"""
    
    _instance: Optional["CacheService"] = None
    _redis: Optional[redis.Redis] = None
    
    def __new__(cls) -> "CacheService":
        """Singleton pattern for cache service"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def connect(self) -> None:
        """Initialize Redis connection"""
        try:
            self._redis = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
            await self._redis.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Cache disabled.")
            self._redis = None
    
    async def disconnect(self) -> None:
        """Close Redis connection"""
        if self._redis:
            await self._redis.close()
            logger.info("Redis connection closed")
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        if not self._redis:
            return None
        
        try:
            value = await self._redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
    ) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            expire: Optional expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        if not self._redis:
            return False
        
        try:
            serialized = json.dumps(value, default=str)
            await self._redis.set(
                key,
                serialized,
                ex=expire or settings.CACHE_EXPIRE_SECONDS,
            )
            return True
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if successful, False otherwise
        """
        if not self._redis:
            return False
        
        try:
            await self._redis.delete(key)
            return True
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> bool:
        """
        Delete all keys matching pattern.
        
        Args:
            pattern: Key pattern (e.g., "items:*")
            
        Returns:
            True if successful, False otherwise
        """
        if not self._redis:
            return False
        
        try:
            keys = await self._redis.keys(pattern)
            if keys:
                await self._redis.delete(*keys)
            return True
        except Exception as e:
            logger.error(f"Cache delete pattern error: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """
        Check if key exists in cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists, False otherwise
        """
        if not self._redis:
            return False
        
        try:
            return bool(await self._redis.exists(key))
        except Exception as e:
            logger.error(f"Cache exists error: {e}")
            return False
    
    async def health_check(self) -> bool:
        """
        Check if Redis connection is healthy.
        
        Returns:
            True if Redis is connected and responding, False otherwise
        """
        if not self._redis:
            return False
        
        try:
            await self._redis.ping()
            return True
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False
    
    @property
    def is_connected(self) -> bool:
        """Check if Redis client is initialized."""
        return self._redis is not None


# Global cache instance
cache_service = CacheService()

