"""Endpoints de Inteligencia de Mercado (NEXUS-005 Fase A)."""

import enum
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user
from app.services.market_service import market_service


class ResearchCreate(BaseModel):
    title: str
    objective: str
    niche_category: str
    subcategory: Optional[str] = None
    source_type: str = "user"
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    source_data: dict = {}
    findings: dict = {}
    confidence_score: float = 0.0
    declared_search_volume: Optional[int] = None
    declared_demand_score: Optional[float] = None


class ResearchResponse(BaseModel):
    id: str
    title: str
    objective: str
    niche_category: str
    subcategory: Optional[str]
    source_type: str
    source_name: Optional[str]
    source_url: Optional[str]
    source_data: dict
    findings: dict
    confidence_score: float
    status: str
    declared_search_volume: Optional[int]
    declared_demand_score: Optional[float]
    created_at: str
    updated_at: Optional[str]
    completed_at: Optional[str]
    workspace_id: str
    created_by_id: str
    related_opportunity_id: Optional[str]

    class Config:
        from_attributes = True


class ResearchComplete(BaseModel):
    findings: Optional[dict] = None
    confidence_score: Optional[float] = None
    status: str = "completed"


class ResearchLinkOpportunity(BaseModel):
    opportunity_id: UUID


router = APIRouter()


def _to_response(r) -> ResearchResponse:
    return ResearchResponse(
        id=str(r.id),
        title=r.title,
        objective=r.objective,
        niche_category=r.niche_category,
        subcategory=r.subcategory,
        source_type=r.source_type.value,
        source_name=r.source_name,
        source_url=r.source_url,
        source_data=r.source_data,
        findings=r.findings,
        confidence_score=r.confidence_score,
        status=r.status.value,
        declared_search_volume=r.declared_search_volume,
        declared_demand_score=r.declared_demand_score,
        created_at=r.created_at.isoformat() if r.created_at else None,
        updated_at=r.updated_at.isoformat() if r.updated_at else None,
        completed_at=r.completed_at.isoformat() if r.completed_at else None,
        workspace_id=str(r.workspace_id),
        created_by_id=str(r.created_by_id),
        related_opportunity_id=str(r.related_opportunity_id) if r.related_opportunity_id else None,
    )


@router.post("/research", response_model=ResearchResponse, status_code=status.HTTP_201_CREATED)
async def create_research(
    data: ResearchCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    research = await market_service.create_research(
        db,
        title=data.title,
        objective=data.objective,
        niche_category=data.niche_category,
        source_type=data.source_type,
        created_by=current_user,
        workspace_id=current_user.workspaces[0].id,
        subcategory=data.subcategory,
        source_name=data.source_name,
        source_url=data.source_url,
        source_data=data.source_data,
        findings=data.findings,
        confidence_score=data.confidence_score,
        declared_search_volume=data.declared_search_volume,
        declared_demand_score=data.declared_demand_score,
    )
    return _to_response(research)


@router.get("/research", response_model=List[ResearchResponse])
async def list_research(
    status: Optional[str] = Query(None),
    niche_category: Optional[str] = Query(None),
    source_type: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        return []
    research_list = await market_service.list_research(
        db,
        workspace_id=current_user.workspaces[0].id,
        status=status,
        niche_category=niche_category,
        source_type=source_type,
        limit=limit,
    )
    return [_to_response(r) for r in research_list]


@router.get("/research/{research_id}", response_model=ResearchResponse)
async def get_research(
    research_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    research = await market_service.get_research(
        db, research_id, current_user.workspaces[0].id
    )
    if not research:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigación no encontrada")
    return _to_response(research)


@router.patch("/research/{research_id}", response_model=ResearchResponse)
async def complete_research(
    research_id: UUID,
    data: ResearchComplete,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    research = await market_service.complete_research(
        db,
        research_id,
        current_user.workspaces[0].id,
        findings=data.findings,
        confidence_score=data.confidence_score,
        status=data.status,
    )
    if not research:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigación no encontrada")
    return _to_response(research)


@router.post("/research/{research_id}/opportunity", response_model=ResearchResponse)
async def link_opportunity(
    research_id: UUID,
    data: ResearchLinkOpportunity,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not current_user.workspaces:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario sin espacio de trabajo")
    research = await market_service.link_opportunity(
        db, research_id, current_user.workspaces[0].id, data.opportunity_id
    )
    if not research:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigación u oportunidad no encontrada")
    return _to_response(research)
