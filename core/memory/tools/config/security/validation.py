
"""JARVIS AI - Input Security and Validation."""

import re


class InputValidator:
    """Validates and sanitizes user input."""

    MAX_MESSAGE_LENGTH = 12000
    MAX_NAME_LENGTH = 80

    @staticmethod
    def validate_message(message: str) -> str:

        if not isinstance(message, str):
            raise TypeError("Message must be text.")

        message = message.strip()

        if not message:
            raise ValueError("Message cannot be empty.")

        if len(message) > InputValidator.MAX_MESSAGE_LENGTH:
            raise ValueError("Message exceeds the allowed length.")

        if "\x00" in message:
            raise ValueError("Invalid null character.")

        return message

    @staticmethod
    def validate_name(name: str) -> str:

        if not isinstance(name, str):
            raise TypeError("Name must be text.")

        name = name.strip()

        if not name or len(name) > InputValidator.MAX_NAME_LENGTH:
            raise ValueError("Invalid name length.")

        if not re.fullmatch(r"[\wÀ-ÿ .'-]+", name):
            raise ValueError("Name contains invalid characters.")

        return name

    @staticmethod
    def validate_category(category: str) -> str:

        if not isinstance(category, str):
            raise TypeError("Category must be text.")

        category = category.strip().lower()

        if not re.fullmatch(r"[a-z0-9_-]{1,40}", category):
            raise ValueError("Invalid category.")

        return category
      
