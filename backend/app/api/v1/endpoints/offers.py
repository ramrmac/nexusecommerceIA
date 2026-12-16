"""Endpoints de ofertas y motor de ventas (NEXUS-005 Fase C)."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user
from app.services.offer_service import offer_service


class OfferCreate(BaseModel):
    name: str
    offer_type: str = "affiliate"
    description: Optional[str] = None
    product_id: Optional[UUID] = None
    destination_url: Optional[str] = None
    affiliate_link: Optional[str] = None
    commission_rate: float = 0.0
    commission_type: str = "percentage"
    commission_fixed: Optional[float] = None
    allowed_countries: List[str] = []
    restricted_countries: List[str] = []
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    campaign_id: Optional[UUID] = None


class OfferResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: Optional[str]
    offer_type: str
    status: str
    product_id: Optional[str]
    product_name: Optional[str]
    destination_url: Optional[str]
    affiliate_link: Optional[str]
    commission_rate: float
    commission_type: str
    commission_fixed: Optional[float]
    allowed_countries: List[str]
    restricted_countries: List[str]
    start_date: Optional[str]
    end_date: Optional[str]
    clicks_count: int
    conversions_count: int
    revenue_generated: float
    commissions_verified: float
    workspace_id: str
    created_by_id: str
    campaign_id: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class OfferUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    destination_url: Optional[str] = None
    affiliate_link: Optional[str] = None
    commission_rate: Optional[float] = None
    commission_type: Optional[str] = None
    commission_fixed: Optional[float] = None
    allowed_countries: Optional[List[str]] = None
    restricted_countries: Optional[List[str]] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    campaign_id: Optional[UUID] = None


class ClickRecord(BaseModel):
    offer_id: UUID


class ConversionCreate(BaseModel):
    offer_id: str
    amount: float
    currency: str = "MXN"
    commission_amount: float = 0.0
    reference_id: Optional[str] = None
    external_transaction_id: Optional[str] = None
    verification_source: Optional[str] = None
    verification_evidence: Optional[dict] = None
    status: str = "pending"
    lead_id: Optional[str] = None








router = APIRouter()


def _offer_response(o) -> OfferResponse:
    return OfferResponse(
        id=str(o.id),
        name=o.name,
        slug=o.slug,
        description=o.description,
        offer_type=getattr(o.offer_type, "value", o.offer_type),
        status=getattr(o.status, "value", o.status),
        product_id=str(o.product_id) if o.product_id else None,
        product_name=o.product.name if o.product else None,
        destination_url=o.destination_url,
        affiliate_link=o.affiliate_link,
        commission_rate=o.commission_rate,
        commission_type=o.commission_type,
        commission_fixed=o.commission_fixed,
        allowed_countries=o.allowed_countries,
        restricted_countries=o.restricted_countries,
        start_date=o.start_date.isoformat() if o.start_date else None,
        end_date=o.end_date.isoformat() if o.end_date else None,
        clicks_count=o.clicks_count,
        conversions_count=o.conversions_count,
        revenue_generated=o.revenue_generated,
        commissions_verified=o.commissions_verified,
        workspace_id=str(o.workspace_id),
        created_by_id=str(o.created_by_id),
        campaign_id=str(o.campaign_id) if o.campaign_id else None,
        created_at=o.created_at.isoformat() if o.created_at else None,
        updated_at=o.updated_at.isoformat() if o.updated_at else None,
    )


def _conversion_response(c) -> dict:
    return {
        "id": str(c.id),
        "offer_id": str(c.offer_id),
        "reference_id": str(c.reference_id) if c.reference_id else None,
        "external_transaction_id": str(c.external_transaction_id) if c.external_transaction_id else None,
        "amount": float(c.amount),
        "currency": str(c.currency),
        "commission_amount": float(c.commission_amount),
        "commission_verified": bool(c.commission_verified),
        "status": str(c.status.value) if hasattr(c.status, "value") else str(c.status),
        "verification_source": str(c.verification_source) if c.verification_source else None,
        "verification_evidence": c.verification_evidence if c.verification_evidence else {},
        "verified_at": c.verified_at.isoformat() if c.verified_at else None,
        "lead_id": str(c.lead_id) if c.lead_id else None,
        "workspace_id": str(c.workspace_id),
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


# --- Ofertas ---

@router.post("", response_model=OfferResponse, status_code=status.HTTP_201_CREATED)
async def create_offer(
    data: OfferCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    offer = await offer_service.create_offer(
        db,
        name=data.name,
        offer_type=data.offer_type,
        created_by=current_user,
        workspace_id=current_user.workspaces[0].id,
        description=data.description,
        product_id=data.product_id,
        destination_url=data.destination_url,
        affiliate_link=data.affiliate_link,
        commission_rate=data.commission_rate,
        commission_type=data.commission_type,
        commission_fixed=data.commission_fixed,
        allowed_countries=data.allowed_countries,
        restricted_countries=data.restricted_countries,
        start_date=datetime.fromisoformat(data.start_date) if data.start_date else None,
        end_date=datetime.fromisoformat(data.end_date) if data.end_date else None,
        campaign_id=data.campaign_id,
    )
    return _offer_response(offer)


# --- Conversiones (definidas ANTES de /{offer_id} para evitar conflictos de ruta) ---

@router.post("/conversions", response_model=None, status_code=status.HTTP_201_CREATED)
async def create_conversion(
    data: ConversionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    conversion = await offer_service.create_conversion(
        db,
        offer_id=data.offer_id,
        workspace_id=current_user.workspaces[0].id,
        amount=data.amount,
        currency=data.currency,
        commission_amount=data.commission_amount,
        reference_id=data.reference_id,
        external_transaction_id=data.external_transaction_id,
        verification_source=data.verification_source,
        verification_evidence=data.verification_evidence,
        status=data.status,
        lead_id=data.lead_id,
    )
    return _conversion_response(conversion)


@router.get("/conversions", response_model=None)
async def list_conversions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        return []
    conversions = await offer_service.list_conversions(
        db,
        workspace_id=current_user.workspaces[0].id,
    )
    return [_conversion_response(c) for c in conversions]


@router.post("/conversions/{conversion_id}/verify", response_model=None)
async def verify_conversion(
    conversion_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    from uuid import UUID as _UUID
    conversion = await offer_service.verify_conversion(
        db,
        _UUID(conversion_id),
        current_user.workspaces[0].id,
        verified=True,
        verification_source=None,
        evidence={},
    )
    if not conversion:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversión no encontrada")
    return _conversion_response(conversion)


# --- Ofertas ---

@router.get("", response_model=List[OfferResponse])
async def list_offers(
    status: Optional[str] = Query(None),
    offer_type: Optional[str] = Query(None),
    campaign_id: Optional[UUID] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        return []
    offers = await offer_service.list_offers(
        db,
        workspace_id=current_user.workspaces[0].id,
        status=status,
        offer_type=offer_type,
        campaign_id=campaign_id,
        limit=limit,
    )
    return [_offer_response(o) for o in offers]


@router.get("/{offer_id}", response_model=OfferResponse)
async def get_offer(
    offer_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    offer = await offer_service.get_offer(db, offer_id, current_user.workspaces[0].id)
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oferta no encontrada")
    return _offer_response(offer)


@router.patch("/{offer_id}", response_model=OfferResponse)
async def update_offer(
    offer_id: UUID,
    data: OfferUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    updates = data.model_dump(exclude_unset=True)
    offer = await offer_service.update_offer(
        db, offer_id, current_user.workspaces[0].id, **updates
    )
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oferta no encontrada")
    return _offer_response(offer)


@router.post("/{offer_id}/click", response_model=OfferResponse)
async def record_click(
    offer_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    offer = await offer_service.record_click(db, offer_id, current_user.workspaces[0].id)
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oferta no encontrada")
    return _offer_response(offer)