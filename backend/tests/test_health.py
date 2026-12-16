"""Pruebas de los endpoints de health y base de datos.

Usan la sesión de prueba isolada (conftest.db_session / client).
No tocan `backend/nexus.db` de forma destructiva.
"""

import pytest


class TestHealthRoot:
    """Endpoint /health (definido en app.main, sin BD)."""

    async def test_health_root_returns_healthy(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["app"] == "Nexus Affiliate Commerce AI"
        assert "version" in data


class TestHealthApiV1:
    """Endpoints /api/v1/health (montados en router, usan get_db de prueba)."""

    async def test_health_check(self, client):
        response = await client.get("/api/v1/health/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    async def test_health_db_connected(self, client):
        response = await client.get("/api/v1/health/db")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"

    async def test_health_ready(self, client):
        response = await client.get("/api/v1/health/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["ready"] is True
        assert data["checks"]["database"] == "ok"

    async def test_health_live(self, client):
        response = await client.get("/api/v1/health/live")
        assert response.status_code == 200
        assert response.json()["alive"] is True
