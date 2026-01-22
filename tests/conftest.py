"""
Test Configuration and Fixtures
Shared fixtures for all tests
"""

import asyncio
import os
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.item import Item, ItemStatus, ItemCategory
from app.utils.security import hash_password, create_access_token


# Test database URL - use PostgreSQL in Docker, SQLite locally
# Check if running in Docker (DATABASE_URL contains 'db:' hostname)
DATABASE_URL = os.getenv("DATABASE_URL", "")
if "db:" in DATABASE_URL or os.getenv("DOCKER_ENV"):
    # Running in Docker - use PostgreSQL
    TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@db:5432/backend_db_test"
else:
    # Running locally - use SQLite
    TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)

# Test session factory
TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Create a fresh database for each test.
    """
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Provide session
    async with TestSessionLocal() as session:
        yield session
    
    # Drop tables after test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create test client with overridden database dependency.
    """
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    """
    Create a test user.
    """
    user = User(
        email="test@example.com",
        hashed_password=hash_password("Test@123!"),
        first_name="Test",
        last_name="User",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_user_token(test_user: User) -> str:
    """
    Create an access token for test user.
    """
    return create_access_token({"sub": test_user.id, "email": test_user.email})


@pytest_asyncio.fixture
async def auth_headers(test_user_token: str) -> dict:
    """
    Create authorization headers for test user.
    """
    return {"Authorization": f"Bearer {test_user_token}"}


@pytest_asyncio.fixture
async def inactive_user(db_session: AsyncSession) -> User:
    """
    Create an inactive test user.
    """
    user = User(
        email="inactive@example.com",
        hashed_password=hash_password("Test@123!"),
        first_name="Inactive",
        last_name="User",
        is_active=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_items(db_session: AsyncSession) -> list[Item]:
    """
    Create test items for list/analytics tests.
    """
    items = [
        Item(
            name="Electronics Item 1",
            description="Test electronics",
            price=99.99,
            status=ItemStatus.ACTIVE,
            category=ItemCategory.ELECTRONICS,
        ),
        Item(
            name="Electronics Item 2",
            description="Test electronics 2",
            price=199.99,
            status=ItemStatus.ACTIVE,
            category=ItemCategory.ELECTRONICS,
        ),
        Item(
            name="Clothing Item",
            description="Test clothing",
            price=49.99,
            status=ItemStatus.ACTIVE,
            category=ItemCategory.CLOTHING,
        ),
        Item(
            name="Book Item",
            description="Test book",
            price=19.99,
            status=ItemStatus.INACTIVE,
            category=ItemCategory.BOOKS,
        ),
        Item(
            name="Home Item",
            description="Test home",
            price=299.99,
            status=ItemStatus.ACTIVE,
            category=ItemCategory.HOME,
        ),
    ]
    
    for item in items:
        db_session.add(item)
    
    await db_session.commit()
    
    for item in items:
        await db_session.refresh(item)
    
    return items

