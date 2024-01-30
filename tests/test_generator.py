"""Tests that templates render correctly through the generator."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from bootstrapper.config import ProjectConfig
from bootstrapper.generator import ProjectGenerator

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    return tmp_path / "output"


@pytest.mark.parametrize(
    "language,expected_file",
    [
        ("go", "main.go"),
        ("python", "main.py"),
        ("node", "index.js"),
    ],
)
def test_generate_creates_entry_point(
    output_dir: Path, language: str, expected_file: str
) -> None:
    config = ProjectConfig(name="test-svc", service_type="api", language=language)
    generator = ProjectGenerator(config, template_dir=TEMPLATES_DIR)
    files = generator.generate(output_dir=output_dir)

    entry = output_dir / "test-svc" / expected_file
    assert entry.exists(), f"Expected {entry} to exist"
    assert entry in files


@pytest.mark.parametrize("language", ["go", "python", "node"])
def test_generate_creates_common_files(output_dir: Path, language: str) -> None:
    config = ProjectConfig(name="my-api", service_type="api", language=language)
    generator = ProjectGenerator(config, template_dir=TEMPLATES_DIR)
    generator.generate(output_dir=output_dir)

    base = output_dir / "my-api"
    assert (base / "Dockerfile").exists()
    assert (base / "Makefile").exists()
    assert (base / ".gitignore").exists()
    assert (base / "helm" / "Chart.yaml").exists()
    assert (base / "helm" / "values.yaml").exists()
    assert (base / "helm" / "templates" / "deployment.yaml").exists()
    assert (base / "helm" / "templates" / "service.yaml").exists()
    assert (base / "helm" / "templates" / "hpa.yaml").exists()
    assert (base / ".github" / "workflows" / "ci.yml").exists()
    assert (base / "terraform" / "main.tf").exists()


@pytest.mark.parametrize("language", ["go", "python", "node"])
def test_project_name_rendered_in_files(output_dir: Path, language: str) -> None:
    config = ProjectConfig(name="payments-api", service_type="api", language=language)
    generator = ProjectGenerator(config, template_dir=TEMPLATES_DIR)
    generator.generate(output_dir=output_dir)

    chart = (output_dir / "payments-api" / "helm" / "Chart.yaml").read_text()
    assert "payments-api" in chart


def test_generate_missing_template_raises(output_dir: Path) -> None:
    config = ProjectConfig(name="x", service_type="worker", language="go")
    generator = ProjectGenerator(config, template_dir=TEMPLATES_DIR)
    with pytest.raises(ValueError, match="No template found"):
        generator.generate(output_dir=output_dir)


def test_config_validation() -> None:
    with pytest.raises(ValueError):
        ProjectConfig(name="", service_type="api", language="go")
    with pytest.raises(ValueError):
        ProjectConfig(name="x", service_type="invalid", language="go")
    with pytest.raises(ValueError):
        ProjectConfig(name="x", service_type="api", language="rust")
