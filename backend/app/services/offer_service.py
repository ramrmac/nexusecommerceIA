"""Servicio de ofertas y motor de ventas (NEXUS-005 Fase C)."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.offer import Offer, OfferStatus, OfferType, Conversion, ConversionStatus
from app.models.market import Product
from app.models.user import User


class OfferService:
    # --- Ofertas ---

    async def create_offer(
        self,
        db: AsyncSession,
        *,
        name: str,
        offer_type: str,
        created_by: User,
        workspace_id: UUID,
        description: Optional[str] = None,
        product_id: Optional[UUID] = None,
        destination_url: Optional[str] = None,
        affiliate_link: Optional[str] = None,
        commission_rate: float = 0.0,
        commission_type: str = "percentage",
        commission_fixed: Optional[float] = None,
        allowed_countries: Optional[List[str]] = None,
        restricted_countries: Optional[List[str]] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        campaign_id: Optional[UUID] = None,
    ) -> Offer:
        import re
        offer_slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        try:
            offer_type_enum = OfferType(offer_type)
        except ValueError:
            offer_type_enum = OfferType.AFFILIATE

        # Verificar que el producto pertenece al mismo workspace si se especifica
        if product_id:
            result = await db.execute(
                select(Product).where(
                    Product.id == product_id,
                    Product.workspace_id == workspace_id,
                )
            )
            if not result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Producto no encontrado en este espacio de trabajo",
                )

        offer = Offer(
            name=name,
            slug=offer_slug,
            description=description,
            offer_type=offer_type_enum,
            status=OfferStatus.DRAFT,
            product_id=product_id,
            destination_url=destination_url,
            affiliate_link=affiliate_link,
            commission_rate=commission_rate,
            commission_type=commission_type,
            commission_fixed=commission_fixed,
            allowed_countries=allowed_countries or [],
            restricted_countries=restricted_countries or [],
            start_date=start_date,
            end_date=end_date,
            campaign_id=campaign_id,
            workspace_id=workspace_id,
            created_by_id=created_by.id,
        )
        db.add(offer)
        await db.flush()
        # Recargar con product cargado para evitar carga perezosa en el endpoint
        result = await db.execute(
            select(Offer).options(selectinload(Offer.product)).where(Offer.id == offer.id)
        )
        return result.scalar_one()

    async def list_offers(
        self,
        db: AsyncSession,
        workspace_id: UUID,
        status: Optional[str] = None,
        offer_type: Optional[str] = None,
        campaign_id: Optional[UUID] = None,
        limit: int = 50,
    ) -> List[Offer]:
        query = select(Offer).where(Offer.workspace_id == workspace_id).options(selectinload(Offer.product))
        if status:
            query = query.where(Offer.status == status)
        if offer_type:
            query = query.where(Offer.offer_type == offer_type)
        if campaign_id:
            query = query.where(Offer.campaign_id == campaign_id)
        query = query.order_by(Offer.created_at.desc()).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_offer(
        self,
        db: AsyncSession,
        offer_id: UUID,
        workspace_id: UUID,
    ) -> Optional[Offer]:
        result = await db.execute(
            select(Offer).where(
                Offer.id == offer_id,
                Offer.workspace_id == workspace_id,
            ).options(selectinload(Offer.product))
        )
        return result.scalar_one_or_none()

    async def update_offer(
        self,
        db: AsyncSession,
        offer_id: UUID,
        workspace_id: UUID,
        **updates,
    ) -> Optional[Offer]:
        offer = await self.get_offer(db, offer_id, workspace_id)
        if not offer:
            return None
        for field, value in updates.items():
            if hasattr(offer, field):
                setattr(offer, field, value)
        await db.flush()
        return offer

    async def record_click(
        self,
        db: AsyncSession,
        offer_id: UUID,
        workspace_id: UUID,
    ) -> Optional[Offer]:
        """Registra un clic en la oferta. Los clics no son ventas."""
        offer = await self.get_offer(db, offer_id, workspace_id)
        if not offer:
            return None
        offer.clicks_count += 1
        await db.flush()
        await db.refresh(offer)
        return offer

    # --- Conversiones ---

    async def create_conversion(
        self,
        db: AsyncSession,
        *,
        offer_id: UUID,
        workspace_id: UUID,
        amount: float,
        currency: str = "MXN",
        commission_amount: float = 0.0,
        reference_id: Optional[str] = None,
        external_transaction_id: Optional[str] = None,
        verification_source: Optional[str] = None,
        verification_evidence: Optional[dict] = None,
        status: str = "pending",
        lead_id: Optional[UUID] = None,
    ) -> Conversion:
        try:
            conv_status = ConversionStatus(status)
        except ValueError:
            conv_status = ConversionStatus.PENDING

        from uuid import UUID as _UUID
        conversion = Conversion(
            offer_id=_UUID(offer_id),
            reference_id=reference_id,
            external_transaction_id=external_transaction_id,
            amount=amount,
            currency=currency,
            commission_amount=commission_amount,
            commission_verified=False,
            status=conv_status,
            verification_source=verification_source,
            verification_evidence=verification_evidence or {},
            lead_id=lead_id,
            workspace_id=workspace_id,
        )
        db.add(conversion)
        await db.flush()
        return conversion

    async def verify_conversion(
        self,
        db: AsyncSession,
        conversion_id: UUID,
        workspace_id: UUID,
        verified: bool,
        verification_source: Optional[str] = None,
        evidence: Optional[dict] = None,
    ) -> Optional[Conversion]:
        result = await db.execute(
            select(Conversion).where(
                Conversion.id == conversion_id,
                Conversion.workspace_id == workspace_id,
            )
        )
        conversion = result.scalar_one_or_none()
        if not conversion:
            return None

        conversion.status = ConversionStatus.VERIFIED if verified else ConversionStatus.REJECTED
        if verified:
            conversion.commission_verified = True
            conversion.verified_at = datetime.utcnow()
            # Actualizar métricas de la oferta
            offer = await self.get_offer(db, conversion.offer_id, workspace_id)
            if offer:
                offer.conversions_count += 1
                offer.revenue_generated += conversion.amount
                offer.commissions_verified += conversion.commission_amount
        if verification_source:
            conversion.verification_source = verification_source
        if evidence is not None:
            conversion.verification_evidence = evidence
        await db.flush()
        await db.refresh(conversion)
        return conversion

    async def list_conversions(
        self,
        db: AsyncSession,
        workspace_id: UUID,
    ) -> List[Conversion]:
        query = select(Conversion).where(Conversion.workspace_id == workspace_id)
        query = query.order_by(Conversion.created_at.desc())
        result = await db.execute(query)
        return result.scalars().all()


offer_service = OfferService()
