"""Servicio de Product Discovery y Afiliados (NEXUS-005 Fase B)."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.market import AffiliateNetwork, Product, ProductEvaluation, ProductStatus
from app.models.user import User


class ProductService:
    # --- Redes de afiliación ---

    async def create_network(
        self,
        db: AsyncSession,
        *,
        name: str,
        display_name: str,
        network_type: str = "cps",
        created_by: User,
        workspace_id: UUID,
        api_base_url: Optional[str] = None,
        default_commission_rate: float = 0.0,
        currency: str = "MXN",
        is_sandbox: bool = True,
    ) -> AffiliateNetwork:
        from app.models.market import AffiliateNetworkType
        try:
            net_type = AffiliateNetworkType(network_type)
        except ValueError:
            net_type = AffiliateNetworkType.CPS
        network = AffiliateNetwork(
            name=name,
            display_name=display_name,
            network_type=net_type,
            api_base_url=api_base_url,
            default_commission_type="percentage",
            default_commission_rate=default_commission_rate,
            currency=currency,
            is_active=True,
            is_sandbox=is_sandbox,
            workspace_id=workspace_id,
        )
        db.add(network)
        await db.flush()
        await db.refresh(network)
        return network

    async def list_networks(
        self,
        db: AsyncSession,
        workspace_id: UUID,
        is_active: Optional[bool] = None,
        limit: int = 50,
    ) -> List[AffiliateNetwork]:
        query = select(AffiliateNetwork).where(AffiliateNetwork.workspace_id == workspace_id)
        if is_active is not None:
            query = query.where(AffiliateNetwork.is_active == is_active)
        query = query.order_by(AffiliateNetwork.created_at.desc()).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_network(
        self,
        db: AsyncSession,
        network_id: UUID,
        workspace_id: UUID,
    ) -> Optional[AffiliateNetwork]:
        result = await db.execute(
            select(AffiliateNetwork).where(
                AffiliateNetwork.id == network_id,
                AffiliateNetwork.workspace_id == workspace_id,
            )
        )
        return result.scalar_one_or_none()

    # --- Productos ---

    async def create_product(
        self,
        db: AsyncSession,
        *,
        name: str,
        network_id: UUID,
        category: str,
        price: float,
        commission_rate: float,
        created_by: User,
        workspace_id: UUID,
        slug: Optional[str] = None,
        description: Optional[str] = None,
        currency: str = "MXN",
        status: str = "active",
        affiliate_url: Optional[str] = None,
        commission_type: str = "percentage",
    ) -> Product:
        import re
        product_slug = slug or re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        product = Product(
            name=name,
            slug=product_slug,
            description=description,
            category=category,
            price=price,
            currency=currency,
            commission_rate=commission_rate,
            commission_type=commission_type,
            affiliate_url=affiliate_url or "",
            network_id=network_id,
            workspace_id=workspace_id,
            status=ProductStatus(status),
        )
        db.add(product)
        await db.flush()
        await db.refresh(product)
        return product

    async def list_products(
        self,
        db: AsyncSession,
        workspace_id: UUID,
        category: Optional[str] = None,
        network_id: Optional[UUID] = None,
        status: Optional[str] = None,
        min_commission: Optional[float] = None,
        limit: int = 50,
    ) -> List[Product]:
        query = select(Product).where(Product.workspace_id == workspace_id)
        if category:
            query = query.where(Product.category == category)
        if network_id:
            query = query.where(Product.network_id == network_id)
        if status:
            query = query.where(Product.status == status)
        if min_commission is not None:
            query = query.where(Product.commission_rate >= min_commission)
        query = query.order_by(Product.created_at.desc()).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_product(
        self,
        db: AsyncSession,
        product_id: UUID,
        workspace_id: UUID,
    ) -> Optional[Product]:
        result = await db.execute(
            select(Product).where(
                Product.id == product_id,
                Product.workspace_id == workspace_id,
            )
        )
        return result.scalar_one_or_none()

    async def evaluate_product(
        self,
        db: AsyncSession,
        product_id: UUID,
        workspace_id: UUID,
        evaluator_type: str = "ai",
        overall_score: float = 0.0,
        recommendation: str = "test",
        confidence: float = 0.0,
    ) -> Optional[ProductEvaluation]:
        product = await self.get_product(db, product_id, workspace_id)
        if not product:
            return None
        evaluation = ProductEvaluation(
            product_id=product_id,
            evaluator_type=evaluator_type,
            overall_score=overall_score,
            recommendation=recommendation,
            confidence=confidence,
            workspace_id=workspace_id,
        )
        db.add(evaluation)
        await db.flush()
        await db.refresh(evaluation)
        return evaluation


product_service = ProductService()
