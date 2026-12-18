
"""JARVIS AI - Developer Engine 1.0."""

import ast
import re
from pathlib import Path


class DeveloperEngine:
    """Analyzes project files without executing generated code."""

    def __init__(self, workspace="workspace"):
        self.workspace = Path(workspace).resolve()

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

    def analyze_file(self, filename):
        """Analyze one file using safe static checks."""

        path = self._validate_path(filename)

        if not path.is_file():
            raise FileNotFoundError("File not found.")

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

    def _analyze_python(self, content, report):
        """Check Python syntax without executing the program."""

        try:
            ast.parse(content)
            report["suggestions"].append(
                "Python syntax passed the AST parsing check."
            )

        except SyntaxError as error:
            report["errors"].append(
                f"Line {error.lineno}: {error.msg}"
            )

    def _analyze_html(self, content, report):
        """Perform basic HTML structure checks."""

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

    def _analyze_javascript(self, content, report):
        """Perform basic JavaScript checks."""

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

    def _analyze_css(self, content, report):
        """Check basic CSS brace balance."""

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

    def analyze_project(self, project_name):
        """Analyze all supported files in a project."""

        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}", project_name):
            raise ValueError("Invalid project name.")

        project_path = self._validate_path(project_name)

        if not project_path.is_dir():
            raise FileNotFoundError("Project not found.")

        files = sorted(
            path for path in project_path.rglob("*")
            if path.is_file() and not path.is_symlink()
        )

        if len(files) > 100:
            raise ValueError("Project contains too many files.")

        reports = []

        for path in files:
            relative = str(path.relative_to(self.workspace))
            reports.append(self.analyze_file(relative))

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
                        
