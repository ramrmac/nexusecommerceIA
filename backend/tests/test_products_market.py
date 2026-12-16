"""Pruebas de Product Discovery y Afiliados (NEXUS-005 Fase B)."""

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


class TestAffiliateNetworks:
    async def test_networks_require_auth(self, client):
        r = await client.get("/api/v1/market/networks")
        assert r.status_code == 401

    async def test_create_and_list_networks(self, client):
        await _register(client, "net1@prueba.com", "clave123", "Net1 Prueba", "ws-net1")
        login = await _login(client, "net1@prueba.com", "clave123")
        token = login.json()["access_token"]

        r = await client.post(
            "/api/v1/market/networks",
            json={
                "name": "awin",
                "display_name": "Awin",
                "network_type": "cps",
                "default_commission_rate": 5.0,
                "currency": "MXN",
                "is_sandbox": True,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        network = r.json()
        assert network["name"] == "awin"
        assert network["is_sandbox"] is True
        network_id = network["id"]

        r = await client.get(
            "/api/v1/market/networks", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert len(r.json()) == 1
        assert r.json()[0]["id"] == network_id

        r = await client.get(
            f"/api/v1/market/networks/{network_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["id"] == network_id

    async def test_networks_isolation(self, client):
        await _register(client, "netA@prueba.com", "clave123", "Net A", "ws-netA")
        loginA = await _login(client, "netA@prueba.com", "clave123")
        tokenA = loginA.json()["access_token"]
        r = await client.post(
            "/api/v1/market/networks",
            json={
                "name": "netA",
                "display_name": "Network A",
                "network_type": "cpa",
            },
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        net_a_id = r.json()["id"]

        await _register(client, "netB@prueba.com", "clave123", "Net B", "ws-netB")
        loginB = await _login(client, "netB@prueba.com", "clave123")
        tokenB = loginB.json()["access_token"]

        r = await client.get(
            "/api/v1/market/networks", headers={"Authorization": f"Bearer {tokenB}"}
        )
        assert r.status_code == 200
        assert all(x["id"] != net_a_id for x in r.json())

        r = await client.get(
            f"/api/v1/market/networks/{net_a_id}",
            headers={"Authorization": f"Bearer {tokenB}"},
        )
        assert r.status_code == 404


class TestProducts:
    async def test_products_crud(self, client):
        await _register(client, "prod1@prueba.com", "clave123", "Prod1 Prueba", "ws-prod1")
        login = await _login(client, "prod1@prueba.com", "clave123")
        token = login.json()["access_token"]

        # Crear red primero
        r = await client.post(
            "/api/v1/market/networks",
            json={
                "name": "awin",
                "display_name": "Awin",
                "network_type": "cps",
                "default_commission_rate": 5.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        network_id = r.json()["id"]

        # Crear producto
        r = await client.post(
            "/api/v1/market/products",
            json={
                "name": "Teclado Mecánico",
                "network_id": network_id,
                "category": "Tecnología",
                "price": 129.99,
                "commission_rate": 15.0,
                "currency": "MXN",
                "status": "active",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        product = r.json()
        assert product["name"] == "Teclado Mecánico"
        assert product["commission_rate"] == 15.0
        assert product["status"] == "active"
        product_id = product["id"]

        # Listar productos
        r = await client.get(
            "/api/v1/market/products", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert len(r.json()) == 1

        # Obtener producto
        r = await client.get(
            f"/api/v1/market/products/{product_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["id"] == product_id

        # Evaluar producto
        r = await client.post(
            f"/api/v1/market/products/{product_id}/evaluate",
            json={
                "evaluator_type": "ai",
                "overall_score": 85.0,
                "recommendation": "promote",
                "confidence": 0.9,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["recommendation"] == "promote"
        assert r.json()["overall_score"] == 85.0

    async def test_products_filter(self, client):
        await _register(client, "prod2@prueba.com", "clave123", "Prod2 Prueba", "ws-prod2")
        login = await _login(client, "prod2@prueba.com", "clave123")
        token = login.json()["access_token"]

        r = await client.post(
            "/api/v1/market/networks",
            json={
                "name": "awin",
                "display_name": "Awin",
                "network_type": "cps",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        network_id = r.json()["id"]

        r = await client.post(
            "/api/v1/market/products",
            json={
                "name": "Producto A",
                "network_id": network_id,
                "category": "Tecnología",
                "price": 100.0,
                "commission_rate": 20.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        r = await client.post(
            "/api/v1/market/products",
            json={
                "name": "Producto B",
                "network_id": network_id,
                "category": "Hogar",
                "price": 50.0,
                "commission_rate": 10.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )

        # Filtrar por categoría
        r = await client.get(
            "/api/v1/market/products?category=Tecnología",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert len(r.json()) == 1
        assert r.json()[0]["category"] == "Tecnología"

        # Filtrar por comisión mínima
        r = await client.get(
            "/api/v1/market/products?min_commission=15",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert len(r.json()) == 1
        assert r.json()[0]["commission_rate"] >= 15.0

    async def test_products_isolation(self, client):
        await _register(client, "prodA@prueba.com", "clave123", "Prod A", "ws-prodA")
        loginA = await _login(client, "prodA@prueba.com", "clave123")
        tokenA = loginA.json()["access_token"]

        r = await client.post(
            "/api/v1/market/networks",
            json={"name": "netA", "display_name": "Net A", "network_type": "cps"},
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        net_a_id = r.json()["id"]
        r = await client.post(
            "/api/v1/market/products",
            json={
                "name": "Producto A",
                "network_id": net_a_id,
                "category": "Tecnología",
                "price": 100.0,
                "commission_rate": 10.0,
            },
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        prod_a_id = r.json()["id"]

        await _register(client, "prodB@prueba.com", "clave123", "Prod B", "ws-prodB")
        loginB = await _login(client, "prodB@prueba.com", "clave123")
        tokenB = loginB.json()["access_token"]

        r = await client.get(
            "/api/v1/market/products", headers={"Authorization": f"Bearer {tokenB}"}
        )
        assert r.status_code == 200
        assert all(x["id"] != prod_a_id for x in r.json())

        r = await client.get(
            f"/api/v1/market/products/{prod_a_id}",
            headers={"Authorization": f"Bearer {tokenB}"},
        )
        assert r.status_code == 404
