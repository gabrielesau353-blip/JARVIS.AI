
"""JARVIS AI - Conversation Orchestrator."""

import json
import re

from core.brain import JarvisBrain
from memory.manager import MemoryManager
from tools.creator import CreatorEngine


class JarvisOrchestrator:
    """Coordinates Gemini, memory and project creation."""

    def __init__(self, brain=None, memory=None, creator=None):
        self.brain = brain or JarvisBrain()
        self.memory = memory or MemoryManager()
        self.creator = creator or CreatorEngine()
        self.last_artifacts = []

    def process_message(self, message, history=None):
        """Process a message and optionally create files."""

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        self.last_artifacts = []
        history = history or []

        memory_context = self.memory.get_memory_context(
            message,
            limit=5
        )

        # Explicit command to create a single file.
        if message.strip().lower().startswith("/crear "):
            return self._create_single_file(message.strip())

        # Explicit command to create a complete project.
        if message.strip().lower().startswith("/proyecto "):
            return self._create_project(message.strip())

        contextual_message = (
            "Relevant stored information:\n"
            f"{memory_context}\n\n"
            "Current user message:\n"
            f"{message.strip()}"
        )

        return self.brain.generate_response(
            message=contextual_message,
            history=history
        )

    def _create_single_file(self, command):
        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            return (
                "Uso correcto: `/crear archivo.py descripción`.\n\n"
                "Ejemplo: `/crear saludo.py crea un programa que salude`."
            )

        filename, description = parts[1], parts[2]

        prompt = (
            "Generate the complete content of one text file.\n"
            f"Filename: {filename}\n"
            f"Requirements: {description}\n"
            "Return ONLY the file content. No Markdown fences."
        )

        content = self.brain.generate_response(prompt)

        result = self.creator.create_file(filename, content)

        self.last_artifacts = [result]

        return (
            f"Archivo creado correctamente: **{result['filename']}**\n\n"
            f"Tamaño: {result['size']} bytes."
        )

    def _create_project(self, command):
        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            return (
                "Uso correcto: `/proyecto nombre descripción`.\n\n"
                "Ejemplo: `/proyecto mi_web crea una página web de videojuegos`."
            )

        project_name, description = parts[1], parts[2]

        prompt = f"""
Create a complete software project.

Project name: {project_name}
Requirements: {description}

Return ONLY valid JSON in this format:
{{
  "files": {{
    "index.html": "complete file content",
    "style.css": "complete file content",
    "script.js": "complete file content"
  }}
}}

Rules:
- Include every required file.
- Use relative filenames only.
- Put all source code inside JSON strings.
- Do not use Markdown fences.
- Do not include explanations outside JSON.
"""

        raw = self.brain.generate_response(prompt)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", raw, re.DOTALL)

            if not match:
                return "No pude interpretar los archivos generados. Inténtalo otra vez."

            data = json.loads(match.group(0))

        files = data.get("files")

        if not isinstance(files, dict):
            return "Gemini no devolvió una estructura válida de archivos."

        result = self.creator.create_project(project_name, files)

        zip_data = self.creator.create_zip(project_name)

        self.last_artifacts = [{
            "project": project_name,
            "filename": f"{project_name}.zip",
            "data": zip_data,
            "file_count": result["file_count"]
        }]

        return (
            f"¡Proyecto **{project_name}** creado correctamente!\n\n"
            f"Archivos generados: {result['file_count']}.\n\n"
            "Ya puedes descargarlo desde la sección de archivos."
            )
                
