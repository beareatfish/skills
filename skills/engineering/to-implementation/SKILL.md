---
name: to-implementation
description: Take a `/decompose-design` output (or any leaf `design.md`) and produce a sibling `implementation.md` per leaf — code-grounded file anchors, prior art with `file:line`, tagged build/test/run commands, binary acceptance criteria, and inter-leaf dependency order — so an AFK Claude Code agent can pick up a leaf and start implementing without re-doing codebase archaeology. Use when user wants to prepare design-tree leaves for implementation, hand a design off to Claude Code or `/to-tickets`, mentions "implementation docs", "ready for Claude Code", "ground the design", or invokes `/to-implementation`.
spec-version: 12
spec-history:
  v1: initial release
  v2: '@ symbol fingerprints + Convergence Check #8 ADR review + Implementation-Driven Design Changes section'
  v3: 'Depends on split into Build-time / Runtime; cross-language litmus test'
  v4: 'ADR trigger categories + foundational type ownership rules; pipeline-shared/ refactor'
  v5: 'ADR-candidate tags require qualifier (foundational | cross-leaf | user-facing | leaf-local | uncertain); enables tag-based severity in /design-review (C) check'
  v6: 'Phase-aware mode — reads `docs/design/PHASE.md` (if present, produced by /phase) and filters work to in-scope leaves only. Out-of-scope leaves skipped (no implementation.md). Partial leaves ground only in-scope acceptance criteria; deferred items stubbed in `## Phase N+1 Acceptance Criteria` section. Cross-phase invariants from PHASE.md referenced in `## Cross-Phase Invariants Honored` section.'
  v7: 'Cross-phase invariant allocation switched from per-leaf grep heuristic to explicit `owned by` field consumption (phase v2+ PHASE.md). For each PHASE.md invariant''s owned-by list, every named leaf MUST carry the invariant in its `## Cross-Phase Invariants Honored` section. Legacy phase v1 PHASE.md (no owned-by field) falls back to v6 content-matching with warning surfaced to user.'
  v8: 'Session handoff trigger — between-leaf `/handoff` at ≥70% context OR ≥3 leaves processed in this session; mirrors `/to-build`''s and `/decompose-design` v6''s same-named trigger. Closes the fact-2 (context budget) asymmetry: filesystem-as-substrate already supports cross-session resume via BFS work-item scan, but multi-leaf processing was previously single-session implicit. New ## Selective triggers section.'
  v9: 'Prelude OBL sweep — reads pipeline-shared/OBLIGATIONS.md and refuses on OBL-02 (stale DAG after pivot defer). DAG `## Leaf Status` emission carries `Layer: unit|shipped` field per OBL-01 (defaults to `unit` on first emission). Step 6 DAG emission writes the field; field is lazy-migrated on existing DAGs by to-build/pivot-design prelude sweeps.'
  v10: 'Companion to decompose-design v9 (catalog-version-guard grounding lesson). Convergence #8 adds Pending-premise flip — leaves citing a gear-2 `proposed` ADR must verify its `## Pending premises` via refutation-framed hop-by-hop dataflow trace, then flip to `accepted` (refuted premise → STOP, escalate to user). New Convergence #11 — deferred cost-basis re-review: when grounding lands a mechanism contradicting a `## Deferred` entry''s `cost(mechanism assumption: …)`, surface "mechanism changed — does the phase split still hold?" at checkpoint; never auto-pull scope.'
  v11: 'Wire-item grounding mode (`--wire`) — umbrella2 2026-06-10 restore-filter drift: wire-up / e2e-smoke had no grounding contract, so AFK build improvised. Produces tree-wide `docs/design/WIRE-CONTRACTS.md` (one `## Wire item:` section per cross-leaf glue item): Seam + Behavior-ownership table (single-owner-per-behavior invariant) + DO-NOT list (`[hand]` from the ownership table''s other side + `[auto: reverted-ADR]` from grepping cited ADRs for reverted/superseded/回退/tombstone) + documented Orchestration order + Anchors + smoke ACs. `/to-build` v8 wire-item target consumes it; DRIFT-PROTOCOL category 7 reads its DO-NOT list. Undecided ownership → `[ADR candidate (cross-leaf)]` → /grill-with-docs, never pick a side. Augment-not-rewrite on re-run.'
  v12: 'Seam-keyed立项 (2026-06-10 dogfood on umbrella2: the actual restore-filter drift seam was NOT a standalone DAG row — it lived INSIDE the `mirror-create-restore` leaf, which spans catalog-Go + dbaas-Python; v11''s "non-leaf DAG row only" detection would have missed it entirely). Wire contract now keys on a **seam** with `Seam-kind: dag-row | leaf-internal`. New entry trigger (b): a leaf whose `## Files to Modify/Create` spans ≥2 modules or ≥2 languages is a leaf-internal seam needing a contract section (leaf keeps its normal implementation.md). Section template gains `**Seam-kind**` field.'
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format + drift severity matrix). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (5 default-ADR-worthy categories). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter + augment protocol). [OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md) — prelude sweep refuses on OBL-02 (stale DAG after pivot defer); Step 6 DAG emission writes OBL-01 `Layer` field. [RECOMMENDED-HOOKS.md](../pipeline-shared/RECOMMENDED-HOOKS.md) — optional hooks #1 (ANCHOR format) + #2 (spec-version frontmatter) catch malformed `implementation.md` at write time instead of `/to-build` pre-flight.

# To Implementation

Take leaf `design.md` files and produce sibling `implementation.md` files that AFK Claude Code can directly act on. Every anchor grounded in real code by mandatory grep + read — see [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md).

## Prelude — obligation sweep (v9)

Before resume detection, read [../pipeline-shared/OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md). Select rows where `Owner(s)` includes `to-implementation`. Currently:

- **OBL-02** — if latest pivot log frontmatter `dag-regen-deferred-until` past date AND DAG `produced-at` < pivot log `produced-at` → **refuse main flow**; surface "stale DAG from pivot <date>; this skill's Step 6 DAG emission is the discharge — re-running on the same scope clears it".

If the user is invoking `/to-implementation` specifically to discharge OBL-02 (i.e., to re-emit DAG), the refuse self-clears once Step 6 writes the new DAG with a fresher `produced-at` than the pivot log.

## Resume detection

A **leaf** is a `design.md` whose directory has no `children/` subdirectory. A leaf is a **work item** if ANY:

1. `implementation.md` is missing.
2. Its `## Convergence Check` has unticked boxes.
3. Its `## Status` is `partial`.
4. **Spec drift**: doc's `spec-version` frontmatter < this skill's `spec-version`. Augment per SPEC-VERSION.md.

Resume = first work-item leaf in BFS order. Empty queue → emit `IMPLEMENTATION-DAG.md` (Step 6) and stop. Never ask the user where to resume — filesystem is authoritative.

Explicit leaf-path argument bypasses the work-item filter (useful for forced re-grounding of a specific leaf). **In Phase-aware mode, explicit leaf-path also bypasses the phase scope filter** — user-explicit work always wins.

### Phase-aware mode

When `docs/design/PHASE.md` exists at invocation time (produced by `/phase`), apply a phase scope filter **before** the work-item check above:

1. **Read PHASE.md** — extract `## In-scope leaves` table (full / partial / status per leaf) + `## Out-of-scope items` per source + `## Cross-phase invariants honored`.
2. **Out-of-scope leaves** (not appearing in `## In-scope leaves`): skip entirely — no `implementation.md` generated this phase. Will be picked up in a future phase when `/phase` is re-run with new scope.
3. **Full in-scope leaves**: ground all design.md items normally (no change from phase-agnostic behavior).
4. **Partial in-scope leaves**: ground ONLY items listed as in-scope under that leaf's row in PHASE.md. Deferred items (acceptance criteria, sub-features) get stubbed in a `## Phase <N+1> Acceptance Criteria (deferred)` section in implementation.md — sketched but not grounded. When `/phase` runs for phase N+1 and promotes them, this skill picks up the stubs.
5. **Cross-phase invariants (v7+)**: PHASE.md `## Cross-phase invariants honored` entries carry an explicit `Owned by: [leaf-1, leaf-2, ...]` field (phase v2+). For each invariant, every leaf in `Owned by` MUST include `## Cross-Phase Invariants Honored` in its implementation.md — verbatim citing the invariant + 1-sentence `preserved by:` tying preservation to a specific `Files to Create` / `Files to Modify` entry. **Mechanical allocation**: walk PHASE.md invariants forward; for each invariant's `Owned by` list, fan out to those leaves' implementation.md. **Legacy fallback** (PHASE.md phase v1, no `Owned by` field): grep heuristic per v6 — surface warning to user recommending PHASE.md regenerate via phase v2+.

**Resume in Phase-aware mode**:
- Walk BFS as before, but enqueue only leaves matching the in-scope filter (Steps 2-4 above) + the work-item filter (cases 1-4 above).
- Empty queue → emit `IMPLEMENTATION-DAG.md` filtered to in-scope leaves only; add `phase: <N>` field to DAG frontmatter; note out-of-scope leaves in a `## Out-of-phase leaves` section in the DAG (for future-phase pickup).

When `docs/design/PHASE.md` is **absent**: this skill runs phase-agnostic per pre-v6 behavior — every leaf in tree is a candidate work item. Suitable for single-phase projects or quick grounding before `/phase` runs.

### Augment, don't rewrite

When a leaf is a work item because of cases 2-4 (the doc already exists), augment the existing `implementation.md` rather than regenerating from scratch:

- Preserve existing decisions, prior-art notes, Open Items, and acceptance criteria.
- Add only what the current spec requires (new fingerprints, new checklist items, new sections like `## Implementation-Driven Design Changes`).
- Re-verify cited anchors per ANCHOR.md drift severity matrix — update only on actual drift, not "just to refresh".
- Record a retrofit-pass line at the top of `## Code Grounding Log`: `- **Retrofit pass (date, spec vN→vM)**: what was added`.

## Process per leaf

### 1. Read context

Read, in order: this leaf's `design.md`, its parent `design.md` (and its parent, up to root), `docs/design/CODEBASE-SURVEY.md`, `CONTEXT.md` if present, `IMPLEMENTATION-DAG.md` if present, **`docs/design/PHASE.md` if present** (extract this leaf's status + in-scope items list + applicable cross-phase invariants). Note any `(new)` / `(assumption)` markers from the design — these get extra grounding attention.

### 2. Per-leaf code grounding (mandatory)

See [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md) for the full protocol. Minimums per leaf: ≥ 3 fresh greps, ≥ 3 file reads (whole file or ≥ 100-line range), ≥ 1 prior-art match identified for `Files to Create`.

For shared types across sibling leaves, follow GROUNDING-PROTOCOL.md "Foundational type ownership" — when ambiguous, surface as `[ADR candidate (cross-leaf)] ownership` rather than picking arbitrarily.

Record findings in `## Code Grounding Log` at the top of `implementation.md`.

If grounding cannot complete (insertion point truly unknown after honest search), do NOT guess — flip `Status: partial`, list the gap in `## Blocked on`. Convergence Check #9 explicitly allows this.

### 3. Fill the IMPL-DOC template

Use [IMPL-DOC-TEMPLATE.md](./IMPL-DOC-TEMPLATE.md). Required sections in order: Status, (Blocked on if partial), (Implementation-Driven Design Changes if grounding revealed a design lock), Code Grounding Log, Files to Modify, Files to Create, Prior Art, Build / Test / Run, Acceptance Criteria, Depends on.

Strict format rules live in IMPL-DOC-TEMPLATE.md "Rules":

- Anchor format per ANCHOR.md
- `Files to Create` skeleton 3-7 signatures per file (>7 → re-decompose)
- Build commands tagged `(verified)` / `(assumption)` / `(needs human confirm)` — no untagged
- Atomic acceptance criteria (one binary check, no compound)
- `Depends on` split into `### Build-time dependencies` (DAG edges) and `### Runtime pairings` (NOT edges); mixing creates false cycles

### 4. Run the convergence checklist

Fill [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) at the end of the doc. Item #8 reviews Open Items + Implementation-Driven Design Changes against [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) 5-category trigger list. One unchecked box → loop back to step 2 or flip `Status: partial`.

### 5. Checkpoint with user

Render `implementation.md` inline; offer five options:

- (a) **Approve** → move to next leaf in BFS order.
- (b) **Adjust anchors** → a `file:line` was wrong or wants different prior art → re-ground that section.
- (c) **Add / remove acceptance criterion** → fold in; re-run Convergence Check (Step 4) since the criterion list changed.
- (d) **Flag needs-design-update** → grounding revealed the design itself is wrong (boundary unimplementable, dependency misidentified); leaf goes back to `/decompose-design` and this skill stops on it.
- (e) **Accept as `partial`** → record the leaf with blockers; flagged in the final DAG.

### 6. Emit `IMPLEMENTATION-DAG.md` (after all leaves done)

When the work-item queue is empty, write `docs/design/IMPLEMENTATION-DAG.md` per [DAG-FORMAT.md](./DAG-FORMAT.md). Five sections: **build context**, topological order, adjacency list + Mermaid, partial leaves, cycles.

**Build context** is the first section and is required — `/to-build` refuses on missing or blank fields. Capture Target repo (remote + local path), Target branch (trunk + feature-branch convention), Build env + method, Deploy env + method. Don't guess: derive concrete values from `git remote -v`, `CONTEXT.md`, `CODEBASE-SURVEY.md`, observed `Makefile` / CI config / deploy manifests. For any field where no signal exists, **ask the user once** rather than ship a placeholder; for fields that genuinely don't apply (e.g., library leaf with no deploy), record `N/A — <one-line reason>`.

Edges come **only** from each leaf's `### Build-time dependencies` subsection — `### Runtime pairings` are NOT edges. No inference beyond what `implementation.md` states. Cycles must be surfaced explicitly, never silently broken; a cycle in build-time deps after the split is almost always a design problem (or a mis-classified runtime pairing leaking into the build subsection) — escalate via `/decompose-design`.

After writing, echo the topological order inline so the user sees it without opening the file. The user invokes `/to-tickets` or hands `implementation.md` files directly to AFK Claude Code (or `/to-build`). This skill does NOT auto-invoke downstream skills.

## Selective triggers

- **Session handoff**: between leaves — after the checkpoint completes (step 5), before popping the next work-item leaf — if context usage ≥ 70% OR ≥ 3 leaves processed in this session → invoke `/handoff` and stop. The next session resumes via Resume Detection's BFS work-item scan; filesystem state is authoritative (design.md / implementation.md / DAG / PHASE all on disk), no in-context handoff payload needed. Mirrors `/to-build`'s and `/decompose-design`'s same-named trigger. Rationale: each leaf costs context read (5+ files: design.md + parent chain + CODEBASE-SURVEY + CONTEXT + DAG + PHASE) + grounding (`≥ 3 fresh greps + ≥ 3 file reads`) + template fill + convergence + checkpoint — order-of-magnitude comparable to a `/to-build` leaf, so the threshold is the same.

## Seam grounding (v12 — `--wire` mode)

A **wire contract** grounds a **seam** — a cross-module / cross-language behavior boundary where one side must NOT re-implement what the other side owns. Two shapes (v12 — broadened from the v11 "non-leaf DAG row only" assumption, which the 2026-06-10 dogfood proved too narrow):

- **`seam-kind: dag-row`** — cross-leaf glue that is its own `IMPLEMENTATION-DAG.md ## Leaf Status` row (an RPC bridge, a dispatch/apply step). No `design.md` directory, never gets an `implementation.md`.
- **`seam-kind: leaf-internal`** — a seam that lives **inside one leaf** whose `## Files to Modify` / `## Files to Create` span ≥ 2 modules or ≥ 2 languages (e.g., `mirror-create-restore` owns both catalog-Go restore AND dbaas-Python `mirror_cleanup`). This is the shape the v11 assumption missed entirely — and it is exactly where the 2026-06-10 restore-filter drift happened. The leaf still gets its normal `implementation.md`; the seam additionally gets a contract section.

Either way the work is real code an AFK agent writes or debugs during wire-up / e2e smoke, and without a contract that work is pure free-hand. This mode produces the contract.

**Entry**: `/to-implementation --wire` (explicit), OR auto when EITHER (a) `IMPLEMENTATION-DAG.md ## Leaf Status` carries wire-item rows (per `/to-e2e` seam detection — `dag-row` shape) lacking a `WIRE-CONTRACTS.md` section, OR (b) a leaf's `## Files to Modify/Create` spans ≥ 2 modules or ≥ 2 languages — a leaf-internal seam — with no contract section yet. The artifact is **tree-wide** `docs/design/WIRE-CONTRACTS.md` — one `## Wire item:` section per seam — sibling in spirit to `E2E-DESIGN.md` (seams are inherently cross-cutting, so they don't belong under any single leaf's directory even when `leaf-internal`).

For each wire item, ground (same grep+read discipline as a leaf — see [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md)) and fill:

```markdown
## Wire item: <name> — <X → Y one-line>
**Spec-version**: 1
**Seam-kind**: dag-row | leaf-internal  (if leaf-internal, name the owning leaf)
**Seam**: module `<X>` → module `<Y>` (<transport: RPC / bundle / shared KV / dispatch>)

### Behavior ownership
| Behavior | Owner (module / seam) | ADR |
|---|---|---|
| <behavior> | <owning module — the SINGLE place the design puts it> | ADR-XXXX D<n> |

### DO-NOT (anti-goals — behaviors owned elsewhere; this wire must NOT re-implement them)
- **<behavior>** — owned by <module> (<ADR>). [hand]
- **<approach>** — tried + reverted (<reason>), <ADR>. [auto: reverted-ADR]

### Orchestration order (documented)
1. <step> → 2. <step> → ...  (source: <file:line @ symbol>)
> A smoke that runs these out of order is a HARNESS bug, not a product bug (DRIFT cat 7 symptom-vs-seam).

### Anchors
- `file:line @ symbol` ×N  (the real insertion/connection points, grep+read verified)

### Smoke acceptance criteria
- [ ] <binary, observable-boundary smoke check>

### Depends on
- <leaves / other wire items that must land first>
```

**DO-NOT list — two sources:**
- **`[hand]`** — from the seam analysis + `### Behavior ownership` table: every behavior the table assigns to the *other* side is a DO-NOT for this side. Single-owner-per-behavior is the invariant; the DO-NOT list makes it visible to the AFK agent at the moment a live debug signal tempts a second implementation.
- **`[auto: reverted-ADR]`** — grep every ADR this wire's seam cites for `reverted` / `superseded` / `rolled back` / `回退` / `tombstone` near a named approach; list each hit so a reverted dead-end is not walked twice. This is the mechanical input to DRIFT-PROTOCOL category 7b. (Ties to memory `feedback_no_reverted_artifacts`.)

If an ownership question is genuinely undecided (no ADR assigns the behavior), do NOT pick a side — surface `[ADR candidate (cross-leaf)] <behavior> ownership` and route to `/grill-with-docs`, same as foundational-type ownership. `/to-build` consumes this contract: `### Anchors` → fingerprint, `### Smoke acceptance criteria` → acceptance walk, `### Behavior ownership` + `### DO-NOT` → category-7 drift check.

`WIRE-CONTRACTS.md` is augment-not-rewrite on re-run (same protocol as `implementation.md`): re-verify anchors per ANCHOR.md, re-run the reverted-ADR grep, preserve hand DO-NOT entries.

## File layout

`implementation.md` is a sibling to `design.md`, same directory:

```
docs/design/<root>/children/<x>/
├── design.md
└── implementation.md      ← produced by this skill (leaves only)
```

Non-leaf modules (directory has `children/`) never get an `implementation.md`. `/decompose-design` handles further breakdown. Cross-cutting **seams** (cross-leaf glue OR leaf-internal cross-module/-language boundaries) are grounded separately in the tree-wide `docs/design/WIRE-CONTRACTS.md` (see Seam grounding above), not under any leaf directory — a leaf-internal seam's leaf still gets its own `implementation.md`.

## Greenfield variant

If no source code exists, this skill is mostly out of scope. Run anyway to produce skeletons for `Files to Create` + `Build / Test / Run` + `Acceptance Criteria`. Mark every `Files to Modify` entry as `N/A — greenfield` and the prior-art check as `(no codebase yet)`.
