
"""JARVIS AI - Advanced Persistent Memory Storage."""

import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager


class MemoryStorage:
    """SQLite storage engine for JARVIS long-term memory."""

    def __init__(self, database_path=None):

        if database_path is None:
            database_path = (
                Path(__file__).parent / "jarvis_memory.db"
            )

        self.database_path = str(database_path)

        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(
                parents=True,
                exist_ok=True
            )

        self.initialize_database()

    # -----------------------------------------
    # DATABASE CONNECTION
    # -----------------------------------------

    @contextmanager
    def connection(self):
        """Create and safely close database connections."""

        db = sqlite3.connect(
            self.database_path,
            timeout=20
        )

        db.row_factory = sqlite3.Row

        try:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("PRAGMA busy_timeout = 20000")

            yield db

            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    # -----------------------------------------
    # DATABASE INITIALIZATION
    # -----------------------------------------

    def initialize_database(self):
        """Initialize the persistent memory database."""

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

            db.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_memories_updated
                ON memories(updated_at)
            """)

    # -----------------------------------------
    # VALIDATION
    # -----------------------------------------

    @staticmethod
    def _validate_text(value, field_name):

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{field_name} cannot be empty."
            )

        return value.strip()

    @staticmethod
    def _validate_limit(limit):

        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or not 1 <= limit <= 1000
        ):
            raise ValueError(
                "Limit must be between 1 and 1000."
            )

    # -----------------------------------------
    # ADD MEMORY
    # -----------------------------------------

    def add_memory(self, content, category="general"):
        """Store a new long-term memory."""

        content = self._validate_text(
            content,
            "Memory content"
        )

        category = self._validate_text(
            category,
            "Memory category"
        ).lower()

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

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
                content,
                category,
                timestamp,
                timestamp
            ))

            return cursor.lastrowid

    # -----------------------------------------
    # UPDATE MEMORY
    # -----------------------------------------

    def update_memory(
        self,
        memory_id,
        content=None,
        category=None
    ):
        """Update an existing memory."""

        if (
            not isinstance(memory_id, int)
            or isinstance(memory_id, bool)
            or memory_id <= 0
        ):
            raise ValueError("Invalid memory ID.")

        if content is None and category is None:
            raise ValueError(
                "At least one field must be updated."
            )

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        updates = []
        values = []

        if content is not None:

            content = self._validate_text(
                content,
                "Memory content"
            )

            updates.append("content = ?")
            values.append(content)

        if category is not None:

            category = self._validate_text(
                category,
                "Memory category"
            ).lower()

            updates.append("category = ?")
            values.append(category)

        updates.append("updated_at = ?")
        values.append(timestamp)

        values.append(memory_id)

        with self.connection() as db:

            cursor = db.execute(
                f"""
                UPDATE memories
                SET {", ".join(updates)}
                WHERE id = ?
                """,
                values
            )

            return cursor.rowcount > 0

    # -----------------------------------------
    # GET MEMORY BY ID
    # -----------------------------------------

    def get_memory(self, memory_id):
        """Retrieve one memory using its ID."""

        with self.connection() as db:

            row = db.execute("""
                SELECT *
                FROM memories
                WHERE id = ?
            """, (memory_id,)).fetchone()

            return dict(row) if row else None

    # -----------------------------------------
    # GET ALL MEMORIES
    # -----------------------------------------

    def get_all_memories(self, limit=100):
        """Retrieve stored memories."""

        self._validate_limit(limit)

        with self.connection() as db:

            rows = db.execute("""
                SELECT *
                FROM memories
                ORDER BY updated_at DESC, id DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [
                dict(row)
                for row in rows
            ]

    # -----------------------------------------
    # SEARCH MEMORIES
    # -----------------------------------------

    def search_memories(self, query, limit=20):
        """Search memories by content or category."""

        if not isinstance(query, str) or not query.strip():
            return []

        self._validate_limit(limit)

        pattern = f"%{query.strip()}%"

        with self.connection() as db:

            rows = db.execute("""
                SELECT *
                FROM memories
                WHERE content LIKE ?
                   OR category LIKE ?
                ORDER BY updated_at DESC, id DESC
                LIMIT ?
            """, (
                pattern,
                pattern,
                limit
            )).fetchall()

            return [
                dict(row)
                for row in rows
            ]

    # -----------------------------------------
    # DELETE MEMORY
    # -----------------------------------------

    def delete_memory(self, memory_id):
        """Delete a memory by its identifier."""

        with self.connection() as db:

            cursor = db.execute("""
                DELETE FROM memories
                WHERE id = ?
            """, (memory_id,))

            return cursor.rowcount > 0

    # -----------------------------------------
    # CLEAR MEMORY
    # -----------------------------------------

    def clear_memories(self):
        """Delete every stored memory."""

        with self.connection() as db:

            db.execute("""
                DELETE FROM memories
            """)

    # -----------------------------------------
    # MEMORY STATISTICS
    # -----------------------------------------

    def get_memory_count(self):
        """Return the total number of stored memories."""

        with self.connection() as db:

            result = db.execute("""
                SELECT COUNT(*) AS total
                FROM memories
            """).fetchone()

            return result["total"]
            
