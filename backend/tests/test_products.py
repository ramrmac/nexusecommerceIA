"""Pruebas del endpoint de productos (/api/v1/products).

Nota: el endpoint actual devuelve datos hardcodeados (modo demo).
Estas pruebas verifican el contrato de respuesta, no la persistencia.
La persistencia real se valida en test_db.py.
"""

import pytest


class TestProducts:
    async def test_list_products_returns_list(self, client):
        response = await client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert isinstance(data["products"], list)
        assert len(data["products"]) == 3
        assert data["total"] == 3
        assert data["page"] == 1
        assert data["page_size"] == 20
        assert data["total_pages"] == 1

    async def test_product_schema_fields(self, client):
        response = await client.get("/api/v1/products")
        product = response.json()["products"][0]
        for field in ("id", "name", "description", "price", "currency",
                      "commission_rate", "category", "status", "network"):
            assert field in product, f"Falta el campo {field}"

    async def test_products_pagination(self, client):
        response = await client.get("/api/v1/products?page=1&page_size=2")
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["products"]) == 2
        # total_pages está hardcodeado a 1 en el endpoint demo actual (ver products.py).
        assert data["total_pages"] == 1
