"""
Main Application Entry Point
FastAPI application setup with middleware and error handling
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import Depends, FastAPI, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db, close_db, get_db
from app.routers import users_router, items_router
from app.services.cache import cache_service
from app.utils.exceptions import APIException
from app.utils.logging import setup_logging


# Setup logging
setup_logging(debug=settings.DEBUG)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting application...")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    # Initialize cache
    await cache_service.connect()
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    
    # Close cache connection
    await cache_service.disconnect()
    
    # Close database connections
    await close_db()
    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Python Backend API

A production-ready REST API built with FastAPI.

### Features
- JWT Authentication with refresh tokens
- Full CRUD operations for items
- Category density analytics
- Redis caching for performance
- Input validation with Pydantic
- Auto-generated OpenAPI documentation

### Authentication
Most endpoints require a valid JWT token. Include it in the Authorization header:
```
Authorization: Bearer <your_access_token>
```
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handlers
@app.exception_handler(APIException)
async def api_exception_handler(
    request: Request,
    exc: APIException,
) -> JSONResponse:
    """Handle custom API exceptions"""
    logger.error(
        f"API Error: {exc.error_code} - {exc.message}",
        extra={"details": exc.details, "path": request.url.path},
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Handle Pydantic validation errors"""
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"],
        })
    
    logger.warning(
        f"Validation error at {request.url.path}",
        extra={"errors": errors},
    )
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "success": False,
            "error": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "details": {"errors": errors},
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Handle unexpected exceptions"""
    logger.exception(
        f"Unexpected error at {request.url.path}: {str(exc)}",
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "INTERNAL_ERROR",
            "message": "An unexpected error occurred",
            "details": {"error": str(exc)} if settings.DEBUG else None,
        },
    )


# Include routers
app.include_router(users_router)
app.include_router(items_router)


# Health check endpoint
@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    description="Check if the API and its dependencies (Database, Redis) are running",
)
async def health_check(
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Comprehensive health check endpoint.
    
    Checks:
    - API status
    - Database connectivity
    - Redis connectivity
    """
    health_status = {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "checks": {
            "database": {"status": "unknown"},
            "redis": {"status": "unknown"},
        },
    }
    
    # Check Database
    try:
        await db.execute(text("SELECT 1"))
        health_status["checks"]["database"] = {
            "status": "healthy",
            "message": "Database connection successful",
        }
    except Exception as e:
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "message": str(e) if settings.DEBUG else "Database connection failed",
        }
        health_status["status"] = "degraded"
    
    # Check Redis
    try:
        redis_healthy = await cache_service.health_check()
        if redis_healthy:
            health_status["checks"]["redis"] = {
                "status": "healthy",
                "message": "Redis connection successful",
            }
        else:
            health_status["checks"]["redis"] = {
                "status": "unavailable",
                "message": "Redis is not connected (cache disabled)",
            }
    except Exception as e:
        health_status["checks"]["redis"] = {
            "status": "unhealthy",
            "message": str(e) if settings.DEBUG else "Redis connection failed",
        }
        health_status["status"] = "degraded"
    
    return health_status


# Root endpoint
@app.get(
    "/",
    tags=["Root"],
    summary="API Info",
    description="Get basic API information",
)
async def root() -> dict:
    """Root endpoint with API information"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )

