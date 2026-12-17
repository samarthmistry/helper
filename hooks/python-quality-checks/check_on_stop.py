import json
import os
import subprocess
import sys
from pathlib import Path

type Check = tuple[str, tuple[str, ...]]

MAX_CYCLES = 3
MAX_LOG_CHARS = 12_000
PROJECT_ROOT = Path(__file__).resolve().parents[3]

AUTOFIX_CHECKS: tuple[Check, ...] = (
    ("ruff check --fix", ("ruff", "check", "--fix")),
    ("ruff format", ("ruff", "format")),
)
CHECKS: tuple[Check, ...] = (
    *AUTOFIX_CHECKS,
    ("ty check", ("ty", "check", "--no-progress", "--color", "never")),
)


def _run_check(name: str, args: tuple[str, ...], env: dict[str, str]) -> str | None:
    completed = subprocess.run(
        ["uv", "run", "-q", "--no-sync", *args],
        cwd=PROJECT_ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode == 0:
        return None
    output = completed.stdout.strip() or "(no output)"
    return f"### {name} (exit code {completed.returncode})\n{output}"


def _continue_reason(raw: str) -> str | None:
    if not raw.strip():
        return None
    try:
        parsed: object = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(parsed, dict):
        return None

    if parsed.get("terminationReason") != "NO_TOOL_CALL":
        return None
    if parsed.get("fullyIdle") is False:
        return None

    exec_obj: object = parsed.get("executionNum", 0)
    execution_num = (
        exec_obj if isinstance(exec_obj, int) and not isinstance(exec_obj, bool) else 0
    )

    env = {**os.environ, "NO_COLOR": "1", "PYTHONUTF8": "1"}
    if execution_num >= MAX_CYCLES:
        for name, args in AUTOFIX_CHECKS:
            _run_check(name, args, env)
        return None

    failures = [
        err for name, args in CHECKS if (err := _run_check(name, args, env)) is not None
    ]
    if not failures:
        return None

    logs = "\n\n".join(failures)
    if len(logs) > MAX_LOG_CHARS:
        logs = f"{logs[:MAX_LOG_CHARS]}\n... [output truncated]"

    cycle = execution_num + 1
    return (
        f"Turn-completion checks failed (cycle {cycle}/{MAX_CYCLES}). "
        "Fix the issues below, then provide your complete final response to the "
        "user's request. Earlier responses before this check are collapsed, so "
        "include everything the user needs—and unless relevant to their request, "
        "don't mention this check or the lint/type fixes.\n\n"
        f"{logs}"
    )


def main() -> None:
    reason = _continue_reason(sys.stdin.read())
    payload = (
        {"decision": "continue", "reason": reason}
        if reason is not None
        else {"decision": "stop"}
    )
    print(json.dumps(payload))


if __name__ == "__main__":
    main()
