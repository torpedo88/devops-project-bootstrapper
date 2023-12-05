"""Template registry and discovery."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml


@dataclass(frozen=True)
class TemplateMetadata:
    """Metadata for a project template."""

    name: str
    description: str
    language: str
    service_type: str
    path: Path

    @property
    def key(self) -> str:
        return f"{self.language}-{self.service_type}"


class TemplateRegistry:
    """Discovers and manages project templates from a directory."""

    def __init__(self, template_dir: Optional[str | Path] = None) -> None:
        if template_dir is None:
            template_dir = Path(__file__).parent.parent / "templates"
        self._dir = Path(template_dir)
        self._templates: dict[str, TemplateMetadata] = {}
        self._discover()

    def _discover(self) -> None:
        """Scan template directory for template.yaml files."""
        if not self._dir.is_dir():
            return
        for entry in sorted(self._dir.iterdir()):
            meta_file = entry / "template.yaml"
            if entry.is_dir() and meta_file.exists():
                meta = self._load_metadata(meta_file, entry)
                if meta:
                    self._templates[meta.key] = meta

    @staticmethod
    def _load_metadata(meta_file: Path, template_path: Path) -> Optional[TemplateMetadata]:
        """Parse template.yaml into TemplateMetadata."""
        try:
            with open(meta_file) as f:
                data = yaml.safe_load(f)
            return TemplateMetadata(
                name=data["name"],
                description=data.get("description", ""),
                language=data["language"],
                service_type=data["type"],
                path=template_path,
            )
        except (KeyError, yaml.YAMLError):
            return None

    def get(self, key: str) -> Optional[TemplateMetadata]:
        """Look up a template by key (e.g. 'go-api')."""
        return self._templates.get(key)

    def list_all(self) -> list[TemplateMetadata]:
        """Return all discovered templates."""
        return list(self._templates.values())

    def validate_template(self, key: str) -> list[str]:
        """Validate a template and return a list of errors (empty means valid)."""
        errors: list[str] = []
        meta = self.get(key)
        if meta is None:
            return [f"Template '{key}' not found"]

        cookiecutter_dir = meta.path / "{{cookiecutter.name}}"
        if not cookiecutter_dir.is_dir():
            errors.append(f"Missing {{{{cookiecutter.name}}}} directory in {meta.path}")

        if not (meta.path / "template.yaml").exists():
            errors.append("Missing template.yaml")

        if not meta.name:
            errors.append("Template name is empty")
        if not meta.language:
            errors.append("Template language is empty")

        return errors
