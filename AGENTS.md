<project_context>
- [project-name] is a Python app for [purpose].
- It is managed by `uv` (`pyproject.toml`, `uv.lock`, `.venv/`).

## Directory Layout
- `src/fitness_tracker/`: Application source code.
- `tests/`: Test suite.
- `docs/`: Project documentation.
- `docs/adr/`: Architecture Decision Records (ADRs). Consult them before making architectural changes, and propose a new ADR for significant architectural decisions.
- `.refs/`: Reference materials (READ-ONLY; DO NOT MODIFY).
</project_context>

<code_requirements>
- Target Python 3.15 exclusively; no compatibility shims for older versions.
- Prefer simple, direct implementations; avoid speculative abstractions without concrete current callers.

## Modern Python Idioms
- Use `frozendict` for immutable mappings and `sentinel("NAME")` instead of `object()` (usable directly in type annotations).
- Use `[*x for x in xs]` to flatten eagerly and `(*x for x in xs)` to flatten lazily (parenthesize when passing to a call) rather than `itertools.chain.from_iterable`.
- Use `except A, B:` without parentheses (parentheses are still required with `as`).
- Omit redundant `encoding="utf-8"` on `open()` and `pathlib` calls for UTF-8 data.

## Typing
- The code MUST be type-complete.
- Use `X | None`, built-in generics, `def f[T]`, `type X = ...`, and `typing.TypeIs` over `TypeGuard` (use `TypeGuard` only when the narrowed type isn't a subtype of the input, or you don't want the negative branch narrowed).
- Do NOT use `typing.Optional`/`List`/`Dict`, `typing_extensions`, `from __future__ import annotations`, or quoted forward references.

## Imports
- Default to module-scope lazy imports (`lazy import x`, `lazy from x import y`). Keep imports eager if they have import-time side effects, are used at import time (base classes, decorators, module-level calls), or sit inside `try/except ImportError`.
- Avoid function-local imports and `if TYPE_CHECKING:` (reserve `TYPE_CHECKING` only for packages not installed at runtime).
- When re-exporting a symbol, ALWAYS use an explicit alias (`from x import y as y`) unless it is listed in `__all__`, because `ruff` removes bare re-exports during lint fixes.

## Error Handling & Logging
- Fail fast on invalid state or data. Only catch specific exceptions you can meaningfully handle; let unexpected exceptions propagate instead of silently swallowing them.
- Use stdlib `logging` with a module-level `logger = logging.getLogger(__name__)`.

## Tests
- New public behavior and bug fixes get tests. Start a bug fix with a failing regression test.
- Write idiomatic `pytest` (plain functions, native `assert`, fixtures, `parametrize`) for example-based contracts, workflows, and discrete edge cases. Use `hypothesis` for invariants, parsers, and calculations over broad input spaces.
- Check existing tests first: extend or parametrize them rather than duplicating. Add a test only when it guards against a meaningful behavioral regression, never a tautological one or one written just because code changed or to hit a branch.
- Test contracts at the highest stable interface. Test a lower-level helper directly only when it owns a distinct invariant, boundary, or failure mode that cannot be proven cleanly from above.
- Assert on observable outcomes rather than private call sequences, intermediate structures, or implementation details, so behavior-preserving refactors don't break tests.
- Prefer real objects, `tmp_path`, and lightweight fakes over mocks. Mock only at external dependency boundaries (e.g. network, clock) to isolate I/O or nondeterminism, or when the interaction itself is part of the contract.
- Don't re-test stdlib or third-party behavior; test only how this code configures, constrains, or responds to it.
- Type-annotate tests like any other code.

## Documentation
- Treat code comments and `docs/` as living documentation: keep them up to date with code changes, and NEVER reference previous code state or change history.
  - Exception: ADRs may record dropped approaches under Considered Options.
- Write Google-style docstrings for all public modules, classes, functions, and methods; skip boilerplate on trivial private helpers and self-evident tests.
  - Document all applicable docstring sections: `Args`, `Returns`/`Yields`, `Raises`, and `Attributes`; include `Examples` when useful.
  - Do NOT include types in docstrings since the code is type-annotated.
</code_requirements>

<working_instructions>
- Run project tools, scripts, and commands with `uv run`.
- If a requirement is ambiguous or there's a meaningful architectural trade-off, ask the user before implementing.
- Do NOT add new dependencies without user confirmation. When approved, use `uv add` (it is configured to pin exact versions automatically).

## Quality Checks
- When you finish your turn, a hook runs `ruff` and `ty`, auto-fixes what it can, and reports any remaining issues.
- Do NOT run `ruff` or `ty` manually (not even to verify your work), and do NOT end your turn early just to trigger the hook.
- If the hook reports issues, fix them properly and end your turn again. If it reports nothing, you are done.
- NEVER loosen tool config, and do NOT use ignore comments (`# noqa`, `# ty: ignore`, `# type: ignore`) or type escape hatches (`typing.Any`, `typing.cast`) unless strictly unavoidable. When unavoidable, add a brief inline explanation and scope any ignore comment to the specific rule (e.g. `# noqa: E501`, `# ty: ignore[rule-name]`).
</working_instructions>
