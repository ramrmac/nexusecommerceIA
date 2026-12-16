"""Servicio de Inteligencia de Mercado (NEXUS-005 Fase A)."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.market import MarketOpportunity
from app.models.research import MarketResearch, ResearchSourceType, ResearchStatus
from app.models.user import User


class MarketService:
    async def create_research(
        self,
        db: AsyncSession,
        *,
        title: str,
        objective: str,
        niche_category: str,
        source_type: str,
        created_by: User,
        workspace_id: UUID,
        subcategory: Optional[str] = None,
        source_name: Optional[str] = None,
        source_url: Optional[str] = None,
        source_data: Optional[dict] = None,
        findings: Optional[dict] = None,
        confidence_score: float = 0.0,
        declared_search_volume: Optional[int] = None,
        declared_demand_score: Optional[float] = None,
    ) -> MarketResearch:
        try:
            source_enum = ResearchSourceType(source_type)
        except ValueError:
            source_enum = ResearchSourceType.USER

        research = MarketResearch(
            title=title,
            objective=objective,
            niche_category=niche_category,
            subcategory=subcategory,
            source_type=source_enum,
            source_name=source_name,
            source_url=source_url,
            source_data=source_data or {},
            findings=findings or {},
            confidence_score=confidence_score,
            status=ResearchStatus.PENDING,
            declared_search_volume=declared_search_volume,
            declared_demand_score=declared_demand_score,
            workspace_id=workspace_id,
            created_by_id=created_by.id,
        )
        db.add(research)
        await db.flush()
        await db.refresh(research)
        return research

    async def list_research(
        self,
        db: AsyncSession,
        workspace_id: UUID,
        status: Optional[str] = None,
        niche_category: Optional[str] = None,
        source_type: Optional[str] = None,
        limit: int = 50,
    ) -> List[MarketResearch]:
        query = select(MarketResearch).where(MarketResearch.workspace_id == workspace_id)
        if status:
            query = query.where(MarketResearch.status == status)
        if niche_category:
            query = query.where(MarketResearch.niche_category == niche_category)
        if source_type:
            query = query.where(MarketResearch.source_type == source_type)
        query = query.order_by(MarketResearch.created_at.desc()).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_research(self, db: AsyncSession, research_id: UUID, workspace_id: UUID) -> Optional[MarketResearch]:
        result = await db.execute(
            select(MarketResearch).where(
                MarketResearch.id == research_id,
                MarketResearch.workspace_id == workspace_id,
            )
        )
        return result.scalar_one_or_none()

    async def complete_research(
        self,
        db: AsyncSession,
        research_id: UUID,
        workspace_id: UUID,
        findings: Optional[dict] = None,
        confidence_score: Optional[float] = None,
        status: str = "completed",
    ) -> Optional[MarketResearch]:
        research = await self.get_research(db, research_id, workspace_id)
        if not research:
            return None
        if findings is not None:
            research.findings = findings
        if confidence_score is not None:
            research.confidence_score = confidence_score
        research.status = ResearchStatus(status)
        research.completed_at = datetime.utcnow()
        research.updated_at = datetime.utcnow()
        await db.flush()
        await db.refresh(research)
        return research

    async def link_opportunity(
        self,
        db: AsyncSession,
        research_id: UUID,
        workspace_id: UUID,
        opportunity_id: UUID,
    ) -> Optional[MarketResearch]:
        research = await self.get_research(db, research_id, workspace_id)
        if not research:
            return None
        # Verificar que la oportunidad pertenece al mismo workspace
        result = await db.execute(
            select(MarketOpportunity).where(
                MarketOpportunity.id == opportunity_id,
                MarketOpportunity.workspace_id == workspace_id,
            )
        )
        if not result.scalar_one_or_none():
            return None
        research.related_opportunity_id = opportunity_id
        research.updated_at = datetime.utcnow()
        await db.flush()
        await db.refresh(research)
        return research


market_service = MarketService()
