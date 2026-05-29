# ADR Format

ADRs live in `docs/adr/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc.

Create the `docs/adr/` directory lazily — only when the first ADR is needed.

## Core principle — ADR ≡ current active decision

An ADR captures **one current decision**. Not a decision history, not an amendment log, not a phase-N+1 sketch. When the decision changes substantively, write a new ADR. When the decision needs cross-cutting reversal, run `/pivot-design`. See "Change paths" below.

**Main ADR body ≤ 200 lines** (excluding frontmatter + Revision history footer). If a single ADR keeps growing past this, the ADR is doing more than one job — split or extract.

## Template

```md
---
phase: 1                  # required from now (legacy ADRs may lack this)
---

# {Short title of the decision}

{1-3 sentences: what's the context, what did we decide, and why.}
```

That's it. An ADR can be a single paragraph. The value is in recording *that* a decision was made and *why* — not in filling out sections.

## Frontmatter

- **`phase`** (required from now): integer matching `PHASE.md target-phase` when the ADR was written. Legacy ADRs without this field are read-only (no retrofit); `/phase` Step 1b deferred-harvest scans only ADRs that carry it.

## Optional sections

Only include these when they add genuine value. Most ADRs won't need them.

- **Status** frontmatter or block (`proposed | accepted | deprecated | superseded by ADR-NNNN`) — useful when decisions are revisited
- **Considered Options** — only when the rejected alternatives are worth remembering
- **Consequences** — only when non-obvious downstream effects need to be called out
- **Supersedes** — list ADRs this one (partially or fully) supersedes; written by `/pivot-design` Step 3
- **Revision history** — ≤ 1 line per version within one grill round (e.g., `- v2 (2026-05-29): pg_tablespace 加 filter`). Footer only; never expands to multi-line per version. Purpose is historical breadcrumb, not rationale archive.

## Change paths

When a decision changes after Accepted, the path depends on scope:

| Change scope | Path | History lives in |
|---|---|---|
| **Small fix** (typo, clarification, no Decision change) | In-place edit ADR | commit log |
| **Decision substantively changes** (one ADR can express it) | Write **new ADR** with `## Supersedes <old> partial \| full` | new ADR's `## Rationale` + `## Supersedes`; old ADR's `## Status` adds ≤ 2-line cross-ref to new |
| **Cross-ADR reversal** (one change touches ≥ 1 old ADR + spawns ≥ 1 new ADR) | `/pivot-design` | pivot log (`docs/design/pivots/<date>-<slug>.md`); affected ADRs' `## Status` get ≤ 2-line cross-refs |

**No "amendment" container.** Don't add `## Amendment YYYY-MM-DD` blocks to an existing ADR — that's the third path above (write new ADR or invoke `/pivot-design`).

When `/pivot-design` Step 3 writes supersession bookkeeping to old ADRs, the block stays ≤ 2 lines:

```md
## Status
Accepted — 2026-MM-DD

**Partial supersession (2026-MM-DD)** — D7/D8 mirror_cleanup wipe 被 [ADR-0020 §D1](0020-...) 取代; 详 [pivot 2026-MM-DD](../design/pivots/2026-MM-DD-...).
```

Details (rationale, scope, alternatives) live in the new ADR or pivot log — not in the old one.

## Numbering

Scan `docs/adr/` for the highest existing number and increment by one.

## When to offer an ADR

All three of these must be true:

1. **Hard to reverse** — the cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will look at the code and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off** — there were genuine alternatives and you picked one for specific reasons

If a decision is easy to reverse, skip it — you'll just reverse it. If it's not surprising, nobody will wonder why. If there was no real alternative, there's nothing to record beyond "we did the obvious thing."

### What qualifies

- **Architectural shape.** "We're using a monorepo." "The write model is event-sourced, the read model is projected into Postgres."
- **Integration patterns between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target. Not every library — just the ones that would take a quarter to swap out.
- **Boundary and scope decisions.** "Customer data is owned by the Customer context; other contexts reference it by ID only." The explicit no-s are as valuable as the yes-s.
- **Deliberate deviations from the obvious path.** "We're using manual SQL instead of an ORM because X." Anything where a reasonable reader would assume the opposite. These stop the next engineer from "fixing" something that was deliberate.
- **Constraints not visible in the code.** "We can't use AWS because of compliance requirements." "Response times must be under 200ms because of the partner API contract."
- **Rejected alternatives when the rejection is non-obvious.** If you considered GraphQL and picked REST for subtle reasons, record it — otherwise someone will suggest GraphQL again in six months.

## Anti-patterns

- ❌ **`## Amendment YYYY-MM-DD` blocks added to existing ADRs.** Use the new-ADR path or `/pivot-design` instead. Old ADRs receive ≤ 2-line cross-ref in `## Status` only.
- ❌ **Phase-N+1 sketch sections inside a phase-N ADR.** Extract to independent Proposed ADR with `phase: N+1` frontmatter, OR write to design.md `## Deferred` if architectural rather than decisional.
- ❌ **Multi-paragraph Revision history per version.** Footer is breadcrumb only — ≤ 1 line per version.
- ❌ **ADR body > 200 lines.** Sign that one ADR is doing multiple jobs — split.
