"""Pruebas de Inteligencia de Mercado (NEXUS-005 Fase A)."""

import pytest


def _register(client, email, password, full_name, slug):
    return client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
            "workspace_slug": slug,
        },
    )


def _login(client, username, password):
    return client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": password},
    )


class TestMarketResearch:
    async def test_market_requires_auth(self, client):
        r = await client.get("/api/v1/market/research")
        assert r.status_code == 401

    async def test_create_and_list_research(self, client):
        await _register(client, "mr1@prueba.com", "clave123", "MR1 Prueba", "ws-mr1")
        login = await _login(client, "mr1@prueba.com", "clave123")
        token = login.json()["access_token"]

        # Crear investigación
        r = await client.post(
            "/api/v1/market/research",
            json={
                "title": "Investigación nicho gaming",
                "objective": "Evaluar demanda de accesorios gaming en México",
                "niche_category": "gaming",
                "subcategory": "accesorios",
                "source_type": "automatic",
                "source_name": "Google Trends",
                "source_url": "https://trends.google.com",
                "source_data": {"region": "MX", "period": "12m"},
                "findings": {"trend": "up", "interest_score": 65},
                "confidence_score": 0.75,
                "declared_search_volume": 5000,
                "declared_demand_score": 70.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        research = r.json()
        assert research["title"] == "Investigación nicho gaming"
        assert research["source_type"] == "automatic"
        assert research["status"] == "pending"
        research_id = research["id"]

        # Listar investigaciones
        r = await client.get(
            "/api/v1/market/research",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert len(r.json()) == 1
        assert r.json()[0]["id"] == research_id

        # Obtener investigación por ID
        r = await client.get(
            f"/api/v1/market/research/{research_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["id"] == research_id

    async def test_complete_research(self, client):
        await _register(client, "mr2@prueba.com", "clave123", "MR2 Prueba", "ws-mr2")
        login = await _login(client, "mr2@prueba.com", "clave123")
        token = login.json()["access_token"]

        r = await client.post(
            "/api/v1/market/research",
            json={
                "title": "Investigación nicho fitness",
                "objective": "Analizar mercado de suplementos",
                "niche_category": "fitness",
                "source_type": "user",
                "findings": {"note": "usuario aportó datos"},
                "confidence_score": 0.5,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201
        research_id = r.json()["id"]

        # Completar investigación
        r = await client.patch(
            f"/api/v1/market/research/{research_id}",
            json={
                "findings": {"conclusion": "demanda alta"},
                "confidence_score": 0.85,
                "status": "completed",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200, r.text
        assert r.json()["status"] == "completed"
        assert r.json()["confidence_score"] == 0.85

    async def test_market_isolation(self, client):
        # Usuario A crea investigación
        await _register(client, "mrA@prueba.com", "clave123", "MR A", "ws-mrA")
        loginA = await _login(client, "mrA@prueba.com", "clave123")
        tokenA = loginA.json()["access_token"]
        r = await client.post(
            "/api/v1/market/research",
            json={
                "title": "Invest A",
                "objective": "obj A",
                "niche_category": "catA",
                "source_type": "user",
            },
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        research_a_id = r.json()["id"]

        # Usuario B
        await _register(client, "mrB@prueba.com", "clave123", "MR B", "ws-mrB")
        loginB = await _login(client, "mrB@prueba.com", "clave123")
        tokenB = loginB.json()["access_token"]

        # B no ve la investigación de A
        r = await client.get(
            "/api/v1/market/research", headers={"Authorization": f"Bearer {tokenB}"}
        )
        assert r.status_code == 200
        assert all(x["id"] != research_a_id for x in r.json())

        # B no puede consultar la investigación de A
        r = await client.get(
            f"/api/v1/market/research/{research_a_id}",
            headers={"Authorization": f"Bearer {tokenB}"},
        )
        assert r.status_code == 404
