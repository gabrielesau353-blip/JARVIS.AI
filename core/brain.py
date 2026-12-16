
"""Gemini intelligence engine for JARVIS AI."""

from google import genai
from google.genai import types

from config.settings import settings, get_api_key
from core.prompts import JARVIS_SYSTEM_INSTRUCTION


class JarvisBrain:
    """Manages requests to the Gemini language model."""

    def __init__(self):
        self.client = genai.Client(api_key=get_api_key())
        self.model = settings.default_model

    def generate_response(
        self,
        message: str,
        history: list | None = None
    ) -> str:
        """Generate a response using Gemini."""

        if not isinstance(message, str) or not message.strip():
            raise ValueError("The message cannot be empty.")

        contents = list(history or [])
        contents.append({
            "role": "user",
            "parts": [{"text": message.strip()}]
        })

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=JARVIS_SYSTEM_INSTRUCTION,
                temperature=settings.temperature,
                max_output_tokens=settings.max_response_tokens
            )
        )

        answer = response.text

        if not answer or not answer.strip():
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return answer.strip()
      
