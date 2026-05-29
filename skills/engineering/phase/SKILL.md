---
name: phase
description: User-driven phase scoping for a decomposed design tree — decides which Q11/Q11a-d items (anomalies, lifecycle phases, observability surface, concurrency scenarios) ship in the current phase (MVP, phase 2, phase 3, ...) vs deferred to later. Sits between `/decompose-design` (which produces the full multi-phase design tree) and `/grill-with-docs` + `/to-implementation` (which only work the current phase's scope). Outputs `docs/design/PHASE.md` listing in-scope items + out-of-scope deferral plan. Re-run between phases — previous `PHASE.md` is auto-archived to `docs/archive/phases/PHASE-<date>-phase<N>.md`. User-heavy (9:1) — LLM proposes default classification per item using probability + criticality heuristics, user makes the call at checkpoint. Use after `/decompose-design` finishes, before `/grill-with-docs`, or whenever a phase ships and the next phase needs scoping. Invoke as `/phase` or when user mentions "MVP scope", "phase 1 / phase 2", "delivery phasing", "what ships first", "ship slice".
spec-version: 3
spec-history:
  v1: initial release
  v2: 'Cross-phase invariants now require explicit `owned by` field (≥ 1 in-scope leaf name) — closes v1 gap where invariants naming shared decisions (RPC namespace / ADR name) got missed by /to-implementation per-leaf grep allocation. v1 PHASE.md still readable by v7+ to-implementation via content-matching fallback.'
  v3: 'Step 1b auto-harvest deferred items from 4 canonical containers (design.md ## Deferred / impl.md ## Phase N+1 AC / independent ADR phase:N+1 Status:Proposed / E2E-DESIGN ## Uncovered with defer-to-phase-N+1) when scoping phase ≥ 2. Step -1 pre-flight OBL-01 sweep — fills DAG `Layer` field opportunistically; not a phase gate. PHASE.md no longer carries a `## Outcome` section (per PHASE-FORMAT.md anti-patterns); /verification-overview is authoritative for live status.'
---

Shared protocols: [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted PHASE.md + version-skew detection on input design tree). [OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md) — Step -1 prelude sweeps OBL-01 (DAG `Layer` field) opportunistically.

# Phase

Partition the decomposed design tree's stress-test outputs (Q11 anomalies, Q11a lifecycle phases, Q11c observability surface, Q11d concurrency scenarios) into **delivery phases**. The current phase scope drives `/grill-with-docs` priority + `/to-implementation` filter + `/to-build` queue. Out-of-scope items are deferred with explicit rationale.

**User-driven** (LLM proposes, user decides). The phase boundary is a product / engineering tradeoff that humans must own — what ships now vs later is rarely a mechanical decision.

**Architecture is stable; phasing is per-phase.** This skill does NOT edit `design.md` files. The full design tree remains the architectural source of truth across all phases; PHASE.md is a per-phase index layered on top.

## When to use

- **First time after `/decompose-design` converges** — to define MVP (phase 1) scope before any grilling/implementation/build starts.
- **After a phase ships** — to define the next phase's scope (previous PHASE.md archived; new PHASE.md compiled).
- **Whenever phase boundary needs revisiting mid-phase** — re-run; previous PHASE.md archived; user re-decides.

## When not to use

- Design tree doesn't exist yet → run `/decompose-design` first.
- Single-phase project (one shippable scope = entire tree) → skip; downstream skills can ground the whole tree.
- Phase rollover is just admin (no scope decisions) → can edit `PHASE.md` manually, no skill needed.

## Inputs

**Required:**
- `docs/design/<root>/` design tree, fully converged (every leaf has design.md with `## Stress-test walks` populated per v5 template).

**Optional, consulted:**
- `docs/design/PHASE.md` (current phase, if any) — input for "what's done so far".
- `docs/archive/phases/PHASE-*-phase<N>.md` — previous phase history, used to compute phase number.
- `docs/design/CHARTER.md` — if exists, its `## Lessons` informs phase priorities.

## Process

### Step -1 — Obligation sweep (v3)

Read [../pipeline-shared/OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md). Select rows where `Owner(s)` includes `phase`. Currently:

- **OBL-01** — for each leaf in DAG `## Leaf Status` with `Layer != shipped`, run trigger (git reachability on `Files to Modify` + `Files to Create` paths). For passing leaves, write `Layer: shipped` to DAG row. git unreachable → skip + warn; phase main flow continues regardless (phase doesn't gate on Layer — VERIFICATION icons are the closure signal).

This sweep is opportunistic, not a gate. `/phase` proceeds whether or not OBL-01 fires.

### Step 0 — Pre-flight

- Verify design tree exists + every leaf has design.md.
- Verify design.md files have v5+ structure (`## Stress-test walks` section present). If pre-v5, refuse with "design tree pre-dates phase-aware methodology; run `/decompose-design` retrofit first, OR add Q11 sections manually before invoking `/phase`."
- Compute current phase number: `count(docs/archive/phases/PHASE-*-phase<N>.md) + (1 if no current PHASE.md else 0) + (1 if current PHASE.md exists else 0)`.
- If iteration ≥ 2: read previous PHASE.md (still in `docs/design/`) to know what was scoped before — items already shipped don't get re-listed.

### Step 1 — Read tree + extract all phase-able items

BFS the design tree. For each design.md, extract:

- `## Error modes` entries (Q11 anomalies) — each with probability + owning child + placement + handling note.
- `## Stress-test walks → Lifecycle lens` entries (Q11a) — 5 phases each with owning child.
- `## Stress-test walks → Observability lens` entries (Q11c) — per-child failure-signal + metrics.
- `## Stress-test walks → Concurrency lens` entries (Q11d) — per-scenario owner.

Q11b evolution items are skipped (they're inherently out-of-current-phase by definition — they describe hypothetical future features in `## Deferred`).

Build a flat list of all phase-able items, each tagged with its source (Q11/Q11a/c/d), source design.md path, and current attributes.

### Step 1b — Auto-harvest deferred items from previous phase (v3, target-phase ≥ 2)

When scoping phase ≥ 2, also harvest items deferred from phase N-1 across 4 canonical containers (see [PHASE-FORMAT.md](./PHASE-FORMAT.md) "Deferred-item containers"):

1. **`design.md ## Deferred` section** in every leaf — architectural deferreds (e.g., "phase-2 加 sinval listener"). Extract bullet text + source design.md path.
2. **`implementation.md ## Phase N+1 Acceptance Criteria (deferred)`** in every leaf — AC-level deferreds. Extract AC text + source impl.md path. Map AC to the deferring leaf.
3. **`docs/adr/*.md`** with frontmatter `phase: <target-phase>` AND `Status ∈ {Proposed, Draft}` — decision-level deferreds. Extract ADR ID + title + 1-line decision summary.
4. **`docs/design/E2E-DESIGN.md ## Uncovered e2e-only AC`** rows tagged `defer-to-phase-<target-phase>` — journey-level deferreds. Extract AC + owning leaf + uncovered rationale.

For each harvested item, render:
```
- [harvested from <container>] <item-text> · source: <path>
```

Aggregate into a single "Items deferred from phase <N-1>" batch that feeds Step 3 user checkpoint alongside the Q11/Q11a/c/d items.

**Producer-side discipline**: when other skills emit a phase-N+1 deferral during phase-N work, they MUST write to one of the 4 containers (NOT into a `## Phase N+1` sketch section inside a phase-N ADR — see ADR-FORMAT.md anti-patterns). `/phase` Step 1b relies on this convention to find items.

**Legacy ADRs without `phase:` frontmatter**: skipped silently from container 3. User should retrofit `phase:` when next touching those ADRs.

### Step 2 — LLM proposes default phase classification

For each item, suggest in-scope / out-of-scope per these heuristics:

**Q11 anomaly default rules:**
- `probability=daily` AND no clean workaround → in-scope (phase 1).
- `probability=daily` AND has workaround (e.g., manual restart) → out-of-scope (phase 2+).
- `probability=monthly` AND data loss / corruption risk → in-scope (phase 1).
- `probability=monthly` AND tolerable (e.g., paused-on-error acceptable) → out-of-scope (phase 2).
- `probability=quarterly` AND critical demo blocker → in-scope (phase 2 typically; rarely phase 1).
- `probability=quarterly` AND non-blocker → out-of-scope (phase 2+).
- `probability=hypothetical-only` → out-of-scope (phase 3+ or never).

**Q11a lifecycle default rules:**
- `First-time bootstrap` → in-scope (phase 1) — nothing ships without it.
- `Long-running drift` → in-scope (phase 1) — typically needs day-1 GC/quota.
- `Steady-state upgrade` → out-of-scope (phase 2) — introduces upgrade concept.
- `Rollback` → out-of-scope (phase 2) — paired with upgrade.
- `Sunset` → out-of-scope (phase 3+) — late-stage.

**Q11c observability default rules:**
- Failure-signal metrics (status, error counters) → in-scope (phase 1) — required for production debug.
- Lag / progress metrics (lag, cursor, throughput) → in-scope (phase 1) — required for operations.
- Detailed performance metrics, dashboards → out-of-scope (phase 2+).

**Q11d concurrency default rules:**
- Any race-without-owner identified → in-scope (phase 1) — can't ship with unresolved races.
- Race-with-owner already handled → no phase implication (handled by design itself).

**Defaults are LAZY toward out-of-scope** — when uncertain, default to out-of-scope to keep phase 1 minimal. User can promote at checkpoint; under-tagging is easier to fix than over-tagging.

### Step 3 — User checkpoint, per source-group

Present items in batches (Q11 first, then Q11a, then Q11c, then Q11d, then **deferred-harvest batch from Step 1b if target-phase ≥ 2**). For each batch:

- Show the proposed classification + rationale per item
- User reviews; can: accept default / change to in-scope / change to out-of-scope-phase-N / mark uncertain (defer decision) / drop entirely (deferred-harvest items only — when the item is no longer relevant)
- LLM does NOT push back unless user's choice contradicts a hard constraint (e.g., promoting `Sunset` to phase 1 when no actual deployment exists yet)

After all batches reviewed, user provides:
- **Phase definition** (one sentence): "Phase 1 ships a single-Mirror catalog sync with hardcoded subscription."
- **Success criteria** (3-5 concrete bullet points): "Mirror Cursor advances; one subscribed table queryable on Mirror; `mirror-control create/describe/delete` 3 CLI commands work."

### Step 4 — Identify in-scope vs out-of-scope leaves

A leaf is **in-scope** if ANY of its Q11/Q11a/c/d items are in-scope OR the leaf's happy-path role is required for phase deliverable.

A leaf is **partial** if some items in-scope, some out-of-scope — partial leaves go to `to-implementation` with only in-scope items grounded.

A leaf is **out-of-scope** if zero items in-scope AND not on happy path of phase deliverable.

User reviews leaf classification at this step (smaller than item-level, faster).

### Step 5 — Compile PHASE.md

Fill [PHASE-FORMAT.md](./PHASE-FORMAT.md). Sections: Frontmatter → Phase definition → Success criteria → In-scope items grouped by source (Q11/Q11a/c/d) → In-scope leaves → Out-of-scope items grouped by source → Out-of-scope leaves → Cross-phase invariants (harvested from design.md `## Deferred` sections referencing this phase or later, **each with explicit `owned by` field**) → Reviewer signoff slot.

**Sub-step 5a — Assign `owned by` per cross-phase invariant** (v2+):

For each invariant harvested from design.md `## Deferred`:

1. **LLM proposes default owners**: scan invariant text for clues — names a specific schema / key / interface / file → identify which in-scope leaf owns that artifact. Cross-reference Step 4's in-scope leaves table.
2. **Heuristics for hard cases**:
   - Invariant names a shared decision (RPC namespace, ADR ID, persistent schema) → owner is the leaf(s) that *implement* it, not the leaf(s) that *consume* it.
   - Invariant spans producer + consumer (e.g., wire format affects both endpoints) → name both; they each need to honor it.
   - Invariant describes architectural constraint with no clear implementer → surface as Open Question rather than ship with phantom ownership.
3. **User checkpoint per invariant**: present default `owned by` proposal + invariant text + Why-these-owners rationale. User adjusts (add / remove / re-allocate).

**This sub-step is the v2 fix for the v1 allocation gap**: invariants that only name shared decisions (e.g., "ADR-0006 `gpdb-replication.*` namespace transport-independent") got missed by per-leaf grep in to-implementation v6 because no leaf name appeared in the invariant text. Explicit `owned by` makes the allocation deterministic.

### Step 6 — Archive previous PHASE.md if exists

If `docs/design/PHASE.md` exists from a prior phase:

`git mv docs/design/PHASE.md docs/archive/phases/PHASE-<previous-date>-phase<N-1>.md`

Lazy-create `docs/archive/phases/` on first run.

Write the new `docs/design/PHASE.md` per Step 5.

### Step 7 — Convergence check + handoff

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes tick → render PHASE.md inline + offer:

- (a) **Proceed to grill** — invoke `/grill-with-docs` with PHASE.md as context; only in-scope ADR candidates get grilled.
- (b) **Pause for team review** — PHASE.md saved; user shares with team; later invokes downstream skills manually.
- (c) **Revise** — user changes mind on items; re-run Step 3.

This skill does NOT auto-invoke downstream.

## Non-goals

- **No design.md edits.** The architectural tree is stable across phases; PHASE.md is overlay only.
- **No ADR creation.** Grilling is `/grill-with-docs`'s job; this skill only flags which items get grilled next.
- **No implementation work.** Just scoping; no `Files to Modify` decisions.
- **No re-running stress-test walks.** Q11 items come from the existing design.md; this skill doesn't re-do Step C of decompose.
- **No automatic phase number assignment without user input.** User must explicitly say "this is phase 2" at start; LLM proposes default phase number from archive count but user confirms.

## Companion skill positioning

| Skill | Role at phase boundary |
|---|---|
| `/decompose-design` | Once at project start (and after distill); produces tree spanning all foreseeable phases |
| **`/phase`** | **Per phase start; produces PHASE.md scope** |
| `/grill-with-docs` | After phase; only grills in-scope ADR candidates |
| `/to-implementation` | After grill; only grounds in-scope leaves |
| `/design-review` | Mandatory; BLOCKING signals only for in-scope items |
| `/to-build` | Per in-scope leaf; queue limited to current phase |
| `/distill-design` | Rare; only on paradigm reset (not normal phase rollover) |
| `/pivot-design` | Within-phase decision reversal; phase-agnostic |

The single biggest pipeline change vs pre-phase era: **downstream skills filter by PHASE.md instead of processing the entire design tree at once**. This makes MVP-style incremental delivery a first-class workflow rather than implicit user discipline.
