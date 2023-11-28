"""Typed project configuration."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

VALID_TYPES = ("api", "worker", "cronjob", "frontend")
VALID_LANGUAGES = ("go", "python", "node")


@dataclass(frozen=True)
class ProjectConfig:
    """Immutable configuration for a bootstrapped project."""

    name: str
    service_type: str = "api"
    language: str = "go"
    port: int = 8080
    namespace: str = "default"
    replicas: int = 2
    owner: str = "platform-team"
    description: str = ""
    extra: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("Project name is required")
        if self.service_type not in VALID_TYPES:
            raise ValueError(f"Invalid type '{self.service_type}', must be one of {VALID_TYPES}")
        if self.language not in VALID_LANGUAGES:
            raise ValueError(f"Invalid language '{self.language}', must be one of {VALID_LANGUAGES}")

    @property
    def template_key(self) -> str:
        """Return the template directory name for this config."""
        return f"{self.language}-{self.service_type}"

    def as_template_context(self) -> dict[str, str | int]:
        """Return a dict suitable for Jinja2 rendering."""
        ctx: dict[str, str | int] = {
            "project_name": self.name,
            "service_type": self.service_type,
            "language": self.language,
            "port": self.port,
            "namespace": self.namespace,
            "replicas": self.replicas,
            "owner": self.owner,
            "description": self.description or f"{self.name} {self.service_type}",
        }
        ctx.update(self.extra)
        return ctx
