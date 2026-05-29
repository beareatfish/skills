# PHASE.md Format

The literal structure of `docs/design/PHASE.md`. **Single active PHASE.md at any time**; previous phases archived to `docs/archive/phases/PHASE-<YYYY-MM-DD>-phase<N>.md` (sibling to `docs/archive/design/`).

## Filename

- Active: `docs/design/PHASE.md`
- Archived (after rollover): `docs/archive/phases/PHASE-<YYYY-MM-DD>-phase<N>.md` (date = when phase ended; N = phase number that file represented)

## Template

```markdown
---
spec-version: 1
produced-by: phase
produced-at: {{ISO 8601 UTC}}
target-phase: {{1 | 2 | 3 | ...}}
previous-phase: {{archive path | none if iteration 1}}
based-on:
  design-tree: docs/design/{{root}}/ @ {{git-SHA-short}}
  charter: docs/design/CHARTER.md @ {{git-SHA-short | n/a}}
  previous-phase: {{archive path | none}}
---

# Phase {{N}} — {{phase short name, e.g., "MVP", "multi-source", "TLS"}}

## Phase definition

{{One sentence — what does this phase ship?}}

> Example: "Phase 1 ships a single-Mirror catalog sync against one hardcoded subscription, with manual bootstrap and minimal CLI."

## Success criteria

(3-5 concrete bullet points — observable outcomes that mean "phase shipped".)

- {{criterion 1: e.g., "Mirror Cursor advances monotonically when source commits OBCs"}}
- {{criterion 2}}
- ...

## In-scope items

(Items from the design tree's Q11/Q11a/c/d outputs that THIS phase handles. Each entry: source citation + brief rationale.)

### Q11 anomalies (in-scope)

- `{{cdc/design.md ## Error modes #N}}` — **{{anomaly}}** — owned by `{{child}}`. Rationale: {{1-sentence why this phase, e.g., "probability=daily AND no workaround"}}.
- ...

### Q11a lifecycle phases (in-scope)

- `{{cdc/design.md ## Stress-test walks → Lifecycle}}` — **{{lifecycle phase, e.g., First-time bootstrap}}** — owned by `{{child}}`. Rationale: {{e.g., "bootstrap is the entry point of phase deliverable"}}.
- ...

### Q11c observability surface (in-scope)

- `{{cdc/children/replication-applier/design.md ## Stress-test walks → Observability}}` — **{{metric/signal: failure-signal status field}}** — owned by `{{child}}`. Rationale: {{e.g., "required for production operability"}}.
- ...

### Q11d concurrency scenarios (in-scope)

- `{{cdc/design.md ## Stress-test walks → Concurrency #N}}` — **{{scenario}}** — owned by `{{child}}`. Rationale: {{e.g., "race-without-owner; can't ship with unresolved race"}}.
- ...

## In-scope leaves

(Leaves whose `to-implementation` grounding is required for this phase. Mark `full` if all leaf items in-scope, `partial` if only some.)

| Leaf | Status | Items in-scope |
|---|---|---|
| `cdc/children/replication-channel/children/fanout-worker` | full | all Q11 + Q11a + Q11c + Q11d items |
| `cdc/children/replication-applier` | full | ... |
| `cdc/children/mirror-control` | partial | `Create/Describe/Delete` only; `Pause/Resume` deferred |
| `cdc/children/bootstrap-clone` | full | ... |
| ... | ... | ... |

## Out-of-scope items (deferred)

(Items NOT in this phase + target phase + rationale.)

### Q11 anomalies (deferred)

- `{{cdc/design.md ## Error modes #M}}` — **{{anomaly}}** — target: phase **{{N+1}}**. Rationale: {{e.g., "probability=quarterly + has manual workaround"}}.
- ...

### Q11a lifecycle phases (deferred)

- `{{Q11a steady-state upgrade}}` — target: phase **{{N+1}}**. Rationale: {{e.g., "no version skew possible in phase 1"}}.
- ...

### Q11c observability (deferred)

- ...

### Q11d concurrency (deferred)

- ...

## Out-of-scope leaves (deferred)

| Leaf | Target phase | Rationale |
|---|---|---|
| `{{leaf-path}}` | {{N+1}} | {{1-line}} |
| ... | ... | ... |

## Cross-phase invariants honored

(Cross-phase invariants from design tree `## Deferred` sections that THIS phase must preserve. Each invariant **must name owning leaf(s)** — downstream `/to-implementation` v7+ uses `owned by` to deterministically allocate which leaves' `implementation.md` need a `## Cross-Phase Invariants Honored` entry. Without explicit owners, allocation falls back to content-matching heuristic which has known miss cases.)

- **Invariant**: {{verbatim text — what current phase must preserve, e.g., "`mirror_meta` KeyBuilder MUST be composite `(mirror_id, source_tenant)` even though phase 1 single-source — preserves phase-2 multi-source extensibility"}}
  - **Source**: `{{path/to/design.md}} ## Deferred` (or `## Non-Purpose` if cross-iteration)
  - **Owned by**: [`{{leaf-name-1}}`, `{{leaf-name-2}}`, ...] — in-scope leaves whose implementation embodies this preservation
  - **Why these owners**: {{1 sentence — what concrete code/schema in these leaves carries the preservation, e.g., "replication-applier owns `mirror_meta` KeyBuilder; table-subscription owns parallel `subscriptions` KeyBuilder"}}
- ...

**`Owned by` rules:**
- MUST name ≥ 1 in-scope leaf from `## In-scope leaves` table (out-of-scope leaves can't preserve anything this phase).
- For invariants spanning multiple leaves (e.g., shared schema), name all relevant leaves.
- For invariants that just *describe* a constraint but don't require active preservation in any in-scope leaf this phase, surface as Open Question — "should this invariant have a leaf-side guard?" — don't ship phase with unowned invariants.

## Open questions for this phase

(Decisions still needed before grilling. Phase-specific; differs from design.md `## Open Questions` which are design-level.)

- {{e.g., "Does phase 1's `mirror-control` need authentication on lifecycle RPCs, or is internal-network sufficient?"}}
- ...

## Reviewer signoff

> **{{empty until signed}}**
>
> By signing, reviewer attests:
> - In-scope items genuinely required for phase deliverable (no scope creep)
> - Out-of-scope items have explicit target phase + non-blocking rationale
> - Cross-phase invariants honored
>
> Signed: `{{name}}` — `{{YYYY-MM-DD}}`
```

## Rules

- **Single active PHASE.md.** Never have `PHASE-1.md` + `PHASE-2.md` etc. at `docs/design/` root — that loses "what's current" signal. Active is always `PHASE.md`; archived ones go to `docs/archive/phases/` with full date+phase suffix.
- **Every item from Q11/Q11a/c/d must be classified.** Either in-scope (current phase) or out-of-scope (with target phase). No item silently dropped.
- **Item references cite source path + section name.** Future readers must be able to `cat <path>` to find the original item.
- **In-scope leaves can be `full` or `partial`.** Partial = some sub-items deferred; `to-implementation` reads PHASE.md to filter which acceptance criteria to ground.
- **No design.md edits.** This artifact is overlay only. If design.md needs changing, that's `/decompose-design` incremental update territory, not phase's.
- **Cross-phase invariants are carry-from-design.** They originate in design.md `## Deferred` (cross-phase invariant fields). PHASE.md surfaces them for the current phase's awareness; doesn't invent new ones.
- **Reviewer signoff slot stays empty if no human attested.** Same convention as pivot log; legitimate to ship phase work without signoff if user is the sole reviewer.
- **Phase definition + success criteria are user-authored.** LLM may propose drafts, but these reflect product/engineering intent and must carry user voice.

## Anti-patterns

- ❌ **`## Phase <N> Outcome` / `## Status summary` section in PHASE.md.** Not in template. PHASE.md is a **scope contract** (in/out items, success criteria, cross-phase invariants), not a live status board. For live "what's been verified" state, read `VERIFICATION.md` (regenerated on demand by `/verification-overview`). Hand-adding an Outcome section creates a stale-snapshot trap — cdc 2026-05-19 froze `manifest-file-sync 0/8` while VERIFICATION's live count was `6/8`. If a frozen snapshot is genuinely needed (e.g., phase-shipping moment), capture in commit message or release note, not PHASE.md.
- ❌ **Re-running `/phase` to "refresh outcome".** `/phase` is for scope decisions only. Status drift is `/verification-overview`'s lane.

## Deferred-item containers

`/phase` Step 1b harvests deferred items from previous phase across 4 known containers (see phase SKILL.md Step 1b). When producing skills emit phase-N+1 deferrals during phase-N work, route to the appropriate container — not into PHASE.md directly:

| Container | Stores | Producer skill |
|---|---|---|
| `design.md ## Deferred` section | Architectural deferred (e.g., "phase-2 加 sinval listener") | `decompose-design`, `to-implementation` grounding |
| `implementation.md ## Phase N+1 Acceptance Criteria (deferred)` | AC-level deferred | `to-implementation` v6+ (phase-aware mode) |
| Independent ADR `phase: N+1` `Status: Proposed` | Decision-level deferred | `grill-with-docs` |
| `E2E-DESIGN.md ## Uncovered e2e-only AC` with `defer-to-phase-N+1` | Journey-level deferred | `to-e2e` Phase B |

**Not a container**: phase-N+1 sketch sections embedded inside phase-N ADRs. See [ADR-FORMAT.md](../grill-with-docs/ADR-FORMAT.md) anti-patterns.
