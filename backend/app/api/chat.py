from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import Conversation, ChatMessage, LLMConfig
from app.models.schema import (
    ConversationCreate,
    ConversationResponse,
    ChatMessageCreate,
    ChatMessageResponse,
    ChatRequest,
    ChatResponse,
)
from app.services.chat_service import chat_service
from app.utils.auth import decode_token

router = APIRouter()


def get_current_user_id(authorization: Optional[str] = Header(None)) -> str:
    """Extract user ID from JWT token in Authorization header."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header",
        )

    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    return payload.get("sub")


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    conv: ConversationCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    # Verify user owns this conversation
    if conv.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    new_conversation = Conversation(
        user_id=conv.user_id,
        title=conv.title or "New Conversation",
    )
    db.add(new_conversation)
    db.commit()
    db.refresh(new_conversation)
    return new_conversation


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id,
    ).first()

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    return conversation


@router.get("/conversations")
async def list_conversations(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    conversations = db.query(Conversation).filter(Conversation.user_id == user_id).all()
    return conversations


@router.post("/message", response_model=ChatResponse)
async def send_message(
    req: ChatRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    # Verify conversation exists and belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == req.conversation_id,
        Conversation.user_id == user_id,
    ).first()

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    # Get active LLM config for user
    llm_config = db.query(LLMConfig).filter(
        LLMConfig.user_id == user_id,
        LLMConfig.active == True,
    ).first()

    if not llm_config:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active LLM configuration found. Please set up an LLM in settings.",
        )

    try:
        # Get conversation history for context
        history = db.query(ChatMessage).filter(
            ChatMessage.conversation_id == req.conversation_id
        ).all()

        # Build messages list for LLM
        messages = [
            {"role": msg.role, "content": msg.content}
            for msg in history
        ]
        messages.append({"role": "user", "content": req.message})

        # Process message through chat service
        response = await chat_service.process_message(
            conversation_id=req.conversation_id,
            user_message=req.message,
            user_id=user_id,
            llm_config={
                "provider": llm_config.provider,
                "model": llm_config.model,
                "temperature": llm_config.temperature,
                "max_tokens": llm_config.max_tokens,
                "api_key": llm_config.api_key,
                "api_base": llm_config.api_base,
            },
            use_rag=req.use_rag,
            mcp_tools=req.mcp_tools,
            db=db,
        )

        # Get the message ID that was just saved
        last_message = db.query(ChatMessage).filter(
            ChatMessage.conversation_id == req.conversation_id
        ).order_by(ChatMessage.created_at.desc()).first()

        return ChatResponse(
            conversation_id=req.conversation_id,
            message_id=last_message.id if last_message else "unknown",
            response=response,
            metadata={
                "provider": llm_config.provider,
                "model": llm_config.model,
            },
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id,
    ).first()

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    db.delete(conversation)
    db.commit()
    return {"message": "Conversation deleted"}
