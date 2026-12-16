"""Authentication service compatible with Cloudflare Workers - Fully Async."""

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.crypto import jwt_handler, hash_handler
from app.models.user import User, UserStatus

settings = get_settings()

async def authenticate_user(db: AsyncSession, email: str, password: str) -> Optional[User]:
    """Authenticate a user by email and password."""
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        return None
    if not await hash_handler.verify_password(password, user.hashed_password):
        return None
    return user


async def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token (async)."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    data = data.copy()
    data.update({"exp": expire})
    return await jwt_handler.create_token(data, expires_delta=int(expires_delta.total_seconds()) if expires_delta else 1800)


async def decode_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT token (async)."""
    return await jwt_handler.verify_token(token)


async def get_password_hash(password: str) -> str:
    """Hash a password (async)."""
    return await hash_handler.hash_password(password)


async def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash (async)."""
    return await hash_handler.verify_password(plain_password, hashed_password)