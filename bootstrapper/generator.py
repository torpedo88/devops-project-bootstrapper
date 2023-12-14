"""Core project generator using Jinja2 templates."""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from bootstrapper.config import ProjectConfig
from bootstrapper.templates import TemplateRegistry


class ProjectGenerator:
    """Renders a project template into a fully scaffolded directory."""

    BINARY_EXTENSIONS = frozenset({".png", ".jpg", ".ico", ".woff", ".woff2", ".ttf"})

    def __init__(
        self,
        config: ProjectConfig,
        template_dir: Optional[str | Path] = None,
    ) -> None:
        self.config = config
        self.registry = TemplateRegistry(template_dir)

    def generate(self, output_dir: str | Path = ".") -> list[Path]:
        """Generate the project and return a list of created file paths."""
        meta = self.registry.get(self.config.template_key)
        if meta is None:
            raise ValueError(
                f"No template found for '{self.config.template_key}'. "
                f"Available: {[t.key for t in self.registry.list_all()]}"
            )

        source_root = meta.path / "{{cookiecutter.name}}"
        if not source_root.is_dir():
            raise FileNotFoundError(f"Template source directory not found: {source_root}")

        dest_root = Path(output_dir) / self.config.name
        dest_root.mkdir(parents=True, exist_ok=True)

        context = self.config.as_template_context()
        created: list[Path] = []

        for dirpath, _dirnames, filenames in os.walk(source_root):
            rel_dir = Path(dirpath).relative_to(source_root)
            target_dir = dest_root / self._render_path(str(rel_dir), context)
            target_dir.mkdir(parents=True, exist_ok=True)

            for filename in filenames:
                src_file = Path(dirpath) / filename
                rendered_name = self._render_path(filename, context)
                target_file = target_dir / rendered_name

                if src_file.suffix in self.BINARY_EXTENSIONS:
                    shutil.copy2(src_file, target_file)
                else:
                    content = self._render_file(src_file, context)
                    target_file.write_text(content)

                created.append(target_file)

        return sorted(created)

    def _render_file(self, path: Path, context: dict) -> str:
        """Render a single template file through Jinja2."""
        env = Environment(
            loader=FileSystemLoader(str(path.parent)),
            undefined=StrictUndefined,
            keep_trailing_newline=True,
        )
        template = env.get_template(path.name)
        return template.render(**context)

    @staticmethod
    def _render_path(path_str: str, context: dict) -> str:
        """Replace template variables in file/directory names."""
        result = path_str
        for key, value in context.items():
            result = result.replace(f"{{{{cookiecutter.{key}}}}}", str(value))
            result = result.replace(f"{{{{{key}}}}}", str(value))
        return result
