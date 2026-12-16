"""Pruebas HTTP para endpoints de agentes y workflows (NEXUS-004.3 Fase B).

Verifica que los endpoints montados (/agents, /workflows) requieran autenticación,
respeten el aislamiento por organización y permitan CRUD completo.
Usa base de datos aislada en SQLite en memoria.
"""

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


class TestAgentsHTTP:
    async def test_agents_require_auth(self, client):
        r = await client.get("/api/v1/agents")
        assert r.status_code == 401

    async def test_agents_crud(self, client):
        await _register(client, "ag1@prueba.com", "clave123", "AG1 Prueba", "ws-ag1")
        login = await _login(client, "ag1@prueba.com", "clave123")
        token = login.json()["access_token"]

        # Listar (vacío inicialmente)
        r = await client.get(
            "/api/v1/agents", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert r.json()["total"] == 0

        # Crear agente
        r = await client.post(
            "/api/v1/agents",
            json={
                "name": "Agente de prueba",
                "type": "market",
                "system_prompt": "Eres un agente de prueba.",
                "model": "qwen3.5:4b",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        agent = r.json()
        assert agent["name"] == "Agente de prueba"
        assert agent["type"] == "market"
        agent_id = agent["id"]

        # Consultar agente
        r = await client.get(
            f"/api/v1/agents/{agent_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["id"] == agent_id

        # Actualizar agente
        r = await client.patch(
            f"/api/v1/agents/{agent_id}",
            json={"description": "Descripción actualizada"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["description"] == "Descripción actualizada"

        # Listar de nuevo (1 agente)
        r = await client.get(
            "/api/v1/agents", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert r.json()["total"] == 1

        # Eliminar agente
        r = await client.delete(
            f"/api/v1/agents/{agent_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 204

        # Verificar que ya no existe
        r = await client.get(
            f"/api/v1/agents/{agent_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 404

    async def test_agents_isolation(self, client):
        # Usuario A crea un agente
        await _register(client, "agA@prueba.com", "clave123", "AgA", "ws-agA")
        loginA = await _login(client, "agA@prueba.com", "clave123")
        tokenA = loginA.json()["access_token"]
        r = await client.post(
            "/api/v1/agents",
            json={
                "name": "Agente A",
                "type": "market",
                "system_prompt": "prompt A",
            },
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        assert r.status_code == 201, r.text
        agent_a_id = r.json()["id"]

        # Usuario B crea su propio espacio
        await _register(client, "agB@prueba.com", "clave123", "AgB", "ws-agB")
        loginB = await _login(client, "agB@prueba.com", "clave123")
        tokenB = loginB.json()["access_token"]

        # B no ve el agente de A
        r = await client.get(
            "/api/v1/agents", headers={"Authorization": f"Bearer {tokenB}"}
        )
        assert r.status_code == 200, r.text
        data = r.json()
        assert isinstance(data, dict)
        assert "items" in data
        assert all(x["id"] != agent_a_id for x in data["items"])

        # B no puede consultar el agente de A
        r = await client.get(
            f"/api/v1/agents/{agent_a_id}",
            headers={"Authorization": f"Bearer {tokenB}"},
        )
        assert r.status_code == 404


class TestWorkflowsHTTP:
    async def test_workflows_require_auth(self, client):
        r = await client.get("/api/v1/workflows")
        assert r.status_code == 401

    async def test_workflows_crud(self, client):
        await _register(client, "wf1@prueba.com", "clave123", "WF1 Prueba", "ws-wf1")
        login = await _login(client, "wf1@prueba.com", "clave123")
        token = login.json()["access_token"]

        # Listar (vacío inicialmente)
        r = await client.get(
            "/api/v1/workflows", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert r.json()["total"] == 0

        # Crear workflow
        r = await client.post(
            "/api/v1/workflows",
            json={
                "name": "Workflow de prueba",
                "description": "Workflow para pruebas HTTP",
                "trigger_type": "manual",
                "nodes": [
                    {"id": "start", "type": "start", "config": {}},
                    {"id": "end", "type": "end", "config": {}},
                ],
                "edges": [{"from": "start", "to": "end"}],
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 201, r.text
        workflow = r.json()
        assert workflow["name"] == "Workflow de prueba"
        assert len(workflow["nodes"]) == 2
        workflow_id = workflow["id"]

        # Consultar workflow
        r = await client.get(
            f"/api/v1/workflows/{workflow_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["id"] == workflow_id

        # Actualizar workflow
        r = await client.patch(
            f"/api/v1/workflows/{workflow_id}",
            json={"description": "Descripción actualizada"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        assert r.json()["description"] == "Descripción actualizada"

        # Listar de nuevo (1 workflow)
        r = await client.get(
            "/api/v1/workflows", headers={"Authorization": f"Bearer {token}"}
        )
        assert r.status_code == 200
        assert r.json()["total"] == 1

        # Eliminar workflow
        r = await client.delete(
            f"/api/v1/workflows/{workflow_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 204

        # Verificar que ya no existe
        r = await client.get(
            f"/api/v1/workflows/{workflow_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 404

    async def test_workflows_isolation(self, client):
        # Usuario A crea un workflow
        await _register(client, "wfA@prueba.com", "clave123", "WfA", "ws-wfA")
        loginA = await _login(client, "wfA@prueba.com", "clave123")
        tokenA = loginA.json()["access_token"]
        r = await client.post(
            "/api/v1/workflows",
            json={
                "name": "Workflow A",
                "trigger_type": "manual",
                "nodes": [{"id": "start", "type": "start", "config": {}}],
                "edges": [],
            },
            headers={"Authorization": f"Bearer {tokenA}"},
        )
        assert r.status_code == 201, r.text
        workflow_a_id = r.json()["id"]

        # Usuario B
        await _register(client, "wfB@prueba.com", "clave123", "WfB", "ws-wfB")
        loginB = await _login(client, "wfB@prueba.com", "clave123")
        tokenB = loginB.json()["access_token"]

        # B no ve el workflow de A
        r = await client.get(
            "/api/v1/workflows", headers={"Authorization": f"Bearer {tokenB}"}
        )
        assert r.status_code == 200, r.text
        data = r.json()
        assert isinstance(data, dict)
        assert "items" in data
        assert all(x["id"] != workflow_a_id for x in data["items"])
