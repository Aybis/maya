from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Conversation, ChatMessage, LLMConfig
from app.services.chat_service import chat_service
from app.websocket.manager import manager
from app.utils.auth import decode_token
import json

router = APIRouter()


@router.websocket("/ws/chat/{conversation_id}")
async def websocket_chat(
    websocket: WebSocket,
    conversation_id: str,
    token: str = Query(...),
    db: Session = Depends(get_db),
):
    """
    WebSocket endpoint for real-time streaming chat.

    Protocol:
    - Client sends: {"message": "user message", "use_rag": true}
    - Server streams: {"type": "token", "data": "token text"}
    - Server sends: {"type": "complete", "data": "full response"}
    - Server sends: {"type": "error", "data": "error message"}
    """

    # Validate token
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Invalid token")
        return

    user_id = payload.get("sub")

    # Verify conversation exists and belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id,
    ).first()

    if not conversation:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Conversation not found")
        return

    # Connect user
    connection_id = await manager.connect(websocket, conversation_id, user_id)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)

            user_message = message_data.get("message", "").strip()
            use_rag = message_data.get("use_rag", True)

            if not user_message:
                await manager.send_personal(
                    websocket,
                    {"type": "error", "data": "Message cannot be empty"},
                )
                continue

            # Get active LLM config
            llm_config = db.query(LLMConfig).filter(
                LLMConfig.user_id == user_id,
                LLMConfig.active == True,
            ).first()

            if not llm_config:
                await manager.send_personal(
                    websocket,
                    {
                        "type": "error",
                        "data": "No active LLM config. Please set up an LLM in settings.",
                    },
                )
                continue

            try:
                # Get conversation history
                history = db.query(ChatMessage).filter(
                    ChatMessage.conversation_id == conversation_id
                ).all()

                messages = [
                    {"role": msg.role, "content": msg.content}
                    for msg in history
                ]
                messages.append({"role": "user", "content": user_message})

                # Save user message
                user_msg = ChatMessage(
                    conversation_id=conversation_id,
                    role="user",
                    content=user_message,
                    message_metadata={"rag_used": use_rag},
                )
                db.add(user_msg)
                db.commit()

                # Stream response
                full_response = ""

                # Send start signal
                await manager.send_personal(
                    websocket,
                    {"type": "start", "data": llm_config.model},
                )

                # Stream from LLM
                async for token in chat_service.stream_message(
                    conversation_id=conversation_id,
                    user_message=user_message,
                    user_id=user_id,
                    llm_config={
                        "provider": llm_config.provider,
                        "model": llm_config.model,
                        "temperature": llm_config.temperature,
                        "max_tokens": llm_config.max_tokens,
                        "api_key": llm_config.api_key,
                        "api_base": llm_config.api_base,
                    },
                    use_rag=use_rag,
                    db=db,
                ):
                    full_response += token

                    # Send token to client
                    await manager.send_personal(
                        websocket,
                        {"type": "token", "data": token},
                    )

                # Save assistant message
                assistant_msg = ChatMessage(
                    conversation_id=conversation_id,
                    role="assistant",
                    content=full_response,
                    message_metadata={
                        "provider": llm_config.provider,
                        "model": llm_config.model,
                        "rag_context_used": use_rag,
                    },
                )
                db.add(assistant_msg)
                db.commit()

                # Send completion signal
                await manager.send_personal(
                    websocket,
                    {"type": "complete", "data": full_response},
                )

            except Exception as e:
                await manager.send_personal(
                    websocket,
                    {"type": "error", "data": f"Error: {str(e)}"},
                )

    except WebSocketDisconnect:
        await manager.disconnect(conversation_id, connection_id, user_id)
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        await manager.disconnect(conversation_id, connection_id, user_id)
