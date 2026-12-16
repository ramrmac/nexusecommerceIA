"""API v1 Router - Main router for demo endpoints."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    agents,
    approvals,
    auth,
    analytics,
    health,
    market,
    ollama,
    offers,
    payments,
    products,
    products_market,
    sales,
    webhooks,
    workflows,
)

api_router = APIRouter()

# Auth & System
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agents"])
api_router.include_router(approvals.router, prefix="/approvals", tags=["Aprobaciones"])
api_router.include_router(health.router, prefix="/health", tags=["Health"])

# Market Intelligence
api_router.include_router(market.router, prefix="/market", tags=["Market Intelligence"])

# Product Discovery & Affiliates
api_router.include_router(products_market.router, prefix="/market", tags=["Product Discovery"])

# Ofertas y Motor de Ventas
api_router.include_router(offers.router, prefix="/offers", tags=["Offers"])

# Sales, CRM, Campaigns, Landing Pages, Leads, Contacts
api_router.include_router(sales.router, prefix="/sales", tags=["Sales"])

# Pagos y transacciones (Pey / CoDi)
api_router.include_router(payments.router, prefix="/payments", tags=["Payments"])

# Analítica y reportes (resumen del dashboard, snapshots, embudos, reportes)
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])

# IA / Ollama
api_router.include_router(ollama.router, prefix="/ollama", tags=["Ollama"])

# Webhooks genéricos (infraestructura local; no declara integraciones activas)
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])

# Products & Affiliate (demo legacy endpoint)
api_router.include_router(products.router, prefix="/products", tags=["Products"])

# Automatización
api_router.include_router(workflows.router, prefix="/workflows", tags=["Workflows"])
