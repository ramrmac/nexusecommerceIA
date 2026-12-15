"""Conversation and chat models."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, JSON, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.conversation import Conversation, Message, Chatbot


class ConversationChannel(str, enum.Enum):
    """Conversation channel."""

    WEB_CHAT = "web_chat"
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    SMS = "sms"
    INTERNAL = "internal"


class ConversationStatus(str, enum.Enum):
    """Conversation status."""

    OPEN = "open"
    PENDING = "pending"  # Waiting for agent
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    ESCALATED = "escalated"
    BOT_HANDLED = "bot_handled"


class ConversationPriority(str, enum.Enum):
    """Conversation priority."""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class Conversation(BaseModel):
    """Conversation/Thread model."""

    __tablename__ = "conversations"

    # Channel & Identity
    channel: Mapped[ConversationChannel] = mapped_column(default=ConversationChannel.WEB_CHAT, nullable=False, index=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # WhatsApp message ID, etc.
    thread_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # For threading

    # Participants
    contact_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("contacts.id"), nullable=True)
    lead_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("leads.id"), nullable=True)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Assigned agent

    # Status
    status: Mapped[ConversationStatus] = mapped_column(default=ConversationStatus.OPEN, nullable=False, index=True)
    priority: Mapped[ConversationPriority] = mapped_column(default=ConversationPriority.NORMAL, nullable=False)

    # Context
    subject: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Bot/Automation
    chatbot_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("chatbots.id"), nullable=True)
    is_bot_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    bot_handoff_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    handoff_reason: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Metrics
    message_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    agent_message_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bot_message_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    first_response_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    closed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    avg_response_time_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Satisfaction
    satisfaction_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 1-5
    satisfaction_feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Metadata
    meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    custom_fields: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    contact: Mapped[Optional["Contact"]] = relationship("Contact")
    lead: Mapped[Optional["Lead"]] = relationship("Lead")
    assigned_agent: Mapped[Optional["User"]] = relationship("User", foreign_keys=[user_id])
    chatbot: Mapped[Optional["Chatbot"]] = relationship("Chatbot")
    messages: Mapped[List["Message"]] = relationship("Message", back_populates="conversation", order_by="Message.created_at")


class MessageType(str, enum.Enum):
    """Message type."""

    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    AUDIO = "audio"
    VIDEO = "video"
    LOCATION = "location"
    CONTACT = "contact"
    TEMPLATE = "template"
    INTERACTIVE = "interactive"  # Buttons, lists, etc.
    SYSTEM = "system"
    BOT_RESPONSE = "bot_response"


class MessageDirection(str, enum.Enum):
    """Message direction."""

    INBOUND = "inbound"
    OUTBOUND = "outbound"


class MessageStatus(str, enum.Enum):
    """Message delivery status."""

    SENDING = "sending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    DELETED = "deleted"


class Message(BaseModel):
    """Message model."""

    __tablename__ = "messages"

    conversation_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False, index=True)

    # Content
    type: Mapped[MessageType] = mapped_column(default=MessageType.TEXT, nullable=False)
    direction: Mapped[MessageDirection] = mapped_column(default=MessageDirection.INBOUND, nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    media_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    media_mime_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    media_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Structured content (for interactive messages)
    structured_content: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Sender info
    sender_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), nullable=True)  # User, contact, or bot
    sender_type: Mapped[str] = mapped_column(String(50), nullable=False)  # user, contact, bot, system
    sender_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Status
    status: Mapped[MessageStatus] = mapped_column(default=MessageStatus.SENDING, nullable=False)
    external_message_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    sent_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # AI/Processing
    intent: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    intent_confidence: Mapped[Optional[float]] = mapped_column(nullable=True)
    entities: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    suggested_actions: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)
    is_ai_generated: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Relationships
    conversation: Mapped["Conversation"] = relationship("Conversation", back_populates="messages")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")


class ChatbotStatus(str, enum.Enum):
    """Chatbot status."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    TRAINING = "training"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class Chatbot(BaseModel):
    """Chatbot configuration."""

    __tablename__ = "chatbots"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Configuration
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    welcome_message: Mapped[str] = mapped_column(Text, default="¡Hola! ¿En qué puedo ayudarte?", nullable=False)
    fallback_message: Mapped[str] = mapped_column(Text, default="No entendí tu mensaje. ¿Podrías reformularlo?", nullable=False)
    handoff_message: Mapped[str] = mapped_column(Text, default="Te voy a transferir con un agente humano.", nullable=False)

    # Behavior
    max_context_messages: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    temperature: Mapped[float] = mapped_column(default=0.7, nullable=False)
    model: Mapped[str] = mapped_column(String(100), default="qwen3.5:9b", nullable=False)
    enable_rag: Mapped[bool] = mapped_column(default=True, nullable=False)
    rag_collection: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Handoff rules
    handoff_keywords: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    handoff_intents: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    max_bot_messages_before_handoff: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    business_hours_only: Mapped[bool] = mapped_column(default=False, nullable=False)
    business_hours: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Channels
    enabled_channels: Mapped[List[str]] = mapped_column(JSON, default=["web_chat"], nullable=False)
    whatsapp_phone_number_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Status
    status: Mapped[ChatbotStatus] = mapped_column(default=ChatbotStatus.INACTIVE, nullable=False)

    # Metrics
    total_conversations: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    resolved_by_bot: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    escalated_to_human: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    avg_satisfaction: Mapped[Optional[float]] = mapped_column(nullable=True)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    conversations: Mapped[List["Conversation"]] = relationship("Conversation", back_populates="chatbot")