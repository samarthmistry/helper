# ADR-001: Turn-Completion Python Quality Hook

- **Status:** Accepted
- **Date:** 2026-12-12
- **Files:**
  - `.agents/hooks.json`
  - `.agents/hooks/python-quality-checks/check_on_stop.py`

## Context

Modern Python projects managed with `uv`, `ruff`, and `ty` rely on consistent formatting, lint rules, and static type checking to maintain code quality.

To enforce these checks automatically without relying on the agent to remember to run them manually, we need a reusable, workspace-scoped Antigravity hook that validates the project whenever an agent finishes a turn and feeds any failures back to the agent for repair. This design assumes a `uv`-managed Python 3.12+ project with `ruff` and `ty` available in the project environment.

## Decision

Configure a workspace `Stop` hook in `.agents/hooks.json` that executes `.agents/hooks/python-quality-checks/check_on_stop.py` via `uv run -q --project .. python hooks/python-quality-checks/check_on_stop.py` (60s timeout).

### 1. Trigger Conditions
- Run checks only on normal idle turn completion: `terminationReason == "NO_TOOL_CALL"` and `fullyIdle` is not `false`.
- Skip checks (return `{"decision": "stop"}`) on cancellations, errors, invocation/token limits, malformed input, or pauses while background tasks/subagents are running.

### 2. Check Order and Aggregation
Run checks in this order:
1. `ruff check --fix`
2. `ruff format`
3. `ty check --no-progress --color never`

Rationale:
- `ruff check --fix` cleans up auto-fixable lint/import issues first so `ty` checks the post-fix code.
- `ruff format` runs immediately after `ruff check --fix` (per Ruff's recommendation) and before `ty check` so `ty`'s reported line/column numbers match the formatted files on disk.
- Because `ty check` is read-only, any subsequent edits the agent makes to fix type errors are autofixed and formatted on the next hook cycle.
- All three steps run per cycle and non-zero outputs (`stdout` + `stderr` merged) are aggregated into one `reason` payload (truncated at 12,000 characters) so the agent can resolve lint and type errors in a single pass.

### 3. Retry Limit and Final-Pass Formatting
- Cap blocking retries at `MAX_CYCLES = 3` using Antigravity's 0-indexed `executionNum` (`0`, `1`, `2` → cycles `1/3`, `2/3`, `3/3`).
- Most lint/type errors resolve in 1–2 cycles; 3 cycles allows for cascading type errors without risking runaway loops on unresolvable issues.
- When `executionNum >= 3`, run `ruff check --fix` and `ruff format` one final time without blocking and return `{"decision": "stop"}`. This ensures edits made during the 3rd fix attempt still end up autofixed and formatted on disk.

### 4. Continuation Prompt
When blocking turn completion (`{"decision": "continue", "reason": ...}`), instruct the agent to:
- Fix the reported issues.
- Provide a complete final response to the user's request (since Antigravity collapses pre-check responses in interactive chats and only returns the final message from subagents).
- Avoid mentioning the hook check or lint/type fixes unless relevant to the user's request.

### 5. Subprocess Invocation
- The outer `hooks.json` command uses `uv run -q --project ..` so `.venv` is synced once per hook invocation if `pyproject.toml` or `uv.lock` changed.
- Inner checks invoke `uv run -q --no-sync` to avoid redundant sync checks while keeping the script simple, readable, and cross-platform.

### 6. Stateless Execution (No File-Edit Gating)
- Keep the hook stateless (`Stop` only) rather than pairing it with a `PostToolUse` dirty flag.

## Alternatives Considered

- **Order: `ty check` → `ruff check --fix` → `ruff format`:** Rejected because `ruff check --fix` can modify code after `ty` has already run, and `ruff format` can shift line numbers referenced in `ty` diagnostics.
- **Inner invocation via `python -m`:** Rejected because spawning three extra Python interpreters adds ~450 ms of startup overhead on Windows compared to `uv run --no-sync`.
- **Inner invocation via direct `.venv` binary lookup (`shutil.which`):** Fastest (~130 ms faster than `uv run --no-sync`), but adds path-resolution logic for a negligible gain at turn completion.
- **Gating on file edits via `PostToolUse` (`write_file|edit_file`) + scratch flag:** Avoids running checks on read-only turns when broken WIP code exists on disk, but misses edits made through `run_command` (e.g., `uv add`, `git`, scripts) unless `run_command` is also hooked, and adds state management plus per-tool-call overhead.
- **Higher retry limit (> 3 cycles):** Unlikely to resolve issues that persist past 3 attempts and risks unnecessary token usage.

## Consequences

### Positive
- Enforces formatting, safe lint fixes, and type checking automatically across both main turns and subagents.
- Simple, stateless, self-contained (~100-line) script with no external state files and zero per-tool-call overhead.
- Catches edits regardless of whether they came from `edit_file`, `write_file`, or `run_command`.
- Seamless UX: users receive a single complete final response without noisy hook chatter.

### Trade-offs
- Adds ~0.5–0.6s of latency on normal idle turn completion.
- If a user manually leaves broken WIP Python code in the working tree while asking an unrelated read-only question, the hook will trigger and ask the agent to fix those errors.
