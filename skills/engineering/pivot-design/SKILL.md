---
name: pivot-design
description: Coordinate a late-stage architectural reversal across the design pipeline — when a decision baked into `design.md` / `implementation.md` / ADRs / `IMPLEMENTATION-DAG.md` turns out to be wrong and needs flipping. Mechanical coordinator (blast radius scan, ADR supersession bookkeeping, audit log, enforced step order) — does NOT generate design content or write ADR text; judgment work is delegated to user + `/grill-with-docs` + `/to-implementation`. Produces `docs/design/pivots/<YYYY-MM-DD>-<slug>.md` audit trail and adds supersession metadata to affected ADRs. Use when reversing a fundamental decision that touches ≥ 3 artifacts AND ≥ 1 existing ADR needs partial / full supersession; not for small tweaks, not for leaves already `shipped` (merged to `main` AND user-facing) — DAG `Status: done` does NOT block, Step 0.5 triages the done-layer (design-locked / unit-done-feature-branch / integration-done / shipped) and offers α/β/γ. Examples — "applier was supposed to run on engine but should be on catalog server", "we picked the wrong wire format", "module X/Y boundary needs to flip". Invoke as `/pivot-design <decision-keyword>` or when user mentions "reverse this design decision", "architectural pivot", "we got this wrong".
spec-version: 4
spec-history:
  v1: initial release
  v2: 'done-layer triage Step 0.5 — `done` no longer hard-refuses, only `shipped` does; gate decision (α/β/γ) recorded in pivot log frontmatter'
  v3: 'Step 0 blast radius scan delegated to Explore subagent — main context receives the structured BLAST-RADIUS-FORMAT output, not raw greps. Closes fact-3 (sub-agent context isolation) gap for the heavy read step. User-supplied synonyms are passed into the subagent prompt.'
  v4: 'Post-pivot state contract (7 invariants) — Step 4 extended with AC review (mechanical default reset + user override); Step 5 split 5a (DAG regen, HARD — defer only with explicit `dag-regen-deferred-until` expiration ≤ 14 days) + 5b (REVIEW regen, SOFT, deferrable). Step 3 supersession bookkeeping shrinks to ≤ 2-line cross-ref (per ADR-FORMAT.md "ADR ≡ current decision only"). Step 0.5 + Step 5a integrate OBLIGATIONS.md (OBL-01 layer sweep + OBL-02 stale-DAG refuse). Post-pivot resume = zero special path — affected leaves Status=partial → /to-build BFS picks them up.'
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format used in blast radius scan). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted pivot log; spec-version checks on inputs). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (the ADR-first gate consults the trigger categories to validate the new ADR matches a real category). [OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md) — Step 0.5 prelude sweeps OBL-01 (DAG `Layer` field); Step 5a refuses defer beyond expiration per OBL-02.

# Pivot Design

Coordinate the reversal of an architecturally significant decision after it has propagated through the pipeline (`design.md` → `implementation.md` → ADRs → DAG → REVIEW). Most of the heavy lifting is already covered by existing skills (`/grill-with-docs` writes the new ADR, `/to-implementation` re-grounds the leaf, `/design-review` validates). What this skill adds is the **mechanical coordination**: blast radius scan, enforced step order, supersession bookkeeping on old ADRs, and an audit log so future readers can reconstruct why the reversal happened.

**Coordinator, not generator.** Does not write design.md content. Does not write ADR text (delegated to `/grill-with-docs`). Does not re-ground implementation.md (delegated to `/to-implementation`). It enforces the 7-step ordering and writes the supersession metadata that no existing skill owns.

## When to use

**Use when ALL three:**
1. The decision being reversed is foundational enough that ≥ 1 ADR will exist after the reversal (or already exists and needs supersession).
2. The change touches ≥ 3 distinct artifacts across `design.md` / `implementation.md` / ADRs / `IMPLEMENTATION-DAG.md`.
3. The affected leaves in `IMPLEMENTATION-DAG.md`'s `## Leaf Status` table are not all `shipped` (merged to `main` AND user-facing). DAG `Status: done` in phased-delivery projects usually means `unit-done` or `integration-done` — does NOT block; see Step 0.5 for done-layer triage + α/β/γ decision.

**Don't use when:**
- Drift signals from `/design-review` are mechanical fixes (frontmatter retrofit, DAG re-emit, tag qualifier add) — those are `/to-implementation` augment passes.
- The decision change is only in wording / rationale on an existing ADR with no behavioral consequence — just edit the ADR.
- The decision affects exactly one leaf with no external consumers — change `design.md` + re-ground that leaf, skip the ceremony.
- Affected leaves include any `shipped` code (merged to `main` AND user-facing) — that's now a `refactor + revert` scope, beyond this skill. Surface to the user; recommend `git revert` + restart from `/decompose-design`. Note: DAG `Status: done` ≠ `shipped` in phased-delivery projects — Step 0.5 classifies the layer; only `shipped` hard-refuses here. `unit-done-feature-branch` and `integration-done` route through Step 0.5's α/β/γ choice instead.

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

### Step -1 — Obligation sweep prelude (v4)

Read [../pipeline-shared/OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md). Select rows where `Owner(s)` includes `pivot-design`. Currently:

- **OBL-02 first** — if latest pivot log frontmatter `dag-regen-deferred-until` past date AND DAG `produced-at` < pivot log `produced-at` → **refuse main flow** with surface message; user runs `/to-implementation` DAG emission to clear before starting a new pivot. (You can't pivot on stale DAG — the blast radius scan needs accurate leaf topology.)
- **OBL-01** — discharged inline within Step 0.5 (done-gate triage already reads git state per affected leaf).

### Step 0 — Blast radius scan

Per [BLAST-RADIUS-FORMAT.md](./BLAST-RADIUS-FORMAT.md).

**Synonym prompt (main context)**: ask the user for synonyms of the decision-keyword. Example: "for `applier-process-placement`, synonyms might be `Mirror Engine bgworker`, `catalog_extension`, `MirrorApplierLauncher`". This step is **deliberately interactive** — automatic synonym expansion produces too much noise.

**Delegate the scan to an Explore subagent** (Agent tool, `subagent_type: Explore`). The subagent runs the grep + classify procedure per [BLAST-RADIUS-FORMAT.md](./BLAST-RADIUS-FORMAT.md) and returns the structured output (the `# Blast Radius — <keyword>` document). Main context receives the classified summary, not raw grep output — closes fact-3 (sub-agent context isolation) for the heavy read step.

Subagent prompt skeleton:

> Perform a blast radius scan for decision keyword `<keyword>` plus synonyms `[<synonym-1>, <synonym-2>, ...]`. Grep `docs/design/**/*.md` + `docs/adr/*.md` + `CONTEXT.md` + `CONTEXT-MAP.md` (if present) + `docs/design/pivots/*.md`. Skip ADRs already `## Status: Superseded` and lines under `<!-- pre-pivot reference -->` markers. Classify each hit per BLAST-RADIUS-FORMAT.md: `needs-flip` / `needs-check` / `consequence-only` / `history`. Return the formatted scan document — sections, totals, affected-leaves block (with DAG `Status` per leaf). Do not write any file; just return the document text. No code grep (this skill is design-doc / ADR scoped).

After the subagent returns, main context reads the scan totals to decide: if total hits = 0 → refuse with "decision keyword not present; check spelling or widen synonyms". If total hits = 1 → refuse with "single hit doesn't warrant /pivot-design; edit in place". Otherwise proceed to Step 0.5.

Embed the returned scan document verbatim into the pivot log's `## Blast radius` section at Step 6 (no main-context re-derivation).

### Step 0.5 — Done-gate triage (with OBL-01 sweep)

`done` in `IMPLEMENTATION-DAG.md` is **not binary**. For pivot disposition, classify each affected leaf into one of four layers:

| Layer | Meaning | Default disposition |
|---|---|---|
| `design-locked` | `design.md` decided, no `implementation.md` written yet (or written but no code) | β / γ — proceed normally; γ skips Step 4 since nothing to re-ground |
| `unit-done-feature-branch` | DAG row `Status: done, Layer: unit` (incl. project-policy "partial-with-zero-[!]-and-zero-contract-gaps treated as effective done"); code committed to a feature branch only; no user-facing surface yet | **β recommended** — override gate, annotate, proceed |
| `integration-done` | Phase-N e2e PR landed, but branch not merged to `main` / no user surface | β with explicit warning — override but flag the integration cost |
| `shipped` | DAG row `Layer: shipped` (per OBL-01) AND user-facing | **α — hard refuse**; surface revert recommendation |

**Classification procedure**, per leaf in the blast radius's `## Affected leaves` block:

1. **OBL-01 sweep first** — per [OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md). For each affected leaf with DAG row `Layer != shipped`, run trigger (`git log -1 --format=%H` on each `Files to Modify` / `Files to Create` path, all reachable from `main`). For passing leaves, write back `Layer: shipped`. git unreachable → skip + warn; fall through to manual probe in step 2.
2. Read `IMPLEMENTATION-DAG.md` for the leaf's `Status` + `Layer` entry, including any project-policy declaration the project has adopted (consumed by `/verification-overview`'s `project-policy: ...` line, if present).
3. Probe additional state (only when OBL-01 sweep insufficient — e.g., distinguishing `integration-done` from `unit-done`):
   - Is there a "phase-N e2e verification owned by phase-N PR carry-over" marker in the leaf's Acceptance Criteria? → likely `unit-done` or `integration-done`, not `shipped`.
   - Does the leaf's `implementation.md` Execution Log show user-facing acceptance (smoke tests against the deployed surface)? → `shipped` (cross-check against OBL-01 result).
4. Assign one layer per leaf.

**Then surface the triage to the user** with the three choices:

- **α — strict refuse + revert.** Default only if any leaf classifies as `shipped`. Skill exits; instruct user to `git revert` + `/decompose-design` from scratch.
- **β — override + annotate.** Proceed with Steps 1-7. Gate decision is recorded in pivot log frontmatter (`gate-decision: override-unit-done` or `override-integration-done`) plus a one-line `gate-rationale`. Default for `unit-done-feature-branch` / `integration-done`.
- **γ — skip re-ground (simplified).** Proceed with Steps 1-3 + 5-7; skip Step 4's `/to-implementation` invocation. Default only when every affected leaf is `design-locked` (no `implementation.md` exists yet, so there's nothing to re-ground).

User picks. Record (gate-decision, gate-rationale, per-leaf classification table) for Step 6 to emit into the pivot log.

**Why this gate**: `done` in a phased-delivery project usually means `unit-done` (per the project's effective-done policy) — code on a feature branch with zero production exposure. Strict `git revert` on `unit-done` work discards already-PASSED verification (Hook + GUC + CLI smoke that this pivot does not invalidate). The α/β/γ choice puts the cost of revert in the user's hands instead of the skill's.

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

### Step 3 — ADR supersession bookkeeping (≤ 2-line cross-ref)

Per [ADR-FORMAT.md](../grill-with-docs/ADR-FORMAT.md) — supersession bookkeeping in the **old** ADR stays ≤ 2 lines. Detailed rationale lives in the new ADR or the pivot log (Step 6), not in the old ADR.

For each ADR whose `## Decision` or `## Consequences` references the old behavior, the skill **automatically** writes:

In the **superseded** ADR (e.g., ADR-0009):
```markdown
## Status
Accepted — 2026-MM-DD

**Partial supersession (2026-MM-DD)** — `<section name>` decision 由 [ADR-NNNN §<section>](NNNN-...) 取代; 详 [pivot 2026-MM-DD](../design/pivots/2026-MM-DD-<slug>.md).
```

≤ 2 lines + ≤ 1 sentence per claim. **Do not** append `## Amendment YYYY-MM-DD` block, `## Cross-references` section, or multi-paragraph rationale — that's the new ADR's / pivot log's job (per ADR-FORMAT.md anti-patterns).

In the **new** ADR (ADR-NNNN), the skill appends:
```markdown
## Supersedes
- **ADR-MMMM** — partial: `<section>` only. 详 [pivot 2026-MM-DD](../design/pivots/2026-MM-DD-<slug>.md).
- **ADR-KKKK** — full.
```

The user has approved the new ADR's content in Step 1; the skill only adds this metadata section — not the substantive decision text.

Full supersession (rare): old ADR's `## Status` adds `Superseded by [ADR-NNNN](NNNN-...) (2026-MM-DD) — 详 pivot ...` line.

### Step 4 — Implementation re-ground + AC review (v4 — invariants 3/4/5)

For each affected leaf (extracted from blast radius scan's `implementation.md` hits):

**4a. Re-ground via `/to-implementation`** — invoke `/to-implementation <leaf-path>` with new ADR ID as context.

Enforce that `/to-implementation` writes a **retrofit-pass marker** at the top of `## Code Grounding Log` that explicitly names the pivot:

```markdown
- **Retrofit pass (2026-MM-DD, ADR-NNNN architectural reversal)**: <one-line summary of the reversal>. <list of sections re-grounded>.
```

If `/to-implementation` returns `Status: partial` for any leaf (grounding hit a gap) — capture it in the pivot log; the skill continues, but the verdict will note "partial reversal".

**4b. AC review (v4 — invariant 4)** — for each currently `[x]` AC in the affected leaf's `## Acceptance walk — current state` section, classify:

- **Default: mechanical reset** — if the AC's verification source (test / `Files to Modify` path / referenced ADR) was touched by Step 2 design edits or Step 4a retrofit → propose **reset `[x]` → `[ ]`** with rationale "evidence invalidated by pivot 2026-MM-DD".
- **Default: keep** — if not touched → propose keep `[x]`.
- **User override** — present the proposed per-AC default list inline; user can override any item per-AC. Override default conservatively to "reset" if uncertain.

After AC review, update the leaf's current-state section: bump date heading + apply resets + append a new sentence to relevant `### Run:` Status decision recording the pivot-driven flip (so history preserved per EXECUTION-LOG-FORMAT.md v3 in-place-edit rule).

**4c. Frontmatter Status sync (invariant 5)** — if any AC reset OR new `Files to Modify` / `Files to Create` entry added OR new AC stubbed:
- impl.md frontmatter `Status` → `partial`
- otherwise keep current Status

The Status change feeds Step 5a (DAG sync).

### Step 5a — DAG regen (HARD — invariant 6)

Run `/to-implementation`'s DAG emission step. Verify:
- DAG `## Leaf Status` row for each affected leaf matches the impl.md frontmatter `Status` written in Step 4c (partial vs done).
- DAG `produced-at` newer than pivot log `produced-at` (so OBL-02 stale-check doesn't fire on next skill invocation).

**Defer is allowed** only with explicit user opt-in:
- Convergence checklist surfaces the option
- If deferred, set pivot log frontmatter `dag-regen-deferred-until: <YYYY-MM-DD>` — **max 14 days from today** (project may tighten via `pipeline-config: dag-regen-max-defer-days: N` in CHARTER.md)
- After expiration date, OBL-02 (per OBLIGATIONS.md) refuses `to-implementation` / `to-build` / next `pivot-design` until DAG regen runs

If `dag-regen-deferred-until` is unset → DAG regen ran cleanly this Step.

### Step 5b — REVIEW regen (SOFT)

Invoke `/design-review` for a full pass. Compare the new REVIEW.md's drift signal counts against the pre-pivot REVIEW.md — record the deltas in the pivot log:

```
Pre-pivot:  A=N1 / C blocking=M1 / C advisory=K1 / B=B1 / F=F1
Post-pivot: A=N2 / C blocking=M2 / C advisory=K2 / B=B2 / F=F2
```

REVIEW.md is a terminal snapshot — re-rendered on demand each `/design-review` invocation; not a canonical pipeline input (see [OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md) "What's NOT in scope"). **Defer allowed without expiration** — pivot log records `review-regen: deferred` or `review-regen: landed`. Next `/design-review` invocation will re-render on demand.

Expected effects per pivot type are noted as commentary, but the skill doesn't grade them subjectively — it surfaces deltas for human read.

### Step 6 — Pivot log written

Per [PIVOT-LOG-FORMAT.md](./PIVOT-LOG-FORMAT.md). Write `docs/design/pivots/<YYYY-MM-DD>-<slug>.md` capturing: the new ADR, the blast radius scan summary, the list of files changed (with old/new line refs), the retrofit markers installed, the pre/post REVIEW deltas, and a reviewer signoff slot.

Lazy-create `docs/design/pivots/` directory on first run.

### Step 7 — Convergence + checkpoint

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) — 7 invariants. All boxes tick → render the pivot log inline + offer:
- (a) **Signoff** — reviewer (user or named delegate) initials the signoff line in the pivot log; skill ends.
- (b) **Issue surfaced** — Step 5b's `/design-review` raised a new BLOCKING signal that's a consequence of the pivot; route back through `/grill-with-docs` (for a new ADR) or `/to-implementation` (for re-grounding).
- (c) **Defer signoff** — pivot log saved without signoff line; user signs off later. Skill stops.

## Post-pivot resume

`/pivot-design` does NOT internally re-execute affected leaves. The contract: after a successful run, 7 invariants hold, leaving the pipeline in a state normal skills can pick up:

- Affected leaves with reset AC → frontmatter `Status: partial` (Step 4c) → DAG `## Leaf Status` row marked `partial` (Step 5a)
- `/to-build` resume detection (BFS for first non-`done` leaf) naturally picks them up
- After re-execution lands code, OBL-01 sweep promotes them back to `Layer: shipped` over time

Normal resume path:

```
/to-build  (or /loop /to-build)  →  BFS picks affected leaves (now partial)
                                  →  re-execute per new impl.md
                                  →  done → continue pre-pivot queue
```

No "Step 8 re-execute" / "Step 9 re-verify" inside `pivot-design`. The pivot's job ends when the 7 invariants hold.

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
