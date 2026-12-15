"""Sales, CRM, and Campaign endpoints."""

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, EmailStr, HttpUrl
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.sales import (
    Lead,
    LeadSource,
    LeadStatus,
    PipelineStage,
    Contact,
    Campaign,
    CampaignStatus,
    CampaignChannel,
    LandingPage,
    LandingPageStatus,
)
from app.models.market import Product
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


# Lead Schemas
class LeadCreate(BaseModel):
    email: EmailStr
    phone: str | None = None
    full_name: str | None = None
    company: str | None = None
    position: str | None = None
    source: LeadSource = LeadSource.DIRECT
    source_detail: str | None = None
    utm_source: str | None = None
    utm_medium: str | None = None
    utm_campaign: str | None = None
    utm_content: str | None = None
    utm_term: str | None = None
    referrer_url: HttpUrl | None = None
    landing_page_url: HttpUrl | None = None
    tracking_id: str | None = None
    fingerprint: str | None = None
    ip_address: str | None = None
    interested_product_id: str | None = None
    interested_category: str | None = None
    consent_marketing: bool = False
    consent_communications: bool = False
    campaign_id: str | None = None
    landing_page_id: str | None = None


class LeadUpdate(BaseModel):
    full_name: str | None = None
    company: str | None = None
    position: str | None = None
    phone: str | None = None
    status: LeadStatus | None = None
    score: int | None = None
    pipeline_stage: PipelineStage | None = None
    estimated_value: float | None = None
    assigned_to: str | None = None
    notes: str | None = None
    tags: List[str] | None = None
    custom_fields: dict | None = None
    lost_reason: str | None = None


class LeadResponse(BaseModel):
    id: str
    email: str
    phone: str | None
    full_name: str | None
    company: str | None
    position: str | None
    source: str
    source_detail: str | None
    status: str
    score: int
    pipeline_stage: str
    estimated_value: float | None
    currency: str
    tracking_id: str | None
    assigned_to: str | None
    assigned_at: str | None
    first_contact_at: str | None
    last_activity_at: str | None
    converted_at: str | None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedLeads(BaseModel):
    items: List[LeadResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Lead Endpoints
@router.get("/leads", response_model=PaginatedLeads)
async def list_leads(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: LeadStatus | None = Query(None),
    source: LeadSource | None = Query(None),
    pipeline_stage: PipelineStage | None = Query(None),
    assigned_to: str | None = Query(None),
    search: str | None = Query(None),
):
    """List leads."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Lead).where(Lead.workspace_id == workspace_id)

    if status:
        query = query.where(Lead.status == status)
    if source:
        query = query.where(Lead.source == source)
    if pipeline_stage:
        query = query.where(Lead.pipeline_stage == pipeline_stage)
    if assigned_to:
        from uuid import UUID
        query = query.where(Lead.assigned_to == UUID(assigned_to))
    if search:
        query = query.where(
            or_(
                Lead.email.ilike(f"%{search}%"),
                Lead.full_name.ilike(f"%{search}%"),
                Lead.company.ilike(f"%{search}%"),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Lead.created_at.desc())
    result = await db.execute(query)
    leads = result.scalars().all()

    return PaginatedLeads(
        items=[
            LeadResponse(
                id=str(l.id),
                email=l.email,
                phone=l.phone,
                full_name=l.full_name,
                company=l.company,
                position=l.position,
                source=l.source.value,
                source_detail=l.source_detail,
                status=l.status.value,
                score=l.score,
                pipeline_stage=l.pipeline_stage.value,
                estimated_value=l.estimated_value,
                currency=l.currency,
                tracking_id=l.tracking_id,
                assigned_to=str(l.assigned_to) if l.assigned_to else None,
                assigned_at=l.assigned_at.isoformat() if l.assigned_at else None,
                first_contact_at=l.first_contact_at.isoformat() if l.first_contact_at else None,
                last_activity_at=l.last_activity_at.isoformat() if l.last_activity_at else None,
                converted_at=l.converted_at.isoformat() if l.converted_at else None,
                created_at=l.created_at.isoformat(),
                updated_at=l.updated_at.isoformat(),
            )
            for l in leads
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("/leads", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_data: LeadCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new lead."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    from uuid import UUID
    lead = Lead(
        **lead_data.model_dump(
            exclude={"campaign_id", "landing_page_id", "referrer_url", "landing_page_url", "interested_product_id"}
        ),
        campaign_id=UUID(lead_data.campaign_id) if lead_data.campaign_id else None,
        landing_page_id=UUID(lead_data.landing_page_id) if lead_data.landing_page_id else None,
        referrer_url=str(lead_data.referrer_url) if lead_data.referrer_url else None,
        landing_page_url=str(lead_data.landing_page_url) if lead_data.landing_page_url else None,
        interested_product_id=UUID(lead_data.interested_product_id) if lead_data.interested_product_id else None,
        workspace_id=workspace_id,
    )
    db.add(lead)
    await db.commit()
    await db.refresh(lead)

    return LeadResponse(
        id=str(lead.id),
        email=lead.email,
        phone=lead.phone,
        full_name=lead.full_name,
        company=lead.company,
        position=lead.position,
        source=lead.source.value,
        source_detail=lead.source_detail,
        status=lead.status.value,
        score=lead.score,
        pipeline_stage=lead.pipeline_stage.value,
        estimated_value=lead.estimated_value,
        currency=lead.currency,
        tracking_id=lead.tracking_id,
        assigned_to=str(lead.assigned_to) if lead.assigned_to else None,
        assigned_at=lead.assigned_at.isoformat() if lead.assigned_at else None,
        first_contact_at=lead.first_contact_at.isoformat() if lead.first_contact_at else None,
        last_activity_at=lead.last_activity_at.isoformat() if lead.last_activity_at else None,
        converted_at=lead.converted_at.isoformat() if lead.converted_at else None,
        created_at=lead.created_at.isoformat(),
        updated_at=lead.updated_at.isoformat(),
    )


@router.get("/leads/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific lead."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Lead).where(
            Lead.id == UUID(lead_id),
            Lead.workspace_id == workspace_id
        )
    )
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return LeadResponse(
        id=str(lead.id),
        email=lead.email,
        phone=lead.phone,
        full_name=lead.full_name,
        company=lead.company,
        position=lead.position,
        source=lead.source.value,
        source_detail=lead.source_detail,
        status=lead.status.value,
        score=lead.score,
        pipeline_stage=lead.pipeline_stage.value,
        estimated_value=lead.estimated_value,
        currency=lead.currency,
        tracking_id=lead.tracking_id,
        assigned_to=str(lead.assigned_to) if lead.assigned_to else None,
        assigned_at=lead.assigned_at.isoformat() if lead.assigned_at else None,
        first_contact_at=lead.first_contact_at.isoformat() if lead.first_contact_at else None,
        last_activity_at=lead.last_activity_at.isoformat() if lead.last_activity_at else None,
        converted_at=lead.converted_at.isoformat() if lead.converted_at else None,
        created_at=lead.created_at.isoformat(),
        updated_at=lead.updated_at.isoformat(),
    )


@router.patch("/leads/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: str,
    lead_data: LeadUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a lead."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Lead).where(
            Lead.id == UUID(lead_id),
            Lead.workspace_id == workspace_id
        )
    )
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    update_data = lead_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "assigned_to" and value:
            value = UUID(value)
        setattr(lead, field, value)

    await db.commit()
    await db.refresh(lead)

    return LeadResponse(
        id=str(lead.id),
        email=lead.email,
        phone=lead.phone,
        full_name=lead.full_name,
        company=lead.company,
        position=lead.position,
        source=lead.source.value,
        source_detail=lead.source_detail,
        status=lead.status.value,
        score=lead.score,
        pipeline_stage=lead.pipeline_stage.value,
        estimated_value=lead.estimated_value,
        currency=lead.currency,
        tracking_id=lead.tracking_id,
        assigned_to=str(lead.assigned_to) if lead.assigned_to else None,
        assigned_at=lead.assigned_at.isoformat() if lead.assigned_at else None,
        first_contact_at=lead.first_contact_at.isoformat() if lead.first_contact_at else None,
        last_activity_at=lead.last_activity_at.isoformat() if lead.last_activity_at else None,
        converted_at=lead.converted_at.isoformat() if lead.converted_at else None,
        created_at=lead.created_at.isoformat(),
        updated_at=lead.updated_at.isoformat(),
    )


@router.delete("/leads/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Soft delete a lead."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Lead).where(
            Lead.id == UUID(lead_id),
            Lead.workspace_id == workspace_id
        )
    )
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    lead.soft_delete()
    await db.commit()


# Contact Schemas
class ContactCreate(BaseModel):
    email: EmailStr
    phone: str | None = None
    whatsapp: str | None = None
    full_name: str
    avatar_url: HttpUrl | None = None
    company: str | None = None
    position: str | None = None
    industry: str | None = None
    company_size: str | None = None
    company_website: HttpUrl | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    postal_code: str | None = None
    linkedin_url: HttpUrl | None = None
    twitter_url: HttpUrl | None = None
    preferred_language: str = "es"
    timezone: str = "America/Mexico_City"
    communication_preferences: dict = {}
    lead_id: str | None = None


class ContactResponse(BaseModel):
    id: str
    email: str
    phone: str | None
    whatsapp: str | None
    full_name: str
    avatar_url: str | None
    company: str | None
    position: str | None
    industry: str | None
    lifecycle_stage: str
    lead_score: int
    owner_id: str | None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedContacts(BaseModel):
    items: List[ContactResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("/contacts", response_model=PaginatedContacts)
async def list_contacts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
):
    """List contacts."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Contact).where(Contact.workspace_id == workspace_id)

    if search:
        query = query.where(
            or_(
                Contact.email.ilike(f"%{search}%"),
                Contact.full_name.ilike(f"%{search}%"),
                Contact.company.ilike(f"%{search}%"),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Contact.created_at.desc())
    result = await db.execute(query)
    contacts = result.scalars().all()

    return PaginatedContacts(
        items=[
            ContactResponse(
                id=str(c.id),
                email=c.email,
                phone=c.phone,
                whatsapp=c.whatsapp,
                full_name=c.full_name,
                avatar_url=str(c.avatar_url) if c.avatar_url else None,
                company=c.company,
                position=c.position,
                industry=c.industry,
                lifecycle_stage=c.lifecycle_stage,
                lead_score=c.lead_score,
                owner_id=str(c.owner_id) if c.owner_id else None,
                created_at=c.created_at.isoformat(),
                updated_at=c.updated_at.isoformat(),
            )
            for c in contacts
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("/contacts", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(
    contact_data: ContactCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new contact."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    from uuid import UUID
    contact = Contact(
        **contact_data.model_dump(exclude={"lead_id", "avatar_url", "company_website", "linkedin_url", "twitter_url"}),
        avatar_url=str(contact_data.avatar_url) if contact_data.avatar_url else None,
        company_website=str(contact_data.company_website) if contact_data.company_website else None,
        linkedin_url=str(contact_data.linkedin_url) if contact_data.linkedin_url else None,
        twitter_url=str(contact_data.twitter_url) if contact_data.twitter_url else None,
        lead_id=UUID(contact_data.lead_id) if contact_data.lead_id else None,
        workspace_id=workspace_id,
    )
    db.add(contact)
    await db.commit()
    await db.refresh(contact)

    return ContactResponse(
        id=str(contact.id),
        email=contact.email,
        phone=contact.phone,
        whatsapp=contact.whatsapp,
        full_name=contact.full_name,
        avatar_url=str(contact.avatar_url) if contact.avatar_url else None,
        company=contact.company,
        position=contact.position,
        industry=contact.industry,
        lifecycle_stage=contact.lifecycle_stage,
        lead_score=contact.lead_score,
        owner_id=str(contact.owner_id) if contact.owner_id else None,
        created_at=contact.created_at.isoformat(),
        updated_at=contact.updated_at.isoformat(),
    )


# Campaign Schemas
class CampaignCreate(BaseModel):
    name: str
    description: str | None = None
    channel: CampaignChannel
    campaign_type: str = "promotional"
    starts_at: str | None = None
    ends_at: str | None = None
    timezone: str = "America/Mexico_City"
    budget: float | None = None
    currency: str = "MXN"
    target_audience: dict = {}
    target_products: List[str] = []
    subject: str | None = None
    preview_text: str | None = None
    content: str | None = None
    template_id: str | None = None
    tracking_domain: str | None = None
    utm_parameters: dict = {}


class CampaignResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    channel: str
    campaign_type: str
    status: str
    starts_at: str | None
    ends_at: str | None
    budget: float | None
    spent: float
    sent_count: int
    delivered_count: int
    opened_count: int
    clicked_count: int
    converted_count: int
    revenue: float
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedCampaigns(BaseModel):
    items: List[CampaignResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("/campaigns", response_model=PaginatedCampaigns)
async def list_campaigns(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: CampaignStatus | None = Query(None),
    channel: CampaignChannel | None = Query(None),
    search: str | None = Query(None),
):
    """List campaigns."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Campaign).where(Campaign.workspace_id == workspace_id)

    if status:
        query = query.where(Campaign.status == status)
    if channel:
        query = query.where(Campaign.channel == channel)
    if search:
        query = query.where(
            or_(
                Campaign.name.ilike(f"%{search}%"),
                Campaign.description.ilike(f"%{search}%"),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Campaign.created_at.desc())
    result = await db.execute(query)
    campaigns = result.scalars().all()

    return PaginatedCampaigns(
        items=[
            CampaignResponse(
                id=str(c.id),
                name=c.name,
                slug=c.slug,
                description=c.description,
                channel=c.channel.value,
                campaign_type=c.campaign_type,
                status=c.status.value,
                starts_at=c.starts_at.isoformat() if c.starts_at else None,
                ends_at=c.ends_at.isoformat() if c.ends_at else None,
                budget=c.budget,
                spent=c.spent,
                sent_count=c.sent_count,
                delivered_count=c.delivered_count,
                opened_count=c.opened_count,
                clicked_count=c.clicked_count,
                converted_count=c.converted_count,
                revenue=c.revenue,
                created_at=c.created_at.isoformat(),
                updated_at=c.updated_at.isoformat(),
            )
            for c in campaigns
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


# Landing Page Schemas
class LandingPageCreate(BaseModel):
    name: str
    title: str
    description: str | None = None
    html_content: str | None = None
    json_content: dict = {}
    css_custom: str | None = None
    js_custom: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    meta_keywords: List[str] = []
    og_image_url: HttpUrl | None = None
    tracking_code: str | None = None
    utm_parameters: dict = {}
    campaign_id: str | None = None
    product_id: str | None = None


class LandingPageResponse(BaseModel):
    id: str
    name: str
    slug: str
    title: str
    description: str | None
    status: str
    published_at: str | None
    published_url: str | None
    views: int
    unique_visitors: int
    conversions: int
    conversion_rate: float
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedLandingPages(BaseModel):
    items: List[LandingPageResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("/landing-pages", response_model=PaginatedLandingPages)
async def list_landing_pages(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: LandingPageStatus | None = Query(None),
    campaign_id: str | None = Query(None),
    search: str | None = Query(None),
):
    """List landing pages."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(LandingPage).where(LandingPage.workspace_id == workspace_id)

    if status:
        query = query.where(LandingPage.status == status)
    if campaign_id:
        from uuid import UUID
        query = query.where(LandingPage.campaign_id == UUID(campaign_id))
    if search:
        query = query.where(
            or_(
                LandingPage.name.ilike(f"%{search}%"),
                LandingPage.title.ilike(f"%{search}%"),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(LandingPage.created_at.desc())
    result = await db.execute(query)
    pages = result.scalars().all()

    return PaginatedLandingPages(
        items=[
            LandingPageResponse(
                id=str(p.id),
                name=p.name,
                slug=p.slug,
                title=p.title,
                description=p.description,
                status=p.status.value,
                published_at=p.published_at.isoformat() if p.published_at else None,
                published_url=p.published_url,
                views=p.views,
                unique_visitors=p.unique_visitors,
                conversions=p.conversions,
                conversion_rate=p.conversion_rate,
                created_at=p.created_at.isoformat(),
                updated_at=p.updated_at.isoformat(),
            )
            for p in pages
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("/landing-pages", response_model=LandingPageResponse, status_code=status.HTTP_201_CREATED)
async def create_landing_page(
    page_data: LandingPageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new landing page."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    from uuid import UUID
    import re
    slug = re.sub(r'[^a-z0-9]+', '-', page_data.name.lower()).strip('-')
    base_slug = slug
    counter = 1
    while True:
        result = await db.execute(
            select(LandingPage).where(
                LandingPage.slug == slug,
                LandingPage.workspace_id == workspace_id
            )
        )
        if not result.scalar_one_or_none():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    page = LandingPage(
        **page_data.model_dump(exclude={"campaign_id", "product_id", "og_image_url"}),
        slug=slug,
        og_image_url=str(page_data.og_image_url) if page_data.og_image_url else None,
        campaign_id=UUID(page_data.campaign_id) if page_data.campaign_id else None,
        product_id=UUID(page_data.product_id) if page_data.product_id else None,
        workspace_id=workspace_id,
    )
    db.add(page)
    await db.commit()
    await db.refresh(page)

    return LandingPageResponse(
        id=str(page.id),
        name=page.name,
        slug=page.slug,
        title=page.title,
        description=page.description,
        status=page.status.value,
        published_at=page.published_at.isoformat() if page.published_at else None,
        published_url=page.published_url,
        views=page.views,
        unique_visitors=page.unique_visitors,
        conversions=page.conversions,
        conversion_rate=page.conversion_rate,
        created_at=page.created_at.isoformat(),
        updated_at=page.updated_at.isoformat(),
    )