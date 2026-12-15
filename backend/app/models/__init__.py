"""Models package - Export all models."""

from app.models.base import Base, BaseModel, TimestampMixin, UUIDMixin, SoftDeleteMixin
from app.models.user import User, UserRole, UserStatus, Workspace, APIKey
from app.models.market import (
    MarketOpportunity,
    MarketOpportunityStatus,
    CompetitionLevel,
    AffiliateNetwork,
    AffiliateNetworkType,
    Product,
    ProductStatus,
    ProductEvaluation,
)
from app.models.payment import (
    Transaction,
    TransactionOrigin,
    TransactionStatus,
    PaymentProvider,
    WebhookEvent,
    WebhookEventStatus,
    Reconciliation,
    ReconciliationStatus,
)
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
from app.models.conversation import (
    Conversation,
    ConversationChannel,
    ConversationStatus,
    ConversationPriority,
    Message,
    MessageType,
    MessageDirection,
    MessageStatus,
    Chatbot,
    ChatbotStatus,
)
from app.models.agent import (
    Agent,
    AgentType,
    AgentStatus,
    AgentCapability,
    AgentTask,
    AgentTaskStatus,
    AgentCollaboration,
    CollaborationType,
)
from app.models.audit import AuditLog, AuditSeverity
from app.models.workflow import (
    Workflow,
    WorkflowStatus,
    WorkflowTriggerType,
    WorkflowNodeType,
    WorkflowExecution,
    WorkflowExecutionStatus,
)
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

__all__ = [
    # Base
    "Base",
    "BaseModel",
    "TimestampMixin",
    "UUIDMixin",
    "SoftDeleteMixin",
    # User
    "User",
    "UserRole",
    "UserStatus",
    "Workspace",
    "APIKey",
    # Market
    "MarketOpportunity",
    "MarketOpportunityStatus",
    "CompetitionLevel",
    "AffiliateNetwork",
    "AffiliateNetworkType",
    "Product",
    "ProductStatus",
    "ProductEvaluation",
    # Payment
    "Transaction",
    "TransactionOrigin",
    "TransactionStatus",
    "PaymentProvider",
    "WebhookEvent",
    "WebhookEventStatus",
    "Reconciliation",
    "ReconciliationStatus",
    # Sales
    "Lead",
    "LeadSource",
    "LeadStatus",
    "PipelineStage",
    "Contact",
    "Campaign",
    "CampaignStatus",
    "CampaignChannel",
    "LandingPage",
    "LandingPageStatus",
    # Conversation
    "Conversation",
    "ConversationChannel",
    "ConversationStatus",
    "ConversationPriority",
    "Message",
    "MessageType",
    "MessageDirection",
    "MessageStatus",
    "Chatbot",
    "ChatbotStatus",
    # Agent
    "Agent",
    "AgentType",
    "AgentStatus",
    "AgentCapability",
    "AgentTask",
    "AgentTaskStatus",
    "AgentCollaboration",
    "CollaborationType",
    # Audit
    "AuditLog",
    "AuditSeverity",
    # Workflow
    "Workflow",
    "WorkflowStatus",
    "WorkflowTriggerType",
    "WorkflowNodeType",
    "WorkflowExecution",
    "WorkflowExecutionStatus",
    # Analytics
    "AnalyticsSnapshot",
    "AnalyticsPeriod",
    "MetricType",
    "Report",
    "ReportStatus",
    "ReportFormat",
    "Funnel",
    "FunnelStep",
]