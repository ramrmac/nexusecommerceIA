"""Database configuration and session management - Wrapper for D1 database.

This module provides backward compatibility with the old database.py API
while using the new D1 implementation underneath.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any
from sqlalchemy.orm import DeclarativeBase

# Define Base here to avoid circular imports
class Base(DeclarativeBase):
    """Base class for all models (compatibility)."""
    pass

# Re-export the Base class
__all__ = [
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_db",
    "init_db",
    "close_db",
    "get_db_context",
]

# Placeholders for backward compatibility
engine = None
AsyncSessionLocal = None

# Lazy imports to avoid circular dependency
_D1SessionLocal = None
_D1Engine = None
_D1_DB = None


def _get_d1_globals():
    """Lazy import of D1 globals."""
    global _D1SessionLocal, _D1Engine, _D1_DB
    if _D1SessionLocal is None:
        from app.core.database_d1 import (
            D1SessionLocal as _D1SessionLocal_,
            D1Engine as _D1Engine_,
            D1_DB as _D1_DB_,
        )
        _D1SessionLocal = _D1SessionLocal_
        _D1Engine = _D1Engine_
        _D1_DB = _D1_DB_
    return _D1SessionLocal, _D1Engine, _D1_DB


async def get_db() -> AsyncGenerator[Any, None]:
    """Dependency for getting database session (D1)."""
    D1SessionLocal, _, _ = _get_d1_globals()
    if D1SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    async with D1SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database tables (delegates to D1)."""
    from app.core.database_d1 import init_db_d1, D1_DB
    if D1_DB is not None:
        await init_db_d1(D1_DB)


async def close_db() -> None:
    """Close database connections."""
    from app.core.database_d1 import close_db_d1
    await close_db_d1()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[Any, None]:
    """Context manager for database session (for scripts/background tasks)."""
    D1SessionLocal, _, _ = _get_d1_globals()
    if D1SessionLocal is None:
        raise RuntimeError("Database not initialized")
    async with D1SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()