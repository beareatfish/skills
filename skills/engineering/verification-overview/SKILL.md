---
name: verification-overview
description: Render a single ≤ 400-line `VERIFICATION.md` answering "what's been built / tested and what hasn't" — a macro status tree (mirrors `docs/design/` with done / effective-done / partial / deferred / blocked icons), an explicit NOT-done block grouped by remediation owner (e2e PR / metrics PR / by-construction-permanent / etc.), and per-leaf cards with tiered density (full / compact / single-line) based on icon. Honors a project-specific `project-policy` declaration (e.g., "partial-with-zero-[!]-and-zero-contract-gaps treated as effective done") that surfaces three-way Status disagreement across Execution Log / DAG / frontmatter rather than silently resolving it. Read-only — extracts from `docs/design/**/design.md`, `docs/design/**/implementation.md` (frontmatter Status, Acceptance Criteria, Execution Log), `docs/design/IMPLEMENTATION-DAG.md`, `docs/design/PHASE.md`; writes only `docs/design/VERIFICATION.md`. Output language matches source docs (CONTEXT.md and root design.md — Chinese / English / mixed). Use when user wants to assess current verification coverage, mentions "what's been tested", "verification report", "what's done vs not done", "acceptance overview", "test coverage view", or invokes `/verification-overview`. Third companion to `/design-review` (mechanical drift) and `/design-overview` (narrative architecture) — same source tree, third reader question.
spec-version: 5
spec-history:
  v1: initial draft (in-progress)
  v2: '(post-dogfood) added `✅*` effective-done icon; `project-policy` frontmatter field; NOT-done block grouped by remediation owner; tiered card density (full / compact / single-line); PHASE.md `## Phase 1 Outcome` staleness cross-check; non-leaf DAG rows explicitly out of scope; spec-vs-impl drift markers cross-linked to `/design-review` rather than treated as verification gap; output language matches source docs.'
  v3: '(post-cdc-second-dogfood 2026-05-26) consume `## Acceptance walk — current state (<date>)` top-level section (per /to-build EXECUTION-LOG-FORMAT.md v2) as primary AC-state source; falls back to latest Run-block `#### Acceptance walk` only if section absent. Catches the manifest-file-sync 0/8 → 6/8 staleness bug from earlier v2 dogfood. Run-header tolerance (`### <ts>` variant). Traffic-light + E2E cross-link deferred to v4.'
  v4: '(post-umbrella-catalog-region-cache dogfood 2026-05-27) folds the 4 hand-rescued items into the mechanical spec so a per-spec run is correct + readable without manual fixup. (1) Traffic-light palette 🟢/🟡/🟠/🔴/⚪/◻️/❔ replaces ✅/✅*/⚠/❌/⏸/◯/❓ across Steps 2/4/5/7/11; tiered HEADING level — 🟢 leaves collapse to bullets under one `### 🟢` section, 🟡 use H4, 🟠/🔴/◻️/❔ use H3. (2) Acceptance-criteria counting (Step 1b) handles both `- [ ]` checkbox AND plain `- ` bullet forms, scoped strictly to `## Acceptance Criteria` — never count `## Convergence Check` checkboxes (umbrella miscount 14→6 root cause). (3) E2E-DESIGN.md cross-link in NOT-done block: each `[ ]` AC → `→ J<N>` or `→ 未覆盖`. (4) pre-build trees (mostly ◻️ planned) are a normal render target, not an anomaly.'
  v5: 'Contract-gap definition tightened. A `[ ]` AC counts as contract-gap (NOT effective-done, leaf icon downgrades 🟡 → 🟠) when its rationale matches a default by-construction keyword AND `E2E-DESIGN.md ## Cross-leaf coverage map` has no paired `Closed by: J<n>` for the AC. Default keyword list: `by-construction` / `single-tx ACID` / `FDB serializable` / `redelivery idempotent` / `cheap fail-fast` / `transparent` / `free via primitive`. `project-policy` frontmatter may override (narrow or widen) the list. Icon derivation in Step 2 now consults E2E-DESIGN.md when present.'
---

Shared protocols: [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted VERIFICATION.md; mild version-skew handling). [ANCHOR.md](../pipeline-shared/ANCHOR.md) (any `file:line @ symbol` citation reuses the canonical format).

# Verification Overview

Produce a single document that answers, in one sitting: **what does this design promise, and which of those promises have been verified by tests that actually ran?** Surface honestly what's done, what's deferred, what's blocked, and what nobody has exercised — without inventing judgment beyond what the source artifacts state.

**Read-only.** Never modifies `design.md`, `implementation.md`, `IMPLEMENTATION-DAG.md`, `PHASE.md`, ADRs, or test files. Only writes `docs/design/VERIFICATION.md` (overwritten each run).

**Renderer, not auditor.** Where `/design-review` grades drift signals as `[BLOCKING]` / `[ADVISORY]`, this skill makes **no judgment**. It surfaces status icons sourced from Execution Logs and frontmatter; the verdict lives in the reader's head.

**Macro-first.** A reader who only looks at the first screen should know which subtrees are green, which need attention, and what's deliberately deferred. Per-leaf detail expands downward only when the reader chooses to read further.

**Project-policy aware.** Projects often adopt a working convention (e.g., "partial-with-zero-`[!]`-and-zero-contract-gaps counts as effective done for downstream-dependency purposes"). The renderer **does not invent or apply** such policies — it reads them from the `project-policy` frontmatter field of `PHASE.md` or `IMPLEMENTATION-DAG.md` if declared, and surfaces source disagreement rather than silently resolving it.

## When to use

- **After a `/loop /to-build` slice completes** — primary use case. The DAG just churned; VERIFICATION.md is how a human catches up.
- **Before stakeholder demo / PR review** — pair with `/design-overview` and a green VERIFICATION.md.
- **When picking up an unfamiliar tree** — answers "what is safe to rely on here?"
- **Mid-phase, sanity-check** — between phase 1 and phase 2 scoping.

Not a build gate. Produces a verification map, not approval.

## Inputs

**Required**: every `docs/design/**/design.md`, every leaf's `docs/design/**/implementation.md`.

**Optional, consulted if present**:
- `docs/design/IMPLEMENTATION-DAG.md` — topological order, per-leaf `## Leaf Status` table. **Note**: this table may contain non-leaf rows (spike milestones, ADR landings, cross-cutting e2e validations) — see Step 1.
- `docs/design/PHASE.md` — deferred classification + (often) a `## Phase <N> Outcome` summary section. If the outcome summary exists, cross-check freshness in Step 7.
- `## Execution Log` sections in each `implementation.md` — primary source for `[x]` / `[!]` / `[ ]` walk results and Tests-run list.
- `CONTEXT.md` — for domain-language consistency in Promise paragraphs and for language detection (Step 4).
- Per-leaf test files — only top-of-file or top-of-test comments; never test bodies. Used to enrich test-intent when a criterion's text is terser than the test it spawned.

**Output language**: matches `CONTEXT.md` + root `design.md`. Chinese-dominant source → Chinese output; English-dominant → English; mixed → preserve identifiers + per-section dominant language.

If `implementation.md` exists but no `## Execution Log` → render that leaf as `◻️ planned`.

## Process

### 1. Walk the tree

BFS from `docs/design/<root>/`. For each module record: depth, name, path, leaf-or-not. For each leaf: `Status` from frontmatter, in-scope acceptance-criteria list, deferred-criteria list, every `### Run:` block in `## Execution Log`, **AND the `## Acceptance walk — current state (<date>)` top-level section if present (v3)**.

### 1a. AC-state source-of-truth priority (v3)

The per-AC `[x]/[!]/[ ]` state in v3 follows this priority — **first non-empty source wins**:

1. **`## Acceptance walk — current state (<date>)` top-level section** (per `/to-build` EXECUTION-LOG-FORMAT.md v2) — if present, this is **the** authoritative cumulative state. Read every AC line + the `**Status**:` summary. **Tolerant heading match**: detect via regex `^## Acceptance walk —` (case-insensitive). The canonical suffix is `current state`, but the historical synonym `consolidated re-verification` (used by leaves produced before EXECUTION-LOG-FORMAT.md v2) is treated identically — both mean "authoritative cumulative AC state superseding per-Run walks".
2. **Latest Run block's `#### Acceptance walk` subsection** — if (1) is absent, fall back to the most recent full Run's walk (skip scoped Runs without walks).
3. **Composed-from-Run-blocks** — if (1) and (2) yield nothing for an AC, search backward through all Run blocks for the latest `[x] / [!] / [ ]` line mentioning that AC ID. Default to `[ ]` if no mention.

**Run-header tolerance (v3)**: detect Run blocks via regex `^### (Run: )?\d{4}-\d{2}-\d{2}T` — the canonical header is `### Run: <ISO-timestamp>` (per `/to-build` EXECUTION-LOG-FORMAT.md) but the variant `### <ISO-timestamp> — <description>` is common (cdc 2026-05 dogfood: 4 of 10 leaves — mirror-control / replication-applier / truncate-policy / manifest-file-sync — used it). A strict `^### Run:` match would miss those leaves' walks and miscount them as all-`[ ]`. Match both forms.

**Why (1) wins over (2)**: a leaf that has any scoped Run will have ACs verified across multiple Runs; the latest Run-block walk on its own undercounts. cdc 2026-05-26 dogfood: manifest-file-sync had Run 1 walk `0/8 [x]` + Runs 3/4 scoped (no walk) + a `## Acceptance walk — current state (2026-05-26)` section with `6/8 [x]`. v2 renderer read Run 1 (0/8); v3 reads the current-state section (6/8) — correct.

**When (1) is present but disagrees with (2)** — record as `(walk-state cross-source: Run says <a>; current-state says <b>; using current-state)` advisory note per Step 3's source-disagreement convention. The current-state section's `**Supersedes**:` clause should already explain why; surface that line verbatim.

### 1b. Counting acceptance criteria (v4) — denominator vs numerator

The **denominator** (how many criteria the leaf promises) and the **numerator** (how many are verified) come from different places and different formats:

- **Denominator** = bullets under the leaf's `## Acceptance Criteria` section. **Two formats both valid**: `- [ ]` checkbox (cdc convention, matches IMPL-DOC-TEMPLATE) OR plain `- ` bullet (umbrella/catalog-region-cache convention). Count either. Assign ordinals AC1..ACN by position.
- **Scope strictly to the `## Acceptance Criteria` section.** Do **NOT** count `- [ ]` lines across the whole file — `## Convergence Check` also uses `- [x]` and will inflate the count. (umbrella dogfood root cause: naive `grep -c '- \['` gave 14, real criteria = 6; the other 8 were Convergence Check ticks.) Bound the scan from the `## Acceptance Criteria` heading to the next `## ` heading.
- **Numerator** = verified-state from the AC-state source (Step 1a: current-state section → latest Run walk → composed). When criteria are plain `- ` bullets (no inline checkbox), the verified state lives **only** in the `#### Acceptance walk` / current-state section, matched to criteria by ordinal. A leaf with plain-bullet criteria and no walk at all (no Execution Log) = **0/N verified** → `◻️ planned` (the un-built normal case, not an error — see Step 2).
- **`❔ no-coverage`** is for `## Acceptance Criteria` genuinely **empty** (0 bullets of either form) — distinct from "criteria exist but un-walked" (◻️ planned).

Read `PHASE.md` if present: in-scope set, deferred set with target phase, optional `## Phase <N> Outcome` summary section.

Read `IMPLEMENTATION-DAG.md` if present: topological order, `## Leaf Status` table.

**Non-leaf rows in `## Leaf Status`** — DAG tables in some projects contain rows that aren't tree leaves (spike work, ADR landings, cross-cutting e2e validation milestones). Detect these by name mismatch against the BFS leaf set. Render them in a separate `## Cross-cutting work items` section (if any present); do **not** treat as leaf cards.

**Spec-version check** per [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md): doc < skill spec → surface as advisory `spec-skew` note in frontmatter; doc > skill spec → stop and alert.

### 2. Compute per-leaf icon

For each leaf, derive one icon from the latest Execution Log `Status decision` text (the most concrete and most recent source). **Traffic-light palette (v4)** — a same-hue scale reads at a glance; the old glyph set (✅/✅*/⚠/❌/⏸/◯/❓) was a monochrome wall that hid which leaves need attention:

| Icon | Meaning | Trigger |
|---|---|---|
| `🟢 done` | every in-scope criterion verified | `Status decision` literal contains `done` or `ready` AND latest walk all `[x]` AND no `[!]` AND no `[ ]` |
| `🟡 effective-done` | `[x]/[ ]` mix; `[ ]` items all have rationale; 0 `[!]`; **0 contract gap** (v5) | `Status decision` contains `done (effective)` OR `done` with `[ ]` present; each `[ ]` carries a stated rationale (`by-construction` / `wrapper-layer-deferred` / `metrics-deferred` / `e2e-only` / `downstream-leaf-scope`); AND **contract-gap definition (Step 2a) returns 0 for this leaf** |
| `🟠 partial` | mechanically `🟡 but contract-gap > 0`; OR Status decision literally `partial`; OR any `[!]` present | `Status decision` literal `partial` AND no `[!]`; OR any `[!]` present regardless of label; OR Step 2a contract-gap > 0 |
| `⚪ deferred` | the entire leaf is out-of-scope this phase | PHASE.md lists this leaf as deferred AND no Execution Log present |
| `🔴 blocked` | leaf is gated on an external resolution | `Status: blocked` OR non-empty `Blocked on:` field |
| `◻️ planned` | implementation.md exists but no Execution Log (designed, not built — the **normal** pre-build state, not an anomaly) | no `## Execution Log` section |
| `❔ no-coverage` | `## Acceptance Criteria` genuinely empty (0 bullets) | suspicious authoring gap (distinct from ◻️ planned) |

### 2a. Contract-gap definition (v5)

A `[ ]` AC counts as **contract gap** (NOT effective-done) when ANY:

- Rationale matches a **by-construction keyword** AND `E2E-DESIGN.md ## Cross-leaf coverage map` has **no** paired `Closed by: J<n>` for this leaf's AC (the journey would be the empirical complement; absent journey means the by-construction claim has no paired evidence).
- Rationale matches `deferred to chaos PR` / `deferred to fault-injection harness` AND no corresponding ADR landed (e2e env ADR per `/to-e2e` Phase A).

**Default by-construction keyword list** (case-insensitive substring match in the rationale text):
- `by-construction`
- `single-tx ACID`
- `FDB serializable`
- `redelivery idempotent`
- `cheap fail-fast`
- `transparent` (when used as "transparently safe / X is transparent to ...")
- `free via primitive`

**Override via `project-policy` frontmatter**: project may narrow (drop keywords) or widen (add keywords) the list. Declaration form in DAG or PHASE.md frontmatter:

```yaml
project-policy:
  contract-gap-keywords:
    add: ["compatible with FDB ACID", "monotonic-by-PG-sequence"]
    drop: ["transparent"]
```

If `E2E-DESIGN.md` does not exist (e.g., pre-`/to-e2e` phase), the journey lookup is skipped — by-construction `[ ]` ACs in this state count as **provisional pass** (no contract-gap), but mark such leaves with a footnote in the macro tree: `(provisional 🟡 — pending E2E-DESIGN)`.

**Why this rule exists**: the cdc 2026-05 dogfood showed leaves with `[ ]` AC rationale "by-construction safe" upgraded to effective-done by project policy without ever being exercised by chaos / fault-injection. Pairing the claim with a journey reference forces empirical complement; absent journey = silent gap.

**`🟠` and `🟡` are mechanically equivalent when no `[!]` is present** — the difference is purely a labeling convention in the source. Acknowledge this in the reading guide preamble (Step 4) rather than normalizing it. cdc/phase-1 showed `partial` and `done (effective)` coexisting on leaves with identical underlying shape; surfacing the inconsistency beats papering over it.

**Pre-build trees are normal**: a tree where `/to-build` has mostly not run renders as mostly `◻️ planned` + maybe one `🟠`. Render it gracefully (the AC promise surface + the one started leaf) — do not treat "no Execution Log" as an error (umbrella/catalog-region-cache 2026-05-27 was 3 ◻️ + 1 🟠, a valid "design done, build starting" snapshot).

Internal (non-leaf) nodes have **no icon of their own** — show a rollup count of children (e.g., `(4/7 done · 2 effective · 1 partial)`).

### 3. Three-way source check

Three sources may disagree on a leaf's status: `implementation.md` frontmatter, the latest Execution Log `Status decision`, and the DAG `## Leaf Status` row.

**Dogfood finding**: three-way disagreement is **the norm**, not the exception, in projects with promotion policies. Don't render every disagreement as drift — that creates alarm fatigue. Instead:

- Icon follows Execution Log `Status decision` (most concrete + most recent + per-run timestamped).
- DAG `## Leaf Status` notes (which often encode project-policy promotion like "partial → effective-done") appear in the per-leaf card preamble as a **policy note**, not a drift signal.
- Frontmatter `Status` field is the least authoritative — note in card only if it disagrees with both other sources.

Render a `(stale: <source> says <X>)` flag only when:
1. DAG says `blocked` but Execution Log says `done` (or vice versa) — real contradiction.
2. Frontmatter `Status` is more than one step ahead of Execution Log decision.
3. PHASE.md `## Phase <N> Outcome` `[x]` counts disagree with current Execution Log walks (handled in Step 7).

### 4. Reading guide preamble

Top of VERIFICATION.md, after frontmatter, before macro tree. ≤ 12 lines. Explain:
- **Traffic-light legend** (mandatory first line): `🟢 done · 🟡 effective-done · 🟠 partial · 🔴 blocked · ⚪ deferred · ◻️ planned · ❔ no-coverage`.
- Icons are descriptive, not gating.
- `🟡` definition and equivalence with `🟠` (when `[!]` count is 0).
- That three-way Status disagreement reflects project policy (cite `project-policy` frontmatter if declared).
- Cross-source disagreement convention; `→ J<N>` E2E-DESIGN cross-link convention (if E2E-DESIGN.md present).

**Language**: match source docs. If `CONTEXT.md` or the root `design.md` is Chinese-dominant, write the preamble in Chinese; keep identifiers (file paths, test names, ADR IDs, KV names, status keywords like `done`/`partial`) in their original form.

### 5. Render the macro status tree

Mirror `docs/design/` structure. Sort children by IMPLEMENTATION-DAG.md topological order if present, else by directory name. Cap at ≤ 50 lines; collapse subtrees deeper than depth 3 as `…(N more leaves: X 🟢, Y 🟠)`.

Each line shows the traffic-light icon, leaf name, and a compact data summary: `(X/Y [x] · breakdown of [ ] reasons)`. The root summary leads with a one-line tally: `(2 真绿 · 6 effective-done · 2 partial · 3 planned)`.

### 6. Render the NOT-done block — grouped by remediation owner (v2)

Three top-level lists. Within "Known unverified failure modes", further group by **what closes the gap** (the dogfood pass on cdc/phase-1 had 20+ items, ~18 of which all closed by the same e2e PR — grouping by leaf would have buried that pattern).

- **Deferred to phase N+1 (⚪)** — sourced from PHASE.md `## Phase <N+1> deferred AC consolidated register` and per-leaf `## Phase <N+1> Acceptance Criteria (deferred)` stubs. One line per leaf or item.
- **Blocked (🔴)** — one line per blocked leaf, with `Blocked on:` text.
- **Known unverified failure modes**:
  - Sub-group by remediation owner detected from the rationale text in `[ ]` entries:
    - **e2e PR carry-overs** — rationales `e2e-only` / `test-infeasible-by-construction-safe` / `process-kill-harness`.
    - **Metrics PR carry-overs** — rationales `metrics-deferred` / `Prometheus PR`.
    - **By-construction (no test ever expected)** — rationales explicitly stating the impossibility is structural; differentiates from "e2e harness needed" by absence of "needs <X> fixture".
    - **Downstream-leaf-scope** — verified by a downstream leaf's AC; cross-reference.
    - **Other / one-off** — anything that doesn't bucket.
  - Within each sub-group, one line per item: `<leaf> <ACID> — <one-line restatement> · <one-line rationale>`.

If the project's PHASE.md has its own per-leaf carry-over consolidation (e.g., a `## Phase-1 e2e stabilization PR — consolidated carry-over` block), cite it explicitly — VERIFICATION.md is the **fresh re-render**; the PHASE.md block is the **frozen snapshot at phase declaration**. Don't fight; cross-reference.

If a `[ ]` rationale contains spec-vs-impl drift language (e.g., "design says X but routine emits Y", "design specifies Z but landed as W"), do **not** count it as a verification gap. Render it under "Known unverified failure modes" with a cross-link arrow: `→ /design-review (B)/(D) signal`. This is `/design-review`'s job; VERIFICATION only surfaces the pointer.

**E2E-DESIGN.md cross-link (v4)** — if `docs/design/E2E-DESIGN.md` exists with a `## Cross-leaf coverage map` (produced by `/to-e2e` Phase B), append to each `[ ]` AC line a reference to the journey that closes it: `→ J<N>` (journey exists) or `→ 未覆盖 / uncovered` (no journey — a real backlog signal, mirror `/to-e2e`'s Uncovered-e2e-only-AC list). Distinguish two relations: `→ J<N>` (a dedicated journey closes it) vs `附带于 J<N> / incidental to J<N>` (verified as a side effect of a happy-path journey, no dedicated journey needed). Metrics-PR / non-e2e items get `→ 不归 E2E-DESIGN.md / not e2e scope`. This makes the three-way `implementation.md AC [ ] ↔ E2E-DESIGN.md journey ↔ VERIFICATION.md NOT-done` cross-reference explicit. If no E2E-DESIGN.md exists, omit the arrows.

### 7. Render per-leaf cards — tiered density (v2)

Density tier driven by icon. **Heading level tracks attention (v4)** — visual weight must correlate with where the reader should look, so 🟢 全绿 leaves do NOT each get an H3 (that made single-line leaves render as bold 2-line headings, the "weight inverted" complaint):

| Icon | Heading level | Card tier | Content |
|---|---|---|---|
| `🟢 done` | **bullet** under one shared `### 🟢 全绿 leaf（N）` section | **Single line** | `- **<leaf>** · N/N [x] · last run <date> · <one-line purpose>` |
| `🟡 effective-done` | `#### 🟡 <leaf>` (H4) | **Compact card (3-5 lines)** | leaf + purpose · AC summary (X/Y [x] with rationale-bucket breakdown + `→ J<N>`) · 1-line three-way note (if any) · Repro · Last run |
| `🟠 partial` | `### 🟠 <leaf>` (H3) | **Full card** | Promise (≤ 3 sentences) · per-AC test list with `→ J<N>` · three-way disagreement preamble · Repro · Last run · explicit leaf-level risk note if `[!]` present |
| `🔴 blocked` | `### 🔴 <leaf>` (H3) | **Full card** | Promise · Blocked-on reason · what unblocks it |
| `◻️ planned` | `### ◻️ <leaf>` (H3) or grouped under `### ◻️ Planned（N）` if many | **Compact card** | Promise · AC count (denominator only; 0/N verified) · "not yet built; depends on <upstream leaves>" |
| `❔ no-coverage` | `### ❔ <leaf>` (H3) | **Compact card with warning** | Promise · "0 acceptance criteria authored — `/to-implementation` re-pass needed" |

Ordering: render attention-first — 🔴 / 🟠 (full H3 cards) → 🟡 (H4 compact) → ◻️ planned → 🟢 (bullets under one section, last). For `🟡` and `🟠`, when AC list is > 9 items, show all but compress unchanged-since-last-run `[x]` items to one line each; reserve multi-line treatment for `[ ]` items needing rationale.

Field sourcing per card:
- **Promise** — first non-frontmatter paragraph of `design.md` `## Purpose`, condensed.
- **Tests** — one entry per `## Acceptance Criteria` item; icon from latest Acceptance walk.
- **Repro** — first `(verified)` command in `## Build / Test / Run`.
- **Last run** — top `### Run:` block header.

### 8. Cross-check PHASE.md staleness (v2)

If `PHASE.md` has a `## Phase <N> Outcome` or `## Status summary` section with per-leaf `[x]/total` counts:

1. For each leaf in that summary, compare the count against current Execution Log walk.
2. Any mismatch → list in a `### PHASE.md ## Status summary 过时项 / staleness` sub-section of the test-mismatch block (Step 9), with: leaf · PHASE.md value · current value · what closed it (cite the Execution Log run that did so).

This is the **single most valuable** v2 addition — it makes the fresh-render advantage of VERIFICATION over hand-written PHASE.md outcome sections visible. The dogfood pass caught `pull-rpc-handler 5/7 → 6/7` on day-6 because the AC3 watermark wire landed after PHASE.md was frozen.

### 9. Test ↔ Criterion match check

End of VERIFICATION.md. Sub-sections:
- **Criteria without tests** (`[ ]` not yet attempted, no rationale) — `<leaf>: <criterion text>`.
- **Tests without criteria** (Tests-run entry doesn't substring-match any criterion) — gold-plating flag.
- **PHASE.md `## Status summary` staleness** (from Step 8) — table of stale rows.
- **E2E-DESIGN.md backlog (v4, if E2E-DESIGN.md present)** — `[ ]` AC tagged `e2e-only` / chaos-harness that map to `→ 未覆盖` (no journey) in Step 6. Mirror `/to-e2e`'s Uncovered-e2e-only-AC list; flag as actionable backlog (e.g., "blocked on fault-injection ADR").

Each sub-section renders `(无 / none)` if empty — never silently drop the heading.

### 10. Emit VERIFICATION.md

Sections in order: Frontmatter (spec-version, produced-by, produced-at, phase, tree-snapshot, project-policy summary line if declared, spec-skew if any) → Reading guide preamble → Macro status tree → NOT-done block (grouped by remediation owner) → Per-leaf cards (tiered) → Cross-cutting work items (if non-leaf DAG rows present) → Test ↔ Criterion mismatches (incl. PHASE.md staleness).

**Hard cap: 400 lines.** If full cards threaten the cap, first compact more `🟡` leaves (drop Repro / Last run when redundant with tree summary); then truncate deepest subtrees as `…(N more leaves)` pointing to source `implementation.md`. Macro tree + NOT-done block must never be truncated.

### 11. Convergence

Self-check before writing:
- [ ] Every leaf in `docs/design/` appears in macro tree or in collapsed `…(N more)` footer.
- [ ] **Traffic-light palette used (v4)** — icons are 🟢/🟡/🟠/🔴/⚪/◻️/❔, not the old ✅/⚠/❌ set; reading-guide legend present.
- [ ] Every `⚪` / `🔴` / `❔` icon has a corresponding NOT-done block entry.
- [ ] **Heading level tracks attention (v4)**: 🟢 leaves are bullets under one `### 🟢` section (not individual H3s); 🟡 use H4 compact cards; 🟠/🔴/◻️/❔ use H3 full/compact.
- [ ] **AC counting scoped (v4)**: denominator counted from `## Acceptance Criteria` bullets only (plain `- ` OR `- [ ]`); `## Convergence Check` ticks NOT counted. Spot-check 1 leaf's denominator.
- [ ] **Contract-gap evaluation per Step 2a (v5)**: 🟡 candidates checked against by-construction keyword list × E2E-DESIGN.md coverage map; contract-gap > 0 → downgrade 🟡 → 🟠. Spot-check 1 such leaf if any.
- [ ] Status icon derivation matches Step 2 for 3 random leaves spot-checked.
- [ ] Three-way disagreements per Step 3 — only true contradictions render `(stale: ...)`; policy-driven divergences appear as policy notes.
- [ ] **AC-state source priority honored (v3)**: for every leaf with a `## Acceptance walk — current state` top-level section, that section was used as primary source (not latest Run-block walk). Spot-check 2 leaves.
- [ ] **E2E-DESIGN cross-link (v4)**: if E2E-DESIGN.md present, every NOT-done `[ ]` AC carries `→ J<N>` / `附带于 J<N>` / `→ 未覆盖` / `→ 不归 E2E-DESIGN.md`. If absent, no arrows.
- [ ] Non-leaf DAG rows surfaced in `## Cross-cutting work items` (if any), not as leaf cards.
- [ ] PHASE.md `## Status summary` staleness check executed (Step 8); mismatches in test-mismatch block. **v5 note**: current PHASE-FORMAT.md anti-patterns explicitly forbid `## Outcome` / `## Status summary` sections; Step 8 fires only on legacy PHASE.md still carrying these. On compliant PHASE.md, skip Step 8 silently.
- [ ] Spec-vs-impl drift language in walk rationales rendered with `→ /design-review` arrow, not as verification gap.
- [ ] Output language matches `CONTEXT.md` + root `design.md` dominant language.
- [ ] Line count ≤ 400.

Any unchecked → loop back.

### 12. Checkpoint

Render VERIFICATION.md inline. Offer:
- (a) **Looks accurate** — user satisfied; skill ends.
- (b) **An icon is wrong** — user disputes; investigate which source disagrees; either fix the source (recommend `/to-build` to refresh Execution Log) or adjust derivation (would be a spec bump).
- (c) **Project-policy declaration missing or wrong** — user disputes the policy preamble; investigate `project-policy` frontmatter source; offer to point at PHASE.md or DAG note.
- (d) **Re-render with revisions** — user updated upstream; restart from Step 1.
- (e) **Source docs missing data** — leaf has no AC or `## Purpose` blank; recommend `/to-implementation` or `/decompose-design`.

## Project-policy interpretation (v2)

A `project-policy:` field may appear in:
- `IMPLEMENTATION-DAG.md` frontmatter — preferred (DAG is the per-run rollup).
- `PHASE.md` frontmatter — alternative.
- Inline in DAG `## Leaf Status` notes (free text, e.g., "User direction 2026-05-18: accept partial-with-zero-[!]-and-zero-contract-gaps as effective `done`").

The renderer **does not parse the policy semantics**. It surfaces:
1. The policy text verbatim in VERIFICATION.md frontmatter and reading guide preamble.
2. Any leaf whose DAG row references the policy gets a per-card preamble note citing the policy date.

The icon derivation in Step 2 remains mechanical — driven by Status decision text + `[x]/[ ]/[!]` walk shape, not by policy reinterpretation. **Surfacing the gap between mechanical truth and project policy is the report's job**, not closing the gap.

## What this skill does NOT do

- **No drift signals, no `[BLOCKING]` / `[ADVISORY]` tags.** `/design-review`'s job. Status icons here are descriptive.
- **No architecture description.** `/design-overview`'s job.
- **No test running.** Pure consumer of Execution Log artifacts.
- **No criterion authoring.** If `## Acceptance Criteria` is empty, leaf renders as `❔ no-coverage`.
- **No test-intent invention.** Each test line is sourced from a real criterion or a real Execution Log entry.
- **No judgment line.** No "ready to ship" / "not ready" verdict.
- **No project-policy reinterpretation.** Surfaces policy text and source disagreement; never auto-resolves them.
- **No spec-vs-impl drift detection.** When walk rationale mentions drift, render with `→ /design-review` pointer; don't grade it.
- **No leaf-card rendering for non-leaf DAG rows.** Cross-cutting work items go in their own section.

## Version skew

Forgiving on input spec-versions. Missing `spec-version` → render with `(no spec-version)` note in the affected leaf's card.

`PHASE.md` absent → all unfinished leaves render as `◻️ planned` or `🔴 blocked` (never `⚪ deferred`); note absence in frontmatter.

If `VERIFICATION.md` exists at a higher `spec-version` than this skill (downgrade scenario), stop and alert.

## Companion skill positioning

`/verification-overview`, `/design-overview`, and `/design-review` form a **three-reader triad** over the same design tree:

| Reader's question | Skill | Output | Stance |
|---|---|---|---|
| "Does this design make sense?" | `/design-overview` | `OVERVIEW.md` | narrative, reasonableness |
| "Is the design internally consistent enough to start AFK build?" | `/design-review` | `REVIEW.md` | mechanical drift, build gate |
| "What's been built / tested, and what hasn't?" | `/verification-overview` | `VERIFICATION.md` | status snapshot, no judgment |

Recommended order when running all three: `/design-overview` → `/design-review` → `/to-build` → `/verification-overview`.

## Version history & remaining candidates

Graduated from `in-progress/` to `engineering/` at v4 (2026-05-27) after dogfood on two trees — cdc/phase-1 (built, 58/80) + umbrella/catalog-region-cache (pre-build, 2/24) — plus a v4 mechanical re-run that independently validated Step 1b criteria-counting (scoped 80 vs naive 314).

Pre-v2 open questions (resolved by 2026-05-26 dogfood on cdc/phase-1):

1. ~~Test-intent source: criterion text alone vs `# what:` convention.~~ **Resolved**: criterion text alone is sufficient for source-doc trees with well-written ACs; no test-file annotation requirement.
2. ~~Negative evidence — required or optional?~~ **Deferred**: not required by v2; surface if Execution Log mentions it but don't gate.
3. ~~Auto-invocation in `/to-build`?~~ **Deferred**: manual-only for v2.
4. ~~Per-leaf files for big trees?~~ **Resolved**: 10-leaf cdc tree fit in 269 lines (67 % of 400 cap); single-file format scales further. Revisit at ≥ 25 leaves.

Resolved in v4 (2026-05-27 umbrella dogfood): traffic-light palette + tiered heading (was candidate #4); E2E-DESIGN.md cross-link (was #5); plain-bullet criteria parsing + Convergence-Check scoping (umbrella format-variances); pre-build ◻️ planned as normal render target.

Remaining v5 candidates:

1. **Cross-cutting work items section** — needs format spec; currently a "if present, render" hand-wave. Spec it on next project that has clean separation between leaves and milestones.
2. **`🟡` ↔ `🟠` normalization** — currently kept separate to preserve source-text fidelity. If users find the equivalence-but-different-icon confusing, consider an opt-in normalization mode driven by `project-policy` field.
3. **NOT-done sub-bucket detection robustness** — buckets via rationale-text substring match. Misses cases when rationale uses non-canonical wording. Either standardize rationale vocabulary in `/to-build` (cross-skill change) or add fuzzier matching here.
4. **In-place `### Run:` walk amendment detection** (from pull-rpc-handler reading): some projects edit Run-block walks in place (forbidden by `/to-build` v4 EXECUTION-LOG-FORMAT.md). Currently the renderer passively reads the latest walk state regardless of how it got there. v5 candidate: surface "leaf used Pattern A in-place edits" as a hygiene advisory recommending migration to current-state section.
