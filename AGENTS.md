<project_context>
- `<package_name>` is <one-sentence summary of what the project does and its primary goal>.
- Pre-release: breaking changes are fine; no backward compatibility required.
- It is a Python project managed with `uv` (`pyproject.toml`, `uv.lock`, `.venv/`).

## Directory Layout
- `src/<package_name>/`: source code.
- `tests/`: mirrors `src/`; shared fixtures in nearest `conftest.py`.
- `GLOSSARY.md`: canonical domain terms; avoid `_Avoid_` aliases.
- `docs/`:
  - `adr/`: read before architectural changes; add one for significant decisions.
- `.refs/`: READ-ONLY.
- `.agents/`: agent config and Stop hook; READ-ONLY.
- `.notes/`: DO NOT READ.
</project_context>

<code_requirements>
- Target Python >=3.15 exclusively; no compatibility shims for older versions.
- Prefer simple, direct implementations; avoid speculative abstractions without concrete current callers.

## Typing
- The code must be type-complete.
- Use `X | None` and built-in generics (not `typing.Optional`/`List`/`Dict`), `def f[T]` (with defaults: `def f[T = int]`), `type X = ...`, and `typing.TypeIs` over `TypeGuard` (use `TypeGuard` only when the narrowed type isn't a subtype of the input, or you don't want the negative branch narrowed).
- Don't use `from __future__ import annotations` or quoted forward references.

## Imports
- Default to eager absolute module-scope imports. Use `lazy import x` / `lazy from x import y` selectively in `src/` for `__init__.py` re-exports, CLI dispatch, heavy dependencies, and cycle/annotation deferral on functions, `Protocol`s, and `type` aliases.
- Keep imports eager for side-effectful or already-eager modules, `try/except`, and import-time evaluation: base classes, decorators, defaults, module-level calls, and `@dataclass` fields (except heavy or cyclic ones below; `@dataclass` loads `lazy import`s at class definition).
- Avoid function-local imports and `if TYPE_CHECKING:` (reserve `TYPE_CHECKING` for packages absent at runtime or heavy/cyclic `@dataclass` field types not inspected at runtime).
- Prefer `__all__` with grouped imports in barrel `__init__.py` files; otherwise use `from x import y as y`, because `ruff` removes bare re-exports.

## Error Handling & Logging
- Fail fast on invalid state or data. Only catch specific exceptions you can meaningfully handle; let unexpected exceptions propagate instead of silently swallowing them.
- Use stdlib `logging` with a module-level `logger = logging.getLogger(__name__)`.

## Tests

### When to add one
- Test new public behavior, invariants, and bug fixes. Every test must guard against a plausible, meaningful regression; a code change alone doesn't justify one.
- Confirm that regression tests fail without the fix.
- Skip boilerplate, static constants, catalog snapshots, hardcoded counts, mirrored literals, and guarantees `ty` already enforces. Still test runtime validation of external input.
- Don't re-test stdlib or third-party behavior; test how this code configures, constrains, or responds to it.

### Where to test
- Check existing tests first. Extend or parametrize tests of the same contract, and delete or consolidate obsolete or redundant ones.
- Own each contract once, at the highest stable interface that can prove it cleanly; for public parsers and pure logic, test them directly. In workflow/CLI tests, cover orchestration, errors, and structured output without re-proving that logic.
- Test private helpers or adapters only for a distinct invariant (e.g. cleanup, atomicity) that can't be proven cleanly from above.

### How to write it
- Focus each test on one contract or cohesive workflow, and name it for what it guarantees, not its change history ("remaining", "expanded", "fixed").
- Assert specific, observable outcomes (values, state, structured output, exception type/attributes), not private calls, internals, arbitrary bounds, or smoke checks.
- Assert message or prose text only when the wording matters for user-facing remediation, disambiguation, or redaction.
- Write type-annotated `pytest` as plain functions with native `assert`, fixtures for shared setup, and `parametrize` for cases of the same contract. Use `hypothesis` for invariants, parsers, and calculations over broad input spaces, without duplicating example tests.
- Prefer real objects, `tmp_path`, lightweight fakes, and builders with defaults over copied payloads.
- Don't compute expected values by re-implementing the code under test; use known examples or independent properties.
- Mock or monkeypatch only at external or failure boundaries, or when the interaction is the contract.

## Documentation
- Document contracts, invariants, and why—never mechanics the code already makes clear (don't narrate control flow).
- Check existing docs first and update them in place rather than creating overlapping files.
- Treat docstrings, comments, `README`, and `docs/` as living documentation: update or delete them in the same change whenever behavior, contracts, or assumptions change, and describe only the current state—never past implementations or change history. The only exception is ADRs, which may record dropped approaches under Considered Options.
- `README` and `docs/`: mental models, workflows, configuration, and cross-cutting architecture—not hand-maintained mirrors of code or API signatures.
- Visuals in `README` and `docs/`: add a visual if it can clarify structure, flow, or ownership faster than prose. Pick the smallest view, place it next to the text it supports, and include only the nodes, states, or boundaries needed:
  - Mermaid: component interactions, request/data flow, and state transitions.
  - Shallow directory tree: subsystem or package ownership (directories and roles, not exhaustive file listings).
  - Concise pseudocode or component/call sketches: core algorithms or key architectural/UI state boundaries where a brief sketch beats a paragraph.
- Inline comments: non-obvious why only—invariants, ordering constraints, trade-offs, or workarounds.

### Docstrings
- Write Google-style docstrings for all public modules, classes, functions, and methods.
- Cover the public contract: preconditions, side effects, units/formats, edge cases, and failure modes.
- Document every applicable section: `Args`, `Returns`/`Yields`, `Raises`, and `Attributes`. List only directly raised exceptions in `Raises`; note propagated contract exceptions in the summary prose (satisfies Ruff `extraneous-docstring-exception`). Include `Examples` when useful.
- Leave types out; the annotations already carry them.
- Skip trivial private helpers, self-evident tests, standard dunders, and unchanged overrides. When intent, preconditions, or invariants aren't obvious for private helpers or test code (tests, fixtures, helpers), write a concise summary; structured sections are optional there.

## Modern Python Idioms
- Use `frozendict` for immutable mappings and `sentinel("NAME")` instead of `object()` (usable directly in type annotations).
- Use `[*x for x in xs]` to flatten eagerly and `(*x for x in xs)` to flatten lazily (parenthesize when passing to a call) rather than `itertools.chain.from_iterable`.
- Use `except A, B:` without parentheses (parentheses are still required with `as`).
- Omit redundant `encoding="utf-8"` on `open()` and `pathlib` calls for UTF-8 data.
- Use `match` to destructure or dispatch on the shape of data (dataclasses, tuples, sequences, dict payloads, type + attributes) and for exhaustive enum/union dispatch. Use dotted names (`Color.RED`) for constants in patterns, since bare names capture. End enum/union matches with `case _: assert_never(x)`. Use `if/elif` or a dict for non-enum scalar equality.
- Use `:=` only when it removes a duplicated call or extra line (`if m := rx.search(s):`, `while chunk := f.read(n):`, reusing a value in a comprehension filter). Don't use it as a standalone statement or nested in complex expressions.
</code_requirements>

<working_instructions>
- Run project tools, scripts, and commands with `uv run`.
- Always ask the user before adding a new dependency. When approved, use `uv add` (it is configured to pin exact versions automatically).
- To upgrade an exact-pinned dependency to the latest version, run `uv remove [--dev] <pkg> && uv add [--dev] <pkg>`.

## Workspace Boundaries
- Stay inside the active workspace. Don't inspect, probe, or modify out-of-workspace paths, user config, credentials, local app data, or environment variables—directly or via scripts or app commands—unless asked.
- If an answer or task depends on out-of-workspace state, ask first instead of checking it.
- Exception: Antigravity skills, plugins, artifacts, and MCP resources.

## Quality Checks
- When you finish your turn, a hook runs `ruff` and `ty`, auto-fixes what it can, and reports any remaining issues. If it reports issues, fix them properly and end your turn again; if not, you are done.
- Leave `ruff` and `ty` to the hook: don't run them yourself, even to verify your work, and don't end your turn early just to trigger it. Exception: before handing modified Python files to a review or audit subagent mid-turn, run `ruff check --fix`, `ruff format`, and `ty check` and fix any reported issues first, since the hook won't have run yet.
- Don't loosen tool config, and don't use ignore comments (`# ruff: ignore`, `# noqa`, `# ty: ignore`, `# type: ignore`) or type escape hatches (`typing.Any`, `typing.cast`) unless strictly unavoidable. When unavoidable, add a brief inline explanation and scope any ignore comment to the specific rule name (e.g. `# ruff: ignore[line-too-long]`, `# ty: ignore[rule-name]`).

## Commit Messages
- Follow Conventional Commits without scopes (`feat`, `fix`, `refactor`, `docs`, `test`, `build`, `chore`), imperative lowercase, no trailing period.
- Body (optional for trivial bumps, wrapped ~72 chars): short prose for *why* on single-focus changes, or `- ` bullets for multi-part changes.
</working_instructions>
