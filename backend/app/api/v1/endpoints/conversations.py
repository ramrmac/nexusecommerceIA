"""Conversations and Chat endpoints."""

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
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
from app.models.sales import Lead, Contact
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


# Conversation Schemas
class ConversationCreate(BaseModel):
    channel: ConversationChannel = ConversationChannel.WEB_CHAT
    external_id: str | None = None
    thread_id: str | None = None
    contact_id: str | None = None
    lead_id: str | None = None
    subject: str | None = None
    priority: ConversationPriority = ConversationPriority.NORMAL
    chatbot_id: str | None = None


class ConversationUpdate(BaseModel):
    status: ConversationStatus | None = None
    priority: ConversationPriority | None = None
    subject: str | None = None
    summary: str | None = None
    tags: List[str] | None = None
    assigned_agent_id: str | None = None
    chatbot_id: str | None = None


class ConversationResponse(BaseModel):
    id: str
    channel: str
    external_id: str | None
    thread_id: str | None
    contact_id: str | None
    lead_id: str | None
    status: str
    priority: str
    subject: str | None
    summary: str | None
    tags: List[str]
    message_count: int
    assigned_agent_id: str | None
    chatbot_id: str | None
    is_bot_active: bool
    first_response_at: str | None
    resolved_at: str | None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedConversations(BaseModel):
    items: List[ConversationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Message Schemas
class MessageCreate(BaseModel):
    type: MessageType = MessageType.TEXT
    content: str | None = None
    media_url: str | None = None
    media_mime_type: str | None = None
    structured_content: dict | None = None


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    type: str
    direction: str
    content: str | None
    media_url: str | None
    media_mime_type: str | None
    structured_content: dict | None
    sender_type: str
    sender_name: str | None
    status: str
    intent: str | None
    intent_confidence: float | None
    is_ai_generated: bool
    sent_at: str | None
    delivered_at: str | None
    read_at: str | None
    created_at: str

    class Config:
        from_attributes = True


class PaginatedMessages(BaseModel):
    items: List[MessageResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Chatbot Schemas
class ChatbotCreate(BaseModel):
    name: str
    description: str | None = None
    system_prompt: str
    welcome_message: str = "¡Hola! ¿En qué puedo ayudarte?"
    fallback_message: str = "No entendí tu mensaje. ¿Podrías reformularlo?"
    handoff_message: str = "Te voy a transferir con un agente humano."
    max_context_messages: int = 10
    temperature: float = 0.7
    model: str = "qwen3.5:9b"
    enable_rag: bool = True
    rag_collection: str | None = None
    handoff_keywords: List[str] = []
    handoff_intents: List[str] = []
    max_bot_messages_before_handoff: int = 5
    business_hours_only: bool = False
    business_hours: dict = {}
    enabled_channels: List[str] = ["web_chat"]


class ChatbotResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    welcome_message: str
    fallback_message: str
    handoff_message: str
    max_context_messages: int
    temperature: float
    model: str
    enable_rag: bool
    rag_collection: str | None
    handoff_keywords: List[str]
    handoff_intents: List[str]
    max_bot_messages_before_handoff: int
    business_hours_only: bool
    business_hours: dict
    enabled_channels: List[str]
    whatsapp_phone_number_id: str | None
    status: str
    total_conversations: int
    resolved_by_bot: int
    escalated_to_human: int
    avg_satisfaction: float | None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedChatbots(BaseModel):
    items: List[ChatbotResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Conversation Endpoints
@router.get("", response_model=PaginatedConversations)
async def list_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: ConversationStatus | None = Query(None),
    channel: ConversationChannel | None = Query(None),
    priority: ConversationPriority | None = Query(None),
    assigned_to_me: bool = Query(False),
    search: str | None = Query(None),
):
    """List conversations."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Conversation).where(Conversation.workspace_id == workspace_id)

    if status:
        query = query.where(Conversation.status == status)
    if channel:
        query = query.where(Conversation.channel == channel)
    if priority:
        query = query.where(Conversation.priority == priority)
    if assigned_to_me:
        query = query.where(Conversation.user_id == current_user.id)
    if search:
        query = query.where(Conversation.subject.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Conversation.created_at.desc())
    result = await db.execute(query)
    conversations = result.scalars().all()

    return PaginatedConversations(
        items=[
            ConversationResponse(
                id=str(c.id),
                channel=c.channel.value,
                external_id=c.external_id,
                thread_id=c.thread_id,
                contact_id=str(c.contact_id) if c.contact_id else None,
                lead_id=str(c.lead_id) if c.lead_id else None,
                status=c.status.value,
                priority=c.priority.value,
                subject=c.subject,
                summary=c.summary,
                tags=c.tags,
                message_count=c.message_count,
                assigned_agent_id=str(c.user_id) if c.user_id else None,
                chatbot_id=str(c.chatbot_id) if c.chatbot_id else None,
                is_bot_active=c.is_bot_active,
                first_response_at=c.first_response_at.isoformat() if c.first_response_at else None,
                resolved_at=c.resolved_at.isoformat() if c.resolved_at else None,
                created_at=c.created_at.isoformat(),
                updated_at=c.updated_at.isoformat(),
            )
            for c in conversations
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conversation_data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new conversation."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    from uuid import UUID
    conversation = Conversation(
        **conversation_data.model_dump(exclude={"contact_id", "lead_id", "chatbot_id"}),
        contact_id=UUID(conversation_data.contact_id) if conversation_data.contact_id else None,
        lead_id=UUID(conversation_data.lead_id) if conversation_data.lead_id else None,
        chatbot_id=UUID(conversation_data.chatbot_id) if conversation_data.chatbot_id else None,
        workspace_id=workspace_id,
    )
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)

    return ConversationResponse(
        id=str(conversation.id),
        channel=conversation.channel.value,
        external_id=conversation.external_id,
        thread_id=conversation.thread_id,
        contact_id=str(conversation.contact_id) if conversation.contact_id else None,
        lead_id=str(conversation.lead_id) if conversation.lead_id else None,
        status=conversation.status.value,
        priority=conversation.priority.value,
        subject=conversation.subject,
        summary=conversation.summary,
        tags=conversation.tags,
        message_count=conversation.message_count,
        assigned_agent_id=str(conversation.user_id) if conversation.user_id else None,
        chatbot_id=str(conversation.chatbot_id) if conversation.chatbot_id else None,
        is_bot_active=conversation.is_bot_active,
        first_response_at=conversation.first_response_at.isoformat() if conversation.first_response_at else None,
        resolved_at=conversation.resolved_at.isoformat() if conversation.resolved_at else None,
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat(),
    )


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific conversation."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == UUID(conversation_id),
            Conversation.workspace_id == workspace_id
        )
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    return ConversationResponse(
        id=str(conversation.id),
        channel=conversation.channel.value,
        external_id=conversation.external_id,
        thread_id=conversation.thread_id,
        contact_id=str(conversation.contact_id) if conversation.contact_id else None,
        lead_id=str(conversation.lead_id) if conversation.lead_id else None,
        status=conversation.status.value,
        priority=conversation.priority.value,
        subject=conversation.subject,
        summary=conversation.summary,
        tags=conversation.tags,
        message_count=conversation.message_count,
        assigned_agent_id=str(conversation.user_id) if conversation.user_id else None,
        chatbot_id=str(conversation.chatbot_id) if conversation.chatbot_id else None,
        is_bot_active=conversation.is_bot_active,
        first_response_at=conversation.first_response_at.isoformat() if conversation.first_response_at else None,
        resolved_at=conversation.resolved_at.isoformat() if conversation.resolved_at else None,
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat(),
    )


@router.get("/{conversation_id}/messages", response_model=PaginatedMessages)
async def list_conversation_messages(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
):
    """List messages in a conversation."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    # Verify conversation exists and belongs to workspace
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == UUID(conversation_id),
            Conversation.workspace_id == workspace_id
        )
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    query = select(Message).where(Message.conversation_id == UUID(conversation_id))
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Message.created_at.asc())
    result = await db.execute(query)
    messages = result.scalars().all()

    return PaginatedMessages(
        items=[
            MessageResponse(
                id=str(m.id),
                conversation_id=str(m.conversation_id),
                type=m.type.value,
                direction=m.direction.value,
                content=m.content,
                media_url=m.media_url,
                media_mime_type=m.media_mime_type,
                structured_content=m.structured_content,
                sender_type=m.sender_type,
                sender_name=m.sender_name,
                status=m.status.value,
                intent=m.intent,
                intent_confidence=m.intent_confidence,
                is_ai_generated=m.is_ai_generated,
                sent_at=m.sent_at.isoformat() if m.sent_at else None,
                delivered_at=m.delivered_at.isoformat() if m.delivered_at else None,
                read_at=m.read_at.isoformat() if m.read_at else None,
                created_at=m.created_at.isoformat(),
            )
            for m in messages
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("/{conversation_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    conversation_id: str,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message in a conversation."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    # Verify conversation
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == UUID(conversation_id),
            Conversation.workspace_id == workspace_id
        )
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    message = Message(
        conversation_id=UUID(conversation_id),
        **message_data.model_dump(),
        direction=MessageDirection.OUTBOUND,
        sender_type="user",
        sender_name=current_user.full_name,
        sender_id=current_user.id,
        status=MessageStatus.SENDING,
        workspace_id=workspace_id,
    )
    db.add(message)

    # Update conversation
    conversation.message_count += 1
    conversation.agent_message_count += 1
    conversation.last_activity_at = datetime.utcnow()

    await db.commit()
    await db.refresh(message)

    return MessageResponse(
        id=str(message.id),
        conversation_id=str(message.conversation_id),
        type=message.type.value,
        direction=message.direction.value,
        content=message.content,
        media_url=message.media_url,
        media_mime_type=message.media_mime_type,
        structured_content=message.structured_content,
        sender_type=message.sender_type,
        sender_name=message.sender_name,
        status=message.status.value,
        intent=message.intent,
        intent_confidence=message.intent_confidence,
        is_ai_generated=message.is_ai_generated,
        sent_at=message.sent_at.isoformat() if message.sent_at else None,
        delivered_at=message.delivered_at.isoformat() if message.delivered_at else None,
        read_at=message.read_at.isoformat() if message.read_at else None,
        created_at=message.created_at.isoformat(),
    )


# Chatbot Endpoints
@router.get("/chatbots", response_model=PaginatedChatbots)
async def list_chatbots(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: ChatbotStatus | None = Query(None),
    search: str | None = Query(None),
):
    """List chatbots."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Chatbot).where(Chatbot.workspace_id == workspace_id)

    if status:
        query = query.where(Chatbot.status == status)
    if search:
        query = query.where(Chatbot.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Chatbot.created_at.desc())
    result = await db.execute(query)
    chatbots = result.scalars().all()

    return PaginatedChatbots(
        items=[
            ChatbotResponse(
                id=str(c.id),
                name=c.name,
                slug=c.slug,
                description=c.description,
                welcome_message=c.welcome_message,
                fallback_message=c.fallback_message,
                handoff_message=c.handoff_message,
                max_context_messages=c.max_context_messages,
                temperature=c.temperature,
                model=c.model,
                enable_rag=c.enable_rag,
                rag_collection=c.rag_collection,
                handoff_keywords=c.handoff_keywords,
                handoff_intents=c.handoff_intents,
                max_bot_messages_before_handoff=c.max_bot_messages_before_handoff,
                business_hours_only=c.business_hours_only,
                business_hours=c.business_hours,
                enabled_channels=c.enabled_channels,
                whatsapp_phone_number_id=c.whatsapp_phone_number_id,
                status=c.status.value,
                total_conversations=c.total_conversations,
                resolved_by_bot=c.resolved_by_bot,
                escalated_to_human=c.escalated_to_human,
                avg_satisfaction=c.avg_satisfaction,
                created_at=c.created_at.isoformat(),
                updated_at=c.updated_at.isoformat(),
            )
            for c in chatbots
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("/chatbots", response_model=ChatbotResponse, status_code=status.HTTP_201_CREATED)
async def create_chatbot(
    chatbot_data: ChatbotCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new chatbot."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    import re
    slug = re.sub(r'[^a-z0-9]+', '-', chatbot_data.name.lower()).strip('-')
    base_slug = slug
    counter = 1
    while True:
        result = await db.execute(
            select(Chatbot).where(
                Chatbot.slug == slug,
                Chatbot.workspace_id == workspace_id
            )
        )
        if not result.scalar_one_or_none():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    chatbot = Chatbot(
        **chatbot_data.model_dump(),
        slug=slug,
        workspace_id=workspace_id,
    )
    db.add(chatbot)
    await db.commit()
    await db.refresh(chatbot)

    return ChatbotResponse(
        id=str(chatbot.id),
        name=chatbot.name,
        slug=chatbot.slug,
        description=chatbot.description,
        welcome_message=chatbot.welcome_message,
        fallback_message=chatbot.fallback_message,
        handoff_message=chatbot.handoff_message,
        max_context_messages=chatbot.max_context_messages,
        temperature=chatbot.temperature,
        model=chatbot.model,
        enable_rag=chatbot.enable_rag,
        rag_collection=chatbot.rag_collection,
        handoff_keywords=chatbot.handoff_keywords,
        handoff_intents=chatbot.handoff_intents,
        max_bot_messages_before_handoff=chatbot.max_bot_messages_before_handoff,
        business_hours_only=chatbot.business_hours_only,
        business_hours=chatbot.business_hours,
        enabled_channels=chatbot.enabled_channels,
        whatsapp_phone_number_id=chatbot.whatsapp_phone_number_id,
        status=chatbot.status.value,
        total_conversations=chatbot.total_conversations,
        resolved_by_bot=chatbot.resolved_by_bot,
        escalated_to_human=chatbot.escalated_to_human,
        avg_satisfaction=chatbot.avg_satisfaction,
        created_at=chatbot.created_at.isoformat(),
        updated_at=chatbot.updated_at.isoformat(),
    )