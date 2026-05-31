---
name: condense-adr
description: Sub-decision-level topic regrouping for an existing ADR set. Decomposes every ADR into its constituent sub-decisions, tags each with topics from CONTEXT.md domain terms + ADR-TRIGGERS categories, builds a topic-overlap graph, and rewrites the set into new ADRs whose boundaries follow topic boundaries instead of file boundaries. Companion to `/distill-design` — that skill clusters at the file level (1 archive ADR = 1 unit); this skill operates BELOW the file boundary, so a "cdc RPC wrapper instantiation pattern" scattered as D1/D2/D5 across 4 ADRs can converge into one. Produces a new Draft ADR set + `docs/design/CONDENSE-LOG.md` audit trail; hands off to `/grill-with-docs` to promote Drafts → Accepted. Use when same-topic sub-decisions are scattered across ≥ 3 ADRs, when a grill output retroactively reassigns content ("OQ1 belongs in 0014"), or when an ADR re-litigates already-landed decisions because related primer wasn't visible. Invoke as `/condense-adr`, or as an opt-in Step 3.5 hook chained after `/distill-design`. Not for: 1-2 ADRs, single wrong ADR (direct edit), Pointer-mode Drafts (no body to decompose).
spec-version: 1
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md).

# Condense ADR

Reshape an existing ADR set so that **topic** — not file boundary — drives ADR identity. Decompose every ADR into sub-decisions, tag sub-decisions with topics, link sub-decisions that share topics, and emit one new ADR per connected component.

**Why this exists.** `/distill-design` clusters at the archive-file granularity: 1 ADR file is 1 cluster unit, merges are 1:1 or N:1 of whole files. When the same topic has been sliced across 4 ADRs as `0014/D1`, `0014/D2`, `0015/D3`, `0007/D-impl`, distill cannot regroup the slices — the file boundary is structural. Patches A-I to distill-design (committed `517ef2d`) closed every mechanical gap reachable at file level; the remaining drift is by construction, see [[feedback-distill-file-clustering-limitation]]. `/condense-adr` is the sub-decision-level pass.

**Partial generator.** This skill writes a new Draft ADR set (`docs/adr/` renumbered from 0001) + an audit log. It does NOT promote Drafts to Accepted — `/grill-with-docs` does. It does NOT change `CHARTER.md`, code, or `docs/design/` leaves.

## When to use

**Use when ALL three:**

1. There are ≥ 3 ADRs in `docs/adr/` with `Status: Accepted` OR `Status: Draft` (NOT Pointer-Draft — no body to decompose). Concrete signals (any 2+):
   - Same domain term appears in `## Decision` of ≥ 3 ADRs
   - A `/grill-with-docs` output ended with a retroactive reassignment note ("OQ1 belongs in ADR-NNNN, not here")
   - An ADR's `## Decision` re-argues decisions already landed in a prior ADR's `## Decision` (suggests the prior ADR's framing wasn't visible at grill time)
   - `## Cross-references` density > 0.5 (each ADR references on average half of the others)
   - `/distill-design` just finished and its CHARTER `## Lessons` flagged cross-file theme aggregation as missed
2. User judges sub-decision-level reshape worth running. **Trigger is judgment, not heuristic.**
3. CONTEXT.md exists OR the user can supply seed vocabulary at the checkpoint. Without seed terms, tagging degenerates to generic labels and graph components collapse.

**Don't use when:**

- 1-2 ADRs total — no graph to build.
- The ADR set was just produced by `/distill-design` with all clusters in **pointer mode** — pointer Drafts have no `## Decision` body to decompose. Run `/grill-with-docs` first to inline the bodies, then `/condense-adr` if cross-ADR drift remains.
- One ADR is wrong about one thing — that's a direct edit or `/pivot-design`.
- The user wants a fresh start from scratch — that's `/distill-design`.

## Inputs

**Required filesystem state:**
- `docs/adr/` with ≥ 3 ADRs in Status: Accepted or non-Pointer Draft.

**Strongly recommended:**
- `CONTEXT.md` at project root — seed topic vocabulary (domain terms).
- `docs/design/<root>/design.md` — Purpose / Boundary terms become secondary seed vocab.

**Optional arguments:**

- `working-dir=<path>` — run condense against a different repo. Reads only; writes go under `output-dir` (or working-dir if unset). Must contain `docs/adr/`.
- `output-dir=<path>` — redirect all writes. Layout mirrors `docs/`: new ADR set at `<output-dir>/docs/adr/`, log at `<output-dir>/docs/design/CONDENSE-LOG.md`. Never flatten.
- `stop-after=stepN` — end after step N (0-4). Typical dry-run: `stop-after=step2` (decompose + tag + graph rendered, no rewrite).
- `min-topical-overlap=<int>` — minimum shared **topical** (umbrella ∪ facets) tag count for a cross-family graph edge (default 2). Tags are partitioned into 3 disjoint roles (axis / umbrella / facets) per [TOPIC-TAGGING.md](./TOPIC-TAGGING.md). Within-family edges (umbrella-equal) form regardless of topical-overlap count; cross-family edges need axis-equal AND ≥ this many shared topical tags. Raise to 3 for very large inventories (> 60 sub-decisions); lower to 1 for small (< 20).
- `when=distill-step-3.5` — invoked as opt-in hook from `/distill-design`. Input is distill's Step 3 Draft set; output replaces it in place; control returns to distill Step 4 (lessons). See "Integration with distill-design" below.
- `seed-vocab=<path>` — supplement to CONTEXT.md (e.g., a glossary file). Concatenated to the seed term list before LLM tagging.

**Default (no args)**: working-dir = cwd; output-dir = working-dir; min-topical-overlap = 2 (umbrella-equal OR ≥2 shared topical tags, plus axis-equal); independent invoke (no distill chain).

## Process

### Step 0 — Inventory + decompose sub-decisions

Per [DECOMPOSE-RULES.md](./DECOMPOSE-RULES.md). For every eligible ADR in `docs/adr/`:

1. Read frontmatter + `## Status` (skip if Status ∈ {Pointer — Draft, Superseded, Rejected}).
2. Apply the 3-pass algorithm:
   - Pass 1 — explicit `### D[N]` markers under `## Decision`
   - Pass 2 — `### <subheader>` blocks under `## Decision` (not D[N], structural sub-headers)
   - Pass 3 — monolithic `## Decision` body → 1 sub-decision = the whole ADR
3. Emit a sub-decision inventory: each entry has stable ID `<old-adr-num>/<pass-marker>` (e.g. `0014/D1`, `0015/H2`, `0007/M`), the source ADR title, and the sub-decision body verbatim.

Surface to user: total ADR count + total sub-decision count + per-ADR breakdown. **No user checkpoint at Step 0** — decompose is mechanical; checkpoint moves to Step 1.

### Step 1 — Topic tagging

Per [TOPIC-TAGGING.md](./TOPIC-TAGGING.md). LLM proposes; user adjusts at checkpoint.

1. Build the **seed vocabulary**: CONTEXT.md domain terms + ADR-TRIGGERS.md 5 categories (`foundational`, `cross-leaf`, `user-facing`, `leaf-local`, `uncertain`) + root `design.md` Purpose/Boundary nouns + optional `seed-vocab` arg.
2. For each sub-decision, propose 1-5 topic tags drawn primarily from seed vocab. Net-new tags allowed but flagged.
3. Surface the **tag histogram** to the user — tags occurring ≥ 3 times across the inventory are "strong axes" (likely to form graph components); tags occurring once are "weak" (likely 1:1 noise).
4. User checkpoint: add / remove / rename / merge tags. Override reasons recorded for Step 4 audit log.

### Step 2 — Build topic graph + extract components

Per [RECLUSTER-RULES.md](./RECLUSTER-RULES.md). LLM proposes; user adjusts at checkpoint.

1. Node = sub-decision. Edge between A and B exists iff `axis(A) == axis(B)` AND (`umbrella(A) == umbrella(B)` OR `|topical(A) ∩ topical(B)| ≥ min-topical-overlap`) where `topical(X) = {umbrella(X)} ∪ facets(X)`. Default `min-topical-overlap = 2`. See [RECLUSTER-RULES.md](./RECLUSTER-RULES.md) "Graph construction" for the role asymmetry rationale.
2. Extract weakly-connected components.
3. Surface to user: each component as `(size, member sub-decision IDs, shared-tag set)`. Singletons listed separately.
4. User checkpoint per non-trivial component (size ≥ 2):
   - Accept → component becomes one new ADR
   - Split → user names sub-grouping; emit multiple new ADRs
   - Reject → fall back to 1:1 (members become singleton-mode ADRs)
   - Merge with adjacent component → user names; emit combined new ADR
5. Singletons (component size = 1) → 1:1 redraft from source ADR.

Hard rule: every sub-decision in the Step 0 inventory ends up in exactly one component (or one singleton). No content loss; the audit log in Step 4 enforces this mechanically.

### Step 3 — Write new ADR set

For each user-accepted component (or singleton), write one new ADR under `docs/adr/`:

1. **Numbering**: from 0001 in topological order — components whose shared-tag set is a superset of others' come first; ties broken by lowest member ID. Cross-references between new ADRs use the new numbers; provenance preserves old numbers.
2. **Frontmatter** (ADRs don't carry `spec-version` per [pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) — they don't migrate):
   ```yaml
   ---
   status: Draft
   produced-by: condense-adr
   produced-at: <ISO timestamp>
   source-archive: <relative path to archive holding old ADR set, set at Step 4>
   condense-component-id: <component index from Step 2>
   ---
   ```
3. **Body**:
   - `## Status: Draft` (always — `/grill-with-docs` promotes).
   - `## Decision` — synthesized from member sub-decision bodies. Verbatim reuse is fine when sub-decisions agree; condensed restatement when they only partially agree (flag disagreements as Open Questions, see below).
   - `## Rationale` — pulled from member sub-decision bodies' rationale paragraphs; consolidated, deduplicated.
   - `## Consequences` — same treatment.
   - `## Provenance` — REQUIRED table: every member sub-decision ID → which paragraph(s) of the new ADR it sourced. Format:
     ```
     | New ADR § | Source sub-decision | Inheritance |
     |---|---|---|
     | Decision ¶1 | 0014/D1 | verbatim |
     | Decision ¶2 | 0015/D3 | condensed |
     | Rationale ¶1 | 0014/D2, 0007/M | merged |
     ```
   - `## Open Questions` — sub-decision disagreements that couldn't be reconciled at synthesis time. `/grill-with-docs` resolves at promotion.
4. **Singleton-mode** ADRs use the same template but `## Provenance` lists exactly one source sub-decision and inheritance is `1:1`.

External code / commit / doc references to the **old** `ADR-NNNN` numbers will resolve only via the archive path written in Step 4. User has acknowledged this trade-off at the Step 2 checkpoint.

### Step 4 — Audit log + handoff

1. **Archive the old ADR set**: `git mv docs/adr/ docs/archive/adr-pre-condense-<YYYY-MM-DD>/`. Set every new ADR's frontmatter `source-archive` field to this path. Skipped if `output-dir` arg set (dry-run — copy instead, no working-dir mutation).
2. **Move the new Draft set** from the staging location (Step 3 wrote them under a temporary prefix to avoid colliding with the still-live old set) into `docs/adr/`.
3. **Write `docs/design/CONDENSE-LOG.md`** with sections:
   - Frontmatter (spec-version 1, source-archive path, run timestamp, source commit SHA).
   - `## Inventory` — total ADRs, total sub-decisions, per-ADR breakdown.
   - `## Tag histogram` — final tag set + occurrence counts after user adjustments.
   - `## Components` — each new ADR ← list of source sub-decision IDs, shared-tag set, verdict (Merged / Split / Kept 1:1 / Rejected-to-singleton).
   - `## User overrides` — every checkpoint deviation from LLM proposal + recorded reason.
   - `## Hand-off` — which option (a/b/c) was chosen at Step 4 closeout.
4. **Hand-off prompt**:
   - (a) **`/grill-with-docs`** — recommended; iterate through new Drafts to resolve Open Questions and promote each to Accepted.
   - (b) **Pause** — user reviews CONDENSE-LOG.md + new Drafts before invoking (a) later.
   - (c) **Revise** — adjust Step 2 components, re-emit Step 3 + log.
   - (d) **Return to distill** — only when invoked with `when=distill-step-3.5`. Skip the hand-off menu; control flow returns to `/distill-design` Step 4 (lessons). The distill-side Step 7 hand-off (grill → decompose) subsumes (a)/(b).

## Non-goals

- **No content invention.** Every paragraph in a new ADR traces to a source sub-decision via `## Provenance`. Synthesis is reorganization + deduplication, not new claims.
- **No promotion to Accepted.** All new ADRs end at Status: Draft. Promotion is `/grill-with-docs`.
- **No code touched.** Same constraint as distill.
- **No CHARTER.md change.** If condense runs standalone, CHARTER stays as-is; if it runs as distill Step 3.5, CHARTER is written by distill Step 5 *after* condense returns.
- **No automatic Step 3.5 invocation from distill.** The hook is opt-in at the distill Step 3 checkpoint.

## Integration with `/distill-design`

`/condense-adr` can chain into `/distill-design` as **Step 3.5** between distill's Step 3 (draft new ADR set) and Step 4 (extract lessons). Activation:

- `/distill-design` Step 3 closes with the checkpoint: "Run `/condense-adr` over the draft set before continuing? (y/n/skip-and-show-drift-only)"
- `y` → invoke `/condense-adr when=distill-step-3.5`. Input = distill's Step 3 Draft set. Output replaces that set in place; distill resumes at Step 4.
- `n` → distill proceeds to Step 4 with its file-level set as-is.
- `skip-and-show-drift-only` → run condense in `stop-after=step2` lint mode: surface the graph components but don't rewrite. User sees the drift; distill proceeds to Step 4 with the original set. Useful as a quality probe before committing to a full re-cluster.

When `when=distill-step-3.5` is set, condense's Step 4 SKIPS the archive move (distill's Step 6 owns the archive) and SKIPS the hand-off menu (control returns to distill).

## Companion skill positioning

| Scope | Skill |
|---|---|
| Single leaf wrong, no ADR change | edit `design.md` |
| One ADR wrong about one thing | direct edit / `/pivot-design` |
| ADR set has file-level noise (partial-supersede chains, wording patches) | `/distill-design` |
| ADR set has **sub-decision-level** topic scatter — same theme across ≥ 3 ADRs | **`/condense-adr`** |
| Both file-level noise AND sub-decision scatter | `/distill-design` → opt into Step 3.5 condense hook |
| Promote Draft → Accepted | `/grill-with-docs` |

`/condense-adr` is the only skill that operates at sub-decision granularity. Distill stays mechanical at file granularity; condense adds judgment-heavy regrouping below the file boundary.
