"""Pruebas de la infraestructura genérica de webhooks (Phase K).

Prueba el endpoint de Pey: recepción, idempotencia por event_id y validación
de campos obligatorios. No declara integraciones activas.
"""

from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from app.models.user import User, UserStatus, Workspace


def _payload(event_id: str, event_type: str = "payment.confirmed") -> dict:
    return {
        "event_id": event_id,
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": {"reference": "ref-123", "amount": 100.0, "status": "confirmed"},
    }


async def _ensure_workspace(db_session) -> None:
    u = User(email="wh@aprob.local", hashed_password="x", full_name="WH", status=UserStatus.ACTIVE)
    db_session.add(u)
    await db_session.flush()
    ws = Workspace(name="WS WH", slug=f"ws-wh-{u.id}", owner_id=u.id, is_active=True)
    db_session.add(ws)
    await db_session.flush()
    from sqlalchemy import insert
    from app.models.user import user_workspace
    await db_session.execute(
        insert(user_workspace).values(user_id=u.id, workspace_id=ws.id)
    )
    await db_session.flush()


@pytest.mark.asyncio
async def test_webhook_recepcion_y_idempotencia(client, db_session):
    await _ensure_workspace(db_session)
    r1 = await client.post("/api/v1/webhooks/pey", json=_payload("evt-webhook-001"))
    assert r1.status_code == 200, r1.text
    # Idempotencia: mismo event_id no debe reprocesarse
    r2 = await client.post("/api/v1/webhooks/pey", json=_payload("evt-webhook-001"))
    assert r2.status_code == 200, r2.text
    assert r2.json().get("status") == "already_processed"


@pytest.mark.asyncio
async def test_webhook_campos_obligatorios(client, db_session):
    await _ensure_workspace(db_session)
    r = await client.post(
        "/api/v1/webhooks/pey",
        json={"event_type": "payment.confirmed"},  # falta event_id
    )
    assert r.status_code == 400, r.text
