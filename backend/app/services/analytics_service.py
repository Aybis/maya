from typing import Dict, Any, List
from datetime import datetime, timedelta
import duckdb
from app.config import settings
import os


class AnalyticsService:
    """Log and retrieve chat analytics using DuckDB."""

    def __init__(self):
        self.db_path = settings.duckdb_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize DuckDB with required tables."""
        try:
            conn = duckdb.connect(self.db_path)

            # Create tables if they don't exist
            conn.execute("""
                CREATE TABLE IF NOT EXISTS chat_analytics (
                    id VARCHAR,
                    user_id VARCHAR,
                    conversation_id VARCHAR,
                    message_id VARCHAR,
                    provider VARCHAR,
                    model VARCHAR,
                    tokens_input INTEGER,
                    tokens_output INTEGER,
                    latency_ms INTEGER,
                    rag_used BOOLEAN,
                    timestamp TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS file_analytics (
                    id VARCHAR,
                    user_id VARCHAR,
                    file_id VARCHAR,
                    filename VARCHAR,
                    file_type VARCHAR,
                    chunks_count INTEGER,
                    upload_time_ms INTEGER,
                    timestamp TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS usage_stats (
                    id VARCHAR,
                    user_id VARCHAR,
                    total_messages INTEGER,
                    total_tokens INTEGER,
                    total_files INTEGER,
                    total_chunks INTEGER,
                    timestamp TIMESTAMP
                )
            """)

            conn.close()
        except Exception as e:
            print(f"Error initializing DuckDB: {e}")

    def log_chat_message(
        self,
        user_id: str,
        conversation_id: str,
        message_id: str,
        provider: str,
        model: str,
        tokens_input: int = 0,
        tokens_output: int = 0,
        latency_ms: int = 0,
        rag_used: bool = False,
    ) -> None:
        """Log a chat message to analytics."""
        try:
            conn = duckdb.connect(self.db_path)

            import uuid

            conn.execute(
                """
                INSERT INTO chat_analytics VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    str(uuid.uuid4()),
                    user_id,
                    conversation_id,
                    message_id,
                    provider,
                    model,
                    tokens_input,
                    tokens_output,
                    latency_ms,
                    rag_used,
                    datetime.utcnow(),
                ],
            )

            conn.close()
        except Exception as e:
            print(f"Error logging chat message: {e}")

    def log_file_upload(
        self,
        user_id: str,
        file_id: str,
        filename: str,
        file_type: str,
        chunks_count: int,
        upload_time_ms: int = 0,
    ) -> None:
        """Log a file upload to analytics."""
        try:
            conn = duckdb.connect(self.db_path)

            import uuid

            conn.execute(
                """
                INSERT INTO file_analytics VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    str(uuid.uuid4()),
                    user_id,
                    file_id,
                    filename,
                    file_type,
                    chunks_count,
                    upload_time_ms,
                    datetime.utcnow(),
                ],
            )

            conn.close()
        except Exception as e:
            print(f"Error logging file upload: {e}")

    def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get aggregate statistics for a user."""
        try:
            conn = duckdb.connect(self.db_path)

            # Chat statistics
            chat_stats = conn.execute(
                """
                SELECT
                    COUNT(*) as total_messages,
                    SUM(tokens_input) as total_input_tokens,
                    SUM(tokens_output) as total_output_tokens,
                    AVG(latency_ms) as avg_latency_ms,
                    SUM(CASE WHEN rag_used THEN 1 ELSE 0 END) as messages_with_rag,
                    COUNT(DISTINCT provider) as providers_used
                FROM chat_analytics
                WHERE user_id = ?
                """,
                [user_id],
            ).fetchall()

            # File statistics
            file_stats = conn.execute(
                """
                SELECT
                    COUNT(*) as total_files,
                    SUM(chunks_count) as total_chunks,
                    AVG(upload_time_ms) as avg_upload_time_ms
                FROM file_analytics
                WHERE user_id = ?
                """,
                [user_id],
            ).fetchall()

            # Model usage
            model_usage = conn.execute(
                """
                SELECT
                    provider,
                    model,
                    COUNT(*) as count
                FROM chat_analytics
                WHERE user_id = ?
                GROUP BY provider, model
                ORDER BY count DESC
                """,
                [user_id],
            ).fetchall()

            conn.close()

            return {
                "chat": {
                    "total_messages": chat_stats[0][0] or 0,
                    "total_tokens": (chat_stats[0][1] or 0) + (chat_stats[0][2] or 0),
                    "input_tokens": chat_stats[0][1] or 0,
                    "output_tokens": chat_stats[0][2] or 0,
                    "avg_latency_ms": round(chat_stats[0][3] or 0, 2),
                    "messages_with_rag": chat_stats[0][4] or 0,
                    "providers_used": chat_stats[0][5] or 0,
                },
                "files": {
                    "total_files": file_stats[0][0] or 0,
                    "total_chunks": file_stats[0][1] or 0,
                    "avg_upload_time_ms": round(file_stats[0][2] or 0, 2),
                },
                "model_usage": [
                    {"provider": row[0], "model": row[1], "count": row[2]}
                    for row in model_usage
                ],
            }

        except Exception as e:
            print(f"Error getting user stats: {e}")
            return {}

    def get_timeline_stats(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Get statistics over time."""
        try:
            conn = duckdb.connect(self.db_path)

            since = datetime.utcnow() - timedelta(days=days)

            daily_messages = conn.execute(
                """
                SELECT
                    DATE(timestamp) as date,
                    COUNT(*) as messages,
                    SUM(tokens_input) + SUM(tokens_output) as tokens
                FROM chat_analytics
                WHERE user_id = ? AND timestamp >= ?
                GROUP BY DATE(timestamp)
                ORDER BY date ASC
                """,
                [user_id, since],
            ).fetchall()

            daily_files = conn.execute(
                """
                SELECT
                    DATE(timestamp) as date,
                    COUNT(*) as files,
                    SUM(chunks_count) as chunks
                FROM file_analytics
                WHERE user_id = ? AND timestamp >= ?
                GROUP BY DATE(timestamp)
                ORDER BY date ASC
                """,
                [user_id, since],
            ).fetchall()

            conn.close()

            return {
                "daily_messages": [
                    {"date": str(row[0]), "messages": row[1], "tokens": row[2] or 0}
                    for row in daily_messages
                ],
                "daily_files": [
                    {"date": str(row[0]), "files": row[1], "chunks": row[2] or 0}
                    for row in daily_files
                ],
            }

        except Exception as e:
            print(f"Error getting timeline stats: {e}")
            return {}

    def get_provider_comparison(self, user_id: str) -> List[Dict[str, Any]]:
        """Compare performance across LLM providers."""
        try:
            conn = duckdb.connect(self.db_path)

            providers = conn.execute(
                """
                SELECT
                    provider,
                    COUNT(*) as messages,
                    AVG(latency_ms) as avg_latency_ms,
                    AVG(tokens_input + tokens_output) as avg_tokens,
                    SUM(tokens_input + tokens_output) as total_tokens
                FROM chat_analytics
                WHERE user_id = ?
                GROUP BY provider
                ORDER BY messages DESC
                """,
                [user_id],
            ).fetchall()

            conn.close()

            return [
                {
                    "provider": row[0],
                    "messages": row[1],
                    "avg_latency_ms": round(row[2] or 0, 2),
                    "avg_tokens": round(row[3] or 0, 0),
                    "total_tokens": row[4] or 0,
                }
                for row in providers
            ]

        except Exception as e:
            print(f"Error getting provider comparison: {e}")
            return []


analytics_service = AnalyticsService()
