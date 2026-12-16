
"""JARVIS AI - Conversation Orchestrator."""

from core.brain import JarvisBrain
from memory.manager import MemoryManager


class JarvisOrchestrator:
    """Coordinates AI responses and memory context."""

    def __init__(self, brain=None, memory=None):
        self.brain = brain or JarvisBrain()
        self.memory = memory or MemoryManager()

    def process_message(self, message, history=None):
        """Process a message using memory and Gemini."""

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        history = history or []

        memory_context = self.memory.get_memory_context(
            message,
            limit=5
        )

        contextual_message = (
            "Relevant stored information:\n"
            f"{memory_context}\n\n"
            "Current user message:\n"
            f"{message.strip()}"
        )

        response = self.brain.generate_response(
            message=contextual_message,
            history=history
        )

        return response
      
