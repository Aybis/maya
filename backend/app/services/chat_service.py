from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models import ChatMessage
from app.services.llm_router import llm_router


class ChatService:
    """Orchestrate chat message processing."""

    async def process_message(
        self,
        conversation_id: str,
        user_message: str,
        user_id: str,
        llm_config: Dict[str, Any],
        use_rag: bool = True,
        mcp_tools: Optional[List[str]] = None,
        db: Optional[Session] = None,
    ) -> str:
        """
        Process user message:
        1. Optionally retrieve RAG context
        2. Build system prompt with context
        3. Call LLM with optional tool calling
        4. Save to database
        5. Return response
        """

        # Build messages list
        messages = [{"role": "user", "content": user_message}]

        try:
            # Call LLM
            response = await llm_router.chat_completion(
                provider=llm_config["provider"],
                model=llm_config["model"],
                messages=messages,
                temperature=llm_config.get("temperature", 0.7),
                max_tokens=llm_config.get("max_tokens", 2000),
                api_key=llm_config.get("api_key"),
                api_base=llm_config.get("api_base"),
                tools=mcp_tools,
            )
        except Exception as e:
            raise Exception(f"LLM Error: {str(e)}")

        # Save messages to database if provided
        if db:
            # Save user message
            user_msg = ChatMessage(
                conversation_id=conversation_id,
                role="user",
                content=user_message,
                message_metadata={},
            )
            db.add(user_msg)

            # Save assistant response
            assistant_msg = ChatMessage(
                conversation_id=conversation_id,
                role="assistant",
                content=response,
                message_metadata={
                    "provider": llm_config["provider"],
                    "model": llm_config["model"],
                },
            )
            db.add(assistant_msg)
            db.commit()

        return response

    async def stream_message(
        self,
        conversation_id: str,
        user_message: str,
        user_id: str,
        llm_config: Dict[str, Any],
        use_rag: bool = True,
        mcp_tools: Optional[List[str]] = None,
        db: Optional[Session] = None,
    ):
        """Stream chat response token by token."""

        # Build messages list
        messages = [{"role": "user", "content": user_message}]

        # Stream response
        full_response = ""
        async for chunk in llm_router.stream_chat_completion(
            provider=llm_config["provider"],
            model=llm_config["model"],
            messages=messages,
            temperature=llm_config.get("temperature", 0.7),
            max_tokens=llm_config.get("max_tokens", 2000),
            api_key=llm_config.get("api_key"),
            api_base=llm_config.get("api_base"),
            tools=mcp_tools,
        ):
            full_response += chunk
            yield chunk

        # Save to database
        if db:
            user_msg = ChatMessage(
                conversation_id=conversation_id,
                role="user",
                content=user_message,
                message_metadata={},
            )
            db.add(user_msg)

            assistant_msg = ChatMessage(
                conversation_id=conversation_id,
                role="assistant",
                content=full_response,
                message_metadata={
                    "provider": llm_config["provider"],
                    "model": llm_config["model"],
                },
            )
            db.add(assistant_msg)
            db.commit()


chat_service = ChatService()
