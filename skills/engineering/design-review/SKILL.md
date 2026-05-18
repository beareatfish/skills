---
name: design-review
description: Compress the design + implementation tree into a single ≤ 200-line `REVIEW.md` so a human (or AFK reviewer) can decide in under a minute whether to greenlight `/to-build` or send something back for revision. **Mandatory pre-build step after `/to-implementation`** — finds mechanical drift signals (boundary leaks, unapplied ADRs, unresolved foundational decisions, DAG mismatches, spec skew) that must be resolved before AFK build runs. Read-only — extracts from `docs/design/**/design.md`, `docs/design/**/implementation.md`, `docs/design/IMPLEMENTATION-DAG.md`, and `docs/adr/`; writes only `docs/design/REVIEW.md`. Use when user invokes `/design-review`, mentions "drift check", "review the design tree", or is about to launch `/to-build` / `/loop /to-build`. Companion skill `/design-overview` produces the narrative human-readable architecture description; this skill produces the mechanical drift report.
spec-version: 2
spec-history:
  v1: initial release
  v2: '(C) severity by ADR-candidate tag qualifier (foundational | cross-leaf | user-facing → BLOCKING; leaf-local | uncertain → ADVISORY); bare tags treated as BLOCKING + spec-skew. Requires to-implementation v5+ producers.'
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted REVIEW.md + version-skew detection on inputs). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (defines what counts as a foundational decision worth surfacing).

# Design Review

Compress the full design tree + implementation docs into one scannable review document. Goal: a human can read it in under a minute and decide whether `/to-build` is safe to launch — catching drift between design intent, ADR decisions, and grounded implementation plans **before** AFK build burns cycles on a wrong design.

**Read-only.** Never modifies `design.md`, `implementation.md`, `IMPLEMENTATION-DAG.md`, ADRs, or CONTEXT.md. The only file this skill writes is `docs/design/REVIEW.md` (overwritten each run — snapshot, not history).

**Not a documentation generator.** REVIEW.md is for triage, not for explaining the system. The source docs remain the source of truth; this skill produces a thin lens onto them.

## When to use

**Mandatory pre-build gate.** Run after `/to-implementation` has produced `implementation.md` for every leaf and emitted `IMPLEMENTATION-DAG.md`, before `/to-build` is launched (especially before `/loop /to-build` runs unattended). Skipping this step risks AFK build burning cycles on boundary leaks or unresolved foundational decisions.

Re-run after any upstream revision. The previous REVIEW.md is overwritten — the verdict is always about the current tree state.

**Companion skill.** `/design-overview` produces a narrative architecture description (`docs/design/OVERVIEW.md`) for stakeholders to evaluate the *reasonableness* of the design. Run `/design-overview` whenever you want a human-readable summary; run this skill (`/design-review`) specifically as the pre-build mechanical check.

## Inputs

**Required**: `docs/design/IMPLEMENTATION-DAG.md`, every `docs/design/**/design.md`, every leaf's `docs/design/**/implementation.md`.

**Optional, consulted if present**: `docs/adr/*.md`, `CONTEXT.md`, `docs/design/CODEBASE-SURVEY.md`.

If `IMPLEMENTATION-DAG.md` is absent → refuse with "`/to-implementation` hasn't emitted the DAG yet". This skill assumes the upstream pipeline has converged enough to be reviewable.

If any leaf is missing `implementation.md` → still proceed, but those leaves are listed up front and the verdict cannot be `ready for /to-build`.

## Process

### 1. Walk the tree

BFS from `docs/design/<root>/`. For each module record: depth, name, path, leaf-or-not (no `children/` subdir = leaf), one-line purpose (first non-frontmatter sentence of `design.md`). For each leaf additionally: `Status` from `implementation.md` frontmatter / Status section, count of `Files to Modify` and `Files to Create` entries, list of cited `file:line` anchors.

Read ADRs under `docs/adr/`: ID, title, status, one-line decision summary.

Read `IMPLEMENTATION-DAG.md`: topological order, edges, `Leaf Status` table if present.

**Spec-version check** per [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md): if any input doc's `spec-version` is **lower** than the producing skill's current version, surface it as drift signal **(F) Spec skew** (advisory) — REVIEW.md is still emitted, but recommend a retrofit pass before `/to-build`. If any input is **higher** than this skill's `spec-version` → stop and alert; do not produce a review off a newer spec.

### 2. Module map

Render the tree as ≤ 30 lines of indented bullets:

```
- <name> (<one-line purpose>) — [design](path/to/design.md)
  - <child> ...
  - <leaf-name> [<status>] — [design](...) [impl](...)
```

If the tree has > 30 nodes, collapse subtrees deeper than depth 3 into `…(N more)`; the root + first two levels always appear in full.

### 3. Key decisions

Two sources merged into one table:

- Every ADR with status ≠ `superseded`.
- Every resolved Open Item from any `implementation.md` (no `[ADR candidate]` tag remaining) where the decision matches an ADR-TRIGGERS.md category.

Format: `| ID | Decision (≤ 15 words) | Applies to | Link |`.

Hard cap: 15 rows. If overflow, prioritise (i) ADRs over inline resolutions, (ii) more recent over older. Cut entries below the line — never silently shorten decision text.

### 4. Drift signals

Run all six checks in [DRIFT-CHECKS.md](./DRIFT-CHECKS.md):

- **(A) Boundary leak** — two sibling leaves overlap on `Files to Modify`.
- **(B) Unapplied ADR** — an ADR is not referenced by any `implementation.md`.
- **(C) Unresolved foundational decision** — an `[ADR candidate]` tag still present in any `implementation.md`.
- **(D) Responsibility / grounding mismatch** — a leaf's grounded files contradict its parent's stated module boundary.
- **(E) DAG / design-tree mismatch** — an `IMPLEMENTATION-DAG.md` build-time edge contradicts dependencies stated in the leaves' design.md / implementation.md.
- **(F) Spec skew** — input doc's `spec-version` < producing skill's current version (from Step 1).

Each signal is **concrete or omitted** — must cite specific files / leaves / `file:line` anchors per ANCHOR.md. No "looks suspicious" entries. If a check yields no findings, write `(none found)` rather than dropping the heading — the reader needs to know the check ran.

Each signal carries a severity per DRIFT-CHECKS.md:
- `[BLOCKING]` — `/to-build` cannot safely start until resolved.
- `[ADVISORY]` — worth discussing, but doesn't block.

### 5. Emit REVIEW.md

Fill [REVIEW-DOC-TEMPLATE.md](./REVIEW-DOC-TEMPLATE.md). Five sections in order: Frontmatter (spec-version, produced-by, produced-at, tree-snapshot) → Verdict → Module Map → Key Decisions → Drift Signals.

**Hard cap: 200 lines.** If raw drift output threatens the cap, group by category and link out to source files for the long tail — the body is for triage, the source files have full detail. The cap is the entire point of this skill; do not bend it.

### 6. Convergence

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes ticked → write the file. Otherwise loop back to whichever step the failed check points to.

### 7. Checkpoint

Render REVIEW.md inline. Offer:
- (a) **Greenlight** — no blocking drift, user satisfied. Suggest `/to-build` (or `/loop /to-build` for DAG-wide). This skill does NOT auto-invoke downstream.
- (b) **Resolve a drift signal** — user names a signal; recommend the relevant pipeline skill per the table below. This skill stops on that signal.
- (c) **Re-run after revisions** — user has updated upstream artifacts; restart from Step 1.
- (d) **Decision reversal** — user identifies that the drift's root cause is a wrong foundational decision (not a mechanical fix). Recommend `/pivot-design <decision-keyword>` to coordinate the reversal across artifacts.

### Drift → remedy routing

| Signal | Remedy |
|---|---|
| (A) Boundary leak | `/decompose-design` on the parent of the leaking siblings |
| (B) Unapplied ADR | confirm intent; if still relevant, `/to-implementation` to ground it into the affected leaves |
| (C) Unresolved foundational decision | `/grill-with-docs` to write the ADR(s) |
| (D) Responsibility / grounding mismatch | `/to-implementation` re-grounding pass on the leaf |
| (E) DAG mismatch | `/to-implementation` to re-emit the DAG after fixing the underlying `Depends on` entries |
| (F) Spec skew | re-run the producing skill (`/decompose-design` or `/to-implementation`) on affected docs |
| **same cluster of (C) keeps reappearing after multiple grills** | `/pivot-design` — the underlying decision is wrong, not the documentation around it |

## Verdict rules (mechanical, never subjective)

Compute in order:

1. Any input has `spec-version` > this skill's `spec-version` → stop earlier in Step 1; no REVIEW.md emitted.
2. Any leaf missing `implementation.md` OR with `Status: partial` / `blocked` → `tree incomplete: N missing, M partial, K blocked`.
3. Any `[BLOCKING]` drift signal present → `N blocking drift signals to resolve` (count only `[BLOCKING]` entries; `[ADVISORY]` entries — including (C) tags qualified `(leaf-local)` / `(uncertain)`, all of (B), all of (F) — are listed but never gate the verdict).
4. Otherwise → `ready for /to-build`. `[ADVISORY]` count, if non-zero, appears as a parenthetical note: `ready for /to-build (M advisory items — see Drift Signals)`.

Cases 2 and 3 can co-occur — list both reasons.

## Non-goals

- Does not regenerate or augment any source document.
- Does not write ADRs (delegates to `/grill-with-docs`).
- Does not execute code or run tests (`/to-build`'s job).
- Does not produce long-form architecture documentation — REVIEW.md is a triage lens, not a system manual.
- Does not score quality subjectively ("this design is good/bad"). Only mechanical drift + counts.
