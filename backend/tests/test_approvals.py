"""Pruebas de aprobaciones humanas (Phase J)."""

from uuid import uuid4

import pytest
from sqlalchemy import select

from app.models.approval import Approval, ApprovalStatus
from app.models.user import User, UserRole, UserStatus, Workspace
from app.services.approval_service import approval_service


async def _make_workspace_and_users(db):
    def mk(email, role):
        u = User(
            email=email,
            hashed_password="x",
            full_name=email,
            role=role,
            status=UserStatus.ACTIVE,
        )
        db.add(u)
        return u

    requester = mk("req@aprob.local", UserRole.OPERATOR)
    approver = mk("apr@aprob.local", UserRole.ADMIN)
    await db.flush()

    ws = Workspace(
        name="Ws Aprobaciones",
        slug=f"ws-aprob-{uuid4().hex[:8]}",
        owner_id=requester.id,
        is_active=True,
    )
    db.add(ws)
    await db.flush()
    return ws, requester, approver


@pytest.mark.asyncio
async def test_create_list_approve_reject(db_session):
    ws, requester, approver = await _make_workspace_and_users(db_session)

    a = await approval_service.create(
        db=db_session,
        title="Publicar campaña",
        requester_id=requester.id,
        workspace_id=ws.id,
        type_value="publicacion",
    )
    assert a.status == ApprovalStatus.PENDING
    assert a.id is not None

    # Listar
    listed = await approval_service.list(db=db_session, workspace_id=ws.id)
    assert len(listed) == 1

    # Aprobar (no es el requester)
    approved = await approval_service.approve(
        db=db_session, approval_id=a.id, approver_id=approver.id, reason="OK"
    )
    assert approved.status == ApprovalStatus.APPROVED
    assert str(approved.approver_id) == str(approver.id)

    # Ya no se puede rechazar (no está pendiente)
    with pytest.raises(Exception):
        await approval_service.reject(
            db=db_session, approval_id=a.id, approver_id=approver.id
        )


@pytest.mark.asyncio
async def test_no_auto_aprobacion(db_session):
    ws, requester, _ = await _make_workspace_and_users(db_session)
    a = await approval_service.create(
        db=db_session,
        title="Autoaprobación",
        requester_id=requester.id,
        workspace_id=ws.id,
    )
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc:
        await approval_service.approve(
            db=db_session, approval_id=a.id, approver_id=requester.id
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_endpoints_exist(client):
    # El router de aprobaciones debe estar montado (responde 401 sin token, no 404)
    r = await client.post("/api/v1/approvals", json={"title": "x"})
    assert r.status_code != 404
