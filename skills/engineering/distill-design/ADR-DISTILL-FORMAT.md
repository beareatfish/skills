# ADR Distill Format

The template for the Draft ADRs that distill writes in Step 3, plus cluster-build guidance. New ADRs end Step 3 as `Status: Draft` (redraft mode) or `Status: Pointer — Draft` (pointer mode); `/grill-with-docs` promotes them to Accepted at hand-off.

Two modes — picked per cluster at Step 3 checkpoint (default proposal per [DISTILLATION-RULES.md](./DISTILLATION-RULES.md) "Cluster mode" table):

- **Redraft mode** — distill writes a clean Decision body; used when archive Decision had wording-patch noise OR cluster is N:1 merge.
- **Pointer mode** — distill writes only the structural shell (Status / Provenance / Validation evidence); Decision body ratified-by-reference to archive predecessor until grill rewrites or inlines.

## Naming + numbering

- File: `docs/adr/<NNNN>-<kebab-slug>.md`, numbered from **`0001`** in cluster-build order (see DISTILLATION-RULES.md "Numbering rule").
- Title line: `# ADR-<NNNN>: <one-line decision name>` — name the decision, not the topic.
- Slug derives from title; keep ≤ 6 words.

## Redraft template

Used when the cluster has noise to clean or material to integrate.

```markdown
# ADR-{{NNNN}}: {{one-line decision name}}

## Status
Draft — {{ISO date when distill wrote this}}

## Context

{{Post-gauntlet framing. 3-8 sentences. State the problem as the team now understands it after iter N — NOT the framing of the original ADR. If the gauntlet revealed the problem was different from what was originally framed, write the *current* problem; the original framing lives in archived predecessors (see Provenance).}}

## Decision

{{Final post-gauntlet truth. If the cluster includes multiple sub-decisions (D1, D2, ...), keep the sub-section structure but write each as the final consolidated form — no "D1 from ADR-0006 + amendment from ADR-0014" hybrid language.}}

### D1 — {{sub-decision title}}

{{The decision, written as if from scratch. No "Partially Superseded by..." / "evolved from..." / "amended by..." phrasing. If a sub-decision absorbed material from multiple predecessors, the Provenance section explains the lineage; the Decision body shouldn't.}}

### D2 — ...

## Rationale

{{Distilled arguments. Drop arguments that the gauntlet invalidated (e.g., umbrella2's ADR-0006 D1 original rationale "avoid C-side complexity" — invalidated when ADR-0014 moved applier to Go; the *decision* stayed but the rationale was rewritten). Keep arguments that survived the gauntlet. If a rationale carries forward verbatim from one predecessor, that's fine — provenance records the lineage.}}

## Consequences

{{Post-gauntlet consequences. Honest about what this decision costs. No inline-patched / "as amended by..." language.}}

## Provenance

{{REQUIRED. Lists every archived predecessor that contributed to this cluster.}}

Distilled from iteration {{N}} (archived: `docs/archive/design/<root>-<date>-iter<N>/adr/`):

- **archive/.../adr/<MMMM>-<old-slug>.md** ({{old status, e.g., "Accepted — 2026-05-15"}}) — {{one line: what was inherited / dropped / merged}}
- **archive/.../adr/<KKKK>-<old-slug>.md** ({{old status}}) — {{...}}
- ...

{{If the cluster has 1 predecessor, list 1. If it has 5 (e.g., the ADR-0014 wording-patch wave), list all 5 with the role each played.}}

## Validation evidence

{{REQUIRED. Layer determines the form. The layer this ADR is being entered at is one of Proven / Probable / Suspect — Discarded ADRs are NOT redrafted, so this section never says "Discarded".}}

**Layer: {{Proven | Probable | Suspect}}**

- {{For Proven}}: cite e2e test path / E2E-DESIGN.md journey ID / integration-test commit SHA where this decision was exercised AND green. Multiple citations OK.
- {{For Probable}}: cite the `implementation.md` anchor (`file:line`) or grounding leaf where this decision has code + unit test. State what's missing (e.g., "no e2e journey yet covers Pause/Resume lifecycle").
- {{For Suspect}}: state the open question explicitly. Name the `/grill-with-docs` invocation that should resolve it (will appear in CHARTER `## Open grills`).
```

## Pointer template

Used when the cluster is 1:1 with a **fully self-contained** archive predecessor. ALL four preconditions must hold (cross-reference: DISTILLATION-RULES.md "Cluster mode" table):

1. Archive Decision body has 0 wording-patch markers
2. Archive has 0 Cross-references TO this ADR from other archive ADRs
3. No sibling archive ADR added methods / fields / sub-decisions to this archive's namespace — additive amendments forbid pointer because they make the archive Decision body incomplete (see DISTILLATION-RULES.md "HARD RULE (additive-amendment redraft)")
4. **Archive ADR has no outbound `## Supersedes` block listing supersedee ADRs** — i.e., the archive ADR is not itself a supersedor. If it is, the supersedor's outbound supersession bookkeeping would double-record with successors' `## Provenance` and drift across iterations (see DISTILLATION-RULES.md "Why supersedor's outbound `## Supersedes` block forces redraft").

If ANY of these four fail → redraft mode, not pointer.

The new ADR file is a structural shell; the Decision body lives in the archive until `/grill-with-docs` rewrites or inlines it.

```markdown
---
adr-mode: pointer
---

# ADR-{{NNNN}}: {{decision name carried from archive predecessor}}

## Status
Pointer — Draft ({{ISO date}}). Decision body ratified-by-reference to archive predecessor below; `/grill-with-docs` will rewrite (if gauntlet truth changed) or inline (if archive Decision survives) at promotion.

## Provenance

Distilled from iteration {{N}} (archived: `docs/archive/design/<root>-<date>-iter<N>/adr/`):

- **archive/.../adr/{{NNNN}}-{{old-slug}}.md** ({{old status}}) — Authoritative for Decision body until grill rewrites or inlines. {{One line on what's carried — typically "Decision body carried verbatim pending grill ratification."}}

## Validation evidence

**Layer: {{Proven | Probable | Suspect}}**

- {{Same content as redraft template — layer-specific citation. Not deferred to grill.}}

## Decision

See archive predecessor (`## Provenance` above). `/grill-with-docs` will rewrite this section (if gauntlet truth changed) or inline the archive Decision body verbatim (if it survived).

## Rationale

See archive predecessor. Same disposition as Decision.

## Consequences

See archive predecessor. Same disposition as Decision.
```

When `/grill-with-docs` promotes a Pointer ADR:
- **Rewrite path** — grill produces a changed Decision body; replaces the placeholder Decision / Rationale / Consequences sections; frontmatter `adr-mode: pointer` → removed; `## Status` → `Accepted — <date>`.
- **Inline path** — grill produces Decision body matching archive verbatim; copies archive content into the placeholder sections; frontmatter `adr-mode: pointer` → `adr-mode: ratified-from-archive`; `## Status` → `Accepted — <date>`.

Either way, after grill, the live `docs/adr/` file is self-contained (readable without consulting archive).

## Provenance rules

- **Path uses the archive directory, not the old `docs/adr/` path.** After Step 6, old `docs/adr/` has been moved to `docs/archive/design/<root>-<date>-iter<N>/adr/` — provenance must cite the post-archive path so readers can `cat` it directly.
- **One line per predecessor.** No multi-paragraph history reconstructions; that material belongs in the archived ADR itself.
- **Name the inheritance shape.** Use one of:
  - "Inherited verbatim" — Decision body taken as-is.
  - "Inherited + tightened" — Decision kept, scope narrowed or constraint added.
  - "Decision kept, Rationale rewritten" — common after gauntlet invalidates original argument (umbrella2 ADR-0006 D1 pattern).
  - "Merged with ADR-XXXX" — material from two predecessors fused.
  - "Dropped: <reason>" — predecessor was in cluster but distill chose to leave its contribution behind. (Rare — usually means user should reconsider cluster boundaries.)
- **Discarded predecessors don't appear here.** They go into the archive only; if external code referenced them, the failed lookup is the signal the reader needs.

## Validation evidence rules

### Proven

Strictest. Acceptable citations:

- Path to e2e test file + most-recent passing run reference (CI job ID, commit SHA).
- `docs/design/E2E-DESIGN.md ## Journey N` cross-reference + the journey's Status marker.
- Integration test passing at a specific commit SHA — including SHAs that were later reverted (the *decision* was validated, only the implementation form didn't survive).

If no such citation exists, this ADR cannot enter as Proven — demote to Probable.

### Probable

Acceptable citations:

- `file:line` anchor in some `implementation.md` from the archive (e.g., `archive/.../children/<leaf>/implementation.md:120 @ FunctionName`).
- Leaf design.md path + section showing this decision has code grounding planned.

State the gap explicitly: "no integration test yet covers X" or "Pause/Resume lifecycle deferred to phase 2."

### Suspect

Acceptable citations:

- The unresolved Open Question, quoted or referenced.
- Name the `/grill-with-docs` invocation that should resolve it (this name appears in CHARTER `## Open grills` in promotion order).
- If a pivot log named this decision as candidate for reversal, cite the pivot log path.

## Cluster build guidance (see DISTILLATION-RULES.md for full rules)

When proposing a cluster:

- Default to **1:1** when the predecessor has no topic overlap with neighbors. Most ADRs end up as their own 1-predecessor cluster.
- **Merge wording-patch chains only when topic-bound.** A wording-patch supersession from ADR-X onto ADR-Y is NOT sufficient grounds for merge unless X's Decision topic IS Y's Decision topic. Otherwise → 1:1 cluster for each, with Provenance noting the wording-patch lineage.
- **Merge on Decision-level topic overlap** — two ADRs that decide the same underlying question.
- **Do not merge across decision categories** — even if two ADRs are about "wire format," if one decides namespace and the other decides batching semantics, keep them separate.
- **Mode per cluster.** After clustering, pick redraft or pointer per cluster (LLM default proposal + user override). 1:1 clusters with low-noise archives default to pointer; noisy or N:1 clusters default to redraft.
- **User adjusts at checkpoint.** LLM's first pass is a proposal; user has final say on cluster shape, numbering order, AND mode.

## Examples

### Good Provenance

```markdown
## Provenance

Distilled from iteration 2 (archived: `docs/archive/design/cdc-2026-05-18-iter2/adr/`):

- **archive/cdc-2026-05-18-iter2/adr/0014-applier-on-mcs.md** (Accepted — 2026-05-15) — Cluster lead. Inherited verbatim: D1 (process placement), D2 (state in mirror_meta), D6 (panic recovery).
- **archive/cdc-2026-05-18-iter2/adr/0002-replication-channel-separate.md** (Partially Superseded — wording only) — Inherited verbatim: channel separation decision. Rationale rewritten: "local client" → "in-process call" no longer needs justification (gauntlet validated).
- **archive/cdc-2026-05-18-iter2/adr/0006-gpdb-replication-rpc.md** (Partially Superseded) — Decision kept (chunk-opaque, 4-message namespace). Rationale rewritten: dropped "avoid C-side complexity" (invalidated when applier moved to Go); kept "wire stability + max_bytes clarity."
- **archive/cdc-2026-05-18-iter2/adr/0010-mirror-obc-skip-walkey.md** (Partially Superseded — wording only) — Inherited verbatim: redelivery-idempotency-by-construction invariant.
```

### Bad Provenance (don't do this)

```markdown
## Provenance

This ADR comes from the old ADR-0014 plus some others.
```

(Vague, no paths, no inheritance shape, can't audit.)

### Good Validation evidence

```markdown
## Validation evidence

**Layer: Proven**

- e2e: `tests/e2e/cdc/applier_lifecycle_test.go::TestApplierPanicRecovery` — most recent run: passing at commit `a3f9c21` (CI #1847).
- E2E-DESIGN.md Journey 3 (`Pause→Resume→Re-bootstrap`) covers ADR D5 lifecycle RPCs — Status: covered.
- Integration: `pull-rpc-handler ↔ applier` round-trip exercised at commit `05c2bbf` (later reverted for unrelated rpcmsg codegen reason; decision validated regardless).
```

### Good Validation evidence (Suspect)

```markdown
## Validation evidence

**Layer: Suspect**

- Open question: bootstrap-snapshot-race placeholder Subscriber lifecycle — what happens if `CreateMirror` SIGKILLs after `Subscribe(placeholder)` but before `tenant-copy` finishes?
- Pivot log `archive/.../pivots/2026-05-15-applier-on-mcs.md ## Open items left after pivot` flagged this as candidate for new ADR.
- To be resolved by: `/grill-with-docs ADR-0015-bootstrap-snapshot-race` (listed in CHARTER `## Open grills`, position 1).
```

### Good Pointer ADR (1:1 clean archive)

```markdown
---
adr-mode: pointer
---

# ADR-0001: Bootstrap path = tenant subspace dump/restore

## Status
Pointer — Draft (2026-05-29). Decision body ratified-by-reference to archive predecessor; `/grill-with-docs` will rewrite or inline at promotion.

## Provenance

Distilled from iteration 2 (archived: `docs/archive/design/cdc-2026-05-18-iter2/adr/`):

- **archive/cdc-2026-05-18-iter2/adr/0001-bootstrap-path.md** (Accepted — 2026-05-12) — Decision body carried verbatim pending grill ratification. Archive has 0 cross-reference / partial-supersede markers; alternatives (a) full replay and (c) fdbbackup rejected with rationale held across two iterations.

## Validation evidence

**Layer: Probable**

- archive `.../children/bootstrap-clone/design.md` references this decision (cluster lead leaf).
- Gap: no e2e journey covers cross-version dump/restore.

## Decision

See archive predecessor (`## Provenance` above). `/grill-with-docs` will rewrite this section (if gauntlet truth changed) or inline the archive Decision body verbatim (if it survived).

## Rationale

See archive predecessor. Same disposition as Decision.

## Consequences

See archive predecessor. Same disposition as Decision.
```
