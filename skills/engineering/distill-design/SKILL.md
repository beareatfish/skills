---
name: distill-design
description: Clean-restart the design pipeline after wire-up / e2e churn has overwritten upstream artifacts past the point patches can absorb. Distills the gauntlet-validated essence of iteration N — Proven / Probable / Suspect / Discarded layered classification — into `docs/design/CHARTER.md`, **rewrites the ADR set from 0001 as clean Drafts** stripped of supersession noise (old `docs/adr/` archived intact alongside the design tree), then hands off to `/grill-with-docs` to promote Drafts → Accepted before `/decompose-design` starts iteration N+1. Use when wire-up / e2e surfaced contradictions that overturned upstream decisions, `implementation.md` got purged or reverted across multiple spec versions, and `docs/adr/` accumulated partial-supersede / wording-patch noise that the next iteration's reader shouldn't have to wade through. Invoke as `/distill-design` or when user mentions "屎山 / 推倒重来 / clean restart / 文档充满补丁".
spec-version: 2
spec-history:
  v1: initial release — 4-tier ADR stickiness (Sticky/Reviewable/Deprecate/Reopen), ADRs persisted across iterations, distill was coordinator-only
  v2: validation-level 4-tier (Proven/Probable/Suspect/Discarded with strict e2e gauntlet criteria); ADRs renumbered from 0001 with old `docs/adr/` archived alongside the design tree; CHARTER organized by validation layer; per-cluster mode (redraft for noisy archives + N:1 merges; pointer for 1:1 clean archives); cluster merge requires topic overlap (wording-patch lineage alone is not sufficient); hand-off sequenced grill → decompose
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md).

# Distill Design

Reset the design pipeline after **the downstream gauntlet (wire-up → integration → e2e)** has surfaced contradictions that overturned upstream decisions, made implementation throw-away across spec churn, and left `docs/adr/` patched into noise. Distill into the **gauntlet-validated essence** — what survived, what's still untested, what's suspect, what's overturned — then hand off to `/grill-with-docs` to lock the clean ADR set, then `/decompose-design` to start iteration N+1 from a true clean slate.

**Not a code reset** — code in `done` leaves is untouched. **Not a memory wipe** — the old `docs/adr/` set and old design tree are archived intact (sibling location), reachable for audit; only the working tree is cleaned.

**Partial generator (v2 shift).** The skill computes the iteration counter, layers ADRs by gauntlet evidence, archives both tree + `adr/`, **and drafts a renumbered ADR set distilled from the old**. Per cluster, that draft is either a full redraft (when archive Decision had noise or cluster is N:1 merge) or a pointer stub (when archive is clean 1:1) — see Step 3. It does NOT promote those Drafts to Accepted — that's `/grill-with-docs`'s job (rewrite, inline, or ratify per cluster mode). It does NOT re-decompose — that's `/decompose-design`. Both called at hand-off.

## When to use

**Use when ALL three:**

1. The downstream gauntlet (wire-up / integration / e2e) has churned upstream artifacts past the point patches can absorb. Concrete signals (any 2+):
   - `implementation.md` was purged or reverted ≥ 2 times across the iteration
   - spec-version (or equivalent) shifted ≥ 3 times within one iteration with retrofit each time
   - `docs/adr/` has ≥ 3 partial-supersede ADRs OR ≥ 1 full-supersede
   - `/design-review` keeps surfacing the same cluster of (C) signals across grill rounds
   - `IMPLEMENTATION-DAG.md ## Partial leaves` stayed > 30% across iterations
2. The user judges incremental fixes now cost more than rebuild. (Skill does **not** set a hard threshold.)
3. There is enough validated material to preserve — at least one ADR has wire-up or e2e evidence, OR the architectural spine (root design.md Purpose / Boundary) is judged stable. Without preservable material, just `/decompose-design` from scratch — no charter needed.

**Don't use when:**

- This is iteration 1 with no implementation evidence at all — nothing has been through the gauntlet yet; edit incrementally instead.
- The cruft is in one or two leaves only — local fix, not pipeline reset.
- One foundational decision is wrong — that's `/pivot-design` (single-decision reversal preserves the rest).
- Code in `done` leaves needs to change — distill doesn't touch code; coordinate refactor after distill (out of scope here).

## Inputs

**Required filesystem state:**
- `docs/design/<root>/` with at least one leaf `design.md`.
- `docs/adr/` with at least one `## Status: Accepted` ADR.

**Optional:**
- Previous `docs/design/CHARTER.md` (read for accumulated `## Lessons`).
- `git log` over the iteration's lifecycle — used as lesson source #5 (see [DISTILLATION-RULES.md](./DISTILLATION-RULES.md)).

**No arguments required for normal mode** — root + iteration discovered from filesystem.

**Optional arguments (dry-run / scoped run)**:

- `working-dir=<path>` — run distill against a different repo than the current cwd. Path is treated as the working-dir root (so it must contain `docs/design/<root>/` + `docs/adr/`). Reads only; no writes outside `output-dir`.
- `output-dir=<path>` — redirect all writes to this directory instead of the working-dir. **Layout under `output-dir` mirrors the working-dir layout exactly**: CHARTER goes to `<output-dir>/docs/design/CHARTER.md`, new Draft ADR set goes to `<output-dir>/docs/adr/*.md`, archive moves (if Step 6 runs) go to `<output-dir>/docs/archive/design/<root>-<date>-iter<N>/...`. Never flatten to `<output-dir>/CHARTER.md` + `<output-dir>/adr/` — keeping the `docs/` subtree intact lets `diff -r` against the working-dir surface real changes cleanly.
- `stop-after=stepN` — end the skill after step N (1-7). Subsequent steps skipped; CONVERGENCE-CHECKLIST not run for skipped checks. Typical dry-run: `stop-after=step5` (CHARTER + Draft ADR set written, archive move + hand-off deferred).
- `no-archive=true` — skip Step 6 archive move even if `stop-after` would otherwise reach it. Equivalent to `stop-after=step5` on the archive dimension; `stop-after` is the more general lever. Use this when the user wants to test Step 7 hand-off semantics without committing to archive.
- `context=<string>` — operator-provided trigger context (e.g., "spec-version churn + 2 impl.md purges"). Appended to CHARTER frontmatter `based-on` as a dedicated entry `- operator-trigger@<distill timestamp>: <verbatim context>` (see CHARTER-FORMAT.md "operator-trigger entry" rule). Does NOT override the gauntlet-cruft signal scan — both the operator-stated trigger AND the mechanical signal counts get surfaced at Step 0.

**Default (no args)**: working-dir = cwd; output-dir = working-dir (in-place); Step 6 archive move runs; full hand-off prompt at Step 7.

## Process

### Step 0 — Iteration counter + readiness check

Compute the new iteration number with the **live-CHARTER-wins** rule, parsing TWO independent live signals (root design.md is authoritative when they disagree):

```
archive_count = count(docs/archive/design/<root>-*)
charter_iter  = parse(docs/design/CHARTER.md frontmatter "iteration:")           if file exists, else 0
root_iter     = parse(docs/design/<root>/design.md frontmatter "iteration:")     if file exists, else 0
live_iter     = max(charter_iter, root_iter)
iter_new      = max(archive_count, live_iter) + 1
```

**Why two signals**: CHARTER frontmatter `iteration:` is convention-drift-prone — different distill rounds historically used either "primer-target iteration" (per CHARTER-FORMAT.md template) or "iteration just distilled" interpretation. Root `<root>/design.md` frontmatter `iteration:` is written by `/decompose-design` with a consistent convention ("this design tree IS iter N"), so when the two disagree, **root design.md wins**. The `max(...)` is the mechanical tie-breaker — both signals can only push iter_new higher, never lower, so taking the max never under-counts.

The `max(...)` over both signals matters when iter N work has accumulated on top of a live CHARTER (new ADRs in `docs/adr/`, pivot logs landed, leaves walked the gauntlet). In that case `root_iter = N` AND `charter_iter` may be `N-1` (stale convention) or `N`. Either way `live_iter = N` while `archive_count = N-1` — this distill round is **iter N → N+1** (archive iter N's tree, prime iter N+1), NOT iter N-1 → N (which the bare `archive_count + 1` formula would suggest and which was the previous distill run).

Step 0 must surface, in order:

1. **`archive_count`**, **`charter_iter`**, **`root_iter`**, **`live_iter`** (and which signal dominated), **`iter_new`**, AND the formula branch (`archive-count-only` or `live-CHARTER-wins`). When `charter_iter ≠ root_iter`, flag the disagreement explicitly: "CHARTER frontmatter says iter X, root design.md says iter Y — root design.md is authoritative, using live_iter=Y. CHARTER may have convention drift (see CHARTER-FORMAT.md Rules)."
2. **List every ADR file in live `docs/adr/` whose filename has no counterpart in the most recent archive snapshot's `adr/` directory** — these are the iter N in-flight additions that prove the `live_iter > archive_count` case is real (not a stale CHARTER file). If the list is empty AND `live_iter > archive_count`, the live CHARTER may be a leftover — flag to user before proceeding. Note: pre-v2 archives may lack `adr/` subdirectory; in that case use most-recent CHARTER's `based-on` ADR list as fallback comparison set.
3. The gauntlet-cruft signals enumerated in "When to use"; report counts.

Wait for explicit user "proceed" / "cancel" — **trigger is user judgment, not skill heuristic**. Never silently pick a branch when the two formulas disagree.

### Step 1 — Scan current state

BFS read:

1. Root + parent `design.md` — `## Purpose`, `## Non-Purpose`, `## Boundary & Interface`, `## Invariants`.
2. **All ADRs** in `docs/adr/` — frontmatter + `## Status` + `## Decision` + `## Consequences` + `## Cross-references` + reference counts across all `design.md` / `implementation.md`.
3. **All `implementation.md`** if present — `## Execution Log`, `## Acceptance Criteria` results, `## Implementation-Driven Design Changes`.
4. **`E2E-DESIGN.md`** if present — journey-level Proven evidence.
5. **`IMPLEMENTATION-DAG.md`** — `## Cross-cutting ADR candidates`, `## Partial leaves`.
6. **Pivot logs** `docs/design/pivots/*.md`.
7. **Previous `CHARTER.md`** if iteration ≥ 2. Source depends on Step 0 branch:
   - `iteration-formula = archive-count-only` (iter N-1 → N distill) → previous CHARTER is at `docs/archive/design/<root>-*-iter<N-1>/CHARTER-iter<N-1>.md` (already archived by previous distill round)
   - `iteration-formula = live-CHARTER-wins` (iter N → N+1 distill) → previous CHARTER is the LIVE `docs/design/CHARTER.md` (the iter N-1 → N distill output, which this round will archive into iter N's snapshot via Step 6)
8. **git log over the iteration's lifecycle** — spec-version transitions, revert markers, CI/build evidence on commits. New in v2; see DISTILLATION-RULES.md lesson source #5.

### Step 2 — Layer ADRs by gauntlet evidence

Per [DISTILLATION-RULES.md](./DISTILLATION-RULES.md) "Validation-level classification". LLM proposes initial layer per ADR; user adjusts at checkpoint.

Four layers (strict — code-anchor + unit test alone does NOT promote to Proven):

- **Proven** — e2e or wire-up integration test evidence exists (or has existed via git log) showing the decision held under the gauntlet.
- **Probable** — `implementation.md` exists with code anchor + unit test, but never reached e2e.
- **Suspect** — partial supersede markers, unresolved Open Questions, or pivot-touched decisions where the post-pivot understanding hasn't been re-validated through the gauntlet.
- **Discarded** — full supersede or explicit iteration reversal. Carried into archive only; **not** redrafted into the new set.

Iter1 distill will typically yield 0 Proven, mostly Probable + Suspect — that's the honest curve when nothing has run the gauntlet yet.

### Step 2.5 — ADR-worthiness review (per ADR, before clustering)

Per [pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md). For every ADR layered as Proven / Probable / Suspect in Step 2, run the worthiness review BEFORE clustering — over-tagged ADRs should drop to Discarded so they don't seed new-ADR clusters that future iterations have to carry.

LLM proposes worthiness verdict; user adjusts at checkpoint.

For each ADR, evaluate in order:

1. **Base test (3 conditions)** — does the ADR satisfy ALL three: hard-to-reverse + surprising-without-context + real-trade-off (named alternatives, not hand-waves)?
2. **5 default-worthy categories** — does it touch persistent schema / wire format (cat 1), external identifier format (cat 2), user-facing surface (cat 3), cross-language/cross-process ABI (cat 4), OR novel-infrastructure-with-no-precedent (cat 5)?
3. **Edge-case reject list** — does it match any of: GUC/config default values, heuristic numeric thresholds, convention-following operator workflow, library choice within existing dep family, file/directory placement, test framework choice, "Nth instance of existing kind" disguised as category 5?
4. **Over-tagging litmus (for category 5 specifically)** — new *kind* or new *instance*? Multiple meaningfully different alternatives or just minor variations? Future readers will genuinely wonder why-this-way?

**Verdicts**:

| Verdict | Action |
|---|---|
| **Worthy** (satisfies base test + matches ≥ 1 category, no edge-case reject hit) | Keep current Step 2 layer; proceed to Step 3 clustering |
| **Borderline** (base test ambiguous; or category-5 fails litmus but cross-leaf consumed) | Keep layer + flag in CHARTER `## Probable` / `## Suspect` row's Cluster summary with `worthiness: borderline — <reason>` so iter N+1's grill can re-evaluate |
| **Over-tagged** (edge-case reject hit OR fails base test conditions 1+2) | **Drop to Discarded** with reason "over-tagged — belongs in design.md / implementation.md / tracker, not ADR set". Listed in CHARTER `## Discarded` table same as full-superseded; not redrafted into new set |
| **Placeholder-only** (Status: Proposed / Draft body is mostly TBD or carries forward across ≥ 2 iterations without resolution) | **Drop to Discarded** with reason "phase-N+ placeholder — belongs in issue tracker as design item, not in `docs/adr/` carrying ADR-numbering weight" |

Worthiness verdicts + reasons go into CHARTER `based-on` notes (or, for Borderline, inline in CHARTER `## Probable`/`## Suspect` table Cluster summary).

**User override rules**:
- **Acceptable**: user upgrades "Borderline" or "Over-tagged" back to Worthy with named ADR-TRIGGERS category + 2 named alternatives + rejection reasons (must clear the hand-wave bar). Reason recorded.
- **Acceptable**: user keeps "Placeholder-only" as Suspect if there's concrete grill on the calendar to resolve within iter N+1.
- **Unacceptable**: user upgrades Over-tagged → Worthy with just "feels important". Distill spec requires the named-alternatives bar.

### Step 3 — Draft new ADR set (renumbered from 0001, per-cluster mode)

Per [ADR-DISTILL-FORMAT.md](./ADR-DISTILL-FORMAT.md). For Proven + Probable + Suspect layers only (Discarded is NOT redrafted):

1. **Cluster** old ADRs per [DISTILLATION-RULES.md](./DISTILLATION-RULES.md) cluster rules. Topic-bound wording-patch chains merge; topic-independent wording-patches stay 1:1 with Provenance noting the patch lineage. LLM proposes clusters; user adjusts at checkpoint.
2. **Pick mode per cluster** — LLM proposes default per DISTILLATION-RULES.md "Cluster mode" table (1:1 clean archive → pointer; noisy or N:1 → redraft); user overrides per cluster at the same checkpoint.
3. **Write** one new ADR per cluster, numbered from 0001 in cluster order:
   - **Redraft mode**: full content per ADR-DISTILL-FORMAT.md "Redraft template". `## Decision` / `## Rationale` / `## Consequences` written from post-gauntlet truth, no Partially-Superseded / Cross-references / inline-patched noise.
   - **Pointer mode**: structural shell per ADR-DISTILL-FORMAT.md "Pointer template". `## Decision` / `## Rationale` / `## Consequences` are placeholder references to the archive predecessor; `/grill-with-docs` rewrites or inlines at promotion. Frontmatter `adr-mode: pointer`.

Both modes require `## Provenance` (full archive paths + inheritance shape) and `## Validation evidence` (layer-specific citation — never deferred to grill).

External code / commit / doc references to the **old** `ADR-NNNN` numbers will resolve only via the archive path after Step 6. User has acknowledged this trade-off.

### Step 3.5 — Optional: condense-adr hook (sub-decision-level regrouping)

The Step 3 output is a **file-level** redraft — clusters are 1:1 or N:1 of whole archive ADRs. When the same topic has been sliced across several archive ADRs as sub-decisions (e.g. `0014/D1`, `0014/D2`, `0015/D3` all about "RPC wrapper instantiation"), file-level clustering cannot regroup the slices — see [[feedback-distill-file-clustering-limitation]].

`/condense-adr` operates BELOW the file boundary: decomposes each Draft ADR's `## Decision` into sub-decisions, tags by topic, builds a topic-overlap graph, and emits one new ADR per connected component. Opt-in.

User checkpoint at Step 3 close:

- **y** → invoke `/condense-adr when=distill-step-3.5`. Input = the Draft set just produced at Step 3. Condense's Step 4 SKIPS its own archive move (Step 6 below owns the archive) AND SKIPS its hand-off menu (control returns here at Step 4). Condense's `CONDENSE-LOG.md` is written and becomes a `based-on` entry in Step 5's CHARTER. NOT compatible with clusters in pointer mode — condense decomposes the `## Decision` body, which pointer-Draft ADRs lack. If ANY Step 3 cluster picked pointer mode, the y option is BLOCKED until either the user re-picks redraft for those clusters OR runs `/grill-with-docs` to inline the pointer bodies first (deferred-condense path: distill completes without condense; user invokes `/condense-adr` standalone after grill).
- **n** → proceed to Step 4 with the file-level Draft set as-is. Default for iter1 distills (limited sub-decision drift).
- **skip-and-show-drift-only** → invoke `/condense-adr stop-after=step2 when=distill-step-3.5`. Condense renders the topic graph + components but does NOT rewrite the Draft set. Output surfaces as a lint warning ("N sub-decisions across the Draft set share topic <X> — consider running condense") and is appended to CHARTER `## Lessons` so iter N+1's grill carries the signal. Cheap quality probe before committing to a full re-cluster.

When y is picked and condense returns successfully, the `docs/adr/` Draft set has been REPLACED (renumbered from 0001 per condense's component-topological order). Step 4 below reads the condense output for lessons; Step 5 CHARTER cites both the distill-side cluster decisions AND the condense-side components in `based-on`; Step 6 archive move treats the condense-replaced Draft set as the new live set (unchanged behavior).

### Step 4 — Extract lessons

Per [DISTILLATION-RULES.md](./DISTILLATION-RULES.md) "Lesson extraction rules" (v2 adds source #5: git history as process record). From cross-cutting ADR clusters, implementation-driven changes, retrofit markers, pivot logs, AND git log (spec-churn / revert sequences are first-class lesson signals when implementation.md was purged). Cap **≤ 7**, each actionable: title (≤ 10 words) + `Missed by:` + `Catch next time:` + `Source:`.

### Step 5 — Write CHARTER.md

Per [CHARTER-FORMAT.md](./CHARTER-FORMAT.md). Write `docs/design/CHARTER.md` (NOT in archive — primer for iter N+1). Sections:

1. Frontmatter (spec-version 2, iteration N, `based-on` with git SHAs or archive-snapshot refs).
2. Purpose (carry-over).
3. Non-Purpose (carry-over; **includes prior `## Out of scope` items — v2 merges the two sections**).
4. **Proven** — new ADRs in this layer + one-line gauntlet evidence pointer.
5. **Probable** — new ADRs in this layer + grounding evidence pointer.
6. **Suspect** — new ADRs in this layer + open question / why suspect.
7. **Discarded** — listed for audit only; not in new ADR set.
8. Architecture sketch — mermaid ≤ 10 nodes; **proven seams** annotated distinctly from **still-speculative seams**.
9. **Open grills** — ordered list of Draft ADRs `/grill-with-docs` must promote to Accepted before `/decompose-design` runs.
10. Lessons from previous iteration (≤ 7).

Hard cap: 400 lines.

### Step 6 — Archive current tree AND old ADR set

In **normal mode** (no `output-dir` argument):

```
git mv docs/design/<root>/  docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/<root>/
git mv docs/adr/            docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/adr/        ⭐ v2 new
```

In **dry-run mode** (with `output-dir=<path>`): the archive does NOT mutate the working-dir. Instead, COPY (not move) the working-dir's `docs/design/<root>/` + `docs/adr/` + ancillary files into `<output-dir>/docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/...`. Paths under output-dir keep the full `docs/archive/...` subtree (NEVER flatten). When `no-archive=true` OR `stop-after` halts before Step 6, this step is skipped entirely.

Also move into the archive:

- `docs/design/IMPLEMENTATION-DAG.md`
- `docs/design/REVIEW.md`
- `docs/design/OVERVIEW.md`
- `docs/design/CODEBASE-SURVEY.md`
- `docs/design/E2E-DESIGN.md` (if present)
- `docs/design/pivots/` (the whole directory)

**Do NOT move:**
- `docs/design/CHARTER.md` (just written in Step 5) — input for iter N+1.
- The new `docs/adr/` Draft set written in Step 3 — input for `/grill-with-docs`.

Archive directory layout after Step 6:

```
docs/
├── design/
│   └── CHARTER.md                       ← primer for /grill-with-docs + /decompose-design
├── adr/                                 ← NEW set (Step 3 output) — per-cluster mode
│   ├── 0001-<slug>.md (Status: Draft, redraft mode)
│   ├── 0002-<slug>.md (Status: Pointer — Draft, adr-mode: pointer)
│   └── ...
└── archive/design/<root>-<date>-iter<N>/
    ├── <root>/
    ├── adr/                             ← OLD set, intact, frozen
    ├── IMPLEMENTATION-DAG.md
    ├── REVIEW.md
    ├── OVERVIEW.md
    ├── CODEBASE-SURVEY.md
    ├── E2E-DESIGN.md (if existed)
    └── pivots/
```

Cross-iteration audit chain: any persisting external reference to a Discarded old ADR resolves via the archive path; new ADR's `## Provenance` is the forward index from new-numbering to archived-numbering.

### Step 7 — Convergence + hand-off

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes tick → render CHARTER.md inline + offer:

- (a) **Hand off to `/grill-with-docs`** — recommended; iterate through `## Open grills` to promote every Draft to Accepted. Required gate before (b).
- (b) **Hand off to `/decompose-design`** — only after (a) completes, or user explicitly accepts running it with some ADRs still Draft (carries the risk forward).
- (c) **Pause for charter review** — user wants team review; skill ends. User invokes (a) / (b) later.
- (d) **Revise charter** — adjust Step 2-4 outputs, re-emit CHARTER.md.

## Non-goals

- **No code touched.** Archive does not affect `done` leaf code; only design / implementation docs. If iter N+1's design invalidates code, that's a follow-up coordination (out of scope).
- **No ADR promotion to Accepted within distill.** New ADRs end Step 3 as Draft; promotion is `/grill-with-docs`'s job.
- **No content invention.** Every new-ADR section traces to archived predecessors via `## Provenance`; CHARTER traces to artifacts via `based-on`.
- **No automatic hand-off.** Step 7 always checkpoints.
- **No threshold-based auto-trigger.** User judgment required.
- **No removal from disk.** Archived files stay readable in `docs/archive/`.

## Companion skill positioning

| Scope | Skill |
|---|---|
| Single leaf wrong, no neighbors affected | edit `design.md` + `/to-implementation` augment |
| One foundational decision wrong, system-wide ripple, no `done` leaves | `/pivot-design` |
| **Wire-up / e2e churn overwrote upstream past patch; ADR set patched into noise; clean restart cheaper than further patching** | **`/distill-design`** |
| Whole feature changed direction at root, no validated material to preserve | re-run `/decompose-design` from scratch, no charter |

`/distill-design` is the only skill that **resets both the iteration counter AND the ADR numbering**. Pivot operates within one iteration and preserves ADR numbers.
