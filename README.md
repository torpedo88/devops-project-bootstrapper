# DevOps Project Bootstrapper

## Why I Built This

Every new microservice at a growing organization follows the same painful ritual: someone copies an existing repo, spends two days ripping out business logic, fixing CI pipelines that reference the old service name, updating Helm values, adjusting Dockerfiles, and wiring up Terraform. By the time the service is "ready," the team has burned 2-3 engineering days on pure boilerplate.

**This tool reduces that to seconds.**

## Problem Statement

Production-grade services require a surprising amount of infrastructure scaffolding:

- **CI/CD pipelines** - lint, test, build, push, deploy
- **Containerization** - multi-stage Dockerfiles with security best practices
- **Kubernetes manifests** - Helm charts with health probes, resource limits, HPA, security contexts
- **Infrastructure as Code** - Terraform skeletons for cloud resources
- **Standard tooling** - Makefiles, linters, gitignore, dependency management

Teams either copy-paste from existing repos (introducing drift and stale patterns) or build from scratch (wasting days). Neither approach scales.

## Architecture

```
bootstrapper/
  cli.py          Click-based CLI with create, list-templates, validate commands
  generator.py    Jinja2-powered project generator
  templates.py    Template registry and discovery
  config.py       Typed project configuration

templates/
  go-api/         Go HTTP service template
  python-api/     FastAPI service template
  node-api/       Express service template
```

**Flow:**

1. User runs `bootstrapper create --name my-svc --type api --language go`
2. CLI resolves the matching template from the registry
3. Generator renders every file through Jinja2 with project config as context
4. Output is a fully wired, ready-to-push repository

## Usage

### Install

```bash
pip install -e .
```

### Create a service

```bash
# Non-interactive
bootstrapper create --name payments-api --type api --language go --output-dir ./out

# Interactive mode
bootstrapper create --interactive

# List available templates
bootstrapper list-templates

# Validate generated output
bootstrapper validate ./out/payments-api
```

### Programmatic usage

```python
from bootstrapper.config import ProjectConfig
from bootstrapper.generator import ProjectGenerator

config = ProjectConfig(name="payments-api", service_type="api", language="go")
generator = ProjectGenerator(config)
files = generator.generate(output_dir="./out")
```

## Design Tradeoffs

| Decision | Alternative | Why |
|---|---|---|
| **Jinja2 over Cookiecutter** | Cookiecutter wraps Jinja2 but adds opinions about prompts and hooks that conflict with our CLI design. Raw Jinja2 gives full control over rendering. |
| **Click over argparse** | Click provides better composability, automatic help generation, and cleaner code for multi-command CLIs. |
| **Template directories over a database** | Templates are plain files in a directory. This makes them easy to version, review in PRs, and extend without touching generator code. |
| **Dataclass config over dict** | Type safety catches misconfiguration at development time rather than at render time deep inside Jinja2. |
| **Helm over raw K8s manifests** | Helm is the de facto standard for parameterized Kubernetes deployments. Teams already know it. |
| **Multi-stage Docker builds** | Reduces final image size by 60-80% and avoids shipping build tools into production. |

## Adoption Guide

### Adding a new template

1. Create a directory under `templates/` (e.g., `templates/rust-api/`)
2. Add a `template.yaml` with metadata:
   ```yaml
   name: rust-api
   description: Rust Actix-web API service
   language: rust
   type: api
   ```
3. Create a `{{cookiecutter.name}}/` directory with your files
4. Use `{{ project_name }}`, `{{ language }}`, `{{ service_type }}` variables in any file
5. Run `bootstrapper validate` against a test render

### Customizing existing templates

Templates are plain Jinja2. Fork the template directory, modify files, and point `--template-dir` at your custom location.

### CI Integration

```yaml
# In your platform team's CI
- name: Bootstrap service
  run: |
    pip install devops-project-bootstrapper
    bootstrapper create --name $SERVICE_NAME --type $SERVICE_TYPE --language $LANGUAGE --output-dir ./generated
    cd ./generated/$SERVICE_NAME && make lint test
```
