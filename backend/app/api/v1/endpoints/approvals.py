"""Endpoints de aprobaciones humanas (Phase J)."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User, UserRole
from app.api.v1.endpoints.auth import get_current_user, require_role
from app.services.approval_service import approval_service


class ApprovalCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: str = "otro"
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    agent_task_id: Optional[UUID] = None


class ApprovalResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    type: str
    status: str
    requester_id: str
    requester_name: Optional[str]
    workspace_id: str
    resource_type: Optional[str]
    resource_id: Optional[str]
    approver_id: Optional[str]
    approver_name: Optional[str]
    approved_at: Optional[str]
    reason: Optional[str]
    created_at: str
    updated_at: Optional[str]

    class Config:
        from_attributes = True


class ApprovalAction(BaseModel):
    reason: Optional[str] = None


router = APIRouter()


def _to_response(a) -> ApprovalResponse:
    return ApprovalResponse(
        id=str(a.id),
        title=a.title,
        description=a.description,
        type=a.type.value,
        status=a.status.value,
        requester_id=str(a.requester_id),
        requester_name=a.requester.full_name if a.requester else None,
        workspace_id=str(a.workspace_id),
        resource_type=a.resource_type,
        resource_id=a.resource_id,
        approver_id=str(a.approver_id) if a.approver_id else None,
        approver_name=a.approver.full_name if a.approver else None,
        approved_at=a.approved_at.isoformat() if a.approved_at else None,
        reason=a.reason,
        created_at=a.created_at.isoformat() if a.created_at else None,
        updated_at=a.updated_at.isoformat() if a.updated_at else None,
    )


@router.post("", response_model=ApprovalResponse, status_code=status.HTTP_201_CREATED)
async def create_approval(
    data: ApprovalCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    approval = await approval_service.create(
        db,
        title=data.title,
        description=data.description,
        type_value=data.type,
        requester_id=current_user.id,
        workspace_id=current_user.workspaces[0].id,
        resource_type=data.resource_type,
        resource_id=data.resource_id,
        agent_task_id=data.agent_task_id,
    )
    return _to_response(approval)


@router.get("", response_model=List[ApprovalResponse])
async def list_approvals(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        return []
    approvals = await approval_service.list(
        db, workspace_id=current_user.workspaces[0].id, status=status
    )
    return [_to_response(a) for a in approvals]


@router.get("/{approval_id}", response_model=ApprovalResponse)
async def get_approval(
    approval_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    approval = await approval_service.get(db, approval_id)
    if not approval:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprobación no encontrada")
    if current_user.workspaces and str(approval.workspace_id) != str(current_user.workspaces[0].id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No pertenece a tu espacio de trabajo")
    return _to_response(approval)


@router.post("/{approval_id}/approve", response_model=ApprovalResponse)
async def approve_approval(
    approval_id: UUID,
    action: ApprovalAction,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.MANAGER])),
    db: AsyncSession = Depends(get_db),
):
    approval = await approval_service.approve(db, approval_id, current_user.id, action.reason)
    return _to_response(approval)


@router.post("/{approval_id}/reject", response_model=ApprovalResponse)
async def reject_approval(
    approval_id: UUID,
    action: ApprovalAction,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.MANAGER])),
    db: AsyncSession = Depends(get_db),
):
    approval = await approval_service.reject(db, approval_id, current_user.id, action.reason)
    return _to_response(approval)
