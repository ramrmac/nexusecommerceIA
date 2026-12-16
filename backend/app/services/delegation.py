"""Delegación controlada de tareas a modelos locales (Ollama).

Política de enrutamiento por tipo de tarea:

- Clasificación, extracción, normalización, resúmenes, tareas ligeras
  -> qwen3.5:4b
- Análisis técnico, evaluación especializada, revisión de resultados
  -> qwen3.5:9b
- Tareas delimitadas de programación y revisión de código
  -> qwen2.5-coder:7b

IMPORTANTE: Nemotron se orquesta desde PI (planificación, coordinación,
decisiones globales, supervisión, validación final). El backend de Nexus
NO finge invocar a Nemotron directamente; aquí solo se deleta a los
modelos locales de Ollama.

Cada delegación registra: identificador de tarea, objetivo, modelo
solicitado, contexto mínimo, entrada estructurada, resultado, estado,
duración, errores y validación.
"""

import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from app.services.ollama import ollama_client

logger = logging.getLogger(__name__)

# Modelo por defecto para tareas no clasificadas.
FALLBACK_MODEL = ollama_client.default_model

# Enrutamiento: tipo de tarea -> modelo de Ollama preferido.
TASK_MODEL_ROUTING: Dict[str, str] = {
    "clasificacion": "qwen3.5:4b",
    "extraccion": "qwen3.5:4b",
    "normalizacion": "qwen3.5:4b",
    "resumen": "qwen3.5:4b",
    "resumen_ligero": "qwen3.5:4b",
    "analisis_tecnico": "qwen3.5:9b",
    "evaluacion_especializada": "qwen3.5:9b",
    "revision_resultados": "qwen3.5:9b",
    "programacion": "qwen2.5-coder:7b",
    "revision_codigo": "qwen2.5-coder:7b",
}


def model_for_task(task_type: str) -> str:
    """Devuelve el modelo de Ollama que debe ejecutar el tipo de tarea."""
    return TASK_MODEL_ROUTING.get(task_type, FALLBACK_MODEL)


def validate_output(result: Dict[str, Any], expect_json: bool = False) -> Dict[str, Any]:
    """Valida la estructura de salida de una delegación.

    - status debe ser "ok".
    - response debe ser un string no vacío.
    - si expect_json, response debe ser parseable como JSON.
    Devuelve el resultado con un campo `valid` y, si falla, `validation_error`.
    """
    validation_error: Optional[str] = None
    if result.get("status") != "ok":
        validation_error = result.get("error", "Estado no ok")
    elif not isinstance(result.get("response"), str) or not result["response"].strip():
        validation_error = "Respuesta vacía"
    elif expect_json:
        import json

        try:
            json.loads(result["response"])
        except Exception as exc:
            validation_error = f"Respuesta no es JSON válido: {exc}"

    result["valid"] = validation_error is None
    result["validation_error"] = validation_error
    return result


class DelegationRecord:
    """Registro inmemoria de una delegación (se persiste por el servicio de agentes)."""

    def __init__(
        self,
        task_id: str,
        objective: str,
        task_type: str,
        model: str,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ):
        self.task_id = task_id
        self.objective = objective
        self.task_type = task_type
        self.model = model
        self.input = input_data
        self.context = context or {}
        self.output: Optional[Dict[str, Any]] = None
        self.status: str = "pending"  # pending | ok | error
        self.duration_ms: int = 0
        self.error: Optional[str] = None
        self.valid: bool = False
        self.validation_error: Optional[str] = None
        self.created_at = time.time()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "objective": self.objective,
            "task_type": self.task_type,
            "model": self.model,
            "input": self.input,
            "context": self.context,
            "output": self.output,
            "status": self.status,
            "duration_ms": self.duration_ms,
            "error": self.error,
            "valid": self.valid,
            "validation_error": self.validation_error,
            "created_at": self.created_at,
        }


class DelegationService:
    """Ejecuta y registra delegaciones a modelos locales de Ollama."""

    def __init__(self):
        self._records: Dict[str, DelegationRecord] = {}

    def route(self, task_type: str) -> str:
        return model_for_task(task_type)

    async def delegate(
        self,
        objective: str,
        task_type: str,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        expect_json: bool = False,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> DelegationRecord:
        """Ejecuta una delegación y la registra.

        No se registra el contenido de prompts/credenciales en logs, solo
        el modelo, la duración y el estado.
        """
        task_id = str(uuid.uuid4())
        chosen_model = model or self.route(task_type)
        record = DelegationRecord(
            task_id=task_id,
            objective=objective,
            task_type=task_type,
            model=chosen_model,
            input_data=input_data,
            context=context,
        )

        prompt = self._build_prompt(objective, input_data, context, expect_json)
        start = time.monotonic()
        try:
            result = await ollama_client.generate(
                prompt=prompt,
                model=chosen_model,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            result = validate_output(result, expect_json=expect_json)
            duration_ms = int((time.monotonic() - start) * 1000)
            record.output = result
            record.duration_ms = duration_ms
            if result["status"] == "ok" and result["valid"]:
                record.status = "ok"
            else:
                record.status = "error"
                record.error = result.get("validation_error") or result.get("error")
        except Exception as exc:  # pragma: no cover - defensa
            duration_ms = int((time.monotonic() - start) * 1000)
            record.status = "error"
            record.duration_ms = duration_ms
            record.error = str(exc)
            record.output = {
                "response": "",
                "model": chosen_model,
                "duration_ms": duration_ms,
                "status": "error",
                "error": str(exc),
                "valid": False,
                "validation_error": str(exc),
            }

        record.valid = bool(record.output and record.output.get("valid"))
        self._records[task_id] = record
        logger.info(
            "Delegación task_id=%s tipo=%s modelo=%s estado=%s duracion_ms=%s valido=%s",
            task_id,
            task_type,
            chosen_model,
            record.status,
            record.duration_ms,
            record.valid,
        )
        return record

    def get(self, task_id: str) -> Optional[DelegationRecord]:
        return self._records.get(task_id)

    def list(self) -> List[DelegationRecord]:
        return sorted(self._records.values(), key=lambda r: r.created_at, reverse=True)

    @staticmethod
    def _build_prompt(
        objective: str,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]],
        expect_json: bool,
    ) -> str:
        """Construye el prompt sin incluir credenciales."""
        lines: List[str] = [f"Objetivo: {objective}"]
        if context:
            lines.append(f"Contexto: {context}")
        if input_data:
            lines.append(f"Entrada: {input_data}")
        if expect_json:
            lines.append("Responde únicamente con un objeto JSON válido.")
        else:
            lines.append("Responde de forma concisa y en español.")
        return "\n".join(lines)


# Instancia compartida.
delegation_service = DelegationService()
