"""Pruebas del servicio de delegación (Phase G).

Se ejecutan contra Ollama local cuando está disponible.
"""

import pytest

from app.services.delegation import delegation_service, model_for_task


@pytest.mark.asyncio
async def test_model_routing():
    assert model_for_task("clasificacion") == "qwen3.5:4b"
    assert model_for_task("analisis_tecnico") == "qwen3.5:9b"
    assert model_for_task("programacion") == "qwen2.5-coder:7b"
    assert model_for_task("desconocido") == delegation_service.route("desconocido")


@pytest.mark.asyncio
async def test_delegate_clasificacion():
    record = await delegation_service.delegate(
        objective="Clasifica el sentimiento del texto",
        task_type="clasificacion",
        input_data={"texto": "Me encanta este producto, es excelente"},
        expect_json=False,
    )
    assert record.task_type == "clasificacion"
    assert record.model == "qwen3.5:4b"
    assert record.status == "ok", record.error
    assert record.valid is True, record.validation_error
    assert record.duration_ms >= 0
    assert record.output["response"].strip()


@pytest.mark.asyncio
async def test_delegate_analisis_tecnico():
    record = await delegation_service.delegate(
        objective="Evalúa la complejidad del algoritmo",
        task_type="analisis_tecnico",
        input_data={"codigo": "for i in range(n): pass"},
        expect_json=False,
    )
    assert record.model == "qwen3.5:9b"
    assert record.status == "ok", record.error
    assert record.valid is True, record.validation_error


@pytest.mark.asyncio
async def test_delegate_get_and_list():
    record = await delegation_service.delegate(
        objective="Tarea de consulta",
        task_type="resumen",
        input_data={"texto": "Texto de ejemplo para resumir"},
    )
    fetched = delegation_service.get(record.task_id)
    assert fetched is not None
    assert fetched.task_id == record.task_id
    all_records = delegation_service.list()
    assert any(r.task_id == record.task_id for r in all_records)
