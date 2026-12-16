"""Pruebas de integración con el cliente Ollama.

Se ejecutan contra el servicio Ollama local cuando está disponible.
Si Ollama no está levantado, las pruebas se omiten (no bloquean la suite).
"""

import pytest

from app.services.ollama import ollama_client


async def _available() -> bool:
    return await ollama_client.is_available()


@pytest.mark.asyncio
async def test_ollama_status_returns_bool():
    assert isinstance(await _available(), bool)


@pytest.mark.asyncio
async def test_ollama_list_models():
    available = await _available()
    if not available:
        pytest.skip("Ollama no disponible")
    models = await ollama_client.available_models()
    assert isinstance(models, list)
    assert ollama_client.default_model in models


@pytest.mark.asyncio
async def test_ollama_generate_returns_ok():
    available = await _available()
    if not available:
        pytest.skip("Ollama no disponible")
    result = await ollama_client.generate(
        prompt="Di solo la palabra: hola",
        model=ollama_client.default_model,
        temperature=0.2,
        max_tokens=10,
    )
    assert result["status"] == "ok", result.get("error")
    assert result["model"] == ollama_client.default_model
    assert isinstance(result["duration_ms"], int)
    assert result["duration_ms"] >= 0
    assert isinstance(result["response"], str)
    assert len(result["response"]) > 0
