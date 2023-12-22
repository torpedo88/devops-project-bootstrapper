"""Click CLI for the project bootstrapper."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import click

from bootstrapper.config import VALID_LANGUAGES, VALID_TYPES, ProjectConfig
from bootstrapper.generator import ProjectGenerator
from bootstrapper.templates import TemplateRegistry


@click.group()
@click.version_option()
def main() -> None:
    """DevOps Project Bootstrapper - scaffold production-ready services in seconds."""


@main.command()
@click.option("--name", type=str, default=None, help="Service name")
@click.option("--type", "service_type", type=click.Choice(VALID_TYPES), default=None, help="Service type")
@click.option("--language", type=click.Choice(VALID_LANGUAGES), default=None, help="Language")
@click.option("--output-dir", type=click.Path(), default=".", help="Output directory")
@click.option("--template-dir", type=click.Path(exists=True), default=None, help="Custom template directory")
@click.option("--interactive", is_flag=True, help="Prompt for all options interactively")
def create(
    name: Optional[str],
    service_type: Optional[str],
    language: Optional[str],
    output_dir: str,
    template_dir: Optional[str],
    interactive: bool,
) -> None:
    """Create a new service repository."""
    if interactive:
        name = name or click.prompt("Service name")
        service_type = service_type or click.prompt(
            "Service type", type=click.Choice(VALID_TYPES), default="api"
        )
        language = language or click.prompt(
            "Language", type=click.Choice(VALID_LANGUAGES), default="go"
        )
        output_dir = click.prompt("Output directory", default=output_dir)

    if not name:
        click.echo("Error: --name is required (or use --interactive)", err=True)
        sys.exit(1)

    config = ProjectConfig(
        name=name,
        service_type=service_type or "api",
        language=language or "go",
    )

    try:
        generator = ProjectGenerator(config, template_dir=template_dir)
        files = generator.generate(output_dir=output_dir)
        click.echo(f"Created {len(files)} files in {output_dir}/{name}/")
        for f in files:
            click.echo(f"  {f}")
    except (ValueError, FileNotFoundError) as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)


@main.command("list-templates")
@click.option("--template-dir", type=click.Path(exists=True), default=None, help="Custom template directory")
def list_templates(template_dir: Optional[str]) -> None:
    """List all available templates."""
    registry = TemplateRegistry(template_dir)
    templates = registry.list_all()
    if not templates:
        click.echo("No templates found.")
        return
    for t in templates:
        click.echo(f"  {t.key:20s} {t.description}")


@main.command()
@click.argument("project_dir", type=click.Path(exists=True))
def validate(project_dir: str) -> None:
    """Validate a generated project directory."""
    path = Path(project_dir)
    errors: list[str] = []

    expected = ["Dockerfile", "Makefile", ".gitignore"]
    for fname in expected:
        if not (path / fname).exists():
            errors.append(f"Missing expected file: {fname}")

    helm_dir = path / "helm"
    if helm_dir.is_dir():
        for fname in ["Chart.yaml", "values.yaml"]:
            if not (helm_dir / fname).exists():
                errors.append(f"Missing Helm file: helm/{fname}")
    else:
        errors.append("Missing helm/ directory")

    if errors:
        click.echo("Validation failed:")
        for e in errors:
            click.echo(f"  - {e}")
        sys.exit(1)
    else:
        click.echo("Validation passed.")


if __name__ == "__main__":
    main()
