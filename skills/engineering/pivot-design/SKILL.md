---
name: pivot-design
description: Coordinate a late-stage architectural reversal across the design pipeline — when a decision baked into `design.md` / `implementation.md` / ADRs / `IMPLEMENTATION-DAG.md` turns out to be wrong and needs flipping. Mechanical coordinator (blast radius scan, ADR supersession bookkeeping, audit log, enforced step order) — does NOT generate design content or write ADR text; judgment work is delegated to user + `/grill-with-docs` + `/to-implementation`. Produces `docs/design/pivots/<YYYY-MM-DD>-<slug>.md` audit trail and adds supersession metadata to affected ADRs. Use when reversing a fundamental decision that touches ≥ 3 artifacts AND ≥ 1 existing ADR needs partial / full supersession; not for small tweaks, not for leaves already `done` in DAG. Examples — "applier was supposed to run on engine but should be on catalog server", "we picked the wrong wire format", "module X/Y boundary needs to flip". Invoke as `/pivot-design <decision-keyword>` or when user mentions "reverse this design decision", "architectural pivot", "we got this wrong".
spec-version: 1
spec-history:
  v1: initial release
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format used in blast radius scan). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted pivot log; spec-version checks on inputs). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (the ADR-first gate consults the trigger categories to validate the new ADR matches a real category).

# Pivot Design

Coordinate the reversal of an architecturally significant decision after it has propagated through the pipeline (`design.md` → `implementation.md` → ADRs → DAG → REVIEW). Most of the heavy lifting is already covered by existing skills (`/grill-with-docs` writes the new ADR, `/to-implementation` re-grounds the leaf, `/design-review` validates). What this skill adds is the **mechanical coordination**: blast radius scan, enforced step order, supersession bookkeeping on old ADRs, and an audit log so future readers can reconstruct why the reversal happened.

**Coordinator, not generator.** Does not write design.md content. Does not write ADR text (delegated to `/grill-with-docs`). Does not re-ground implementation.md (delegated to `/to-implementation`). It enforces the 7-step ordering and writes the supersession metadata that no existing skill owns.

## When to use

**Use when ALL three:**
1. The decision being reversed is foundational enough that ≥ 1 ADR will exist after the reversal (or already exists and needs supersession).
2. The change touches ≥ 3 distinct artifacts across `design.md` / `implementation.md` / ADRs / `IMPLEMENTATION-DAG.md`.
3. The affected leaves have `Status: ready` or `partial` in `IMPLEMENTATION-DAG.md`'s `## Leaf Status` table — NOT `done`.

**Don't use when:**
- Drift signals from `/design-review` are mechanical fixes (frontmatter retrofit, DAG re-emit, tag qualifier add) — those are `/to-implementation` augment passes.
- The decision change is only in wording / rationale on an existing ADR with no behavioral consequence — just edit the ADR.
- The decision affects exactly one leaf with no external consumers — change `design.md` + re-ground that leaf, skip the ceremony.
- Affected leaves include any already `done` in DAG — that's now a `refactor + revert` scope, beyond this skill. Surface to the user; recommend `git revert` + restart from `/decompose-design`.

## Inputs

**Required arguments**:
- `<decision-keyword>` — short handle for the decision being reversed (used in blast radius grep + audit log slug). E.g., `"applier-process-placement"`, `"obc-wire-format"`, `"mirror-id-shape"`.

**Optional arguments**:
- `--leaf=<leaf-name>` — focus the blast radius on a specific leaf subtree. If omitted, scans entire `docs/design/`.
- `--new-adr=<NNNN-slug>` — the ADR file (existing or to-be-written) that locks the reversal. If omitted, the skill computes the next ADR number and asks for a slug.

**Required filesystem state**:
- `docs/design/<root>/` exists.
- `docs/adr/` exists (lazy-created if not).
- At least one `design.md` references the old decision (blast radius scan finds zero ⇒ refuse with "decision not present").

## Process

### Step 0 — Blast radius scan

Per [BLAST-RADIUS-FORMAT.md](./BLAST-RADIUS-FORMAT.md). Grep all `docs/design/**/*.md` + `docs/adr/*.md` + `CONTEXT.md` (if present) for the decision-keyword AND its synonyms (the user provides the synonyms at invocation; the skill prompts for them). For each hit record: file path, line number, ≤ 60-char snippet, classification (`needs-flip` / `needs-check` / `consequence-only`).

Emit a scan report. If total hits = 0 → refuse with "decision keyword not present; check spelling or widen synonyms". If total hits = 1 → refuse with "single hit doesn't warrant /pivot-design; edit in place".

### Step 1 — ADR-first gate

The skill **refuses to enter Step 2** until one of these holds:
- An ADR file matching `--new-adr` slug exists in `docs/adr/` with `## Status: Accepted` AND its `## Decision` section names the reversal AND its `## Rationale` lists at least 2 alternatives + rejection reasons.
- OR the user has just invoked `/grill-with-docs` to write it (the skill explicitly invokes `/grill-with-docs` and pauses).

If neither: pause, instruct user to run `/grill-with-docs` with the decision keyword + the blast radius scan as context. Resume on next invocation when the ADR is Accepted.

**Why this gate**: ADR-first prevents "design.md flipped but no one wrote down why" — the most common failure mode of manual reversals.

### Step 2 — Design.md edits surfacing

For each `needs-flip` hit in design tree files, output a structured suggestion:
- File + line
- Current text (verbatim, ≤ 80 chars)
- Suggested change (≤ 80 chars, terse — the reversal direction, not the full new prose)

**Do NOT auto-edit `design.md`.** Show the suggestions; user edits manually using their judgment. After user signals "done", re-grep to confirm the old decision references are gone (or have been deliberately retained as historical context with a marker like `<!-- pre-pivot reference, see ADR-NNNN -->`).

### Step 3 — ADR supersession bookkeeping

For each ADR whose `## Decision` or `## Consequences` references the old behavior, the skill **automatically** writes:

In the **superseded** ADR (e.g., ADR-0009):
```markdown
## Status
Accepted — 2026-MM-DD  
**Partially Superseded by ADR-NNNN (2026-MM-DD)** — see "Cross-references" below for the affected section.

## Cross-references
- **ADR-NNNN** (2026-MM-DD): supersedes the `<section name>` decision in this ADR. Reason: <one-line summary from new ADR's Context>.
```

In the **new** ADR (ADR-NNNN), the skill appends:
```markdown
## Supersedes
- **ADR-MMMM (<title>)** — partial: the `<section>` decision only. Other decisions in ADR-MMMM remain in force.
- **ADR-KKKK (<title>)** — full.
```

The user has approved the new ADR's content in Step 1; the skill only adds these metadata sections — not the substantive decision text.

Full supersession (rare): old ADR's `## Status: Superseded by ADR-NNNN` with no qualifier.

### Step 4 — Implementation re-ground trigger

For each affected leaf (extracted from blast radius scan's `implementation.md` hits): invoke `/to-implementation <leaf-path>` to re-ground per the new design. Pass the new ADR ID as context.

Enforce that `/to-implementation` writes a **retrofit-pass marker** at the top of `## Code Grounding Log` that explicitly names the pivot:

```markdown
- **Retrofit pass (2026-MM-DD, ADR-NNNN architectural reversal)**: <one-line summary of the reversal>. <list of sections re-grounded>.
```

If `/to-implementation` returns `Status: partial` for any leaf (grounding hit a gap) — capture it in the pivot log; the skill continues, but the verdict will note "partial reversal".

### Step 5 — DAG + REVIEW regen

Run `/to-implementation`'s DAG emission step (or directly invoke it if already done in Step 4 for the last leaf). Then invoke `/design-review` for a full pass. Compare the new REVIEW.md's drift signal counts against the pre-pivot REVIEW.md — record the deltas in the pivot log:

```
Pre-pivot:  A=N1 / C blocking=M1 / C advisory=K1 / B=B1 / F=F1
Post-pivot: A=N2 / C blocking=M2 / C advisory=K2 / B=B2 / F=F2
```

Expected effects per pivot type are noted as commentary, but the skill doesn't grade them subjectively — it surfaces deltas for human read.

### Step 6 — Pivot log written

Per [PIVOT-LOG-FORMAT.md](./PIVOT-LOG-FORMAT.md). Write `docs/design/pivots/<YYYY-MM-DD>-<slug>.md` capturing: the new ADR, the blast radius scan summary, the list of files changed (with old/new line refs), the retrofit markers installed, the pre/post REVIEW deltas, and a reviewer signoff slot.

Lazy-create `docs/design/pivots/` directory on first run.

### Step 7 — Convergence + checkpoint

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes tick → render the pivot log inline + offer:
- (a) **Signoff** — reviewer (user or named delegate) initials the signoff line in the pivot log; skill ends.
- (b) **Issue surfaced** — Step 5's `/design-review` raised a new BLOCKING signal that's a consequence of the pivot; route back through `/grill-with-docs` (for a new ADR) or `/to-implementation` (for re-grounding).
- (c) **Defer signoff** — pivot log saved without signoff line; user signs off later. Skill stops.

## Non-goals

- **No design.md content generation.** The reversal direction is the user's judgment call; the skill surfaces where to change, not what to change.
- **No ADR drafting.** Delegated to `/grill-with-docs`. The skill only writes supersession metadata sections.
- **No implementation re-grounding logic.** Delegated to `/to-implementation`. The skill only triggers it with the right context.
- **No code changes.** Affected leaves that have already produced code (DAG status `done`) are out of scope — escalate to user.
- **No batch pivots.** One invocation = one decision reversed. Multiple simultaneous pivots would race each other's supersession bookkeeping.
- **No grading of the reversal's correctness.** The new ADR captures the rationale; future readers judge whether it holds up. The skill is mechanism, not opinion.

## Companion skill positioning

| Question the user has | Skill | When |
|---|---|---|
| "Is this design reasonable?" | `/design-overview` | any time |
| "Is the design internally consistent enough to start build?" | `/design-review` | after `/to-implementation` |
| "This decision is wrong — flip it" | `/pivot-design` | after a `/design-review` or `/design-overview` reveals a fundamental issue |
| "Write the ADR for this decision" | `/grill-with-docs` | invoked by `/pivot-design` Step 1 or standalone |

`/pivot-design` typically runs after `/design-overview` surfaces "the rationale here is weak" or `/design-review` keeps flagging the same cluster of (C) signals despite multiple grill rounds — both heuristics that the decision itself, not its surroundings, is what's wrong.
