from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON
from sqlalchemy.sql import func
import uuid
from app.database import Base


class LLMConfig(Base):
    __tablename__ = "llm_configs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False)
    provider = Column(String(50), nullable=False)  # 'openai', 'anthropic', 'openrouter', 'local', etc.
    model = Column(String(100), nullable=False)
    api_key = Column(String(500), nullable=True)  # Should be encrypted in production
    api_base = Column(String(255), nullable=True)  # For custom endpoints
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=2000)
    active = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<LLMConfig {self.provider}:{self.model}>"


class MCPServer(Base):
    __tablename__ = "mcp_servers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False)
    name = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    api_key = Column(String(500), nullable=True)
    enabled = Column(Boolean, default=True)
    tools = Column(JSON, nullable=True)  # List of available tools from MCP server
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<MCPServer {self.name}>"
