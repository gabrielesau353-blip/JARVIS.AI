
"""JARVIS AI - Creator Engine 2.0."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re
import io


class CreatorEngine:
    """Creates and packages complete software projects."""

    MAX_FILES = 30
    MAX_FILE_SIZE = 200_000
    MAX_PROJECT_SIZE = 2_000_000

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
            raise ValueError("Unsupported filename characters.")

        destination = (self.workspace / relative).resolve()

        if not destination.is_relative_to(self.workspace):
            raise ValueError("Path outside workspace is forbidden.")

        return destination

    def create_file(self, filename, content):
        """Create one file without overwriting existing files."""

        if not isinstance(content, str):
            raise TypeError("Content must be text.")

        if len(content.encode("utf-8")) > self.MAX_FILE_SIZE:
            raise ValueError("File exceeds the size limit.")

        destination = self._validate_path(filename)
        destination.parent.mkdir(parents=True, exist_ok=True)

        if destination.exists():
            raise FileExistsError("File already exists.")

        destination.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "filename": str(destination.relative_to(self.workspace)),
            "size": destination.stat().st_size
        }

    def create_project(self, project_name, files):
        """Create a project containing multiple text files."""

        if not isinstance(project_name, str):
            raise ValueError("Invalid project name.")

        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}", project_name):
            raise ValueError("Project name contains invalid characters.")

        if not isinstance(files, dict) or not files:
            raise ValueError("Project files must be a non-empty dictionary.")

        if len(files) > self.MAX_FILES:
            raise ValueError("Too many files in this project.")

        project_root = self._validate_path(project_name)

        if project_root.exists():
            raise FileExistsError(
                "Project already exists. Choose another name."
            )

        validated = []
        total_size = 0

        for filename, content in files.items():
            if not isinstance(filename, str):
                raise ValueError("Invalid filename.")

            if not isinstance(content, str):
                raise TypeError("Every file must contain text.")

            relative = Path(filename)

            if len(relative.parts) == 0:
                raise ValueError("Invalid filename.")

            destination = self._validate_path(
                f"{project_name}/{filename}"
            )

            if destination == project_root:
                raise ValueError("A filename is required.")

            if destination.exists():
                raise FileExistsError("Duplicate project file.")

            size = len(content.encode("utf-8"))

            if size > self.MAX_FILE_SIZE:
                raise ValueError(f"{filename} exceeds the file size limit.")

            total_size += size

            if total_size > self.MAX_PROJECT_SIZE:
                raise ValueError("Project exceeds the total size limit.")

            validated.append((destination, content))

        # Validate all files before writing anything.
        for destination, content in validated:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "project": project_name,
            "files": [
                str(path.relative_to(self.workspace))
                for path, content in validated
            ],
            "file_count": len(validated),
            "total_size": total_size
        }

    def list_files(self):
        """List files in the workspace."""

        return sorted(
            str(path.relative_to(self.workspace))
            for path in self.workspace.rglob("*")
            if path.is_file()
        )

    def read_file(self, filename):
        """Read a file inside the workspace."""

        destination = self._validate_path(filename)

        if not destination.is_file():
            raise FileNotFoundError("File not found.")

        return destination.read_text(encoding="utf-8")

    def create_zip(self, project_name):
        """Package a project as a ZIP archive in memory."""

        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}", project_name):
            raise ValueError("Invalid project name.")

        project_root = self._validate_path(project_name)

        if not project_root.is_dir():
            raise FileNotFoundError("Project not found.")

        files = sorted(
            path for path in project_root.rglob("*")
            if path.is_file()
        )

        if not files or len(files) > self.MAX_FILES:
            raise ValueError("Invalid project file count.")

        archive_buffer = io.BytesIO()

        with ZipFile(
            archive_buffer, "w", compression=ZIP_DEFLATED
        ) as archive:
            for path in files:
                if path.is_symlink():
                    raise ValueError("Symbolic links are not allowed.")

                if path.stat().st_size > self.MAX_FILE_SIZE:
                    raise ValueError("A project file exceeds the size limit.")

                archive.write(
                    path,
                    arcname=str(path.relative_to(self.workspace))
                )

        archive_buffer.seek(0)
        return archive_buffer.getvalue()
        
