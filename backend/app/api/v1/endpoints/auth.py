"""Authentication endpoints - Fully Async."""

from datetime import timedelta
from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.models.user import User, UserRole, UserStatus, Workspace, user_workspace
from app.services.auth import (
    authenticate_user,
    create_access_token,
    decode_token,
    get_password_hash,
)

router = APIRouter()
settings = get_settings()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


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


class DemoLoginRequest(BaseModel):
    """Request para login de demostración."""
    pass


class DemoUserResponse(BaseModel):
    """Respuesta con token demo e info de usuario demo."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
    is_demo: bool = True


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: AsyncSession = Depends(get_db),
) -> User:
    """Usuario autenticado a partir del token JWT.

    Requiere siempre un token válido. Soporta tokens de demo (is_demo=true).
    """
    payload = await decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verificar si es token de demo
    is_demo = payload.get("is_demo", False)
    email: str | None = payload.get("sub")

    if is_demo and email == "demo@nexus.local":
        # Retornar usuario demo virtual (no existe en BD)
        from app.models.user import User as UserModel, UserRole, UserStatus
        demo_user = UserModel(
            id=UUID("00000000-0000-0000-0000-000000000001"),
            email="demo@nexus.local",
            hashed_password="",
            full_name="Usuario Demo",
            role=UserRole.VIEWER,
            status=UserStatus.ACTIVE,
            email_verified=True,
            permissions=[],
            is_deleted=False,
        )
        demo_user.workspaces = []
        demo_user.owned_workspaces = []
        return demo_user

    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token sin sujeto",
            headers={"WWW-Authenticate": "Bearer"},
        )
    result = await db.execute(
        select(User).where(User.email == email).options(selectinload(User.workspaces))
    )
    user = result.scalar_one_or_none()
    if not user or user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o inactivo",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_role(allowed_roles: List[UserRole]):
    """Dependencia que exige que el usuario autenticado tenga uno de los roles permitidos."""

    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permisos insuficientes",
            )
        return current_user

    return role_checker


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> Token:
    """Inicio de sesión: verifica credenciales y emite JWT."""
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = await create_access_token(
        {"sub": user.email}, expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return Token(access_token=access_token, expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
async def register(
    request: Request,
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Registro de un nuevo usuario y su espacio de trabajo (organización)."""
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya está registrado",
        )

    slug = user_data.workspace_slug or user_data.email.split("@")[0]
    result = await db.execute(select(Workspace).where(Workspace.slug == slug))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El slug del espacio de trabajo ya existe",
        )

    hashed_pw = await get_password_hash(user_data.password)
    user = User(
        email=user_data.email,
        hashed_password=hashed_pw,
        full_name=user_data.full_name,
        role=UserRole.ADMIN,
        status=UserStatus.ACTIVE,
        email_verified=True,
    )
    db.add(user)
    await db.flush()

    workspace = Workspace(
        name=f"Espacio de {user_data.full_name}",
        slug=slug,
        owner_id=user.id,
    )
    db.add(workspace)
    await db.flush()

    await db.execute(
        insert(user_workspace).values(user_id=user.id, workspace_id=workspace.id)
    )

    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        role=user.role.value,
        status=user.status.value,
        email_verified=user.email_verified,
        created_at=user.created_at.isoformat(),
    )


@router.post("/demo", response_model=DemoUserResponse)
@limiter.limit("10/minute")
async def demo_login(request: Request) -> DemoUserResponse:
    """Acceso como invitado (demo).

    Genera un JWT con claims de demo para explorar la plataforma
    sin registro. El usuario demo tiene permisos de solo lectura.
    """
    demo_user = UserResponse(
        id="00000000-0000-0000-0000-000000000001",
        email="demo@nexus.local",
        full_name="Usuario Demo",
        role=UserRole.VIEWER.value,
        status=UserStatus.ACTIVE.value,
        email_verified=True,
        created_at="2024-01-01T00:00:00",
    )

    # Token con claim especial is_demo=true
    access_token = await create_access_token(
        {
            "sub": demo_user.email,
            "is_demo": True,
            "role": demo_user.role,
        },
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return DemoUserResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=demo_user,
    )


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Perfil del usuario autenticado."""
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role.value,
        status=current_user.status.value,
        email_verified=current_user.email_verified,
        created_at=current_user.created_at.isoformat(),
    )


def require_not_demo():
    """Dependencia que bloquea operaciones para usuarios demo."""
    async def demo_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.email == "demo@nexus.local":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operación no permitida en modo demostración",
            )
        return current_user
    return demo_checker


def get_demo_status(
    current_user: User = Depends(get_current_user),
) -> bool:
    """Retorna True si el usuario actual es demo."""
    return current_user.email == "demo@nexus.local"