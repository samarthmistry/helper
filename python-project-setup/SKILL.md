---
name: python-project-setup
description: Use this skill when the user asks to set up, initialize, scaffold, or bootstrap a new greenfield Python project using uv, ruff, ty, pytest, hypothesis, and project-scoped Antigravity hooks.
disable-model-invocation: false
---

# Python Project Setup

Automates greenfield Python project setup with `uv`-managed Python, exact dependency pinning, preconfigured tooling (`ruff`, `ty`, `pytest`, `pytest-cov`, `pytest-randomly`, `hypothesis`, `prek`), workspace directories, `.agents/AGENTS.md`, git pre-commit hooks, and selectively installed Antigravity hooks.

## Defaults

- **Python:** `3.15` (`requires-python = "==3.15.*"`, uv-managed)
- **Project type:** Library (`uv init --lib`; pass `--app` for a packaged application)
- **Dev dependencies (`[dependency-groups] dev`):** `ruff`, `ty`, `pytest`, `pytest-cov`, `pytest-randomly`, `hypothesis`, `prek`
- **Tool configs:** [pyproject-tools.toml](./resources/pyproject-tools.toml)
- **Hooks:** `python-quality-checks` from [CATALOG.md](./resources/hooks/CATALOG.md)
- **Workspace dirs & `.gitignore`:** `docs/adr/`, `tests/`, `.refs/`, `.notes/` plus testing/coverage and workflow `.gitignore` entries

## Procedure

### 1. Confirm Inputs
Check what the user already provided and briefly confirm any non-default choices before running the script:
- Target directory (default: current workspace directory; must be greenfield without an existing `pyproject.toml`)
- Project name and short description (optional; `uv init` derives the name from the directory if omitted)
- Python version (default: `3.15`) and library (default) vs. app (`--app`)
- Hooks to install from [CATALOG.md](./resources/hooks/CATALOG.md) (default: `python-quality-checks`; use `--no-hooks` to skip)

If the user already specified everything or asked for defaults, proceed directly.

### 2. Run the Bootstrap Script
Execute [bootstrap.py](./scripts/bootstrap.py) with `uv`-managed Python (stdlib-only, no external dependencies):

```powershell
uv run --managed-python --no-project --python 3.15 ~/.gemini/config/skills/python-project-setup/scripts/bootstrap.py <target-dir> [options]
```

Common options:
- `--name <project-name>`
- `--description "<short description>"`
- `--python <major.minor>` (default: `3.15`)
- `--app` (for packaged applications)
- `--hook <name>` (repeatable; overrides the default hook list)
- `--no-hooks` (install no hooks)
- `--list-hooks` (print available catalog hooks)

The script handles `uv init`, `pyproject.toml` updates + `tomllib` validation, `uv add --dev`, starter `__init__.py` cleanup, directory creation, `.gitignore` updates, `.agents/AGENTS.md` rendering, selective hook installation into `.agents/`, `prek install` for git hooks, and final `prek validate-config` / `ruff` / `ty` verification.

### 3. Hand Off & Refine
Report the created project layout, pinned versions, and installed hooks, then offer to refine `.agents/AGENTS.md` (`<project_context>` and project-specific instructions) once the user is ready to define the project scope.
