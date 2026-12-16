"""Servicio de agentes funcionales (Phase H).

Implementa tres agentes concretos y ejecutables:

- A. Research Agent: investiga un objetivo, delega extracción/clasificación a
  Ollama y devuelve un resultado estructurado con fuentes y limitaciones.
- B. Product Analysis Agent: analiza productos existentes con reglas
  explicables (no inventa comisiones ni demanda) y devuelve recomendaciones
  justificadas.
- C. Analytics Agent: consulta datos existentes, calcula indicadores y genera
  un informe estructurado distinguiendo datos reales de simulados.

Cada ejecución se registra como AgentTask con: identificador, tipo, estado,
tarea, modelo usado, resultado, errores, fecha y duración.
"""

import logging
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent, AgentStatus, AgentTask, AgentTaskStatus, AgentType
from app.models.user import User, UserRole, UserStatus, Workspace
from app.services.delegation import delegation_service

logger = logging.getLogger(__name__)

DEFAULT_USER_EMAIL = "system@nexus.local"
DEFAULT_WORKSPACE_SLUG = "espacio-predeterminado"

AGENT_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "slug": "research-agent",
        "name": "Research Agent",
        "type": AgentType.RESEARCH if hasattr(AgentType, "RESEARCH") else AgentType.MARKET,
        "system_prompt": "Eres un agente de investigación. Organiza el objetivo, "
        "delega extracción o clasificación cuando sea útil y devuelve un "
        "resultado estructurado con hallazgos, fuentes y limitaciones.",
        "model": "qwen3.5:9b",
    },
    {
        "slug": "product-analysis-agent",
        "name": "Product Analysis Agent",
        "type": AgentType.PRODUCT,
        "system_prompt": "Analiza productos existentes con reglas explicables. "
        "No inventes comisiones ni demanda. Devuelve recomendaciones "
        "justificadas.",
        "model": "qwen3.5:9b",
    },
    {
        "slug": "analytics-agent",
        "name": "Analytics Agent",
        "type": AgentType.ANALYTICS,
        "system_prompt": "Consulta datos existentes, calcula indicadores y "
        "genera informes estructurados distinguiendo datos reales de simulados.",
        "model": "qwen3.5:9b",
    },
]


async def _ensure_default_workspace_and_user(db: AsyncSession) -> uuid.UUID:
    """Garantiza un usuario y espacio de trabajo por defecto para alojar agentes."""
    result = await db.execute(select(User).where(User.email == DEFAULT_USER_EMAIL))
    user = result.scalar_one_or_none()
    if not user:
        from app.services.auth import get_password_hash

        user = User(
            email=DEFAULT_USER_EMAIL,
            hashed_password=get_password_hash("system"),
            full_name="Sistema NEXUS",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            email_verified=True,
        )
        db.add(user)
        await db.flush()

    result = await db.execute(select(Workspace).where(Workspace.slug == DEFAULT_WORKSPACE_SLUG))
    workspace = result.scalar_one_or_none()
    if not workspace:
        workspace = Workspace(
            name="Espacio predeterminado",
            slug=DEFAULT_WORKSPACE_SLUG,
            owner_id=user.id,
            is_active=True,
        )
        db.add(workspace)
        await db.flush()
        from sqlalchemy import insert
        from app.models.user import user_workspace

        await db.execute(
            insert(user_workspace).values(user_id=user.id, workspace_id=workspace.id)
        )
    return workspace.id


async def _get_or_create_agent(
    db: AsyncSession,
    slug: str,
    name: str,
    agent_type: AgentType,
    system_prompt: str,
    model: str,
    workspace_id,
) -> Agent:
    result = await db.execute(select(Agent).where(Agent.slug == slug))
    agent = result.scalar_one_or_none()
    if agent:
        return agent
    agent = Agent(
        name=name,
        slug=slug,
        description=f"Agente {name} (NEXUS-004.1)",
        type=agent_type,
        status=AgentStatus.ACTIVE,
        system_prompt=system_prompt,
        model=model,
        temperature=0.7,
        max_tokens=4096,
        tools=[],
        config={},
        can_delegate=True,
        delegation_rules={},
        memory_enabled=True,
        memory_window=20,
        use_cva=False,
        workspace_id=workspace_id,
    )
    db.add(agent)
    await db.flush()
    return agent


async def _create_task(
    db: AsyncSession,
    agent: Agent,
    objective: str,
    input_data: Dict[str, Any],
    context: Dict[str, Any],
) -> AgentTask:
    task = AgentTask(
        agent_id=agent.id,
        workspace_id=agent.workspace_id,
        objective=objective,
        input_data=input_data,
        context=context,
        status=AgentTaskStatus.RUNNING,
        model_used=agent.model,
        tokens_input=0,
        tokens_output=0,
        cost=0.0,
        requires_approval=False,
    )
    db.add(task)
    await db.flush()
    return task


async def _complete_task(
    db: AsyncSession,
    task: AgentTask,
    status: AgentTaskStatus,
    output_data: Optional[Dict[str, Any]],
    error_message: Optional[str] = None,
    duration_ms: int = 0,
) -> None:
    task.status = status
    task.output_data = output_data
    task.error_message = error_message
    task.duration_ms = duration_ms
    task.completed_at = datetime.utcnow()
    await db.flush()


async def ensure_default_agents(db: AsyncSession) -> List[Agent]:
    """Crea los tres agentes por defecto si aún no existen."""
    workspace_id = await _ensure_default_workspace_and_user(db)
    created: List[Agent] = []
    for definition in AGENT_DEFINITIONS:
        agent = await _get_or_create_agent(
            db,
            slug=definition["slug"],
            name=definition["name"],
            agent_type=definition["type"],
            system_prompt=definition["system_prompt"],
            model=definition["model"],
            workspace_id=workspace_id,
        )
        created.append(agent)
    await db.flush()
    return created


async def run_research_agent(
    db: AsyncSession,
    objective: str,
    input_data: Optional[Dict[str, Any]] = None,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    input_data = input_data or {}
    context = context or {}
    agents = await ensure_default_agents(db)
    agent = next(a for a in agents if a.slug == "research-agent")
    task = await _create_task(db, agent, objective, input_data, context)
    start = time.monotonic()
    try:
        result = await delegation_service.delegate(
            objective=objective,
            task_type="extraccion",
            input_data=input_data,
            context=context,
            expect_json=False,
        )
        duration_ms = int((time.monotonic() - start) * 1000)
        if result.status == "ok" and result.valid:
            response = result.output["response"]
            output = {
                "objective": objective,
                "findings": response,
                "sources": ["ollama local (qwen3.5:4b)"],
                "limitations": [
                    "Los hallazgos se generaron con un modelo local sin acceso a internet",
                    "Verificar fuentes críticas antes de usarlas en producción",
                ],
                "model_used": result.model,
            }
            await _complete_task(db, task, AgentTaskStatus.COMPLETED, output, duration_ms=duration_ms)
            return {"agent": "research", "task_id": task.id, "status": "ok", "result": output}
        await _complete_task(
            db,
            task,
            AgentTaskStatus.FAILED,
            None,
            error_message=result.error or "Extracción falló",
            duration_ms=duration_ms,
        )
        return {"agent": "research", "task_id": task.id, "status": "error", "error": result.error}
    except Exception as exc:
        duration_ms = int((time.monotonic() - start) * 1000)
        await _complete_task(
            db, task, AgentTaskStatus.FAILED, None, error_message=str(exc), duration_ms=duration_ms
        )
        return {"agent": "research", "task_id": task.id, "status": "error", "error": str(exc)}


async def run_product_analysis_agent(
    db: AsyncSession,
    objective: str,
    input_data: Optional[Dict[str, Any]] = None,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Analiza productos con reglas explicables. No inventa comisiones ni demanda."""
    input_data = input_data or {}
    context = context or {}
    products = input_data.get("productos", [])
    min_commission = float(input_data.get("min_commission", 0.0) or 0.0)
    min_price = float(input_data.get("min_price", 0.0) or 0.0)
    max_price = float(input_data.get("max_price", float("inf")) if input_data.get("max_price") is not None else float("inf"))
    category = input_data.get("categoria")
    agents = await ensure_default_agents(db)
    agent = next(a for a in agents if a.slug == "product-analysis-agent")
    task = await _create_task(db, agent, objective, {"products_count": len(products)}, context)
    start = time.monotonic()
    try:
        recommendations: List[Dict[str, Any]] = []
        for p in products:
            price = float(p.get("price", 0) or 0)
            commission = float(p.get("commission_rate", p.get("commissionRate", 0)) or 0)
            status = str(p.get("status", "")).lower()
            prod_category = str(p.get("category", ""))
            reasons: List[str] = []
            score = 0.0
            if status != "active":
                reasons.append(f"Producto no activo ({status})")
            if price < min_price:
                reasons.append(f"Precio {price} por debajo del mínimo {min_price}")
            if price > max_price:
                reasons.append(f"Precio {price} por encima del máximo {max_price}")
            if commission < min_commission:
                reasons.append(f"Comisión {commission}% por debajo del mínimo {min_commission}%")
            if category and prod_category.lower() != category.lower():
                reasons.append(f"Categoría {prod_category} no coincide con {category}")
            if not reasons:
                score = round((commission * 0.6) + ((1 / (price + 1)) * 100 * 0.4), 2)
                reasons.append(
                    f"Cumple filtros: comisión {commission}%, precio {price}, categoría {prod_category}"
                )
            recommendations.append(
                {
                    "id": p.get("id"),
                    "name": p.get("name"),
                    "price": price,
                    "commission_rate": commission,
                    "category": prod_category,
                    "network": p.get("network", p.get("network", "")),
                    "score": score,
                    "recommended": not reasons
                    or all(
                        "por debajo" not in r
                        and "por encima" not in r
                        and "no coincide" not in r
                        and "no activo" not in r
                        for r in reasons
                    ),
                    "justification": "; ".join(reasons) if reasons else "Sin observaciones",
                }
            )
        recommendations.sort(key=lambda r: r["score"], reverse=True)
        output = {
            "objective": objective,
            "products_analyzed": len(products),
            "recommendations": recommendations,
            "rules_applied": ["estado activo", "rango de precio", "comisión mínima", "categoría"],
            "note": "Las comisiones y la demanda son las declaradas en el producto; no se inventan valores.",
        }
        duration_ms = int((time.monotonic() - start) * 1000)
        await _complete_task(db, task, AgentTaskStatus.COMPLETED, output, duration_ms=duration_ms)
        return {"agent": "product_analysis", "task_id": task.id, "status": "ok", "result": output}
    except Exception as exc:
        duration_ms = int((time.monotonic() - start) * 1000)
        await _complete_task(
            db, task, AgentTaskStatus.FAILED, None, error_message=str(exc), duration_ms=duration_ms
        )
        return {"agent": "product_analysis", "task_id": task.id, "status": "error", "error": str(exc)}


async def run_analytics_agent(
    db: AsyncSession,
    objective: str,
    input_data: Optional[Dict[str, Any]] = None,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Calcula indicadores sobre datos existentes distinguiendo reales de simulados."""
    input_data = input_data or {}
    context = context or {}
    data = input_data.get("datos", [])
    indicators = input_data.get("indicadores") or ["total", "promedio", "conteo"]
    data_source = input_data.get("origen", "simulado")
    agents = await ensure_default_agents(db)
    agent = next(a for a in agents if a.slug == "analytics-agent")
    task = await _create_task(db, agent, objective, {"indicators": indicators, "rows": len(data)}, context)
    start = time.monotonic()
    try:
        is_real = str(data_source).lower() not in ("simulado", "demo", "mock")
        numeric_values: List[float] = []
        for row in data:
            for key in ("value", "price", "amount", "revenue", "commission"):
                if key in row and isinstance(row[key], (int, float)):
                    numeric_values.append(float(row[key]))
                    break
        report: Dict[str, Any] = {
            "objective": objective,
            "data_source": data_source,
            "is_real_data": is_real,
            "rows_analyzed": len(data),
            "indicators": {},
        }
        if numeric_values:
            total = sum(numeric_values)
            report["indicators"] = {
                "conteo": len(numeric_values),
                "total": round(total, 2),
                "promedio": round(total / len(numeric_values), 2),
                "minimo": round(min(numeric_values), 2),
                "maximo": round(max(numeric_values), 2),
            }
        else:
            report["indicators"] = {"conteo": 0, "mensaje": "No se detectaron valores numéricos"}
        report["limitations"] = [
            "Los indicadores se calculan únicamente sobre los datos proporcionados",
            "No se infiere demanda ni comisiones reales",
        ]
        duration_ms = int((time.monotonic() - start) * 1000)
        await _complete_task(db, task, AgentTaskStatus.COMPLETED, report, duration_ms=duration_ms)
        return {"agent": "analytics", "task_id": task.id, "status": "ok", "result": report}
    except Exception as exc:
        duration_ms = int((time.monotonic() - start) * 1000)
        await _complete_task(
            db, task, AgentTaskStatus.FAILED, None, error_message=str(exc), duration_ms=duration_ms
        )
        return {"agent": "analytics", "task_id": task.id, "status": "error", "error": str(exc)}


from app.services.workflow_service import register_agent_runner  # noqa: E402

register_agent_runner("research-agent", run_research_agent)
register_agent_runner("product-analysis-agent", run_product_analysis_agent)
register_agent_runner("analytics-agent", run_analytics_agent)
