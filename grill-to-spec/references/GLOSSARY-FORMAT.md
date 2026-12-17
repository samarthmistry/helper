# GLOSSARY.md Format

`GLOSSARY.md` lives at the repo root. Create it lazily at the end of the session once terms are confirmed.

## Structure

```md
# {Project Name}

{One or two sentence description of what this project is and why it exists.}

## Language

**Order**:
A **Customer**'s request for one or more products.
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment for an **Order**, owed by its **Customer**.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places an **Order**.
_Avoid_: Client, buyer, account
```

## Rules

- **Be opinionated.** When multiple words exist for the same concept, pick the best one and list the others under `_Avoid_`.
- **Keep definitions tight.** One or two sentences max. Define what it IS, not what it does.
- **Bold other glossary terms inside a definition.** When a definition mentions another term, write it as `**Order**`, and let the sentence around it say how the two relate.
- **No implementation details.** `GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.
- **Only include terms specific to this project's domain.** General programming concepts (timeouts, error types, utility patterns) don't belong even if the project uses them extensively. Before adding a term, ask: is this a concept unique to this domain, or a general programming concept? Only the former belongs.
- **Keep definitions living.** Update existing terms in place when their meaning shifts, moving a superseded term name under `_Avoid_` rather than recording change history.
- **Group terms under subheadings** when natural clusters emerge. If all terms belong to a single cohesive area, a flat list is fine.