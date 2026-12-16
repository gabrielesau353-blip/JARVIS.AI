
"""JARVIS AI - Persistent Memory Storage."""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager


class MemoryStorage:
    """SQLite storage engine for JARVIS long-term memory."""

    def __init__(self, database_path=None):
        if database_path is None:
            database_path = Path(__file__).parent / "jarvis_memory.db"

        self.database_path = str(database_path)

        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(
                parents=True,
                exist_ok=True
            )

        self.initialize_database()

    @contextmanager
    def connection(self):
        """Create and safely close database connections."""

        connection = sqlite3.connect(
            self.database_path,
            timeout=15
        )

        connection.row_factory = sqlite3.Row

        try:
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize_database(self):
        """Create the memory database structure."""

        with self.connection() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'general',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            db.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_memories_category
                ON memories(category)
            """)

    def add_memory(self, content, category="general"):
        """Save a new memory."""

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content cannot be empty.")

        if not isinstance(category, str) or not category.strip():
            raise ValueError("Memory category cannot be empty.")

        timestamp = datetime.now(timezone.utc).isoformat()

        with self.connection() as db:
            cursor = db.execute("""
                INSERT INTO memories (
                    content,
                    category,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                content.strip(),
                category.strip().lower(),
                timestamp,
                timestamp
            ))

            return cursor.lastrowid

    def get_all_memories(self, limit=100):
        """Retrieve stored memories."""

        if not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        with self.connection() as db:
            rows = db.execute("""
                SELECT *
                FROM memories
                ORDER BY updated_at DESC, id DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [dict(row) for row in rows]

    def search_memories(self, query, limit=20):
        """Search memories by their content."""

        if not isinstance(query, str) or not query.strip():
            return []

        if not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("Invalid search limit.")

        pattern = f"%{query.strip()}%"

        with self.connection() as db:
            rows = db.execute("""
                SELECT *
                FROM memories
                WHERE content LIKE ?
                ORDER BY updated_at DESC
                LIMIT ?
            """, (pattern, limit)).fetchall()

            return [dict(row) for row in rows]

    def delete_memory(self, memory_id):
        """Delete a memory by its identifier."""

        with self.connection() as db:
            cursor = db.execute("""
                DELETE FROM memories
                WHERE id = ?
            """, (memory_id,))

            return cursor.rowcount > 0

    def clear_memories(self):
        """Delete all stored memories."""

        with self.connection() as db:
            db.execute("DELETE FROM memories")
      
