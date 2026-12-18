"""JARVIS AI - Creator Engine.
Creates safe project files and downloadable artifacts.
"""

from pathlib import Path
import re


class CreatorEngine:
    """Generates project files inside a controlled workspace."""

    def __init__(self, workspace="workspace"):
        self.workspace = Path(workspace).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def _validate_path(self, filename):
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("A filename is required.")

        relative = Path(filename)

        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Invalid file path.")

        if not re.fullmatch(r"[a-zA-Z0-9_./ -]+", filename):
            raise ValueError("Filename contains unsupported characters.")

        destination = (self.workspace / relative).resolve()

        if not destination.is_relative_to(self.workspace):
            raise ValueError("File outside workspace is not allowed.")

        return destination

    def create_file(self, filename, content):
        """Create a text file inside the JARVIS workspace."""

        if not isinstance(content, str):
            raise TypeError("File content must be text.")

        destination = self._validate_path(filename)
        destination.parent.mkdir(parents=True, exist_ok=True)

        if destination.exists():
            raise FileExistsError(
                "This file already exists. Confirm before replacing it."
            )

        destination.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "filename": str(destination.relative_to(self.workspace)),
            "path": str(destination),
            "size": destination.stat().st_size
        }

    def list_files(self):
        """List files created inside the workspace."""

        return [
            str(path.relative_to(self.workspace))
            for path in self.workspace.rglob("*")
            if path.is_file()
        ]

    def read_file(self, filename):
        """Read a file from the controlled workspace."""

        destination = self._validate_path(filename)

        if not destination.is_file():
            raise FileNotFoundError("The requested file does not exist.")

        return destination.read_text(encoding="utf-8")
      
