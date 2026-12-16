"""Pruebas de los tres agentes funcionales (Phase H)."""

import pytest

from app.services.agent_service import (
    run_analytics_agent,
    run_product_analysis_agent,
    run_research_agent,
)


@pytest.mark.asyncio
async def test_product_analysis_agent(db_session):
    products = [
        {"id": "p1", "name": "Teclado", "price": 129.99, "commission_rate": 15.0,
         "category": "Tecnología", "network": "Awin", "status": "active"},
        {"id": "p2", "name": "Mouse", "price": 69.99, "commission_rate": 12.0,
         "category": "Tecnología", "network": "Amazon", "status": "active"},
        {"id": "p3", "name": "Monitor", "price": 499.99, "commission_rate": 10.0,
         "category": "Tecnología", "network": "Awin", "status": "paused"},
    ]
    result = await run_product_analysis_agent(
        db=db_session,
        objective="Analizar productos y recomendar oportunidades justificadas",
        input_data={
            "productos": products,
            "min_commission": 12.0,
            "categoria": "Tecnología",
        },
    )
    assert result["agent"] == "product_analysis"
    assert result["status"] == "ok"
    recs = result["result"]["recommendations"]
    assert len(recs) == 3
    # p3 está pausado → no recomendado; p1 y p2 cumplen
    recommended = [r for r in recs if r["recommended"]]
    assert any(r["id"] == "p1" for r in recommended)
    assert any(r["id"] == "p2" for r in recommended)
    assert not any(r["id"] == "p3" for r in recommended)
    for r in recs:
        assert "justification" in r
        assert "score" in r


@pytest.mark.asyncio
async def test_analytics_agent_real_vs_simulado(db_session):
    data = [
        {"value": 100.0, "category": "A"},
        {"value": 200.0, "category": "B"},
        {"value": 300.0, "category": "A"},
    ]
    result = await run_analytics_agent(
        db=db_session,
        objective="Calcular indicadores y generar informe estructurado",
        input_data={
            "datos": data,
            "indicadores": ["total", "promedio"],
            "origen": "simulado",
        },
    )
    assert result["agent"] == "analytics"
    assert result["status"] == "ok"
    assert result["result"]["is_real_data"] is False
    assert result["result"]["rows_analyzed"] == 3
    assert result["result"]["indicators"]["conteo"] == 3
    assert result["result"]["indicators"]["total"] == 600.0
    assert result["result"]["indicators"]["promedio"] == 200.0

    result_real = await run_analytics_agent(
        db=db_session,
        objective="Calcular indicadores",
        input_data={"datos": data, "indicadores": ["conteo"], "origen": "api"},
    )
    assert result_real["result"]["is_real_data"] is True


@pytest.mark.asyncio
async def test_research_agent(db_session):
    result = await run_research_agent(
        db=db_session,
        objective="Investigar el mercado de accesorios gaming en México",
        input_data={"mercado": "gaming", "pais": "MX"},
    )
    assert result["agent"] == "research"
    assert result["status"] == "ok", result.get("error")
    assert "findings" in result["result"]
    assert "limitations" in result["result"]
    assert result["result"]["model_used"]
