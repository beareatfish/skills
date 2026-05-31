# Convergence Checklist — condense-adr

New Draft ADR set is written, CONDENSE-LOG.md is in place, hand-off happens only when ALL boxes tick. One unchecked box blocks — loop to the indicated step.

## The checks

### 1. Step 0 inventory covers every eligible ADR

**Pass:** Every ADR in `docs/adr/` with `Status: Accepted` OR non-pointer `Status: Draft` has at least one sub-decision in the inventory. Pointer-Draft / Superseded / Rejected ADRs have a `skipped:` entry with reason. Inventory total = sum of per-ADR sub-decision counts; no ADR is silently dropped.
**Fail:** An eligible ADR is absent from the inventory; OR an ineligible ADR was decomposed (pointer-Draft included); OR per-ADR counts don't sum.
**Fix:** Re-run Step 0 over the full `docs/adr/` listing. For pointer-Draft inclusion, demote to skipped and note in CONDENSE-LOG.

### 2. Decompose pass assignment is consistent per ADR

**Pass:** Each ADR's sub-decisions all come from exactly one Pass (1, 2, or 3 per DECOMPOSE-RULES.md). Mixed-pass within one ADR is a bug — the algorithm specifies "stop at the first pass that matches".
**Fail:** Some ADR has both `D[N]`-form and `H<N>`-form sub-decisions; OR has `M` sub-decision plus other sub-decisions.
**Fix:** Re-run Step 0 for the affected ADR with strict Pass precedence.

### 3. Tag histogram user-reviewed

**Pass:** Step 1 user checkpoint was reached; tag histogram surfaced; user took an action (accept-as-is, rename, remove, add, or split). Net-new `*`-flagged tags either were renamed-to-seed by user OR were explicitly accepted with override reason. Override reasons recorded in `.condense-staging/checkpoint-tagging.md`.
**Fail:** Tagging emitted without user checkpoint; OR `*`-flagged net-new tags remain in the final tag set without user override; OR no override reasons captured for non-default actions.
**Fix:** Re-run Step 1 checkpoint with histogram + interactive prompt.

### 4. Graph parameters + components user-reviewed

**Pass:** Step 2 user checkpoint reached for every non-trivial component (size ≥ 2). For each: action ∈ {accept, split, reject-to-singletons, merge} recorded with override reason if non-default. `min-topical-overlap` value + edge-rule (axis-equal AND (umbrella-equal OR topical ≥ N)) recorded in `.condense-staging/components.md` frontmatter. Bridge nodes flagged and explicitly handled (kept / moved / duplicated). Components are axis-pure per [RECLUSTER-RULES.md](./RECLUSTER-RULES.md) — no component contains members from two different axis tags. Each edge labeled `'U'` (umbrella-equal) or integer (topical-overlap count) in the components dump for user inspection.
**Fail:** A non-trivial component bypassed checkpoint; OR bridge nodes unhandled; OR `min-topical-overlap` not recorded; OR component contains members from two different axis tags (edge rule violation); OR giant component (> 7) auto-emitted without warning.
**Fix:** Re-run Step 2 checkpoint loop.

### 5. No content loss — every sub-decision mapped to exactly one new ADR

**Pass:** For each sub-decision in the Step 0 inventory, exactly one new ADR's `## Provenance` table lists it. Bridge-node duplication (sub-decision referenced in two new ADRs) is allowed BUT the body lives in only one new ADR; the other's Provenance row is marked `inheritance: pointer-only (see new ADR-NNNN)`. Skipped (pointer-Draft / placeholder-demoted) sub-decisions appear in CONDENSE-LOG `## Inventory` but not in any new ADR — also acceptable as long as the log explains why.
**Fail:** Some sub-decision appears in 0 new ADRs without a log entry; OR appears in 2+ new ADRs with body content in both (true duplication, not pointer-only).
**Fix:** Diff `inventory.md` vs union of all new ADRs' Provenance tables; reconcile gaps and duplicates.

### 6. Every new ADR has Provenance + Status: Draft

**Pass:** Every new ADR has:
- `## Status: Draft` (NEVER Accepted at this step).
- `## Provenance` table per SKILL.md Step 3 format. Every member sub-decision ID appears in the table with inheritance type ∈ {verbatim, condensed, merged, pointer-only, 1:1}.
- Frontmatter `source-archive` field pointing to the archived old-set location.
- `## Open Questions` section if Step 3 surfaced disagreements among member sub-decisions (allowed to be absent if no disagreements).
**Fail:** Status: Accepted slipped in; OR Provenance missing / incomplete; OR source-archive path missing or wrong.
**Fix:** Re-emit ADR per SKILL.md Step 3 template.

### 7. CONDENSE-LOG.md complete

**Pass:** `docs/design/CONDENSE-LOG.md` exists (or `<output-dir>/docs/design/CONDENSE-LOG.md` in dry-run) with all sections per SKILL.md Step 4: frontmatter (spec-version 1, source-archive, run timestamp, source commit SHA), `## Inventory`, `## Tag histogram`, `## Components` (verdicts per new ADR), `## User overrides` (every checkpoint deviation + reason), `## Hand-off` (option a/b/c/d chosen).
**Fail:** Any section missing; OR no source commit SHA; OR user override section empty when the staging checkpoint files show non-default actions.
**Fix:** Re-emit log from the staging checkpoint files.

### 8. Hand-off explicit (or distill-chain handback)

**Pass:** Step 4 checkpoint completed. Two valid endings:
- **Independent invoke**: user picked option (a) `/grill-with-docs` / (b) pause / (c) revise. Skill exits with explicit status.
- **`when=distill-step-3.5` chain**: skipped the menu; control returned to `/distill-design` Step 4 (lessons). Distill's Step 6 archive move owns the old-ADR-set archive (condense's Step 4 archive step was skipped). CONDENSE-LOG.md still written so distill Step 5 CHARTER can reference it under `based-on`.
**Fail:** Skill exits without a recorded ending; OR `when=distill-step-3.5` ran but ALSO did the archive move (double-archive); OR independent invoke skipped the menu.
**Fix:** Re-emit hand-off prompt OR (for chain mode) verify distill's Step 4 picked up control.

## Note on partial outcomes

`/condense-adr` is mostly all-or-nothing — partial outcomes are rare. Legitimate partial states:

- **Stop-after=stepN dry-run**: skill halts after step N, no archive, no log finalization. Staging files under `.condense-staging/` are the durable output. User inspects and either re-runs full or discards.
- **User picks option (c) revise at Step 4**: loop back to Step 2 (recluster) or Step 1 (retag) per user instruction; do NOT re-archive (Step 4.1 hadn't run yet at the checkpoint).

If Step 4.1 (archive move) fails mid-flight (e.g., `git mv` errors), HALT — do NOT write CONDENSE-LOG.md, because a half-archived state plus a log would be confusing. Surface error; recover; re-run from Step 4.1.
