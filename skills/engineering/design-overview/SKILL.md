---
name: design-overview
description: Generate a single ≤ 300-line narrative `OVERVIEW.md` that lets a human (PM, tech lead, new joiner, design reviewer) understand the current design in one sitting and judge whether it makes sense — purpose + module collaboration diagram + 3-5 key choices with why-and-consequence + tradeoffs / non-goals + open questions. Companion to `/design-review` — that skill finds mechanical drift signals; this skill produces the prose architecture description that humans actually read. Read-only — extracts from `docs/design/**/design.md` (required), plus optional `docs/design/**/implementation.md`, `docs/adr/`, `CONTEXT.md`, `docs/design/CODEBASE-SURVEY.md`; writes only `docs/design/OVERVIEW.md`. Use when user wants to evaluate design reasonableness, mentions "architecture overview", "design summary", "explain the design", "human-readable architecture description", or invokes `/design-overview`. Stage-agnostic — runs whenever design.md files exist; doesn't require `/to-implementation` to have finished.
spec-version: 1
spec-history:
  v1: initial release
---

Shared protocols: [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted OVERVIEW.md; version-skew detection is mild — see "Version skew" below).

# Design Overview

Produce a single narrative document that a human can read in one sitting and walk away understanding **what the system does, how it's organised, and which design choices carry the most weight**. The reader's job after reading is to judge *whether the design is reasonable*, not to verify file anchors or drift — those belong to `/design-review`.

**Read-only.** Never modifies `design.md`, `implementation.md`, ADRs, or CONTEXT.md. Only writes `docs/design/OVERVIEW.md` (overwritten each run — snapshot, not history).

**Prose-first, not table-first.** Tables are for lookup. This document is for *reading*. Each section should flow as readable prose with structured artifacts (one mermaid diagram, a numbered list of key choices) supporting the prose — not replacing it.

## When to use

Stage-agnostic. The minimum requirement is **at least one `design.md`** under `docs/design/`. Useful invocation moments:

- **After `/decompose-design` converges** — first reasonableness check on the freshly decomposed tree, before grounding work begins.
- **After `/to-implementation`** — re-read once grounding has revealed any design adjustments (`## Implementation-Driven Design Changes` sections); the overview should still feel coherent.
- **Before stakeholder review / PR demo** — companion artifact alongside `/design-review`'s drift report.
- **When a new contributor joins** — entry point to the design tree.

Not a build gate. The user is *always* free to proceed without this skill; it produces explanation, not verification.

## Inputs

**Required**: every `docs/design/**/design.md` reachable from the root.

**Optional, makes the overview richer if present**:
- `docs/adr/*.md` — for "why" behind key choices and rejected alternatives.
- `docs/design/CODEBASE-SURVEY.md` — for the brownfield context paragraph.
- `CONTEXT.md` — for domain-language consistency.
- `docs/design/**/implementation.md` — only consulted for `## Implementation-Driven Design Changes` and resolved `## Open Items`; **never** for `Files to Modify`, `Acceptance Criteria`, or anchor data. Those are too fine-grained for this doc.
- `docs/design/IMPLEMENTATION-DAG.md` — for the module-collaboration diagram (dependency direction).

Missing optional inputs → still produce OVERVIEW.md; note absences in passing rather than refusing.

## Process

### 1. Read for understanding, not extraction

BFS from `docs/design/<root>/`. For each module read the full `design.md` (especially `## Purpose`, `## Non-Purpose`, `## Boundary & Interface`, `## Dependencies`, `## Open Questions`). Read all ADRs in full. Skim `IMPLEMENTATION-DAG.md` for dependency direction.

You are reading to understand the *story* of this design — what problem it solves, how the pieces fit, where it deliberately makes hard choices. Resist the urge to enumerate; aim to *explain*.

### 2. Draft the Purpose paragraph

One paragraph, 4-6 sentences, in the language of the source docs (Chinese, English, or mixed — match `CONTEXT.md` and the root `design.md`). Answers: **what is this system, what real-world problem does it solve, who is the primary user, what does success look like.** No jargon dumps; if a domain term must appear, define it inline on first use.

Resist embedding "non-goals" here — those have their own section.

### 3. Draft the Architecture section

A paragraph + a mermaid diagram. The paragraph (≤ 8 sentences) walks the reader through the module map: how the major modules collaborate, what flows between them, where the system boundaries lie. Use the parent-child structure of the design tree as the spine — don't enumerate every leaf.

The mermaid diagram shows **major modules + significant data/control flow**. ≤ 15 nodes. Use labelled arrows for the kind of flow (`RPC`, `events`, `KV`, etc.) when it matters for understanding. Cluster sub-modules with `subgraph` when one module has children worth showing.

Pick **one** primary diagram axis — typically "data flow" (how does information move through the system) or "deployment topology" (where do the modules run). Multi-axis diagrams turn into noise.

### 4. Draft 3-5 Key Design Choices

Walk the ADRs and resolved foundational decisions. Pick the **3-5 with the highest blast radius** — the ones whose alternatives would meaningfully change the system's shape. For each, write 2-4 sentences:

- **What was chosen** (one sentence).
- **What the alternatives were** (one sentence — name 1-2 concrete alternatives, not "we considered options").
- **Why this one** (one sentence — the decisive reason).
- **What it commits us to** (one sentence — the consequence the reader should hold onto when judging reasonableness).

No file anchors. No section IDs. Link the ADR by ID at the end of the entry if it exists. If a choice is decided but unwritten (no ADR yet), tag it `(undocumented — see /grill-with-docs)`.

### 5. Draft Tradeoffs & Non-goals

A short numbered list (or paragraph) of what this system **deliberately does not do**, drawn from each `design.md`'s `## Non-Purpose` sections. The reader needs to know which edges are intentional — without that, they may judge the design as "incomplete" when in fact a non-goal was deliberate.

For each non-goal, explain the *tradeoff*: what is gained by not doing this thing? E.g. "Does not support cross-mirror cascading — keeps the data flow strictly source→mirror, which simplifies replay semantics and rules out feedback loops; revisit if a real A→B→C scenario emerges."

### 6. Draft Open Questions / Risks

Top **3-5** items only. Sources: unresolved `## Open Questions` in any `design.md`; unresolved `[ADR candidate]` tags from `implementation.md` (when those files exist); explicit "uncertain" markers in ADRs.

Each item: one sentence stating the question, one sentence on what's at stake, one sentence on who/what could resolve it. No long lists — if there are 20 open questions, the design isn't ready for overview-level review; surface the top 5 by impact and note "(N more in source docs)".

### 7. Emit OVERVIEW.md

Fill [OVERVIEW-DOC-TEMPLATE.md](./OVERVIEW-DOC-TEMPLATE.md). Five sections in order: Purpose → Architecture → Key Design Choices → Tradeoffs & Non-goals → Open Questions / Risks.

**Hard cap: 300 lines.** The mermaid diagram counts. Prose density matters more than section completeness — better to write four sharp Key Choices than five mushy ones.

### 8. Convergence

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes ticked → write the file. Otherwise loop back to whichever step the failed check points to.

### 9. Checkpoint

Render OVERVIEW.md inline. Offer:
- (a) **Looks reasonable** — user is satisfied; skill ends.
- (b) **Sharpen a section** — user names a section that needs tighter prose / better diagram / different choice prioritisation; re-run that step.
- (c) **Source docs are wrong** — user identifies a flaw the overview surfaces; recommend `/decompose-design` (boundary / structure issue), `/grill-with-docs` (ADR-worthy decision missing), or `/to-implementation` (grounding contradiction).
- (d) **Re-run after revisions** — user has updated upstream artifacts; restart from Step 1.

## What this skill does NOT do

- **No file:line anchors.** Those belong in `implementation.md` and are surfaced by `/design-review`. The reader of OVERVIEW.md should not be hunting through code while reading.
- **No acceptance criteria, no file counts, no Status flags.** Implementation-level concerns.
- **No drift signals, no severity tags, no `[BLOCKING]` / `[ADVISORY]` annotations.** That is `/design-review`'s job.
- **No full ADR text.** Distil to what + why + consequence. The ADR file remains authoritative.
- **No verdict line.** This skill does not gate `/to-build`. It produces explanation, not judgment.
- **No tree enumeration.** Mention every leaf? No. The architecture paragraph + diagram show structure; leaf-by-leaf is what `/design-review`'s Module Map is for.

## Version skew

Unlike `/design-review`, this skill is forgiving on input spec-versions. Missing or outdated frontmatter on `design.md` / `implementation.md` does not stop production — the overview is a narrative, not a contract. Note the skew in a passing sentence if it materially affects the narrative (e.g., outdated `Open Questions` format).

If `OVERVIEW.md` itself exists at a higher `spec-version` than this skill (downgrade scenario), stop and alert.

## Companion skill positioning

`/design-overview` and `/design-review` complement each other and should usually run together at the end of `/to-implementation`:

| Question the reader has | Skill | Output |
|---|---|---|
| "Does this design make sense as a whole?" | `/design-overview` | `OVERVIEW.md` — narrative |
| "Is the design internally consistent enough to start AFK build?" | `/design-review` | `REVIEW.md` — drift signals |

If the user only wants one: `/design-overview` is for *understanding*, `/design-review` is for *gating*. Different questions, different docs.
