# Distillation Rules

Heuristics for Step 2 (validation-level layering), Step 3 (ADR cluster + redraft), and Step 4 (lesson extraction). LLM applies these mechanically; user adjusts at checkpoint.

## Validation-level classification (Step 2)

The four layers are **evidence-based**, not status-based. `## Status: Accepted` is necessary but never sufficient — Proven requires gauntlet evidence.

### Proven — survived the gauntlet

ALL must hold:

1. ADR's `## Status: Accepted` (not Draft / Proposed).
2. **Gauntlet evidence exists** (any one):
   - An e2e test exercises the decision AND the most recent run passed.
   - An `E2E-DESIGN.md` journey cites this ADR + the journey is marked covered.
   - A wire-up / integration test exists with passing evidence — `implementation.md ## Execution Log` shows ≥ `integration-done` state, OR git log shows a commit SHA where the integration was green.
3. **Evidence post-dates the last decision change.** If the ADR was wording-patched after the test ran, evidence is stale → demote to Probable.

Gauntlet evidence can be recovered from git history when `implementation.md` was purged — a commit SHA where the test passed counts, even if later reverted. The *decision* was validated; only the *implementation form* didn't survive.

### Probable — grounded, not exercised

ANY ONE qualifies (and Proven criteria fail):

- `implementation.md` exists for a leaf citing this ADR + has code anchors + has unit tests, but `## Execution Log` never reached `integration-done`.
- ADR cited in ≥ 2 leaf `design.md` files with concrete code anchors (no `implementation.md` for any leaf yet).
- ADR was newly Accepted in the current iteration (via `/grill-with-docs` or a closing pivot) but the gauntlet hasn't run yet.

The honest layer for "we believe it, we've coded against it, we haven't proven it under load."

### Suspect — gauntlet contradicted or open

ANY ONE qualifies:

- `## Status: Partially Superseded by ADR-NNNN` AND the supersession edits **are not pure wording** (i.e., Decision段被改写 — not just Consequences/Cross-references nudged).
- ADR has Open Questions unresolved across ≥ 1 iteration.
- A pivot log names this ADR as candidate for further reversal.
- An `## Implementation-Driven Design Changes` section in some `implementation.md` contradicts the ADR.
- ADR was `## Status: Draft` for ≥ 2 iterations without grill promotion.

### Discarded — explicitly overturned OR worthiness-failed

ANY ONE qualifies:

- `## Status: Superseded by ADR-NNNN` (full supersede).
- Iteration explicitly reversed via pivot AND the reversal landed.
- LLM flag "Accepted but 0 references across all `design.md`/`implementation.md` after ≥ 2 iterations" (dead letter) AND user confirms speculative.
- **Failed Step 2.5 ADR-worthiness review** (Patch I, 2026-05-30):
  - **Over-tagged**: edge-case reject hit (GUC default / heuristic threshold / convention-following operator workflow / library-choice-within-existing-family / file-or-directory-placement / test-framework-choice / "Nth instance of existing kind" disguised as category 5) OR fails ADR-TRIGGERS base conditions 1+2. Reason recorded as "over-tagged — belongs in design.md / implementation.md / tracker, not ADR set."
  - **Placeholder-only**: `## Status: Proposed` or Draft body mostly TBD across ≥ 2 iterations without grill resolution. Reason recorded as "phase-N+ placeholder — belongs in issue tracker as design item, not in `docs/adr/` carrying ADR-numbering weight."

Discarded ADRs are carried into archive only. They do NOT seed any new-ADR cluster; their content does NOT seed a Draft. The CHARTER `## Discarded` table lists them with the discard reason inline (full-superseded / pivot-reversed / dead-letter / over-tagged / placeholder-only) so iter N+1's reader can audit the verdict.

### Cluster layer inherits the LOWEST constituent

If a cluster mixes layers (e.g., 1 Suspect + 3 Probable old ADRs), the new Draft starts at **Suspect** — contradiction in one constituent contaminates the cluster's truth. User can override at checkpoint if the Suspect constituent is purely peripheral to the post-gauntlet decision.

### Edge cases

| Situation | Layer |
|---|---|
| ADR Accepted in current iter via closing pivot, no gauntlet evidence yet | **Probable** (pivot-ADRs don't graduate to Proven without wire-up) |
| ADR cited only in `design.md`, no `implementation.md` anywhere | **Suspect** (no grounding evidence at all) |
| Two ADRs with overlapping decisions, both independently exercised | Keep separate clusters; let `/grill-with-docs` decide if they merge |
| `Draft` + `Partially Superseded` (double signal) | **Suspect** |
| Wording-only `Partially Superseded` (Decision unchanged, only Consequences/Cross-references patched) | NOT Suspect — folds into the supersedor's cluster |

### User override rules at Step 2 checkpoint

**Acceptable:**
- Promote Probable → Proven when out-of-band gauntlet evidence exists (production smoke test not captured in `E2E-DESIGN.md`).
- Demote Probable → Suspect when user distrusts despite grounding.
- Move Discarded → Suspect if user wants to reopen via next iteration's grill.

**Unacceptable:**
- Promote without gauntlet evidence (Proven is evidence-bound, period).
- Move Discarded directly to Proven (a superseded ADR must go through fresh grill before claiming Proven).

Override + reason recorded in CHARTER frontmatter `based-on` notes.

## ADR cluster + redraft (Step 3)

### Cluster rules

Build clusters from Proven + Probable + Suspect (Discarded excluded):

1. **Topic-bound wording-patch supersession** — an ADR plus every ADR it nothing-but-wording-patched → 1 cluster ONLY when the patched ADR's core Decision topic is bound to the supersedor's topic. The supersedor leads. Wording-patch lineage alone is NOT sufficient — without topic binding, the patched ADR gets its own 1:1 redraft and the wording-patch goes in Provenance.

   *Negative example:* umbrella2 archive 0014 (applier process placement) wording-patched 0002 (channel separation) / 0006 (gpdb-replication wire) / 0010 (OBC skip walKey) / 0012 (mirror_id format). All four patched-Decisions are topic-independent of applier placement — **do NOT merge**. Each gets a 1:1 redraft cluster + Provenance notes the wording-patch lineage. (If merged, you'd get a 10-decision mega-ADR.)

2. **Decision-level topic overlap** — two ADRs that decide the same underlying question → propose as 1 cluster; user adjusts.

   *Positive example:* umbrella2 archive 0011 (SubspaceTypeReplication enum) + 0013 (KeyBuilder descriptors) — both define Go-side schema types for the `replication/` subspace; same topic. Candidate merge.

3. **Schema / namespace / wire-format groupings** — ADRs defining a shared schema (KeyBuilder descriptors, RPC namespace) → 1 cluster per schema.
4. **One ADR per independent decision** — no overlap, no topic-bound wording-patch chain → ADR is its own cluster (1:1 redraft).

Discarded ADRs are not clustered. If a Discarded ADR was full-superseded by an Accepted one, the Accepted one leads its own cluster; the predecessor is referenced only in `## Provenance`.

### Cluster mode: redraft vs pointer

Each cluster's new ADR is authored in one of two modes (LLM proposes, user picks at Step 3 checkpoint per cluster):

- **Redraft mode** — distill writes a clean Decision / Rationale / Consequences body in Step 3, dropping wording-patch noise and integrating cluster-merged Decisions. Used when the archive Decision body has noise (cross-references / partial-supersede language / inline-patched Consequences) OR cluster is N:1 merge.
- **Pointer mode** — distill writes only the structural shell (`Status: Pointer — Draft`, Provenance, Validation evidence). Decision body is ratified-by-reference to the archive predecessor's body. `/grill-with-docs` rewrites at promotion if gauntlet truth changed, OR ratifies the pointer (inlining archive content) if unchanged.

LLM default proposal per cluster:

| Cluster shape | Archive Decision condition | Default mode |
|---|---|---|
| 1:1 | Decision body has 0 wording-patch markers, 0 Cross-references to other ADRs, 0 additive amendments from sibling archive ADRs, AND archive ADR has **no outbound `## Supersedes` block** listing supersedee ADRs (no new methods / fields / sub-decisions introduced by another archive ADR into this one's namespace; the archive ADR is not itself a supersedor) | **pointer** |
| 1:1 | Has wording-patch markers OR Cross-references from other ADRs OR additive amendments from sibling archive ADRs OR archive ADR is itself a supersedor (has an outbound `## Supersedes` block listing one or more supersedee ADRs) | **redraft** |
| N:1 merge | any | **redraft** (integration needed) |

**Why supersedor's outbound `## Supersedes` block forces redraft** (not pointer-eligible). The successor's `## Provenance` is supposed to be the single audit point for what the new ADR inherited / dropped / merged from archive predecessors. Pointer mode preserves the archive Decision body verbatim — and with it, the archive's `## Supersedes` block persists as the supersedor-side lineage record. Lineage then lives in two places (`## Supersedes` on archive ADR + `## Provenance` on successor), and they will drift across iterations as supersedees move between Discarded / redrafted / re-clustered. Force redraft so the supersedor's outbound supersession bookkeeping collapses into `## Provenance` with explicit "Inherited / Dropped / Merged" inheritance shape per predecessor. The archive ADR's `## Supersedes` block still exists on disk under `docs/archive/` — auditors can read it — but the live `docs/adr/` form has one authoritative lineage record, not two.

*Concrete example*: archive `ADR-0014 (applier-on-mcs)` has an outbound `## Supersedes` block listing 6 supersedees (`0002 partial` / `0003 partial` / `0006 partial` / `0009 full` / `0010 partial` / `0012 partial`). Pointer mode would carry that block forward in the new file, duplicating what the successor-side cluster ADRs (`0005 / 0006 / 0007 / 0009 / 0011` Provenance entries) already record from the predecessor side. Force redraft: the new ADR for archive 0014 keeps D1-D7 Decision body, drops the `## Supersedes` block entirely; supersession lineage lives in each redrafted child's `## Provenance` going forward.

> ⚠️ **HARD RULE (additive-amendment redraft)**. pointer + sibling additive amendments is **never** valid. Pointer mode means "archive's Decision body fully and completely describes the post-gauntlet truth." If a sibling archive ADR added methods, fields, or sub-decisions to this cluster's lead archive, the archive Decision body alone is INCOMPLETE — pointer mode would leave grill with no clear "see archive predecessor" instruction (grill would either miss the additive content silently or have to chase Provenance to reconstruct the full post-gauntlet Decision). Force redraft when this condition holds. Covers both wording-patches and additive amendments uniformly — **any modification of the post-gauntlet Decision content beyond what's in the lead archive file means redraft, with no exceptions**.
>
> *Worked example — wrong:* iter2 archive `ADR-0007 gpdb-mirror.* (6 method)` was amended twice in iter3 (Amendment 2026-05-21 added `GetTablespaceStorageConfig` as a 7th method, Amendment 2026-05-29 added `GetSourceTablespaceStorageConfig` as an 8th). A distill that classifies the new ADR for archive 0007 as `pointer + Provenance noting "+2 Amendments additive"` is **invalid** — the pointer points at archive 0007's file, but archive 0007's `## Decision` body shows 6 methods + 2 Amendment blocks (post-gauntlet truth is 8 methods integrated). Grill would have to read both Amendments + reason about whether they ratify or rewrite, defeating the point of pointer mode. **Correct**: redraft. The new ADR §Namespace lists 8 methods directly in the Decision body; `## Provenance` summarizes "archive 0007 (6 base) + 2 Amendments (2026-05-21 + 2026-05-29) collapsed into single 8-method Decision body".
>
> *Worked example — right:* iter3 archive `ADR-0004 (`replication/` key prefix layout)` has 0 wording-patch markers, 0 Cross-references inbound, 0 additive amendments from siblings, no outbound `## Supersedes` block. L1 + R1 + S1 triplet (subspace layout / role discrimination / bootstrap prefix-skip) held across iter2 + iter3 unchanged. Pointer is the honest mode — distill has nothing to "distill" beyond renumbering + classification.

User overrides per cluster.

**Trade-off**: pointer mode saves ~150 lines per cluster of Step 3 write effort but defers Decision-body cleanup to grill. If a pointer ADR never gets grilled (e.g., user skips its Open grills entry), the archive's noise persists in the readable lineage — though the live `docs/adr/` file still shows a clean stub. For ADRs with noisy archives, redraft is the higher-value mode; for already-clean archives, pointer is the honest mode (distill has nothing to "distill" beyond renumbering + classification).

### Numbering rule

Number clusters from `0001` in **cluster-build order**. LLM proposes order; user adjusts. Suggested heuristic: architectural dependency (foundational schemas → mechanisms → policies) so ascending numbers track architectural depth. Don't re-group by layer — that would shuffle numbers between iterations and break grill / decompose linkage.

### Draft content requirements

Per [ADR-DISTILL-FORMAT.md](./ADR-DISTILL-FORMAT.md). Hard rules:

- `## Status: Draft` — never Accepted at Step 3.
- `## Decision` — post-gauntlet truth only. No "Partially Superseded by..." / inline-patched / Cross-references-to-old language. Gauntlet contradictions go in `## Rationale`, not `## Decision`.
- `## Rationale` — distilled; drop arguments invalidated by gauntlet learnings; keep arguments that survived.
- `## Provenance` (required) — every archived predecessor by full path + one line on what was inherited / dropped / merged.
- `## Validation evidence` — Proven: cite e2e / integration test path; Probable: cite `implementation.md` anchor or grounding leaf; Suspect: state open question + name the grill that should resolve it.

## Lesson extraction (Step 4)

Sources, in priority order:

### 1. Cross-cutting ADR candidate clusters (highest)

From `IMPLEMENTATION-DAG.md ## Cross-cutting ADR candidates`. Each cluster that took multiple iterations to crystallize → previous decomposition didn't surface it early enough.

**Form**: "Decompose-design root-level self-grill should explicitly enumerate {{category}} decisions to catch them in iteration 1."

### 2. Implementation-Driven Design Changes (medium)

From every `implementation.md ## Implementation-Driven Design Changes`. Constraints discovered during grounding — things `decompose-design` couldn't have anticipated without code.

Skip if the constraint was already absorbed into a Proven cluster (lesson is "cluster N, hold").

### 3. Retrofit-pass markers (low)

From `## Code Grounding Log` retrofit markers. ≥ 3 retrofits per leaf → design.md was insufficient.

### 4. Pivot log lessons

From `docs/design/pivots/*.md ## Open items left after pivot`.

### 5. Git history as process record (v2 NEW)

When `implementation.md` was purged or reverted within the iteration, sources 2-3 are partially or fully unavailable on disk. `git log` over the iteration's lifecycle becomes the only signal for **process-level lessons**:

- Spec-version transition commits (e.g., `1a66872 → 667db62 → cde7bb4`) → "spec was revised N times mid-iteration without freeze; CHARTER should require freeze before `/to-implementation`."
- `Revert "implement X"` markers → "downstream `/to-build` failed N times; `/to-implementation` Convergence Check missed binary-build-evidence requirement."
- Force-pushed feature branches → "iteration branch hygiene broke; pipeline doesn't require pre-merge sanity."
- Throw-away `implementation.md` sequences (purge → re-author → purge) → "the `decompose-design` ↔ `/to-implementation` contract doesn't survive spec revision; need spec-version-frozen handoff."

This source is **first-class** when implementation evidence on disk is missing. Don't downrank because it's the newest source category.

### Deduplication

After extracting from all 5 sources, dedupe by topic. Keep the version with strongest evidence (highest source priority + most specific "catch next time" hint).

### Cap at 7

If > 7 candidate lessons, rank by:
1. Cross-cutting impact (affects ≥ 2 leaves) — keep
2. Severity (process-level lessons from source 5 outrank narrow retrofit lessons when iteration suffered downstream churn)
3. Source priority

Drop the tail; surviving 7 should be highest-ROI guidance for iter N+1.

### Anti-patterns (do NOT emit)

- "Don't forget to write tests" — too generic.
- "ADRs should have rationale" — already in ADR-TRIGGERS.
- "Don't decompose too shallow" — vague.
- Verbatim retrofit-marker copy — distill the takeaway.

Good lesson form (concrete + actionable):

> **spec-version freeze before /to-implementation**
> - Missed by: `/to-implementation` spec contract had no forward-compat or version-freeze policy; iteration burned through spec v1→v4 with retrofit each time
> - Catch next time: CHARTER frontmatter declares the spec-version snapshot; spec changes go through a new distill round, not retrofit
> - Source: git log `1a66872 → 667db62 → cde7bb4 → 52b69be → fc0a2ec → 05c2bbf`

Bad (vague):

> **Don't churn the spec**
> - We changed it a lot.
