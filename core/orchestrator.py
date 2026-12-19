"""JARVIS AI - Conversation Orchestrator."""

import json
import re

from core.brain import JarvisBrain
from memory.manager import MemoryManager
from tools.creator import CreatorEngine
from tools.developer import DeveloperEngine


class JarvisOrchestrator:
    """Coordinates Gemini, memory and development tools."""

    def __init__(
        self,
        brain=None,
        memory=None,
        creator=None,
        developer=None
    ):
        self.brain = brain or JarvisBrain()
        self.memory = memory or MemoryManager()
        self.creator = creator or CreatorEngine()
        self.developer = developer or DeveloperEngine()

        self.last_artifacts = []
        self.pending_correction = None

    def process_message(self, message, history=None):

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        self.last_artifacts = []
        history = history or []
        command = message.strip()

        if command.lower().startswith("/crear "):
            return self._create_single_file(command)

        if command.lower().startswith("/proyecto "):
            return self._create_project(command)

        if command.lower().startswith("/analizar "):
            return self._analyze_project(command)

        if command.lower().startswith("/revisar "):
            return self._review_file(command)

        if command.lower().startswith("/autofix "):
            return self._prepare_correction(command)

        if command.lower() == "/aprobar":
            return self._approve_correction()

        if command.lower() == "/rechazar":
            return self._reject_correction()

        memory_context = self.memory.get_memory_context(
            message,
            limit=5
        )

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

    # ---------------------------------------------
    # FILE CREATION
    # ---------------------------------------------

    def _create_single_file(self, command):

        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            return "Uso: `/crear archivo.py descripción`"

        filename = parts[1]
        description = parts[2]

        prompt = f"""
Generate the complete contents of this file.

Filename: {filename}
Requirements: {description}

Return only source code.
Do not include Markdown fences or explanations.
"""

        content = self.brain.generate_response(prompt).strip()

        content = re.sub(
            r"^```[a-zA-Z0-9_-]*\s*",
            "",
            content
        )
        content = re.sub(r"\s*```$", "", content)

        result = self.creator.create_file(filename, content)

        self.last_artifacts = [result]

        return (
            f"Archivo creado: **{result['filename']}**\n\n"
            f"Tamaño: {result['size']} bytes."
        )

    # ---------------------------------------------
    # JSON EXTRACTION
    # ---------------------------------------------

    def _extract_json(self, raw):

        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("Gemini returned an empty response.")

        cleaned = raw.strip()

        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE
        )

        cleaned = re.sub(r"\s*```$", "", cleaned)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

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

    # ---------------------------------------------
    # PROJECT CREATION
    # ---------------------------------------------

    def _create_project(self, command):

        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            return "Uso: `/proyecto nombre descripción`"

        project_name = parts[1]
        description = parts[2]

        prompt = f"""
You are a professional software project generator.

Project name: {project_name}
Description: {description}

Return ONLY valid JSON:
{{
  "files": {{
    "index.html": "complete source code",
    "style.css": "complete source code",
    "script.js": "complete source code"
  }}
}}

Rules:
- Return valid JSON only.
- Escape newlines correctly.
- No Markdown fences.
- Use relative filenames.
- Include complete source code.
- Maximum 15 files.
"""

        try:

            raw = self.brain.generate_response(prompt)

            try:
                data = self._extract_json(raw)

            except (ValueError, json.JSONDecodeError):

                repair_prompt = f"""
Convert this response into valid JSON.
Required structure: {{"files": {{"filename": "content"}}}}
Return only valid JSON.

Previous response:
{raw}
"""

                data = self._extract_json(
                    self.brain.generate_response(repair_prompt)
                )

            files = data.get("files") if isinstance(data, dict) else None

            if not isinstance(files, dict) or not files:
                return "Gemini did not generate a valid project structure."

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
                f"Archivos: {result['file_count']}.\n"
                "Descarga el ZIP desde la interfaz."
            )

        except Exception as error:
            return f"No pude crear el proyecto.\n\nDetalle: {error}"

    # ---------------------------------------------
    # PROJECT ANALYSIS
    # ---------------------------------------------

    def _format_report(self, report):

        lines = [
            f"### Análisis: {report['filename']}",
            f"**Estado:** {report['status']}",
            ""
        ]

        for error in report["errors"]:
            lines.append(f"- ❌ Error: {error}")

        for warning in report["warnings"]:
            lines.append(f"- ⚠️ Advertencia: {warning}")

        for suggestion in report["suggestions"]:
            lines.append(f"- 💡 {suggestion}")

        if not report["errors"] and not report["warnings"]:
            lines.append("No se encontraron problemas básicos.")

        return "\n".join(lines)

    def _review_file(self, command):

        parts = command.split(maxsplit=1)

        if len(parts) < 2:
            return "Uso: `/revisar archivo.py`"

        try:
            report = self.developer.analyze_file(parts[1].strip())
            return self._format_report(report)

        except Exception as error:
            return f"No pude revisar el archivo.\n\nDetalle: {error}"

    def _analyze_project(self, command):

        parts = command.split(maxsplit=1)

        if len(parts) < 2:
            return "Uso: `/analizar nombre_proyecto`"

        try:
            report = self.developer.analyze_project(parts[1].strip())

            lines = [
                f"## Análisis del proyecto: {report['project']}",
                f"**Archivos revisados:** {report['total_files']}",
                f"**Errores:** {report['total_errors']}",
                f"**Advertencias:** {report['total_warnings']}",
                ""
            ]

            for file_report in report["files"]:
                lines.append(self._format_report(file_report))
                lines.append("---")

            return "\n".join(lines)

        except Exception as error:
            return f"No pude analizar el proyecto.\n\nDetalle: {error}"

    # ---------------------------------------------
    # AUTOFIX: PREPARE CORRECTION
    # ---------------------------------------------

    def _prepare_correction(self, command):

        parts = command.split(maxsplit=1)

        if len(parts) < 2:
            return "Uso: `/autofix proyecto/archivo.py`"

        filename = parts[1].strip()

        try:
            original = self.developer.read_source(filename)
            report = self.developer.analyze_file(filename)

            prompt = f"""
You are an expert software engineer.

Review and improve the following source code.

File: {filename}

Static analysis report:
{json.dumps(report, ensure_ascii=False)}

Original source code:
<source>
{original}
</source>

Instructions:
- Correct genuine errors.
- Preserve existing functionality.
- Avoid unnecessary changes.
- Do not remove important features.
- Return ONLY the complete corrected source code.
- Do not use Markdown fences.
"""

            corrected = self.brain.generate_response(prompt).strip()

            corrected = re.sub(
                r"^```[a-zA-Z0-9_-]*\s*",
                "",
                corrected
            )
            corrected = re.sub(r"\s*```$", "", corrected)

            if not corrected:
                return "Gemini did not generate corrected code."

            if corrected == original:
                return (
                    "Gemini did not identify a necessary change. "
                    "The original file remains untouched."
                )

            self.pending_correction = {
                "filename": filename,
                "original": original,
                "corrected": corrected
            }

            return (
                f"## Corrección preparada: {filename}\n\n"
                "Gemini ha generado una posible versión corregida.\n\n"
                "**El archivo original todavía no ha sido modificado.**\n\n"
                "Para guardar la corrección escribe `/aprobar`.\n"
                "Para descartarla escribe `/rechazar`."
            )

        except Exception as error:
            return f"No pude preparar la corrección.\n\nDetalle: {error}"

    # ---------------------------------------------
    # AUTOFIX: APPROVE
    # ---------------------------------------------

    def _approve_correction(self):

        if not self.pending_correction:
            return "No hay ninguna corrección pendiente."

        pending = self.pending_correction

        try:

            current = self.developer.read_source(
                pending["filename"]
            )

            if current != pending["original"]:
                self.pending_correction = None

                return (
                    "La corrección fue cancelada porque el archivo "
                    "original cambió desde que se preparó."
                )

            result = self.developer.save_corrected_file(
                pending["filename"],
                pending["corrected"]
            )

            self.pending_correction = None

            return (
                f"¡Corrección aplicada correctamente!\n\n"
                f"Archivo: **{result['filename']}**\n\n"
                f"Copia original: `{result['backup']}`"
            )

        except Exception as error:
            return f"No pude guardar la corrección.\n\nDetalle: {error}"

    # ---------------------------------------------
    # AUTOFIX: REJECT
    # ---------------------------------------------

    def _reject_correction(self):

        if not self.pending_correction:
            return "No hay ninguna corrección pendiente."

        filename = self.pending_correction["filename"]

        self.pending_correction = None

        return (
            f"Corrección cancelada para **{filename}**.\n\n"
            "El archivo original permanece intacto."
        )
        
