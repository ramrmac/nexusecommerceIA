"""Database configuration and session management - Wrapper for D1 database."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any

from app.core.database_d1 import (
    get_db_d1 as _get_db_d1,
    init_db_d1 as _init_db_d1,
    close_db_d1 as _close_db_d1,
    D1SessionLocal as _D1SessionLocal,
    D1Engine as _D1Engine,
    D1_DB as _D1_DB,
)
from sqlalchemy.orm import DeclarativeBase

# Re-export the Base class from database_d1 (which uses the same Base from database_d1)
from app.core.database_d1 import Base

# Re-export the engine and session factory for compatibility
engine = None  # Will be set during init
AsyncSessionLocal = None

# Alias the D1 functions for backward compatibility
async def get_db() -> Any:
    """Dependency for getting database session."""
    async with _D1SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database tables."""
    # This is handled by init_db_d1 which is called in lifespan
    pass


async def close_db() -> None:
    """Close database connections."""
    # Handled by close_db_d1 in lifespan
    pass


@asynccontextmanager
async def get_db_context() -> Any:
    """Context manager for database session (for scripts/background tasks)."""
    from app.core.database_d1 import D1SessionLocal
    async with D1SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# For backward compatibility - expose the Base
__all__ = [
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_db",
    "init_db",
    "close_db",
    "get_db_context",
]