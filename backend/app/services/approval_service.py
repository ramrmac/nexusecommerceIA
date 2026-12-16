"""Servicio de aprobaciones humanas (Phase J)."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.approval import Approval, ApprovalStatus
from app.models.user import User


class ApprovalService:
    async def create(
        self,
        db: AsyncSession,
        *,
        title: str,
        requester_id: UUID,
        workspace_id: UUID,
        description: Optional[str] = None,
        type_value: str = "otro",
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        agent_task_id: Optional[UUID] = None,
    ) -> Approval:
        from app.models.approval import ApprovalType
        try:
            approval_type = ApprovalType(type_value)
        except ValueError:
            approval_type = ApprovalType.OTRO
        approval = Approval(
            title=title,
            description=description,
            type=approval_type,
            status=ApprovalStatus.PENDING,
            requester_id=requester_id,
            workspace_id=workspace_id,
            resource_type=resource_type,
            resource_id=resource_id,
            agent_task_id=agent_task_id,
        )
        db.add(approval)
        await db.flush()
        await db.refresh(approval)
        return approval

    async def list(
        self,
        db: AsyncSession,
        workspace_id: UUID,
        status: Optional[str] = None,
        requester_id: Optional[UUID] = None,
        limit: int = 50,
    ) -> List[Approval]:
        query = select(Approval).where(Approval.workspace_id == workspace_id)
        if status:
            query = query.where(Approval.status == status)
        if requester_id:
            query = query.where(Approval.requester_id == requester_id)
        query = query.order_by(Approval.created_at.desc()).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get(self, db: AsyncSession, approval_id: UUID) -> Optional[Approval]:
        result = await db.execute(select(Approval).where(Approval.id == approval_id))
        return result.scalar_one_or_none()

    async def approve(
        self,
        db: AsyncSession,
        approval_id: UUID,
        approver_id: UUID,
        reason: Optional[str] = None,
    ) -> Approval:
        approval = await self.get(db, approval_id)
        if not approval:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprobación no encontrada")
        if approval.status != ApprovalStatus.PENDING:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ya no está pendiente")
        if approval.requester_id == approver_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No se puede aprobar la propia solicitud")
        approval.status = ApprovalStatus.APPROVED
        approval.approver_id = approver_id
        approval.approved_at = datetime.utcnow()
        approval.reason = reason
        approval.updated_at = datetime.utcnow()
        await db.flush()
        await db.refresh(approval)
        return approval

    async def reject(
        self,
        db: AsyncSession,
        approval_id: UUID,
        approver_id: UUID,
        reason: Optional[str] = None,
    ) -> Approval:
        approval = await self.get(db, approval_id)
        if not approval:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprobación no encontrada")
        if approval.status != ApprovalStatus.PENDING:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Ya no está pendiente")
        if approval.requester_id == approver_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No se puede rechazar la propia solicitud")
        approval.status = ApprovalStatus.REJECTED
        approval.approver_id = approver_id
        approval.approved_at = datetime.utcnow()
        approval.reason = reason
        approval.updated_at = datetime.utcnow()
        await db.flush()
        await db.refresh(approval)
        return approval


approval_service = ApprovalService()
