"""Market Intelligence endpoints."""

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, HttpUrl
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.market import (
    MarketOpportunity,
    MarketOpportunityStatus,
    CompetitionLevel,
    AffiliateNetwork,
    AffiliateNetworkType,
    Product,
    ProductStatus,
)
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


# Market Opportunity Schemas
class MarketOpportunityCreate(BaseModel):
    name: str
    category: str
    subcategory: str | None = None
    demand_score: float = 0.0
    search_volume: int | None = None
    trend_direction: str = "stable"
    seasonality_data: dict = {}
    competition_level: CompetitionLevel = CompetitionLevel.MEDIUM
    competitor_count: int | None = None
    top_competitors: List[dict] = []
    opportunity_score: float = 0.0
    profit_potential: float | None = None
    entry_barriers: List[str] = []
    recommendations: List[str] = []
    source: str
    source_url: HttpUrl | None = None
    source_data: dict = {}


class MarketOpportunityUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    subcategory: str | None = None
    demand_score: float | None = None
    search_volume: int | None = None
    trend_direction: str | None = None
    seasonality_data: dict | None = None
    competition_level: CompetitionLevel | None = None
    competitor_count: int | None = None
    top_competitors: List[dict] | None = None
    opportunity_score: float | None = None
    profit_potential: float | None = None
    entry_barriers: List[str] | None = None
    recommendations: List[str] | None = None
    status: MarketOpportunityStatus | None = None
    last_analyzed_at: str | None = None


class MarketOpportunityResponse(BaseModel):
    id: str
    name: str
    slug: str
    category: str
    subcategory: str | None
    demand_score: float
    search_volume: int | None
    trend_direction: str
    seasonality_data: dict
    competition_level: str
    competitor_count: int | None
    top_competitors: List[dict]
    opportunity_score: float
    profit_potential: float | None
    entry_barriers: List[str]
    recommendations: List[str]
    source: str
    source_url: str | None
    source_data: dict
    last_analyzed_at: str | None
    status: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedMarketOpportunities(BaseModel):
    items: List[MarketOpportunityResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("/opportunities", response_model=PaginatedMarketOpportunities)
async def list_market_opportunities(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str | None = Query(None),
    competition: CompetitionLevel | None = Query(None),
    status: MarketOpportunityStatus | None = Query(None),
    min_score: float | None = Query(None),
    search: str | None = Query(None),
):
    """List market opportunities."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(MarketOpportunity).where(MarketOpportunity.workspace_id == workspace_id)

    if category:
        query = query.where(MarketOpportunity.category == category)
    if competition:
        query = query.where(MarketOpportunity.competition_level == competition)
    if status:
        query = query.where(MarketOpportunity.status == status)
    if min_score:
        query = query.where(MarketOpportunity.opportunity_score >= min_score)
    if search:
        query = query.where(
            (MarketOpportunity.name.ilike(f"%{search}%")) |
            (MarketOpportunity.category.ilike(f"%{search}%"))
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size).order_by(MarketOpportunity.opportunity_score.desc())
    result = await db.execute(query)
    opportunities = result.scalars().all()

    return PaginatedMarketOpportunities(
        items=[
            MarketOpportunityResponse(
                id=str(o.id),
                name=o.name,
                slug=o.slug,
                category=o.category,
                subcategory=o.subcategory,
                demand_score=o.demand_score,
                search_volume=o.search_volume,
                trend_direction=o.trend_direction,
                seasonality_data=o.seasonality_data,
                competition_level=o.competition_level.value,
                competitor_count=o.competitor_count,
                top_competitors=o.top_competitors,
                opportunity_score=o.opportunity_score,
                profit_potential=o.profit_potential,
                entry_barriers=o.entry_barriers,
                recommendations=o.recommendations,
                source=o.source,
                source_url=str(o.source_url) if o.source_url else None,
                source_data=o.source_data,
                last_analyzed_at=o.last_analyzed_at.isoformat() if o.last_analyzed_at else None,
                status=o.status.value,
                created_at=o.created_at.isoformat(),
                updated_at=o.updated_at.isoformat(),
            )
            for o in opportunities
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("/opportunities", response_model=MarketOpportunityResponse, status_code=status.HTTP_201_CREATED)
async def create_market_opportunity(
    opportunity_data: MarketOpportunityCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new market opportunity."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    # Generate slug
    import re
    slug = re.sub(r'[^a-z0-9]+', '-', opportunity_data.name.lower()).strip('-')
    # Ensure uniqueness
    base_slug = slug
    counter = 1
    while True:
        result = await db.execute(
            select(MarketOpportunity).where(
                MarketOpportunity.slug == slug,
                MarketOpportunity.workspace_id == workspace_id
            )
        )
        if not result.scalar_one_or_none():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    opportunity = MarketOpportunity(
        **opportunity_data.model_dump(exclude={"source_url"}),
        slug=slug,
        source_url=str(opportunity_data.source_url) if opportunity_data.source_url else None,
        workspace_id=workspace_id,
    )
    db.add(opportunity)
    await db.commit()
    await db.refresh(opportunity)

    return MarketOpportunityResponse(
        id=str(opportunity.id),
        name=opportunity.name,
        slug=opportunity.slug,
        category=opportunity.category,
        subcategory=opportunity.subcategory,
        demand_score=opportunity.demand_score,
        search_volume=opportunity.search_volume,
        trend_direction=opportunity.trend_direction,
        seasonality_data=opportunity.seasonality_data,
        competition_level=opportunity.competition_level.value,
        competitor_count=opportunity.competitor_count,
        top_competitors=opportunity.top_competitors,
        opportunity_score=opportunity.opportunity_score,
        profit_potential=opportunity.profit_potential,
        entry_barriers=opportunity.entry_barriers,
        recommendations=opportunity.recommendations,
        source=opportunity.source,
        source_url=str(opportunity.source_url) if opportunity.source_url else None,
        source_data=opportunity.source_data,
        last_analyzed_at=opportunity.last_analyzed_at.isoformat() if opportunity.last_analyzed_at else None,
        status=opportunity.status.value,
        created_at=opportunity.created_at.isoformat(),
        updated_at=opportunity.updated_at.isoformat(),
    )


@router.get("/opportunities/{opportunity_id}", response_model=MarketOpportunityResponse)
async def get_market_opportunity(
    opportunity_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific market opportunity."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(MarketOpportunity).where(
            MarketOpportunity.id == UUID(opportunity_id),
            MarketOpportunity.workspace_id == workspace_id
        )
    )
    opportunity = result.scalar_one_or_none()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market opportunity not found",
        )

    return MarketOpportunityResponse(
        id=str(opportunity.id),
        name=opportunity.name,
        slug=opportunity.slug,
        category=opportunity.category,
        subcategory=opportunity.subcategory,
        demand_score=opportunity.demand_score,
        search_volume=opportunity.search_volume,
        trend_direction=opportunity.trend_direction,
        seasonality_data=opportunity.seasonality_data,
        competition_level=opportunity.competition_level.value,
        competitor_count=opportunity.competitor_count,
        top_competitors=opportunity.top_competitors,
        opportunity_score=opportunity.opportunity_score,
        profit_potential=opportunity.profit_potential,
        entry_barriers=opportunity.entry_barriers,
        recommendations=opportunity.recommendations,
        source=opportunity.source,
        source_url=str(opportunity.source_url) if opportunity.source_url else None,
        source_data=opportunity.source_data,
        last_analyzed_at=opportunity.last_analyzed_at.isoformat() if opportunity.last_analyzed_at else None,
        status=opportunity.status.value,
        created_at=opportunity.created_at.isoformat(),
        updated_at=opportunity.updated_at.isoformat(),
    )


@router.patch("/opportunities/{opportunity_id}", response_model=MarketOpportunityResponse)
async def update_market_opportunity(
    opportunity_id: str,
    opportunity_data: MarketOpportunityUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a market opportunity."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(MarketOpportunity).where(
            MarketOpportunity.id == UUID(opportunity_id),
            MarketOpportunity.workspace_id == workspace_id
        )
    )
    opportunity = result.scalar_one_or_none()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market opportunity not found",
        )

    update_data = opportunity_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "last_analyzed_at" and value:
            from datetime import datetime
            value = datetime.fromisoformat(value)
        setattr(opportunity, field, value)

    await db.commit()
    await db.refresh(opportunity)

    return MarketOpportunityResponse(
        id=str(opportunity.id),
        name=opportunity.name,
        slug=opportunity.slug,
        category=opportunity.category,
        subcategory=opportunity.subcategory,
        demand_score=opportunity.demand_score,
        search_volume=opportunity.search_volume,
        trend_direction=opportunity.trend_direction,
        seasonality_data=opportunity.seasonality_data,
        competition_level=opportunity.competition_level.value,
        competitor_count=opportunity.competitor_count,
        top_competitors=opportunity.top_competitors,
        opportunity_score=opportunity.opportunity_score,
        profit_potential=opportunity.profit_potential,
        entry_barriers=opportunity.entry_barriers,
        recommendations=opportunity.recommendations,
        source=opportunity.source,
        source_url=str(opportunity.source_url) if opportunity.source_url else None,
        source_data=opportunity.source_data,
        last_analyzed_at=opportunity.last_analyzed_at.isoformat() if opportunity.last_analyzed_at else None,
        status=opportunity.status.value,
        created_at=opportunity.created_at.isoformat(),
        updated_at=opportunity.updated_at.isoformat(),
    )


@router.delete("/opportunities/{opportunity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_market_opportunity(
    opportunity_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a market opportunity."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(MarketOpportunity).where(
            MarketOpportunity.id == UUID(opportunity_id),
            MarketOpportunity.workspace_id == workspace_id
        )
    )
    opportunity = result.scalar_one_or_none()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market opportunity not found",
        )

    await db.delete(opportunity)
    await db.commit()