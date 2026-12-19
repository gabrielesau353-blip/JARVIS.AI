"""JARVIS AI - Developer Engine 2.0."""

import ast
import re
from pathlib import Path


class DeveloperEngine:
    """Analyzes and safely manages project source files."""

    MAX_FILE_SIZE = 200_000
    MAX_PROJECT_FILES = 100

    def __init__(self, workspace="workspace"):
        self.workspace = Path(workspace).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------
    # PATH VALIDATION
    # ---------------------------------------------

    def _validate_path(self, filename):

        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("A filename is required.")

        relative = Path(filename)

        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Invalid file path.")

        destination = (self.workspace / relative).resolve()

        if not destination.is_relative_to(self.workspace):
            raise ValueError("Path outside workspace is forbidden.")

        return destination

    # ---------------------------------------------
    # SOURCE CODE READING
    # ---------------------------------------------

    def read_source(self, filename):
        """Read the original source code of a project file."""

        path = self._validate_path(filename)

        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError("File not found.")

        if path.stat().st_size > self.MAX_FILE_SIZE:
            raise ValueError("File exceeds the size limit.")

        return path.read_text(encoding="utf-8")

    # ---------------------------------------------
    # APPROVED CODE CORRECTIONS
    # ---------------------------------------------

    def save_corrected_file(self, filename, corrected_content):
        """Save an approved correction and preserve the original."""

        if not isinstance(corrected_content, str):
            raise TypeError("Corrected content must be text.")

        if len(corrected_content.encode("utf-8")) > self.MAX_FILE_SIZE:
            raise ValueError("Corrected file exceeds the size limit.")

        destination = self._validate_path(filename)

        if not destination.is_file() or destination.is_symlink():
            raise FileNotFoundError("Original file not found.")

        backup = self._validate_path(filename + ".backup")

        if backup.exists():
            raise FileExistsError(
                "A backup already exists. Protect the previous backup first."
            )

        original_content = self.read_source(filename)

        # Preserve the original before applying changes.
        backup.write_text(original_content, encoding="utf-8")

        try:
            destination.write_text(
                corrected_content,
                encoding="utf-8"
            )
        except Exception:
            # Restore the original if writing the correction fails.
            destination.write_text(
                original_content,
                encoding="utf-8"
            )
            raise

        return {
            "success": True,
            "filename": filename,
            "backup": str(backup.relative_to(self.workspace))
        }

    # ---------------------------------------------
    # FILE ANALYSIS
    # ---------------------------------------------

    def analyze_file(self, filename):
        """Analyze one file using safe static checks."""

        path = self._validate_path(filename)

        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError("File not found.")

        if path.stat().st_size > self.MAX_FILE_SIZE:
            raise ValueError("File exceeds the size limit.")

        content = path.read_text(encoding="utf-8")
        extension = path.suffix.lower()

        report = {
            "filename": filename,
            "language": extension,
            "status": "analyzed",
            "errors": [],
            "warnings": [],
            "suggestions": []
        }

        if extension == ".py":
            self._analyze_python(content, report)

        elif extension == ".html":
            self._analyze_html(content, report)

        elif extension == ".js":
            self._analyze_javascript(content, report)

        elif extension == ".css":
            self._analyze_css(content, report)

        else:
            report["warnings"].append(
                "No specialized analyzer exists for this file type."
            )

        if report["errors"]:
            report["status"] = "errors_found"

        elif report["warnings"]:
            report["status"] = "needs_review"

        else:
            report["status"] = "no_basic_issues_found"

        return report

    # ---------------------------------------------
    # PYTHON ANALYSIS
    # ---------------------------------------------

    def _analyze_python(self, content, report):

        try:
            ast.parse(content)

            report["suggestions"].append(
                "Python syntax passed the AST parsing check."
            )

        except SyntaxError as error:

            report["errors"].append(
                f"Line {error.lineno}: {error.msg}"
            )

    # ---------------------------------------------
    # HTML ANALYSIS
    # ---------------------------------------------

    def _analyze_html(self, content, report):

        if not re.search(r"<html[\s>]", content, re.IGNORECASE):
            report["warnings"].append(
                "HTML document does not contain an html element."
            )

        if not re.search(r"<head[\s>]", content, re.IGNORECASE):
            report["warnings"].append(
                "HTML document does not contain a head element."
            )

        if not re.search(r"<body[\s>]", content, re.IGNORECASE):
            report["warnings"].append(
                "HTML document does not contain a body element."
            )

        report["suggestions"].append(
            "HTML received a basic structure check, not full validation."
        )

    # ---------------------------------------------
    # JAVASCRIPT ANALYSIS
    # ---------------------------------------------

    def _analyze_javascript(self, content, report):

        if not content.strip():
            report["warnings"].append(
                "JavaScript file is empty."
            )

        if "\x00" in content:
            report["errors"].append(
                "Unexpected null character found."
            )

        report["suggestions"].append(
            "For complete JavaScript syntax validation, use a dedicated parser."
        )

    # ---------------------------------------------
    # CSS ANALYSIS
    # ---------------------------------------------

    def _analyze_css(self, content, report):

        if not content.strip():
            report["warnings"].append(
                "CSS file is empty."
            )

        if content.count("{") != content.count("}"):
            report["errors"].append(
                "CSS opening and closing braces do not match."
            )

        report["suggestions"].append(
            "CSS received a basic structural check."
        )

    # ---------------------------------------------
    # PROJECT ANALYSIS
    # ---------------------------------------------

    def analyze_project(self, project_name):
        """Analyze all files in a project."""

        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}", project_name):
            raise ValueError("Invalid project name.")

        project_path = self._validate_path(project_name)

        if not project_path.is_dir() or project_path.is_symlink():
            raise FileNotFoundError("Project not found.")

        files = sorted(
            path for path in project_path.rglob("*")
            if path.is_file() and not path.is_symlink()
        )

        if len(files) > self.MAX_PROJECT_FILES:
            raise ValueError("Project contains too many files.")

        reports = []

        for path in files:

            relative = str(path.relative_to(self.workspace))

            reports.append(
                self.analyze_file(relative)
            )

        return {
            "project": project_name,
            "total_files": len(reports),
            "files": reports,
            "total_errors": sum(
                len(item["errors"]) for item in reports
            ),
            "total_warnings": sum(
                len(item["warnings"]) for item in reports
            )
        }
        
