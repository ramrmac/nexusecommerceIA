"""Endpoints de Product Discovery y Afiliados (NEXUS-005 Fase B)."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user
from app.services.product_service import product_service


class NetworkCreate(BaseModel):
    name: str
    display_name: str
    network_type: str = "cps"
    api_base_url: Optional[str] = None
    default_commission_rate: float = 0.0
    currency: str = "MXN"
    is_sandbox: bool = True


class NetworkResponse(BaseModel):
    id: str
    name: str
    display_name: str
    network_type: str
    api_base_url: Optional[str]
    default_commission_type: str
    default_commission_rate: float
    payment_frequency: str
    payment_threshold: float
    currency: str
    cookie_duration_days: int
    attribution_model: str
    is_active: bool
    is_sandbox: bool
    last_sync_at: Optional[str]
    workspace_id: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    name: str
    network_id: UUID
    category: str
    price: float
    commission_rate: float
    slug: Optional[str] = None
    description: Optional[str] = None
    currency: str = "MXN"
    status: str = "active"
    affiliate_url: Optional[str] = None
    commission_type: str = "percentage"


class ProductResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: Optional[str]
    category: str
    subcategory: Optional[str]
    brand: Optional[str]
    price: float
    original_price: Optional[float]
    currency: str
    commission_rate: float
    commission_type: str
    affiliate_url: str
    status: str
    network_id: str
    workspace_id: str
    ai_score: Optional[float]
    clicks_count: int
    conversions_count: int
    revenue_generated: float
    trend: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ProductEvalCreate(BaseModel):
    evaluator_type: str = "ai"
    overall_score: float
    recommendation: str = "test"
    confidence: float = 0.0


router = APIRouter()


def _net_response(n) -> NetworkResponse:
    return NetworkResponse(
        id=str(n.id),
        name=n.name,
        display_name=n.display_name,
        network_type=n.network_type.value,
        api_base_url=n.api_base_url,
        default_commission_type=n.default_commission_type,
        default_commission_rate=n.default_commission_rate,
        payment_frequency=n.payment_frequency,
        payment_threshold=n.payment_threshold,
        currency=n.currency,
        cookie_duration_days=n.cookie_duration_days,
        attribution_model=n.attribution_model,
        is_active=n.is_active,
        is_sandbox=n.is_sandbox,
        last_sync_at=n.last_sync_at.isoformat() if n.last_sync_at else None,
        workspace_id=str(n.workspace_id),
        created_at=n.created_at.isoformat() if n.created_at else None,
        updated_at=n.updated_at.isoformat() if n.updated_at else None,
    )


def _prod_response(p) -> ProductResponse:
    return ProductResponse(
        id=str(p.id),
        name=p.name,
        slug=p.slug,
        description=p.description,
        category=p.category,
        subcategory=p.subcategory,
        brand=p.brand,
        price=p.price,
        original_price=p.original_price,
        currency=p.currency,
        commission_rate=p.commission_rate,
        commission_type=p.commission_type,
        affiliate_url=p.affiliate_url,
        status=p.status.value,
        network_id=str(p.network_id),
        workspace_id=str(p.workspace_id),
        ai_score=p.ai_score,
        clicks_count=p.clicks_count,
        conversions_count=p.conversions_count,
        revenue_generated=p.revenue_generated,
        trend=p.trend,
        created_at=p.created_at.isoformat() if p.created_at else None,
        updated_at=p.updated_at.isoformat() if p.updated_at else None,
    )


# --- Redes de afiliación ---

@router.post("/networks", response_model=NetworkResponse, status_code=status.HTTP_201_CREATED)
async def create_network(
    data: NetworkCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    network = await product_service.create_network(
        db,
        name=data.name,
        display_name=data.display_name,
        network_type=data.network_type,
        created_by=current_user,
        workspace_id=current_user.workspaces[0].id,
        api_base_url=data.api_base_url,
        default_commission_rate=data.default_commission_rate,
        currency=data.currency,
        is_sandbox=data.is_sandbox,
    )
    return _net_response(network)


@router.get("/networks", response_model=List[NetworkResponse])
async def list_networks(
    is_active: Optional[bool] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        return []
    networks = await product_service.list_networks(
        db, workspace_id=current_user.workspaces[0].id, is_active=is_active, limit=limit
    )
    return [_net_response(n) for n in networks]


@router.get("/networks/{network_id}", response_model=NetworkResponse)
async def get_network(
    network_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    network = await product_service.get_network(
        db, network_id, current_user.workspaces[0].id
    )
    if not network:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Red no encontrada")
    return _net_response(network)


# --- Productos ---

@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    product = await product_service.create_product(
        db,
        name=data.name,
        network_id=data.network_id,
        category=data.category,
        price=data.price,
        commission_rate=data.commission_rate,
        created_by=current_user,
        workspace_id=current_user.workspaces[0].id,
        slug=data.slug,
        description=data.description,
        currency=data.currency,
        status=data.status,
        affiliate_url=data.affiliate_url,
        commission_type=data.commission_type,
    )
    return _prod_response(product)


@router.get("/products", response_model=List[ProductResponse])
async def list_products(
    category: Optional[str] = Query(None),
    network_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    min_commission: Optional[float] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        return []
    products = await product_service.list_products(
        db,
        workspace_id=current_user.workspaces[0].id,
        category=category,
        network_id=network_id,
        status=status,
        min_commission=min_commission,
        limit=limit,
    )
    return [_prod_response(p) for p in products]


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    product = await product_service.get_product(
        db, product_id, current_user.workspaces[0].id
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return _prod_response(product)


@router.post("/products/{product_id}/evaluate", response_model=dict)
async def evaluate_product(
    product_id: UUID,
    data: ProductEvalCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    evaluation = await product_service.evaluate_product(
        db,
        product_id,
        current_user.workspaces[0].id,
        evaluator_type=data.evaluator_type,
        overall_score=data.overall_score,
        recommendation=data.recommendation,
        confidence=data.confidence,
    )
    if not evaluation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return {
        "id": str(evaluation.id),
        "product_id": str(evaluation.product_id),
        "evaluator_type": evaluation.evaluator_type,
        "overall_score": evaluation.overall_score,
        "recommendation": evaluation.recommendation,
        "confidence": evaluation.confidence,
        "evaluated_at": evaluation.evaluated_at.isoformat() if evaluation.evaluated_at else None,
    }
