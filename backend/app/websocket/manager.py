from typing import Dict, Set
from fastapi import WebSocket
import json


class ConnectionManager:
    """Manage WebSocket connections for real-time chat streaming."""

    def __init__(self):
        # Track active connections per conversation
        # Format: {conversation_id: {connection_id: websocket}}
        self.active_connections: Dict[str, Dict[str, WebSocket]] = {}
        self.user_connections: Dict[str, Set[str]] = {}  # Track user's active conversations

    async def connect(self, websocket: WebSocket, conversation_id: str, user_id: str):
        """Register a new WebSocket connection."""
        await websocket.accept()

        if conversation_id not in self.active_connections:
            self.active_connections[conversation_id] = {}

        connection_id = f"{user_id}_{id(websocket)}"
        self.active_connections[conversation_id][connection_id] = websocket

        if user_id not in self.user_connections:
            self.user_connections[user_id] = set()
        self.user_connections[user_id].add(conversation_id)

        return connection_id

    async def disconnect(self, conversation_id: str, connection_id: str, user_id: str):
        """Unregister a WebSocket connection."""
        if conversation_id in self.active_connections:
            self.active_connections[conversation_id].pop(connection_id, None)

            if not self.active_connections[conversation_id]:
                del self.active_connections[conversation_id]

        if user_id in self.user_connections:
            self.user_connections[user_id].discard(conversation_id)

    async def broadcast_to_conversation(
        self,
        conversation_id: str,
        message: dict,
        exclude_connection_id: str = None,
    ):
        """Broadcast message to all clients in a conversation."""
        if conversation_id not in self.active_connections:
            return

        disconnected = []
        for conn_id, websocket in self.active_connections[conversation_id].items():
            if exclude_connection_id and conn_id == exclude_connection_id:
                continue

            try:
                await websocket.send_json(message)
            except Exception as e:
                print(f"Error sending message: {e}")
                disconnected.append(conn_id)

        # Clean up disconnected clients
        for conn_id in disconnected:
            self.active_connections[conversation_id].pop(conn_id, None)

    async def send_personal(self, websocket: WebSocket, message: dict):
        """Send message to a specific client."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"Error sending personal message: {e}")

    async def send_text(self, websocket: WebSocket, text: str):
        """Send text to a specific client."""
        try:
            await websocket.send_text(text)
        except Exception as e:
            print(f"Error sending text: {e}")

    def get_connection_count(self, conversation_id: str) -> int:
        """Get number of active connections in a conversation."""
        return len(self.active_connections.get(conversation_id, {}))

    def get_user_active_conversations(self, user_id: str) -> Set[str]:
        """Get all conversations with active connections for a user."""
        return self.user_connections.get(user_id, set())


manager = ConnectionManager()
