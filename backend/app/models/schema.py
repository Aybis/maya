from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Chat Schemas
class ChatMessageCreate(BaseModel):
    conversation_id: str
    role: str
    content: str
    metadata: Optional[Dict[str, Any]] = None


class ChatMessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    metadata: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    user_id: str
    title: Optional[str] = None


class ConversationResponse(BaseModel):
    id: str
    user_id: str
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessageResponse] = []

    class Config:
        from_attributes = True


# LLM Config Schemas
class LLMConfigCreate(BaseModel):
    user_id: str
    provider: str
    model: str
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000
    active: bool = False


class LLMConfigResponse(BaseModel):
    id: str
    user_id: str
    provider: str
    model: str
    api_base: Optional[str]
    temperature: float
    max_tokens: int
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# MCP Server Schemas
class MCPServerCreate(BaseModel):
    user_id: str
    name: str
    url: str
    api_key: Optional[str] = None
    enabled: bool = True


class MCPServerResponse(BaseModel):
    id: str
    user_id: str
    name: str
    url: str
    enabled: bool
    tools: Optional[List[Dict[str, Any]]]
    created_at: datetime

    class Config:
        from_attributes = True


# File Schemas
class FileChunkResponse(BaseModel):
    id: str
    file_id: str
    chunk_text: str
    chunk_index: Optional[int]
    embedding_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class UploadedFileResponse(BaseModel):
    id: str
    user_id: str
    filename: str
    file_type: Optional[str]
    uploaded_at: datetime
    processed: bool
    chunks: List[FileChunkResponse] = []

    class Config:
        from_attributes = True


# Chat Request/Response
class ChatRequest(BaseModel):
    conversation_id: str
    message: str
    use_rag: bool = True
    mcp_tools: Optional[List[str]] = None


class ChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    response: str
    metadata: Optional[Dict[str, Any]] = None


# Health Check
class HealthResponse(BaseModel):
    status: str
    version: str = "0.1.0"


# Auth Schemas
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
