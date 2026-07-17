from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models import ChatMessage
from app.services.llm_router import llm_router
from app.services.rag_service import rag_service
from app.services.hybrid_search import hybrid_search_service
from app.services.reranker import reranker_service
from app.integrations.mcp_client import mcp_client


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

        # Optionally add RAG context
        rag_context = ""
        retrieved_chunks = []
        if use_rag:
            try:
                # Use hybrid search (semantic + keyword)
                retrieved_chunks = await hybrid_search_service.hybrid_search(
                    query=user_message,
                    user_id=user_id,
                    top_k=5,
                )

                # Rerank results for better relevance
                if retrieved_chunks:
                    retrieved_chunks = await reranker_service.rerank(
                        query=user_message,
                        documents=retrieved_chunks,
                        top_k=5,
                    )

                if retrieved_chunks:
                    rag_context = await rag_service.format_context(retrieved_chunks)

                    # Prepend RAG context to user message
                    messages[0]["content"] = f"{rag_context}\n\n**Your Question:**\n{user_message}"
            except Exception as e:
                # Log error but continue without RAG context
                print(f"Warning: RAG retrieval failed: {str(e)}")
                # Just use the message as-is if RAG fails

        # TODO: Prepare MCP tools if provided
        # TODO: Call tool_use handling loop if tools are called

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
                metadata={
                    "rag_used": use_rag,
                    "rag_chunks_retrieved": len(
                        [c for c in (retrieved_chunks or []) if c.get("chunk_text")]
                    ),
                },
            )
            db.add(user_msg)

            # Save assistant response
            assistant_msg = ChatMessage(
                conversation_id=conversation_id,
                role="assistant",
                content=response,
                metadata={
                    "provider": llm_config["provider"],
                    "model": llm_config["model"],
                    "rag_context_used": bool(rag_context),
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

        # Optionally add RAG context
        if use_rag:
            retrieved_chunks = await rag_service.retrieve(user_message, top_k=5)
            rag_context = await rag_service.format_context(retrieved_chunks)
            messages[0]["content"] = f"Context:\n{rag_context}\n\nQuestion: {user_message}"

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
                metadata={"rag_used": use_rag},
            )
            db.add(user_msg)

            assistant_msg = ChatMessage(
                conversation_id=conversation_id,
                role="assistant",
                content=full_response,
                metadata={
                    "provider": llm_config["provider"],
                    "model": llm_config["model"],
                },
            )
            db.add(assistant_msg)
            db.commit()


chat_service = ChatService()
