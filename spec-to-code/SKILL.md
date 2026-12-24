---
name: spec-to-code
description: Implement a spec and run four sequential fresh-context audit gates (adversarial review, test audit, docstring audit, documentation audit) before drafting a commit message.
disable-model-invocation: true
---

# Spec to Code

Implement a spec and carry it through four sequential, fresh-context audit gates to a drafted commit message. Run Phases 1–3 end-to-end without pausing between phases unless blocked by a genuine spec ambiguity or conflict with repository rules. Standards live in the repository's `AGENTS.md`, the spec, any referenced glossary/ADRs, and project tool config—this skill owns only the workflow.

## Prerequisite

Require a spec file path. If none was provided, ask for it before starting.

## Phase 1: Implement

1. Read the spec and the context it references (glossary, ADRs, external/local refs, and affected code, test, and doc files).
2. Implement the spec—including tests, documentation, spec-approved dependencies, and Completion Tasks (respecting any read-only boundaries in `AGENTS.md`).

## Phase 2: Sequential Audit Gates

Always run all four gates strictly sequentially: finish all passes and fixes
for a gate before starting the next.

### Shared Gate Rules

- **Fresh `research` subagent every pass**: Launch a new `research` subagent for every pass—never reuse an earlier pass's subagent or pass prior-pass fix checklists, so each pass reviews cold without anchoring bias. Include the spec path, relevant reference paths, and the exact list of changed files in its scope (added, modified, moved, or deleted), since fresh subagents have no conversation history or shell access.
- **Clean handoffs**: Whenever files have changed since the last clean run, run the project's applicable static checks (formatter, linter, type checker) and test suite until clean before launching any audit pass. After final-pass edits in Gate 4, re-run applicable tests (and static checks too if no turn-end hook runs them).
- **Structured report**: Require **Blocking** and **Non-blocking** sections, each finding citing file path, line(s), symbol/test name, concrete failure mode or violated rule, and fix.
- **Critical triage**: Fix all **Blocking** findings. Evaluate **Non-blocking** findings critically—fix concrete defects, edge cases, and rule gaps, but reject or defer subjective preferences and churn (especially after Pass 1) to avoid fresh-reviewer oscillation.
- **Pass trigger & cap**: Gates 1–2 cap at **3 passes**; Gates 3–4 cap at **2 passes**. - Stop a gate as soon as a pass produces no changes to apply. - If edits were applied and the gate is below its cap, launch a fresh pass. - If the final allowed pass still requires edits, apply them, stop, and flag  those unverified fixes in the final summary.

### Gate 1: Adversarial Implementation Review — `Gemini Neon (Medium)`, Max 3 Passes

- **Role**: `Adversarial Code Reviewer`
- **Audit against**: The spec, `AGENTS.md`, and any referenced glossary/ADRs.
- **Scope**: All changed implementation files (added, modified, moved, or deleted). Leave test quality, docstrings, and prose docs to Gates 2–4.

### Gate 2: Test Quality Audit — `Gemini Helium (Medium)`, Max 3 Passes

- **Role**: `Test Quality Auditor`
- **Audit against**: `AGENTS.md` testing rules and the spec's testing section.
- **Scope**: All changed test files (added, modified, moved, or deleted), plus changed implementation files to catch missing coverage.

### Gate 3: Docstring Audit — `Gemini Helium (Medium)`, Max 2 Passes

- **Role**: `Docstring Auditor`
- **Audit against**: `AGENTS.md` docstring rules, any glossary, and any linter docstring config.
- **Scope**: Docstrings only across all added and modified source files (including missing or stale docstrings).

### Gate 4: Documentation Audit — `Gemini Helium (Medium)`, Max 2 Passes

- **Role**: `Documentation Auditor`
- **Audit against**: `AGENTS.md` documentation rules, any glossary/ADRs, spec Completion Tasks, and the current implementation.
- **Scope**: `README.md`, `docs/` (including `docs/adr/`), glossary, and inline comments in changed source files—excluding docstrings. Catch issues in edited or moved docs, broken links, and existing docs left stale or missed.

## Phase 3: Commit Message Draft

1. Draft a commit message following `AGENTS.md`. **Never run `git commit`.**
2. Present a concise summary covering each gate's pass count, applied fixes, any deferred Non-blocking items (with brief rationale), any final-pass fixes left unverified due to the pass cap (if any), and the drafted commit message.
