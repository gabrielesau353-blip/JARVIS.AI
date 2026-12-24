
"""JARVIS AI - Advanced Memory Management System."""

from memory.storage import MemoryStorage


class MemoryManager:
    """Controls JARVIS long-term memory operations."""

    def __init__(self, storage=None):
        self.storage = storage or MemoryStorage()

    # -----------------------------------------
    # REMEMBER
    # -----------------------------------------

    def remember(self, information, category="general"):
        """Store important information."""

        if not isinstance(information, str):
            raise ValueError("Information must be text.")

        information = information.strip()

        if not information:
            raise ValueError("Information cannot be empty.")

        return self.storage.add_memory(
            content=information,
            category=category
        )

    # -----------------------------------------
    # RECALL
    # -----------------------------------------

    def recall(self, query, limit=10):
        """Retrieve relevant stored memories."""

        return self.storage.search_memories(
            query=query,
            limit=limit
        )

    # -----------------------------------------
    # CONTEXT
    # -----------------------------------------

    def get_memory_context(self, query, limit=10):
        """Build contextual information for Gemini."""

        memories = self.recall(query, limit)

        if not memories:
            return "No relevant stored memories."

        context = []

        for memory in memories:

            context.append(
                f"[{memory['category']}] "
                f"{memory['content']}"
            )

        return "\n".join(context)

    # -----------------------------------------
    # GET ALL
    # -----------------------------------------

    def get_all(self, limit=100):
        """Retrieve all stored memories."""

        return self.storage.get_all_memories(limit)

    # -----------------------------------------
    # GET ONE
    # -----------------------------------------

    def get_one(self, memory_id):
        """Retrieve a memory by ID."""

        return self.storage.get_memory(memory_id)

    # -----------------------------------------
    # UPDATE
    # -----------------------------------------

    def update(
        self,
        memory_id,
        information=None,
        category=None
    ):
        """Update an existing memory."""

        return self.storage.update_memory(
            memory_id=memory_id,
            content=information,
            category=category
        )

    # -----------------------------------------
    # DELETE
    # -----------------------------------------

    def forget(self, memory_id):
        """Delete an individual memory."""

        return self.storage.delete_memory(memory_id)

    # -----------------------------------------
    # CLEAR
    # -----------------------------------------

    def clear_all(self):
        """Delete all stored memories."""

        self.storage.clear_memories()

    # -----------------------------------------
    # STATISTICS
    # -----------------------------------------

    def count(self):
        """Return total stored memories."""

        return self.storage.get_memory_count()
        
