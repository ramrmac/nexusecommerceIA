"""API v1 Router - Main router for demo endpoints."""

from fastapi import APIRouter

from app.api.v1.endpoints import health, products

api_router = APIRouter()

# Health & System
api_router.include_router(health.router, prefix="/health", tags=["Health"])

# Products & Affiliate
api_router.include_router(products.router, prefix="/products", tags=["Products"])
