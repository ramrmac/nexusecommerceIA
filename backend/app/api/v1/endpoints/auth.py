"""Authentication endpoints."""

from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.models.user import User, UserStatus
from app.services.auth import (
    authenticate_user,
    create_access_token,
    decode_token,
    get_password_hash,
)

router = APIRouter()
settings = get_settings()

# Custom OAuth2 scheme that allows optional authentication for demo mode
class OptionalOAuth2PasswordBearer(OAuth2PasswordBearer):
    async def __call__(self, request: Request) -> str | None:
        authorization: str | None = request.headers.get("Authorization")
        if not authorization:
            return None
        scheme, param = authorization.split(" ", 1)
        if scheme.lower() != "bearer":
            return None
        return param

oauth2_scheme = OptionalOAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    workspace_slug: str | None = None


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    status: str
    email_verified: bool
    created_at: str
    class Config:
        from_attributes = True


DEMO_USER_CONTEXT: dict = {
    "id": "demo-user-123",
    "email": "demo@nexuscommerce.ai",
    "full_name": "Demo User",
    "role": "operator",
    "status": "active",
    "workspaces": [{"id": "demo-workspace-123", "name": "Demo Workspace"}],
}


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not token or token == "":
        return DEMO_USER_CONTEXT.copy()
    try:
        payload = decode_token(token)
        if not payload:
            return DEMO_USER_CONTEXT.copy()
        email: str = payload.get("sub")
        if not email:
            return DEMO_USER_CONTEXT.copy()
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user and user.status == UserStatus.ACTIVE:
            return {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role,
                "status": user.status,
                "workspaces": getattr(user, "workspaces", []) or [],
            }
        return DEMO_USER_CONTEXT.copy()
    except Exception:
        return DEMO_USER_CONTEXT.copy()


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> Token:
    import jwt
    from datetime import datetime, timedelta
    demo_payload = {"sub": "demo@nexuscommerce.ai", "exp": datetime.utcnow() + timedelta(hours=1)}
    demo_token = jwt.encode(demo_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return Token(access_token=demo_token, expires_in=3600)