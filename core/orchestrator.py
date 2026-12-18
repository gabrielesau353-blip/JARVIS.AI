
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

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        self.last_artifacts = []
        history = history or []

        memory_context = self.memory.get_memory_context(
            message,
            limit=5
        )

        command = message.strip()

        if command.lower().startswith("/crear "):
            return self._create_single_file(command)

        if command.lower().startswith("/proyecto "):
            return self._create_project(command)

        contextual_message = (
            "Relevant stored information:\n"
            f"{memory_context}\n\n"
            "Current user message:\n"
            f"{command}"
        )

        return self.brain.generate_response(
            message=contextual_message,
            history=history
        )

    def _create_single_file(self, command):

        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            return (
                "Uso: `/crear archivo.py descripción`\n"
                "Ejemplo: `/crear saludo.py crea un programa que salude`"
            )

        filename = parts[1]
        description = parts[2]

        prompt = f"""
Generate the complete contents of this file.

Filename: {filename}
Requirements: {description}

Return only the source code.
Do not include Markdown fences or explanations.
"""

        content = self.brain.generate_response(prompt)

        # Remove accidental Markdown code fences.
        content = content.strip()

        if content.startswith("```"):
            content = re.sub(
                r"^```[a-zA-Z0-9_-]*\s*",
                "",
                content
            )
            content = re.sub(r"\s*```$", "", content)

        result = self.creator.create_file(filename, content)

        self.last_artifacts = [result]

        return (
            f"Archivo creado correctamente: **{result['filename']}**\n\n"
            f"Tamaño: {result['size']} bytes."
        )

    def _extract_json(self, raw):

        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("Gemini returned an empty response.")

        # Remove Markdown fences if present.
        cleaned = raw.strip()

        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE
        )

        cleaned = re.sub(r"\s*```$", "", cleaned)

        # First try the entire response.
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Find the first complete JSON object.
        start = cleaned.find("{")

        if start == -1:
            raise ValueError("No JSON object found.")

        depth = 0
        inside_string = False
        escaped = False

        for index in range(start, len(cleaned)):

            char = cleaned[index]

            if inside_string:

                if escaped:
                    escaped = False

                elif char == "\\":
                    escaped = True

                elif char == '"':
                    inside_string = False

            else:

                if char == '"':
                    inside_string = True

                elif char == "{":
                    depth += 1

                elif char == "}":
                    depth -= 1

                    if depth == 0:
                        return json.loads(cleaned[start:index + 1])

        raise ValueError("Incomplete JSON object.")

    def _create_project(self, command):

        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            return (
                "Uso: `/proyecto nombre descripción`\n"
                "Ejemplo: `/proyecto mi_web crea una página de videojuegos`"
            )

        project_name = parts[1]
        description = parts[2]

        prompt = f"""
You are a professional software project generator.

Create a complete project with these requirements:

PROJECT NAME: {project_name}
DESCRIPTION: {description}

Return ONLY one valid JSON object using this exact structure:

{{
  "files": {{
    "index.html": "<complete HTML source>",
    "style.css": "<complete CSS source>",
    "script.js": "<complete JavaScript source>"
  }}
}}

IMPORTANT RULES:
1. Return valid JSON, not Markdown.
2. Use double quotes for JSON keys and strings.
3. Escape newlines and special characters correctly.
4. Do not add explanations before or after the JSON.
5. Include complete working source code in every file.
6. Use relative filenames only.
7. Do not include empty files.
8. Include a README.md when useful.
9. Keep the project within 15 files.
"""

        try:

            raw = self.brain.generate_response(prompt)

            try:
                data = self._extract_json(raw)

            except (ValueError, json.JSONDecodeError):

                # Ask Gemini to repair its previous output.
                repair_prompt = f"""
Convert the following response into valid JSON.

The required structure is:
{{"files": {{"filename.html": "file contents"}}}}

Return ONLY valid JSON.
Do not use Markdown fences.
Do not explain anything.

Previous response:
{raw}
"""

                repaired = self.brain.generate_response(repair_prompt)

                data = self._extract_json(repaired)

            files = data.get("files") if isinstance(data, dict) else None

            if not isinstance(files, dict) or not files:
                return (
                    "Gemini no generó una lista válida de archivos. "
                    "Inténtalo con una descripción más sencilla."
                )

            result = self.creator.create_project(
                project_name,
                files
            )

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
                "Puedes descargarlo desde el botón que aparece debajo del chat."
            )

        except json.JSONDecodeError:

            return (
                "Gemini no pudo generar un JSON válido después de dos intentos. "
                "Prueba con una descripción más sencilla."
            )

        except Exception as error:

            return (
                "No pude completar la creación del proyecto.\n\n"
                f"**Detalle:** {error}"
        )
                
