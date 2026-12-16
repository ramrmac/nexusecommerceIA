"""Pruebas de ofertas y motor de ventas (NEXUS-005 Fase C)."""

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


class TestOffers:
    async def test_offers_require_auth(self, client):
        r = await client.get("/api/v1/offers")
        assert r.status_code == 401

    async def test_create_and_list_offers(self, client):
        await _register(client, "of1@prueba.com", "clave123", "OF1 Prueba", "ws-of1")
        login = await _login(client, "of1@prueba.com", "clave123")
        token = login.json()["access_token"]

        # Crear red y producto primero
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
                "name": "Teclado",
                "network_id": network_id,
                "category": "Tecnología",
                "price": 129.99,
                "commission_rate": 15.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        product_id = r.json()["id"]

        # Crear oferta
        r = await client.post(
            "/api/v1/offers",
            json={
                "name": "Oferta Teclado Gaming",
                "offer_type": "affiliate",
                "product_id": product_id,
                "destination_url": "https://ejemplo.com/teclado",
                "affiliate_link": "https://awin.com/track?id=123",
                "commission_rate": 15.0,
                "commission_type": "percentage",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        offer = r.json()
        assert offer["name"] == "Oferta Teclado Gaming"
        assert offer["offer_type"] == "affiliate"
        assert offer["status"] == "draft"
        offer_id = offer["id"]

        # Listar ofertas
        r = await client.get(
            "/api/v1/offers", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert len(r.json()) == 1

        # Obtener oferta
        r = await client.get(
            f"/api/v1/offers/{offer_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["id"] == offer_id

        # Actualizar oferta (activar)
        r = await client.patch(
            f"/api/v1/offers/{offer_id}",
            json={"status": "active"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["status"] == "active"

    async def test_create_and_verify_conversion(self, client):
        await _register(client, "of2@prueba.com", "clave123", "OF2 Prueba", "ws-of2")
        login = await _login(client, "of2@prueba.com", "clave123")
        token = login.json()["access_token"]

        # Crear red y producto y oferta
        r = await client.post(
            "/api/v1/market/networks",
            json={"name": "net", "display_name": "Net", "network_type": "cps"},
            headers={"Authorization": f"Bearer {token}"},
        )
        network_id = r.json()["id"]
        r = await client.post(
            "/api/v1/market/products",
            json={
                "name": "Producto X",
                "network_id": network_id,
                "category": "Tecnología",
                "price": 200.0,
                "commission_rate": 10.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        product_id = r.json()["id"]
        r = await client.post(
            "/api/v1/offers",
            json={
                "name": "Oferta X",
                "offer_type": "direct",
                "product_id": product_id,
                "commission_rate": 10.0,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        offer_id = r.json()["id"]

        # Registrar conversión pendiente
        r = await client.post(
            "/api/v1/offers/conversions",
            json={
                "offer_id": offer_id,
                "amount": 200.0,
                "commission_amount": 20.0,
                "reference_id": "ref-001",
                "verification_source": "red_afiliada",
                "status": "pending",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        conversion_id = r.json()["id"]
        assert r.json()["status"] == "pending"
        assert r.json()["commission_verified"] is False

        # Verificar conversión
        r = await client.post(
            f"/api/v1/offers/conversions/{conversion_id}/verify",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["status"] == "verified"
        assert r.json()["commission_verified"] is True

        # Listar conversiones
        r = await client.get(
            "/api/v1/offers/conversions", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert len(r.json()) == 1

    async def test_offers_isolation(self, client):
        await _register(client, "ofA@prueba.com", "clave123", "OF A", "ws-ofA")
        loginA = await _login(client, "ofA@prueba.com", "clave123")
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
        r = await client.post(
            "/api/v1/offers",
            json={
                "name": "Oferta A",
                "offer_type": "affiliate",
                "product_id": prod_a_id,
                "commission_rate": 10.0,
            },
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        offer_a_id = r.json()["id"]

        await _register(client, "ofB@prueba.com", "clave123", "OF B", "ws-ofB")
        loginB = await _login(client, "ofB@prueba.com", "clave123")
        tokenB = loginB.json()["access_token"]

        r = await client.get(
            "/api/v1/offers", headers={"Authorization": f"Bearer {tokenB}"}
        )
        assert r.status_code == 200
        assert all(x["id"] != offer_a_id for x in r.json())

        r = await client.get(
            f"/api/v1/offers/{offer_a_id}",
            headers={"Authorization": f"Bearer {tokenB}"},
        )
        assert r.status_code == 404
