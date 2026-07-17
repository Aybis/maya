from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.config import LLMConfig, MCPServer
from app.models.schema import (
    LLMConfigCreate,
    LLMConfigResponse,
    MCPServerCreate,
    MCPServerResponse,
)

router = APIRouter()

# LLM Config endpoints
@router.post("/llm", response_model=LLMConfigResponse)
async def create_llm_config(config: LLMConfigCreate, db: Session = Depends(get_db)):
    # If this is being set as active, deactivate others for this user
    if config.active:
        db.query(LLMConfig).filter(
            LLMConfig.user_id == config.user_id,
            LLMConfig.active == True,
        ).update({"active": False})

    new_config = LLMConfig(**config.dict())
    db.add(new_config)
    db.commit()
    db.refresh(new_config)
    return new_config


@router.get("/llm", response_model=LLMConfigResponse)
async def get_active_llm_config(user_id: str, db: Session = Depends(get_db)):
    config = db.query(LLMConfig).filter(
        LLMConfig.user_id == user_id,
        LLMConfig.active == True,
    ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active LLM config found",
        )
    return config


@router.get("/llm/all")
async def list_llm_configs(user_id: str, db: Session = Depends(get_db)):
    configs = db.query(LLMConfig).filter(LLMConfig.user_id == user_id).all()
    return configs


# MCP Server endpoints
@router.post("/mcp", response_model=MCPServerResponse)
async def create_mcp_server(server: MCPServerCreate, db: Session = Depends(get_db)):
    new_server = MCPServer(**server.dict())
    db.add(new_server)
    db.commit()
    db.refresh(new_server)
    return new_server


@router.get("/mcp")
async def list_mcp_servers(user_id: str, db: Session = Depends(get_db)):
    servers = db.query(MCPServer).filter(MCPServer.user_id == user_id).all()
    return servers


@router.get("/mcp/{server_id}", response_model=MCPServerResponse)
async def get_mcp_server(server_id: str, db: Session = Depends(get_db)):
    server = db.query(MCPServer).filter(MCPServer.id == server_id).first()
    if not server:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="MCP server not found")
    return server


@router.delete("/mcp/{server_id}")
async def delete_mcp_server(server_id: str, db: Session = Depends(get_db)):
    server = db.query(MCPServer).filter(MCPServer.id == server_id).first()
    if not server:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="MCP server not found")

    db.delete(server)
    db.commit()
    return {"message": "MCP server deleted"}
