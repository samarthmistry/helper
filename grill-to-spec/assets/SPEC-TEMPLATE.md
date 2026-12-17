<!--
Writing rules. Leave this comment out of the spec.
- Use finalized `GLOSSARY.md` vocabulary throughout without redefining terms. Link to relevant or newly created ADRs without repeating their rationale.
- Record only settled decisions: what must be built and constrained. Omit rejected feature-level alternatives (lasting architectural trade-offs belong in ADRs).
- Specify public interfaces, schemas, error contracts, and required integration points strictly. Leave private helper decomposition and internal control flow to the implementing agent.
- Inline type definitions, schemas, or state-transition tables/machines only where prose would be ambiguous.
-->

# {Feature / Change Title}

## Goal & Context

{1-2 paragraphs covering the problem being solved and the solution from the user's perspective.}

- **Glossary**: {Link to `GLOSSARY.md`, or "None"}
- **ADRs**: {Links to relevant existing or newly created ADRs, or "None"}

## Behavior & Domain Rules

### Capabilities & Flows

{Concrete, testable behaviors using canonical glossary terms. For each capability or flow, state the trigger/input, observable outcome, and failure behavior.}

1. **{Capability or flow name}**: When {trigger/input}, the system {observable outcome}. If {failure condition}, {observable failure behavior}.

### Invariants & Edge Cases

{Universal domain rules, state transitions, and edge cases that must always hold.}

- {Testable invariant or edge-case rule}

## Interfaces & Design Constraints

{Settled contract boundaries only. Omit rejected alternatives and internal helper decomposition.}

- **Public interfaces**: {Module/API/CLI signatures, entry points, and contracts to add or modify, including identifier renames to canonical glossary terms}
- **Data & schemas**: {Data models, persistence/schema changes, or migrations, including renamed fields or columns; inline concise type/schema/state-machine shapes only where unambiguous precision is needed}
- **Terminology mapping**: {For deferred renames only: canonical glossary term → current code identifier (e.g. **Session** → `Workout`). Omit if none.}
- **Error & logging contracts**: {What fails fast vs. recovers, explicit exception/error types or exit behavior, and any required log events and levels}
- **Integration points**: {Existing modules touched; include exact paths only for existing touchpoints or required placement}
- **Dependencies & configuration**: {Approved new dependencies or config changes, or "None"}

## Testing

Adhere to the project's testing guidance (as loaded in repository instructions). Apply these feature-specific decisions:

- **Testing seam(s)**: {Interface(s) the tests exercise, plus any lower-level unit tested directly and why}
- **Boundary isolation**: {Specific external boundaries to fake or mock for this feature vs. what stays real}
- **Verification scope & existing tests**: {Key behavioral contracts, invariants, and edge cases to prove, plus existing test modules/suites to extend or parametrize}

## Completion Tasks

Apply these once the implementation lands:

- Set `**Status**: Accepted` in {each Proposed ADR this feature implements: new, rewritten, or existing}.
- {Rewrite `docs/adr/NNNN-slug.md` to the approved text below, or delete it and update inbound references, as approved at sign-off.}

## Out of Scope

- {Explicitly excluded capabilities, edge cases, or follow-up work, including deferred renames}

## Further Notes

{Optional rollout notes, migration caveats, or external constraints not captured above. Omit this section if empty.}