"""Cliente de integración con Ollama (modelos locales).

Funciones:
- consultar estado de Ollama
- listar modelos disponibles
- validar que un modelo exista antes de usarlo
- enviar tareas de generación/chat y recibir respuesta
- registrar duración, estado y errores (sin registrar el contenido del prompt)

La URL es configurable mediante `settings.OLLAMA_BASE_URL`.
No se registra nunca el contenido de los prompts ni credenciales.
"""

import logging
import time
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class OllamaClient:
    def __init__(self, base_url: Optional[str] = None, timeout: float = 60.0):
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.default_model = settings.OLLAMA_DEFAULT_MODEL

    # ------------------------------------------------------------------
    # Estado y catálogo
    # ------------------------------------------------------------------

    async def is_available(self) -> bool:
        """Devuelve True si el servicio Ollama responde."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception as exc:
            logger.warning("Ollama no disponible en %s: %s", self.base_url, exc)
            return False

    async def available_models(self) -> List[str]:
        """Devuelve los nombres de los modelos instalados en Ollama."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            data = response.json()
            return [m.get("name", "") for m in data.get("models", []) if m.get("name")]
        except Exception as exc:
            logger.warning("No se pudieron listar modelos de Ollama: %s", exc)
            return []

    async def ensure_model(self, model: str) -> bool:
        """Valida que el modelo solicitado exista en Ollama."""
        models = await self.available_models()
        return model in models

    # ------------------------------------------------------------------
    # Generación de tareas
    # ------------------------------------------------------------------

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False,
    ) -> Dict[str, Any]:
        """Envía una tarea de generación a Ollama y devuelve el resultado.

        El resultado incluye: `response`, `model`, `duration_ms`, `status`
        ("ok" | "error") y, cuando falla, `error`.
        Nunca se registra el contenido del `prompt`.
        """
        model = model or self.default_model
        start = time.monotonic()
        payload: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": stream,
        }
        if system:
            payload["system"] = system
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["num_predict"] = max_tokens

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            data = response.json()
            duration_ms = int((time.monotonic() - start) * 1000)
            logger.info(
                "Ollama generate ok model=%s duration_ms=%s",
                model,
                duration_ms,
            )
            return {
                "response": data.get("response", ""),
                "model": model,
                "duration_ms": duration_ms,
                "status": "ok",
                "done": data.get("done", True),
            }
        except Exception as exc:
            duration_ms = int((time.monotonic() - start) * 1000)
            logger.error(
                "Ollama generate error model=%s duration_ms=%s error=%s",
                model,
                duration_ms,
                exc,
            )
            return {
                "response": "",
                "model": model,
                "duration_ms": duration_ms,
                "status": "error",
                "error": str(exc),
            }

    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Envía una conversación (chat) a Ollama y devuelve el resultado."""
        model = model or self.default_model
        start = time.monotonic()
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": False,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["num_predict"] = max_tokens

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            message = data.get("message", {})
            duration_ms = int((time.monotonic() - start) * 1000)
            logger.info(
                "Ollama chat ok model=%s duration_ms=%s",
                model,
                duration_ms,
            )
            return {
                "response": message.get("content", ""),
                "model": model,
                "duration_ms": duration_ms,
                "status": "ok",
            }
        except Exception as exc:
            duration_ms = int((time.monotonic() - start) * 1000)
            logger.error(
                "Ollama chat error model=%s duration_ms=%s error=%s",
                model,
                duration_ms,
                exc,
            )
            return {
                "response": "",
                "model": model,
                "duration_ms": duration_ms,
                "status": "error",
                "error": str(exc),
            }


# Instancia compartida (usa la configuración de la aplicación).
ollama_client = OllamaClient()
