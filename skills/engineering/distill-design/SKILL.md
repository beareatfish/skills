---
name: distill-design
description: Clean-restart the design pipeline after accumulated cruft (multiple retrofit passes, repeated grill cycles, persistent drift signals) makes incremental patching costlier than a fresh decomposition. Distills the stable essence — purpose / non-purpose, sticky ADRs, lessons learned from previous iteration's `## Implementation-Driven Design Changes`, cross-cutting ADR candidates that only emerged late — into a `docs/design/CHARTER.md`, archives the old tree to `docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/` (sibling to `docs/design/` for physical context isolation), then hands off to `/decompose-design` for iteration N+1. ADRs are NOT archived — they persist across iterations and serve as the cross-iteration memory. Use when the design tree has been through ≥ 3 pipeline iterations, accumulated multiple retrofit passes, or has persistent (C) drift signals that grill rounds can't drive down; user judges the cruft has crossed the threshold where rebuild is cheaper than patch. Invoke as `/distill-design` or when user mentions "屎山 / cruft accumulated", "let's restart cleanly", "the docs need a refresh", "too many patches", "fresh decomposition".
spec-version: 1
spec-history:
  v1: initial release
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line` citations in lessons). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on CHARTER.md). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (informs sticky-vs-reviewable ADR classification).

# Distill Design

Reset the design pipeline after accumulated patches have left the working docs harder to read than re-doing them from scratch would be. **Not a code reset** — code (in `done` leaves) is untouched. **Not an ADR reset** — ADRs persist across iterations as the team's institutional memory.

What this skill does is **extract the stable parts of the current iteration's design knowledge into a CHARTER, archive the current tree to a sibling location (so it doesn't pollute the next iteration's context), then hand control to `/decompose-design` for a clean iteration N+1**.

**Coordinator, not generator.** The skill computes the iteration counter mechanically, classifies ADRs by stickiness (LLM-judged, user-adjusted at checkpoint), archives the tree, and writes the CHARTER. It does NOT re-decompose — that's `/decompose-design`'s job, called at the end as a hand-off.

## When to use

**Use when ALL three:**
1. The design tree has been through **≥ 3 distinct pipeline iterations** (multiple `/decompose-design` + `/to-implementation` cycles, OR multiple `/design-review` rounds with repeated grills).
2. The user judges the cruft has crossed a threshold — incremental fixes are now slower than a rebuild would be. (This skill does **not** set a hard threshold — user decides.)
3. The team has at least 3-5 sticky ADRs that would carry forward. (Fewer than that and there's no real "memory" to preserve — just start fresh with `/decompose-design`.)

**Don't use when:**
- This is iteration 1 — there's nothing to distill yet; just edit incrementally.
- The cruft is in one or two leaves only — that's `/revise-design` scope (a local fix), not pipeline reset.
- One foundational decision is wrong — that's `/pivot-design` scope (single-decision reversal preserves rest of tree).
- Code in `done` leaves needs to change — distill doesn't touch code; if the new iteration's design invalidates committed code, you'll need to coordinate refactor after distill (out of scope here).

**Optional cruft indicators (heuristics user can consult, not gates):**
- ≥ 5 retrofit-pass markers accumulated per leaf's `## Code Grounding Log`
- ADR supersession graph has ≥ 3 partial-supersedes
- `/design-review` keeps surfacing the same cluster of (C) signals across multiple grill rounds
- `IMPLEMENTATION-DAG.md ## Partial leaves` count stays > 30% of leaves across iterations
- DAG `## Cross-cutting ADR candidates` section keeps growing despite ADRs landing

If 2+ indicators hold, distill is likely cheaper than patch.

## Inputs

**Required filesystem state:**
- `docs/design/<root>/` exists with at least one leaf-level `design.md`.
- `docs/adr/` exists with at least one `## Status: Accepted` ADR.

**Optional:**
- Previous `docs/design/CHARTER.md` from a prior distill (read for accumulated `## Lessons` to merge).

**No arguments required** — the skill discovers root + iteration number from filesystem.

## Process

### Step 0 — Iteration counter + readiness check

Compute iteration number: `iter = count(docs/archive/design/<root>-*) + 1`. If iter = 1 (no prior archives), surface "this is iteration 1 — confirm cruft exists worth distilling, or `/decompose-design` from scratch may be a cleaner action".

Run the "Optional cruft indicators" enumeration; report counts to user. Wait for explicit user "proceed" or "cancel" — **the trigger is user judgment, not skill heuristic**.

### Step 1 — Scan current state

Read in BFS order:

1. **Root + parent design.md files** — extract `## Purpose`, `## Non-Purpose`, `## Boundary & Interface` `## Invariants` sections (the architectural spine).
2. **All ADRs** (`docs/adr/*.md`) with non-`Superseded` status — frontmatter, `## Status` line, `## Decision` first paragraph, count of references across `implementation.md` + `design.md` (stickiness signal).
3. **All leaf `implementation.md`** — specifically `## Implementation-Driven Design Changes` sections + Open Items that have qualifier tags. These are the late-arriving lessons.
4. **`IMPLEMENTATION-DAG.md`** — `## Cross-cutting ADR candidates` section + `## Partial leaves` (the gaps the previous iteration couldn't close).
5. **Pivot logs** if present (`docs/design/pivots/*.md`) — each pivot's "Lessons" / "Open items left after pivot" sections.
6. **Previous CHARTER.md** if present — its `## Lessons from previous iteration` section (so lessons accumulate across iterations).

### Step 2 — Classify ADRs by stickiness

Per [DISTILLATION-RULES.md](./DISTILLATION-RULES.md) "ADR stickiness classification" — LLM gives initial rating; user reviews and adjusts at checkpoint.

Four tiers:

- **Sticky** — `Accepted`, widely referenced, no supersession candidate. Carry forward as fixed inputs to iteration N+1; new decomposition treats as immutable.
- **Reviewable** — `Draft`, partially superseded, low-usage, or recently changed. Carry forward as soft references; new iteration MAY revisit via grill.
- **Deprecate** — user decides to drop without replacement (problem solved no longer exists, over-specified, made redundant by higher-level decision). Distill mechanically edits the ADR's `## Status` to add `Deprecated — <date>, reason: <one-liner>`. File preserved (audit trail); NOT carried into CHARTER.
- **User-flagged for reopen** — user explicitly chooses to reopen even a Sticky ADR via the new iteration's grill.

Render the 4-tier classification inline; user adjusts each entry at checkpoint before Step 3. Already-Superseded ADRs (marked by prior `/pivot-design`) are excluded from review — distill doesn't re-touch them.

**Decision aid for "Deprecate vs Supersede vs Reviewable"** — pick by the question *"what replaces this decision?"*:
- New ADR with different decision → use `/pivot-design` (writes new ADR + Supersedes old). Not distill's job.
- Nothing — implementer should choose freely → **Deprecate**.
- Not sure — let next iteration grill decide → **Reviewable**.

> 2-3 Deprecates per iteration is a signal the pipeline is over-tagging ADR candidates — flag to user.

### Step 3 — Extract lessons

Per [DISTILLATION-RULES.md](./DISTILLATION-RULES.md) "Lesson extraction rules". From `## Implementation-Driven Design Changes` sections + cross-cutting ADR candidate clusters + pivot log "Lessons" sections, distill **≤ 7 lessons** the next iteration should bake in. Each lesson:

- 1-2 sentences
- Names which previous design step missed it (decompose? grounding? grill?)
- Hints at where the next iteration should catch it (e.g., "decompose-design root-level should explicitly check process-placement decisions")

Do not just paste retrofit markers — distill them into actionable guidance.

### Step 4 — Write CHARTER.md

Per [CHARTER-FORMAT.md](./CHARTER-FORMAT.md). Write `docs/design/CHARTER.md` (NOT in archive — CHARTER is the input for next iteration, lives with current `docs/design/`). Sections:

1. Frontmatter (spec-version, iteration N, based-on artifact list with git SHAs)
2. Purpose (carry-over, verbatim or minimal edit)
3. Non-Purpose (carry-over)
4. Sticky ADRs (with links + stickiness rating)
5. Reviewable ADRs (with reason for reviewability)
6. Architecture sketch (high-level module map + mermaid; **no implementation details**)
7. Lessons from previous iteration (≤ 7)
8. Deliberately reopened in this iteration (user's picks from Step 2)
9. Out of scope (carry-over)

Hard cap: 400 lines (CHARTER is a primer, not a manual).

### Step 5 — Archive current tree

`git mv docs/design/<root>/ docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/`. Also move into the archive directory:
- `docs/design/IMPLEMENTATION-DAG.md`
- `docs/design/REVIEW.md`
- `docs/design/OVERVIEW.md`
- `docs/design/CODEBASE-SURVEY.md`
- `docs/design/pivots/` (the whole directory, if it exists) — pivots are iteration-scoped audit (their internal cross-refs point to leaf paths and DAG/REVIEW that are being archived; leaving pivots in `docs/design/` creates dangling pointers)

**Do NOT move**:
- `docs/adr/*` — persist across iterations as institutional memory
- `docs/design/CHARTER.md` (just written in Step 4) — input for iteration N+1

Archive directory layout after Step 5:

```
docs/
├── design/
│   └── CHARTER.md             ← input for /decompose-design iter N+1
├── archive/
│   └── design/
│       └── <root>-<date>-iter<N>/
│           ├── <root>/
│           ├── IMPLEMENTATION-DAG.md
│           ├── REVIEW.md
│           ├── OVERVIEW.md
│           ├── CODEBASE-SURVEY.md
│           └── pivots/         ← iteration-scoped audit trail, moved with the tree
└── adr/                       ← unchanged; pivot logs in archive still cite these
```

Sibling-location guarantees: `find docs/design ...`, `grep -r ... docs/design/`, and pipeline skills' Resume detection will not see archived files. User can still read archived pivot logs via explicit `cat docs/archive/design/<root>-<date>-iter<N>/pivots/<...>.md`. The cross-iteration audit chain remains intact: any persisting ADR's `## Context` / `## Supersedes` sections still cite the (now-archived) pivot log path, which resolves correctly.

### Step 6 — Convergence + hand-off

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes tick → render CHARTER.md inline + offer:

- (a) **Hand off to `/decompose-design`** — recommended; invoke immediately. Decompose reads CHARTER.md as primer (per the decompose-design v1+ Brownfield pre-step extension).
- (b) **Pause for charter review** — user wants to share CHARTER.md with team first; skill ends. User invokes `/decompose-design` manually later.
- (c) **Revise charter** — user adjusts Step 2 or Step 3 outputs and re-emits CHARTER.md.

## Non-goals

- **No code touched.** Archive does not affect `done` leaf code; only design / implementation docs. If the new iteration's design invalidates code, that's a follow-up coordination (out of this skill's scope).
- **No ADR archiving.** ADRs persist in `docs/adr/`. The new iteration may supersede some, but the supersession protocol is `/grill-with-docs` + `/pivot-design`, not distill.
- **No CHARTER content generation from thin air.** Every section traces to a specific input artifact (cited in `based-on` frontmatter). The skill summarizes; it doesn't invent.
- **No automatic re-decomposition.** Hand-off to `/decompose-design` is offered, not forced.
- **No threshold-based auto-trigger.** This skill does not run automatically when cruft indicators cross. User judgment required.
- **No removal from disk.** Archived files stay readable in `docs/archive/`. If user wants them gone, that's a separate `git rm` operation outside this skill.

## Companion skill positioning

| Scope | Skill |
|---|---|
| Single leaf wrong, no neighbors affected | edit `design.md` + `/to-implementation` augment |
| One module + ≤ 2 neighbors affected; possibly `done` leaves | (not yet built; was the deleted `/revise-design`) |
| One foundational decision wrong, system-wide ripple, no `done` leaves | `/pivot-design` |
| **Multiple iterations' accumulated cruft, clean restart cheaper than patch** | **`/distill-design`** |
| Whole feature changed direction at root level | re-run `/decompose-design` from scratch, no charter needed |

`/distill-design` is the only skill that **resets the iteration counter**. Everything below it (pivot, revise) operates within one iteration.
