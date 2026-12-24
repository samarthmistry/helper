---
name: grill-to-spec
description: Interview the user across a design tree to take a feature, plan, or architecture decision from a rough idea or draft to an agent-ready implementation spec—sharpening domain terminology, recording qualifying ADRs, and running a fresh-context adversarial review (or stopping without a spec).
disable-model-invocation: true
---

# Grill to Spec

Interview the user relentlessly across a design tree while actively sharpening the project's domain model, then capture the settled terminology, qualifying architectural decisions, and an implementation spec for a coding agent. Keep all repository files untouched during discovery so evolving concepts do not cause premature churn; write approved artifacts only after shared understanding is confirmed.

## Source of Truth

Keep strict single-source-of-truth boundaries across the three artifact types so they do not drift:

- `GLOSSARY.md` (repo root) owns what domain concepts ARE (canonical vocabulary, tight definitions, and terms to avoid). It contains zero implementation details.
- `docs/adr/` owns lasting architectural decisions and their rationale.
- The spec owns the behavioral contract, feature-level design constraints, and feature-specific testing plan for an implementing coding agent. It uses canonical glossary terms without redefining them and links to relevant ADRs without repeating their rationale.

## Workflow

### 1. Load the Domain Model

Before asking Round 1, read `GLOSSARY.md` and the list of ADR titles in `docs/adr/` (if present) so you can challenge conflicting terms and respect existing decisions from the first message. Read an ADR in full only when a question touches it. Inspect code lazily, as questions need it (see **Look up facts yourself** below).

### 2. Grill the Design Tree (With Active Domain Modeling)

Map the problem as a **design tree**: every decision branches into the decisions that hang off it. Work the tree in **rounds**.

The **frontier** is every decision whose prerequisites are already settled: the questions you can ask *now* without guessing at answers you have not heard yet. Ask the whole frontier in one round, numbering each question and providing your recommended answer, then wait for the user's answers before starting the next round.

Format each round like this:

```markdown
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a *later* round, not this one.

**Look up facts yourself.** Finding *facts* is your job, not the user's. Whenever a frontier question needs a fact from the environment (filesystem, code, tools), find it yourself instead of asking the user, using a fresh `research` subagent on `Gemini Helium (Medium)` for detailed, multi-file, or broad repo or web lookups where available. Only put *decisions* to the user, plus any fact the environment can't answer. Before sending each round, resolve every frontier question the environment can answer.

**Run active domain modeling inside every round.** Do not edit any files yet, but actively challenge and sharpen the model as concepts come up:

- **Challenge against the glossary**: When the user uses a term that conflicts with existing `GLOSSARY.md` language, call it out immediately (for example, "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?").
- **Sharpen fuzzy language**: When the user uses vague or overloaded terms, propose a precise canonical term (for example, "You are saying 'account': do you mean the Customer or the User?").
- **Discuss concrete scenarios**: Stress-test domain relationships with specific edge-case scenarios that force precision about boundaries between concepts.
- **Cross-reference with code**: When the user describes how something works, verify it against the codebase and surface contradictions immediately.
- **Reconcile renames with code**: When a glossary change renames a term the code already uses, add a frontier question: rename the code in this feature, or defer?
- **Track candidates in working notes**: Keep a running list of proposed glossary additions/edits and potential ADR candidates as decisions crystallize. Revise them silently if later rounds shift the model.

**Evaluate ADR candidates sparingly.** Only add a decision to your ADR candidate list when it clears the bar in [references/ADR-FORMAT.md](./references/ADR-FORMAT.md#when-to-offer-an-adr).

**Resolve testing as a downstream branch.** Once behavioral and architectural decisions settle, settle the decisions the [spec template](./assets/SPEC-TEMPLATE.md)'s Testing section needs in a later round, applying the project's testing guidance (such as rules loaded via `AGENTS.md`). Skip this if the user has said they don't want a spec.

### 3. Consolidated Sign-Off

The grilling phase ends when the frontier is empty: every branch of the design tree visited, every fact looked up, and nothing left silently assumed. Do not write any files yet. Present one consolidated sign-off message containing:

1. A concise summary of the settled shared understanding.
2. The exact proposed `GLOSSARY.md` additions or edits.
3. The exact proposed ADR changes, each labeled as a new ADR, a rewrite, or a deletion (or note explicitly that no decisions met the ADR bar). Only propose rewrites or deletions for ADRs whose topics this session's decisions touch.
4. A prompt asking the user to:
   - Confirm shared understanding.
   - Approve or adjust the proposed glossary and ADR changes.
   - Confirm whether to generate the spec file (default yes, with an easy opt-out for purely exploratory or domain-modeling-only sessions), and if yes, ask the user for the target spec file path.

### 4. Write Approved Artifacts

Once the user confirms, write only the approved artifacts in strict dependency order so downstream documents reference finalized terms and concrete ADR numbers:

1. **Glossary**: Create or update `GLOSSARY.md` at the repo root lazily, only when there are confirmed terms to write. Follow [references/GLOSSARY-FORMAT.md](./references/GLOSSARY-FORMAT.md).
2. **ADRs**: Follow [references/ADR-FORMAT.md](./references/ADR-FORMAT.md). Write new ADRs and changes to `Proposed` ADRs now. Changes to `Accepted` ADRs wait for the code, so record them as completion tasks in the spec. If the user opted out of the spec, leave `Accepted` ADRs unchanged and list all pending ADR changes, with approved text, and status flips in the final reply.
3. **Spec**: If approved, synthesize the settled session into the user-specified file path using the template in [assets/SPEC-TEMPLATE.md](./assets/SPEC-TEMPLATE.md). Do not start a new interview during spec writing; purely synthesize what was already decided for a coding agent executing pure implementation in a fresh context window. Follow the writing rules at the top of the template. Never include full implementation code or working demos.

### 5. Adversarial Spec Review

Immediately after Step 4 (without pausing), if a spec was written, run one cold-start audit before handoff. Launch a fresh `research` subagent (`Role: Adversarial Spec Reviewer`, `Gemini Neon (Medium)` where available) with no conversation history—passing the spec path plus `GLOSSARY.md`, `docs/adr/`, and `AGENTS.md` (if present)—to challenge the spec against the codebase as an implementing agent.

Ask for **Blocking** and **Non-blocking** findings covering ambiguities, codebase/ADR/rule contradictions, missed failure modes, and glossary/ADR boundary violations—while respecting `Out of Scope` and leaving internal decomposition to the implementer. Triage critically:

- **Spec-only fixes** (omissions from settled decisions, wrong paths/symbols, glossary/template hygiene): patch the spec directly and summarize in the final reply.
- **Open decisions, invalidated assumptions, or changes to signed-off `GLOSSARY.md` / `docs/adr/`**: put them to the user in a focused Step 2 `❓` round, then apply confirmed updates per Step 4.
- **Subjective preferences or scope creep**: ignore.
