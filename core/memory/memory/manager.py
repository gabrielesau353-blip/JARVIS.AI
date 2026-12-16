
"""JARVIS AI - Memory Management System."""

from memory.storage import MemoryStorage


class MemoryManager:
    """Controls memory retrieval and contextual information."""

    def __init__(self, storage=None):
        self.storage = storage or MemoryStorage()

    def remember(self, information, category="general"):
        """Store important information."""

        return self.storage.add_memory(
            content=information,
            category=category
        )

    def recall(self, query, limit=10):
        """Retrieve relevant memories."""

        return self.storage.search_memories(
            query=query,
            limit=limit
        )

    def get_memory_context(self, query, limit=10):
        """Build a readable context for the AI."""

        memories = self.recall(query, limit)

        if not memories:
            return "No relevant stored memories."

        context = []

        for memory in memories:
            context.append(
                f"[{memory['category']}] {memory['content']}"
            )

        return "\n".join(context)

    def get_all(self, limit=100):
        """Return all available memories."""

        return self.storage.get_all_memories(limit)

    def forget(self, memory_id):
        """Remove an individual memory."""

        return self.storage.delete_memory(memory_id)

    def clear_all(self):
        """Remove every stored memory."""

        self.storage.clear_memories()
      
