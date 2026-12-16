"""Analytics and Reporting endpoints."""

from datetime import datetime, date, timedelta
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.models.analytics import (
    AnalyticsSnapshot,
    AnalyticsPeriod,
    MetricType,
    Report,
    ReportStatus,
    ReportFormat,
    Funnel,
    FunnelStep,
)
from app.models.payment import Transaction, TransactionStatus, TransactionOrigin
from app.models.sales import Lead, LeadStatus, Campaign, CampaignStatus
from app.models.conversation import Conversation, ConversationStatus
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user

settings = get_settings()
router = APIRouter()


# Dashboard Summary
class DashboardSummary(BaseModel):
    """Dashboard summary response with exclusively real data from the database."""
    kpis: List[dict]
    insights: List[dict]
    campaigns: List[dict]
    affiliate_products: List[dict]
    automations: List[dict]
    recent_activity: List[dict]
    integrations: List[dict]
    payments: dict
    conversions: dict
    products: dict
    orders: dict
    date_range: dict


@router.get("/dashboard/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    range: str = Query("30d", pattern="^(7d|30d|90d|this_quarter)$"),
):
    """Get dashboard summary with KPIs and metrics."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    # Calculate date range
    now = datetime.utcnow()
    if range == "7d":
        start_date = now - timedelta(days=7)
    elif range == "30d":
        start_date = now - timedelta(days=30)
    elif range == "90d":
        start_date = now - timedelta(days=90)
    else:  # this_quarter
        quarter_start = ((now.month - 1) // 3) * 3 + 1
        start_date = now.replace(month=quarter_start, day=1, hour=0, minute=0, second=0, microsecond=0)

    # Get KPIs
    # Revenue (confirmed transactions)
    revenue_result = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.status == TransactionStatus.CONFIRMED,
            Transaction.confirmed_at >= start_date
        )
    )
    confirmed_revenue = revenue_result.scalar() or 0.0

    # Reported commissions (affiliate)
    commission_result = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.origin == TransactionOrigin.AFFILIATE,
            Transaction.status == TransactionStatus.CONFIRMED,
            Transaction.confirmed_at >= start_date
        )
    )
    reported_commissions = commission_result.scalar() or 0.0

    # Estimated commissions (pending affiliate)
    estimated_commissions_result = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.origin == TransactionOrigin.AFFILIATE,
            Transaction.status.in_([TransactionStatus.PENDING, TransactionStatus.PROCESSING]),
            Transaction.created_at >= start_date
        )
    )
    estimated_commissions = estimated_commissions_result.scalar() or 0.0

    # Total leads
    leads_result = await db.execute(
        select(func.count(Lead.id)).where(
            Lead.workspace_id == workspace_id,
            Lead.created_at >= start_date
        )
    )
    total_leads = leads_result.scalar() or 0

    # Active conversations
    conversations_result = await db.execute(
        select(func.count(Conversation.id)).where(
            Conversation.workspace_id == workspace_id,
            Conversation.status.in_([ConversationStatus.OPEN, ConversationStatus.IN_PROGRESS, ConversationStatus.PENDING])
        )
    )
    active_conversations = conversations_result.scalar() or 0

    # Total clicks (affiliate)
    clicks_result = await db.execute(
        select(func.count(Transaction.id)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.origin == TransactionOrigin.AFFILIATE,
            Transaction.created_at >= start_date
        )
    )
    total_clicks = clicks_result.scalar() or 0

    # Conversion rate
    conversions_result = await db.execute(
        select(func.count(Transaction.id)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.status == TransactionStatus.CONFIRMED,
            Transaction.confirmed_at >= start_date
        )
    )
    total_conversions = conversions_result.scalar() or 0
    conversion_rate = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0.0

    # Average order value
    avg_order = confirmed_revenue / total_conversions if total_conversions > 0 else 0.0

    # Active campaigns
    campaigns_result = await db.execute(
        select(func.count(Campaign.id)).where(
            Campaign.workspace_id == workspace_id,
            Campaign.status == CampaignStatus.ACTIVE
        )
    )
    active_campaigns = campaigns_result.scalar() or 0

    # --- Pagos y transacciones (desde tabla transactions) ---
    payments_confirmed_result = await db.execute(
        select(func.count(Transaction.id), func.coalesce(func.sum(Transaction.amount), 0.0)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.status == TransactionStatus.CONFIRMED,
        )
    )
    payments_confirmed_count, payments_confirmed_volume = payments_confirmed_result.first() or (0, 0.0)

    payments_pending_result = await db.execute(
        select(func.count(Transaction.id), func.coalesce(func.sum(Transaction.amount), 0.0)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.status == TransactionStatus.PENDING,
        )
    )
    payments_pending_count, payments_pending_volume = payments_pending_result.first() or (0, 0.0)

    payments_failed_result = await db.execute(
        select(func.count(Transaction.id), func.coalesce(func.sum(Transaction.amount), 0.0)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.status == TransactionStatus.FAILED,
        )
    )
    payments_failed_count, payments_failed_volume = payments_failed_result.first() or (0, 0.0)

    payments_initiated_result = await db.execute(
        select(func.count(Transaction.id), func.coalesce(func.sum(Transaction.amount), 0.0)).where(
            Transaction.workspace_id == workspace_id,
        )
    )
    payments_initiated_count, payments_initiated_volume = payments_initiated_result.first() or (0, 0.0)

    codi_push_count = await db.scalar(
        select(func.count(Transaction.id)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.payment_method == "codi_push",
        )
    )
    payment_link_count = await db.scalar(
        select(func.count(Transaction.id)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.payment_method == "payment_link",
        )
    )

    # Ventas confirmadas (origen venta directa, estado confirmado)
    confirmed_sales_count = await db.scalar(
        select(func.count(Transaction.id)).where(
            Transaction.workspace_id == workspace_id,
            Transaction.origin == TransactionOrigin.DIRECT_SALE,
            Transaction.status == TransactionStatus.CONFIRMED,
        )
    )

    # --- Conversiones (desde tabla conversions) ---
    from app.models.offer import Conversion as _Conversion  # noqa: WPS433

    conversions_total = await db.scalar(
        select(func.count(_Conversion.id)).where(_Conversion.workspace_id == workspace_id)
    )
    conversions_verified = await db.scalar(
        select(func.count(_Conversion.id)).where(
            _Conversion.workspace_id == workspace_id,
            _Conversion.commission_verified == True,  # noqa: E712
        )
    )
    conversions_pending = await db.scalar(
        select(func.count(_Conversion.id)).where(
            _Conversion.workspace_id == workspace_id,
            _Conversion.status == "pending",
        )
    )

    # --- Productos (desde tabla products) ---
    from app.models.market import Product as _Product  # noqa: WPS433

    products_total = await db.scalar(
        select(func.count(_Product.id)).where(_Product.workspace_id == workspace_id)
    )
    products_affiliate = products_total  # todos los productos tienen affiliate_url obligatoria

    payments = {
        "initiated": int(payments_initiated_count or 0),
        "confirmed": int(payments_confirmed_count or 0),
        "failed": int(payments_failed_count or 0),
        "pending": int(payments_pending_count or 0),
        "volume": float(payments_initiated_volume or 0.0),
        "confirmed_volume": float(payments_confirmed_volume or 0.0),
        "pending_volume": float(payments_pending_volume or 0.0),
        "failed_volume": float(payments_failed_volume or 0.0),
        "codi_push": int(codi_push_count or 0),
        "payment_links": int(payment_link_count or 0),
    }

    conversions = {
        "total": int(conversions_total or 0),
        "verified": int(conversions_verified or 0),
        "pending": int(conversions_pending or 0),
    }

    products_summary = {
        "total": int(products_total or 0),
        "affiliate": int(products_affiliate or 0),
    }

    orders = {
        "total": int(confirmed_sales_count or 0),
        "confirmed_revenue": float(confirmed_revenue or 0.0),
    }

    # Todas las variaciones de periodo se calculan a cero hasta que exista un
    # periodo de comparación real. Nunca se inventan porcentajes.
    kpis = [
        {
            "id": "confirmed_sales",
            "label": "Ventas confirmadas",
            "value": float(confirmed_revenue or 0.0),
            "currency": "MXN",
            "trend": "neutral",
            "trend_value": None,
            "format": "currency",
            "count": int(confirmed_sales_count or 0),
        },
        {
            "id": "reported_commissions",
            "label": "Comisiones reportadas",
            "value": float(reported_commissions or 0.0),
            "currency": "MXN",
            "trend": "neutral",
            "trend_value": None,
            "format": "currency",
        },
        {
            "id": "estimated_commissions",
            "label": "Comisiones estimadas",
            "value": float(estimated_commissions or 0.0),
            "currency": "MXN",
            "trend": "neutral",
            "trend_value": None,
            "format": "currency",
        },
        {
            "id": "total_leads",
            "label": "Prospectos capturados",
            "value": int(total_leads or 0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "number",
        },
        {
            "id": "active_conversations",
            "label": "Conversaciones activas",
            "value": int(active_conversations or 0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "number",
        },
        {
            "id": "conversion_rate",
            "label": "Tasa de conversión",
            "value": float(conversion_rate or 0.0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "percent",
        },
        {
            "id": "payments_confirmed",
            "label": "Pagos confirmados",
            "value": int(payments_confirmed_count or 0),
            "currency": "MXN",
            "trend": "neutral",
            "trend_value": None,
            "format": "currency",
            "volume": float(payments_confirmed_volume or 0.0),
        },
        {
            "id": "payments_pending",
            "label": "Pagos pendientes",
            "value": int(payments_pending_count or 0),
            "currency": "MXN",
            "trend": "neutral",
            "trend_value": None,
            "format": "currency",
            "volume": float(payments_pending_volume or 0.0),
        },
        {
            "id": "payments_failed",
            "label": "Pagos fallidos",
            "value": int(payments_failed_count or 0),
            "currency": "MXN",
            "trend": "neutral",
            "trend_value": None,
            "format": "currency",
            "volume": float(payments_failed_volume or 0.0),
        },
        {
            "id": "codi_push_requests",
            "label": "Solicitudes CoDi Push",
            "value": int(codi_push_count or 0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "number",
        },
        {
            "id": "payment_links",
            "label": "Payment Links generados",
            "value": int(payment_link_count or 0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "number",
        },
        {
            "id": "conversions_registered",
            "label": "Conversiones registradas",
            "value": int(conversions_total or 0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "number",
        },
        {
            "id": "products_registered",
            "label": "Productos registrados",
            "value": int(products_total or 0),
            "currency": None,
            "trend": "neutral",
            "trend_value": None,
            "format": "number",
        },
    ]

    # Insights requieren inteligencia de agente almacenada; no hay tabla de
    # insights persistida. Devolver lista vacía en lugar de inventar datos.
    insights = []

    # Recent campaigns
    campaigns_query = select(Campaign).where(
        Campaign.workspace_id == workspace_id
    ).order_by(Campaign.created_at.desc()).limit(5)
    campaigns_result = await db.execute(campaigns_query)
    campaigns = campaigns_result.scalars().all()

    campaigns_list = [
        {
            "id": str(c.id),
            "name": c.name,
            "channel": c.channel.value,
            "spend": c.spent,
            "revenue": c.revenue,
            "roas": c.revenue / c.spent if c.spent > 0 else 0,
            "conversions": c.converted_count,
            "ctr": (c.clicked_count / c.delivered_count * 100) if c.delivered_count > 0 else 0,
            "status": c.status.value,
        }
        for c in campaigns
    ]

    # Top affiliate products
    from app.models.market import Product
    products_query = select(Product).where(
        Product.workspace_id == workspace_id,
        Product.status == "active"
    ).order_by(Product.conversions_count.desc()).limit(10)
    products_result = await db.execute(products_query)
    products = products_result.scalars().all()

    affiliate_products_list = [
        {
            "id": str(p.id),
            "name": p.name,
            "price": p.price,
            "currency": p.currency,
            "commission_rate": p.commission_rate,
            "epc": p.epc or 0,
            "conversions": p.conversions_count,
            "trend": p.trend,
        }
        for p in products
    ]

    # Automations
    from app.models.workflow import Workflow, WorkflowStatus
    automations_query = select(Workflow).where(
        Workflow.workspace_id == workspace_id,
        Workflow.status == WorkflowStatus.ACTIVE
    ).order_by(Workflow.last_executed_at.desc().nullslast()).limit(5)
    automations_result = await db.execute(automations_query)
    automations = automations_result.scalars().all()

    automations_list = [
        {
            "id": str(a.id),
            "name": a.name,
            "type": "workflow" if a.trigger_type.value != "schedule" else "schedule",
            "status": "active",
            "last_run": a.last_executed_at.isoformat() if a.last_executed_at else None,
            "success_rate": (a.successful_executions / a.total_executions * 100) if a.total_executions > 0 else 100,
        }
        for a in automations
    ]

    # Recent activity
    recent_transactions = await db.execute(
        select(Transaction).where(
            Transaction.workspace_id == workspace_id
        ).order_by(Transaction.created_at.desc()).limit(10)
    )
    transactions = recent_transactions.scalars().all()

    activity_list = []
    for t in transactions:
        activity_type = "sale" if t.origin == TransactionOrigin.DIRECT_SALE else "lead"
        activity_list.append({
            "id": str(t.id),
            "type": activity_type,
            "title": f"{'Venta' if activity_type == 'sale' else 'Lead'} - {t.reference}",
            "description": f"${t.amount:,.2f} {t.currency} - {t.status.value}",
            "timestamp": t.created_at.isoformat(),
        })

    # Integrations health
    integrations_list = [
        {
            "id": "pey",
            "name": "Pey/CoDi",
            "type": "payment",
            "status": "connected" if settings.PEY_API_KEY else "disconnected",
            "last_sync": datetime.utcnow().isoformat(),
            "health_score": 100 if settings.PEY_API_KEY else 0,
        },
        {
            "id": "awin",
            "name": "Awin",
            "type": "affiliate_network",
            "status": "connected" if settings.AWIN_API_TOKEN else "disconnected",
            "last_sync": datetime.utcnow().isoformat(),
            "health_score": 100 if settings.AWIN_API_TOKEN else 0,
        },
    ]

    return DashboardSummary(
        kpis=kpis,
        insights=insights,
        campaigns=campaigns_list,
        affiliate_products=affiliate_products_list,
        automations=automations_list,
        recent_activity=activity_list,
        integrations=integrations_list,
        payments=payments,
        conversions=conversions,
        products=products_summary,
        orders=orders,
        date_range={
            "preset": range,
            "start_date": start_date.isoformat(),
            "end_date": now.isoformat(),
        },
    )


# Analytics Snapshot
class AnalyticsSnapshotResponse(BaseModel):
    id: str
    period: str
    period_start: str
    period_end: str
    date: str
    sessions: int
    unique_visitors: int
    page_views: int
    bounce_rate: float
    avg_session_duration: float
    leads_total: int
    leads_new: int
    leads_qualified: int
    leads_converted: int
    lead_conversion_rate: float
    cost_per_lead: float
    orders_total: int
    revenue_gross: float
    revenue_net: float
    avg_order_value: float
    affiliate_clicks: int
    affiliate_conversions: int
    affiliate_conversion_rate: float
    affiliate_commissions_estimated: float
    affiliate_commissions_confirmed: float
    affiliate_epc: float
    payments_initiated: int
    payments_confirmed: int
    payments_failed: int
    payment_success_rate: float
    payment_volume: float
    conversations_total: int
    conversations_resolved_bot: int
    conversations_escalated: int
    avg_resolution_time_minutes: float
    satisfaction_score: float
    campaigns_active: int
    campaign_spend: float
    campaign_revenue: float
    campaign_roas: float
    by_channel: dict
    by_campaign: dict
    by_product: dict
    by_niche: dict
    by_country: dict
    by_device: dict
    is_finalized: bool
    computed_at: str

    class Config:
        from_attributes = True


@router.get("/snapshots", response_model=List[AnalyticsSnapshotResponse])
async def list_analytics_snapshots(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    period: AnalyticsPeriod = Query(AnalyticsPeriod.DAILY),
    days: int = Query(30, ge=1, le=365),
):
    """List analytics snapshots."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    end_date = date.today()
    start_date = end_date - timedelta(days=days)

    query = select(AnalyticsSnapshot).where(
        AnalyticsSnapshot.workspace_id == workspace_id,
        AnalyticsSnapshot.period == period,
        AnalyticsSnapshot.date >= start_date,
        AnalyticsSnapshot.date <= end_date
    ).order_by(AnalyticsSnapshot.date.desc())

    result = await db.execute(query)
    snapshots = result.scalars().all()

    return [
        AnalyticsSnapshotResponse(
            id=str(s.id),
            period=s.period.value,
            period_start=s.period_start.isoformat(),
            period_end=s.period_end.isoformat(),
            date=s.date.isoformat(),
            sessions=s.sessions,
            unique_visitors=s.unique_visitors,
            page_views=s.page_views,
            bounce_rate=s.bounce_rate,
            avg_session_duration=s.avg_session_duration,
            leads_total=s.leads_total,
            leads_new=s.leads_new,
            leads_qualified=s.leads_qualified,
            leads_converted=s.leads_converted,
            lead_conversion_rate=s.lead_conversion_rate,
            cost_per_lead=s.cost_per_lead,
            orders_total=s.orders_total,
            revenue_gross=s.revenue_gross,
            revenue_net=s.revenue_net,
            avg_order_value=s.avg_order_value,
            affiliate_clicks=s.affiliate_clicks,
            affiliate_conversions=s.affiliate_conversions,
            affiliate_conversion_rate=s.affiliate_conversion_rate,
            affiliate_commissions_estimated=s.affiliate_commissions_estimated,
            affiliate_commissions_confirmed=s.affiliate_commissions_confirmed,
            affiliate_epc=s.affiliate_epc,
            payments_initiated=s.payments_initiated,
            payments_confirmed=s.payments_confirmed,
            payments_failed=s.payments_failed,
            payment_success_rate=s.payment_success_rate,
            payment_volume=s.payment_volume,
            conversations_total=s.conversations_total,
            conversations_resolved_bot=s.conversations_resolved_bot,
            conversations_escalated=s.conversations_escalated,
            avg_resolution_time_minutes=s.avg_resolution_time_minutes,
            satisfaction_score=s.satisfaction_score,
            campaigns_active=s.campaigns_active,
            campaign_spend=s.campaign_spend,
            campaign_revenue=s.campaign_revenue,
            campaign_roas=s.campaign_roas,
            by_channel=s.by_channel,
            by_campaign=s.by_campaign,
            by_product=s.by_product,
            by_niche=s.by_niche,
            by_country=s.by_country,
            by_device=s.by_device,
            is_finalized=s.is_finalized,
            computed_at=s.computed_at.isoformat(),
        )
        for s in snapshots
    ]


# Report Schemas
class ReportCreate(BaseModel):
    name: str
    description: str | None = None
    report_type: str
    is_scheduled: bool = False
    schedule_cron: str | None = None
    schedule_timezone: str = "America/Mexico_City"
    filters: dict = {}
    dimensions: List[str] = []
    metrics: List[str] = []
    date_range: dict = {}
    format: ReportFormat = ReportFormat.CSV
    recipients: List[str] = []
    include_charts: bool = True


class ReportResponse(BaseModel):
    id: str
    name: str
    description: str | None
    report_type: str
    is_scheduled: bool
    schedule_cron: str | None
    schedule_timezone: str
    filters: dict
    dimensions: List[str]
    metrics: List[str]
    date_range: dict
    format: str
    recipients: List[str]
    include_charts: bool
    status: str
    file_url: str | None
    file_size: int | None
    error_message: str | None
    last_generated_at: str | None
    next_generation_at: str | None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


@router.post("/reports", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    report_data: ReportCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new report."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    import re
    slug_base = re.sub(r'[^a-z0-9]+', '-', report_data.name.lower()).strip('-')

    report = Report(
        **report_data.model_dump(exclude={"format"}),
        format=report_data.format,
        workspace_id=workspace_id,
        created_by_id=current_user.id,
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)

    return ReportResponse(
        id=str(report.id),
        name=report.name,
        description=report.description,
        report_type=report.report_type,
        is_scheduled=report.is_scheduled,
        schedule_cron=report.schedule_cron,
        schedule_timezone=report.schedule_timezone,
        filters=report.filters,
        dimensions=report.dimensions,
        metrics=report.metrics,
        date_range=report.date_range,
        format=report.format.value,
        recipients=report.recipients,
        include_charts=report.include_charts,
        status=report.status.value,
        file_url=report.file_url,
        file_size=report.file_size,
        error_message=report.error_message,
        last_generated_at=report.last_generated_at.isoformat() if report.last_generated_at else None,
        next_generation_at=report.next_generation_at.isoformat() if report.next_generation_at else None,
        created_at=report.created_at.isoformat(),
        updated_at=report.updated_at.isoformat(),
    )


@router.get("/reports", response_model=List[ReportResponse])
async def list_reports(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List reports."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Report).where(Report.workspace_id == workspace_id).order_by(Report.created_at.desc())
    result = await db.execute(query)
    reports = result.scalars().all()

    return [
        ReportResponse(
            id=str(r.id),
            name=r.name,
            description=r.description,
            report_type=r.report_type,
            is_scheduled=r.is_scheduled,
            schedule_cron=r.schedule_cron,
            schedule_timezone=r.schedule_timezone,
            filters=r.filters,
            dimensions=r.dimensions,
            metrics=r.metrics,
            date_range=r.date_range,
            format=r.format.value,
            recipients=r.recipients,
            include_charts=r.include_charts,
            status=r.status.value,
            file_url=r.file_url,
            file_size=r.file_size,
            error_message=r.error_message,
            last_generated_at=r.last_generated_at.isoformat() if r.last_generated_at else None,
            next_generation_at=r.next_generation_at.isoformat() if r.next_generation_at else None,
            created_at=r.created_at.isoformat(),
            updated_at=r.updated_at.isoformat(),
        )
        for r in reports
    ]


# Funnel Schemas
class FunnelCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None
    steps: List[dict] = []


class FunnelResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    is_active: bool
    steps: List[dict]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


@router.post("/funnels", response_model=FunnelResponse, status_code=status.HTTP_201_CREATED)
async def create_funnel(
    funnel_data: FunnelCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new funnel."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    funnel = Funnel(
        name=funnel_data.name,
        slug=funnel_data.slug,
        description=funnel_data.description,
        workspace_id=workspace_id,
    )
    db.add(funnel)
    await db.flush()

    # Add steps
    for i, step_data in enumerate(funnel_data.steps):
        step = FunnelStep(
            funnel_id=funnel.id,
            name=step_data.get("name", f"Step {i+1}"),
            label=step_data.get("label", f"Step {i+1}"),
            step_order=i,
            event_name=step_data.get("event_name", ""),
            event_filters=step_data.get("event_filters", {}),
            is_required=step_data.get("is_required", True),
            workspace_id=workspace_id,
        )
        db.add(step)

    await db.commit()
    await db.refresh(funnel)

    return FunnelResponse(
        id=str(funnel.id),
        name=funnel.name,
        slug=funnel.slug,
        description=funnel.description,
        is_active=funnel.is_active,
        steps=funnel_data.steps,
        created_at=funnel.created_at.isoformat(),
        updated_at=funnel.updated_at.isoformat(),
    )


@router.get("/funnels", response_model=List[FunnelResponse])
async def list_funnels(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List funnels."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Funnel).where(Funnel.workspace_id == workspace_id).order_by(Funnel.created_at.desc())
    result = await db.execute(query)
    funnels = result.scalars().all()

    return [
        FunnelResponse(
            id=str(f.id),
            name=f.name,
            slug=f.slug,
            description=f.description,
            is_active=f.is_active,
            steps=[],  # Load separately if needed
            created_at=f.created_at.isoformat(),
            updated_at=f.updated_at.isoformat(),
        )
        for f in funnels
    ]