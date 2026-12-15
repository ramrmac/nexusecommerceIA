"""Workspace management endpoints."""

from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User, Workspace, UserRole
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


class WorkspaceCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None


class WorkspaceUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    logo_url: str | None = None
    settings: dict | None = None
    is_active: bool | None = None


class WorkspaceResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    logo_url: str | None
    settings: dict
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


class WorkspaceMemberResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    status: str
    joined_at: str | None = None

    class Config:
        from_attributes = True


@router.get("", response_model=List[WorkspaceResponse])
async def list_workspaces(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List workspaces for current user."""
    result = await db.execute(
        select(Workspace).where(Workspace.users.any(id=current_user.id))
    )
    workspaces = result.scalars().all()

    return [
        WorkspaceResponse(
            id=str(w.id),
            name=w.name,
            slug=w.slug,
            description=w.description,
            logo_url=w.logo_url,
            settings=w.settings,
            is_active=w.is_active,
            created_at=w.created_at.isoformat(),
        )
        for w in workspaces
    ]


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    workspace_data: WorkspaceCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new workspace."""
    # Check slug uniqueness
    result = await db.execute(select(Workspace).where(Workspace.slug == workspace_data.slug))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug already in use",
        )

    workspace = Workspace(
        name=workspace_data.name,
        slug=workspace_data.slug,
        description=workspace_data.description,
        owner_id=current_user.id,
    )
    workspace.users.append(current_user)
    db.add(workspace)
    await db.commit()
    await db.refresh(workspace)

    return WorkspaceResponse(
        id=str(workspace.id),
        name=workspace.name,
        slug=workspace.slug,
        description=workspace.description,
        logo_url=workspace.logo_url,
        settings=workspace.settings,
        is_active=workspace.is_active,
        created_at=workspace.created_at.isoformat(),
    )


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific workspace."""
    from uuid import UUID
    result = await db.execute(
        select(Workspace).where(
            Workspace.id == UUID(workspace_id),
            Workspace.users.any(id=current_user.id)
        )
    )
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    return WorkspaceResponse(
        id=str(workspace.id),
        name=workspace.name,
        slug=workspace.slug,
        description=workspace.description,
        logo_url=workspace.logo_url,
        settings=workspace.settings,
        is_active=workspace.is_active,
        created_at=workspace.created_at.isoformat(),
    )


@router.patch("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: str,
    workspace_data: WorkspaceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a workspace."""
    from uuid import UUID
    result = await db.execute(
        select(Workspace).where(
            Workspace.id == UUID(workspace_id),
            Workspace.owner_id == current_user.id  # Only owner can update
        )
    )
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found or not owner",
        )

    update_data = workspace_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workspace, field, value)

    await db.commit()
    await db.refresh(workspace)

    return WorkspaceResponse(
        id=str(workspace.id),
        name=workspace.name,
        slug=workspace.slug,
        description=workspace.description,
        logo_url=workspace.logo_url,
        settings=workspace.settings,
        is_active=workspace.is_active,
        created_at=workspace.created_at.isoformat(),
    )


@router.get("/{workspace_id}/members", response_model=List[WorkspaceMemberResponse])
async def list_workspace_members(
    workspace_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List workspace members."""
    from uuid import UUID
    # Verify access
    result = await db.execute(
        select(Workspace).where(
            Workspace.id == UUID(workspace_id),
            Workspace.users.any(id=current_user.id)
        )
    )
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    # Get members with join date (from association table)
    from app.models.user import user_workspace
    stmt = select(User, user_workspace.c.created_at.label("joined_at")).join(
        user_workspace, User.id == user_workspace.c.user_id
    ).where(user_workspace.c.workspace_id == UUID(workspace_id))
    result = await db.execute(stmt)
    members = result.all()

    return [
        WorkspaceMemberResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            status=user.status.value,
            joined_at=joined_at.isoformat() if joined_at else None,
        )
        for user, joined_at in members
    ]


@router.post("/{workspace_id}/members", status_code=status.HTTP_201_CREATED)
async def add_workspace_member(
    workspace_id: str,
    email: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a member to workspace."""
    from uuid import UUID
    # Verify ownership
    result = await db.execute(
        select(Workspace).where(
            Workspace.id == UUID(workspace_id),
            Workspace.owner_id == current_user.id
        )
    )
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found or not owner",
        )

    # Find user
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Check if already member
    if user in workspace.users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member",
        )

    workspace.users.append(user)
    await db.commit()

    return {"message": "Member added successfully"}


@router.delete("/{workspace_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_workspace_member(
    workspace_id: str,
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a member from workspace."""
    from uuid import UUID
    # Verify ownership
    result = await db.execute(
        select(Workspace).where(
            Workspace.id == UUID(workspace_id),
            Workspace.owner_id == current_user.id
        )
    )
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found or not owner",
        )

    # Cannot remove owner
    if str(workspace.owner_id) == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove workspace owner",
        )

    # Find and remove member
    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user or user not in workspace.users:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found",
        )

    workspace.users.remove(user)
    await db.commit()