"""Template validation tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrapper.templates import TemplateRegistry

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


@pytest.fixture
def registry() -> TemplateRegistry:
    return TemplateRegistry(TEMPLATES_DIR)


def test_discovers_all_templates(registry: TemplateRegistry) -> None:
    templates = registry.list_all()
    keys = {t.key for t in templates}
    assert "go-api" in keys
    assert "python-api" in keys
    assert "node-api" in keys


def test_get_existing_template(registry: TemplateRegistry) -> None:
    meta = registry.get("go-api")
    assert meta is not None
    assert meta.language == "go"
    assert meta.service_type == "api"


def test_get_missing_template(registry: TemplateRegistry) -> None:
    assert registry.get("rust-worker") is None


@pytest.mark.parametrize("key", ["go-api", "python-api", "node-api"])
def test_validate_template_no_errors(registry: TemplateRegistry, key: str) -> None:
    errors = registry.validate_template(key)
    assert errors == [], f"Template {key} has validation errors: {errors}"


def test_validate_missing_template(registry: TemplateRegistry) -> None:
    errors = registry.validate_template("nonexistent")
    assert len(errors) == 1
    assert "not found" in errors[0]


@pytest.mark.parametrize("key", ["go-api", "python-api", "node-api"])
def test_template_has_cookiecutter_dir(registry: TemplateRegistry, key: str) -> None:
    meta = registry.get(key)
    assert meta is not None
    cookiecutter_dir = meta.path / "{{cookiecutter.name}}"
    assert cookiecutter_dir.is_dir()


@pytest.mark.parametrize("key", ["go-api", "python-api", "node-api"])
def test_template_metadata_fields(registry: TemplateRegistry, key: str) -> None:
    meta = registry.get(key)
    assert meta is not None
    assert meta.name
    assert meta.description
    assert meta.language
    assert meta.service_type
