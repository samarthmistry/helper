<project_context>
- `fitness_tracker` is a Python app for tracking my personal fitness.
- It is managed by `uv` (`pyproject.toml`, `uv.lock`, `.venv/`).

## Directory Layout
- `src/fitness_tracker/`: Application source code.
- `tests/`: Test suite.
- `docs/`: Project documentation.
- `docs/adr/`: Architecture Decision Records (ADRs). Consult them before making architectural changes, and propose a new ADR for significant architectural decisions.
- `.refs/`: Reference materials (READ-ONLY; DO NOT MODIFY).
- `.notes/`: User's personal notes (DO NOT READ).
</project_context>

<code_requirements>
- Target Python >=3.15 exclusively; no compatibility shims for older versions.
- Prefer simple, direct implementations; avoid speculative abstractions without concrete current callers.

## Typing
- The code must be type-complete.
- Use `X | None` and built-in generics (not `typing.Optional`/`List`/`Dict`), `def f[T]` (with defaults: `def f[T = int]`), `type X = ...`, and `typing.TypeIs` over `TypeGuard` (use `TypeGuard` only when the narrowed type isn't a subtype of the input, or you don't want the negative branch narrowed).
- Don't use `from __future__ import annotations` or quoted forward references.

## Imports
- Default to module-scope lazy imports (`lazy import x`, `lazy from x import y`). Keep imports eager if they have import-time side effects, are used at import time (base classes, decorators, module-level calls), or sit inside `try/except ImportError`.
- Avoid function-local imports and `if TYPE_CHECKING:` (reserve `TYPE_CHECKING` only for packages not installed at runtime).
- When re-exporting a symbol, use an explicit alias (`from x import y as y`) unless it is listed in `__all__`, because `ruff` removes bare re-exports during lint fixes.

## Error Handling & Logging
- Fail fast on invalid state or data. Only catch specific exceptions you can meaningfully handle; let unexpected exceptions propagate instead of silently swallowing them.
- Use stdlib `logging` with a module-level `logger = logging.getLogger(__name__)`.

## Tests

### When to add one
- Test new public behavior and meaningful behavioral bug fixes. Every test must guard against a meaningful behavioral regression, so never add a tautological one, or one just because code changed or to hit a branch.
- Check existing tests first, and extend or parametrize them rather than duplicating.
- Verify that a bug-fix regression test fails without the fix. Writing that failing test first is preferred for logic or state bugs, but not mandatory.

### What to test
- Test contracts at the highest stable interface. Test a lower-level helper directly only when it owns a distinct invariant, boundary, or failure mode that can't be proven cleanly from above.
- Don't re-test stdlib or third-party behavior; test only how this code configures, constrains, or responds to it.
- Assert on observable outcomes, not private call sequences, intermediate structures, or other implementation details, so behavior-preserving refactors don't break tests.

### How to write it
- Write idiomatic, type-annotated `pytest`. For example-based contracts, workflows, and discrete edge cases, use plain functions, native `assert`, fixtures, and `parametrize`. For invariants, parsers, and calculations over broad input spaces, use `hypothesis`.
- Use real objects, `tmp_path`, and lightweight fakes. Mock only at external boundaries (e.g. network, clock) to isolate I/O or nondeterminism, or when the interaction itself is part of the contract.

## Documentation
- Treat code comments and `docs/` as living documentation: keep them up to date with code changes, and describe only the current state, without referencing previous code or change history. The only exception is ADRs, which may record dropped approaches under Considered Options.
- Write Google-style docstrings for all public modules, classes, functions, and methods, documenting every applicable section: `Args`, `Returns`/`Yields`, `Raises`, and `Attributes`. Include `Examples` when useful.
  - Leave types out of docstrings; the annotations already carry them.
  - Skip docstrings on trivial private helpers and self-evident tests. For non-trivial tests, fixtures, and test helpers, write a concise summary docstring explaining the intent or scenario; structured sections are optional in `tests/`.

## Modern Python Idioms
- Use `frozendict` for immutable mappings and `sentinel("NAME")` instead of `object()` (usable directly in type annotations).
- Use `[*x for x in xs]` to flatten eagerly and `(*x for x in xs)` to flatten lazily (parenthesize when passing to a call) rather than `itertools.chain.from_iterable`.
- Use `except A, B:` without parentheses (parentheses are still required with `as`).
- Omit redundant `encoding="utf-8"` on `open()` and `pathlib` calls for UTF-8 data.
- Use `match` to destructure or dispatch on the shape of data (dataclasses, tuples, sequences, dict payloads, type + attributes). Use dotted names (`Color.RED`) for constants in patterns, since bare names capture. End enum/union matches with `case _: assert_never(x)`. Use `if/elif` or a dict for plain scalar equality.
- Use `:=` only when it removes a duplicated call or extra line (`if m := rx.search(s):`, `while chunk := f.read(n):`, reusing a value in a comprehension filter). Don't use it as a standalone statement or nested in complex expressions.
</code_requirements>

<working_instructions>
- Run project tools, scripts, and commands with `uv run`.
- If a requirement is ambiguous or there's a meaningful architectural trade-off, ask the user before implementing.
- Always ask the user before adding a new dependency. When approved, use `uv add` (it is configured to pin exact versions automatically).

## Quality Checks
- When you finish your turn, a hook runs `ruff` and `ty`, auto-fixes what it can, and reports any remaining issues.
- Leave `ruff` and `ty` to the hook: don't run them yourself, even to verify your work, and don't end your turn early just to trigger it.
- If the hook reports issues, fix them properly and end your turn again. If it reports nothing, you are done.
- Don't loosen tool config, and don't use ignore comments (`# noqa`, `# ty: ignore`, `# type: ignore`) or type escape hatches (`typing.Any`, `typing.cast`) unless strictly unavoidable. When unavoidable, add a brief inline explanation and scope any ignore comment to the specific rule (e.g. `# noqa: E501`, `# ty: ignore[rule-name]`).
</working_instructions>
