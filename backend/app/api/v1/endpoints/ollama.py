"""Endpoints de Ollama (delegación a modelos locales)."""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, status

from app.services.ollama import ollama_client

router = APIRouter()


@router.get("/status", response_model=Dict[str, Any])
async def ollama_status() -> Dict[str, Any]:
    """Estado del servicio Ollama."""
    available = await ollama_client.is_available()
    return {
        "available": available,
        "base_url": ollama_client.base_url,
        "default_model": ollama_client.default_model,
    }


@router.get("/models", response_model=Dict[str, Any])
async def ollama_models() -> Dict[str, Any]:
    """Modelos instalados en Ollama."""
    models = await ollama_client.available_models()
    return {"available": bool(models), "models": models}


@router.post("/generate", response_model=Dict[str, Any])
async def ollama_generate(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
) -> Dict[str, Any]:
    """Ejecuta una tarea de generación contra Ollama."""
    available = await ollama_client.is_available()
    if not available:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ollama no disponible",
        )
    result = await ollama_client.generate(
        prompt=prompt,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=result.get("error", "Error generando con Ollama"),
        )
    return result
