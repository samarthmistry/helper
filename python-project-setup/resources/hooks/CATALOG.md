# Master Hook Catalog

Reusable project-scoped Antigravity hooks stored here are selectively copied into each new project's `.agents/hooks/<name>/` directory and wired into `.agents/hooks.json` by `scripts/bootstrap.py`.

## Available Hooks

| Name | Event | Default | Prerequisites | Summary |
| :--- | :--- | :--- | :--- | :--- |
| `python-quality-checks` | `Stop` | Yes | `uv`, `ruff`, `ty` | Runs `ruff check --fix`, `ruff format`, and `ty check` on idle turn completion and feeds failures back to the agent (max 3 cycles). See [ADR-001](./python-quality-checks/files/ADR-001-stop-quality-hook.md). |

## Adding a New Hook

1. Create a folder `resources/hooks/<hook-name>/`.
2. Add `hook.json` containing the top-level hook entry object to merge into `.agents/hooks.json`.
3. Put all files to copy into `.agents/hooks/<hook-name>/` (scripts, ADRs, helpers) inside `files/`.
4. Document the new hook in the table above.
