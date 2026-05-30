# CHARTER.md Format

The literal structure of `docs/design/CHARTER.md`. Lives at the root of `docs/design/` — the primer that next iteration's `/grill-with-docs` (to promote Drafts) and then `/decompose-design` (to start iter N+1) read.

**Hard cap: 400 lines.** Charter is a primer, not a manual. Density matters more than completeness.

## Template

```markdown
---
spec-version: 2
produced-by: distill-design
produced-at: {{ISO 8601 UTC}}
iteration: {{N+1}}
iteration-formula: {{archive-count-only | live-CHARTER-wins}}    # which Step 0 branch dominated; see SKILL.md Step 0
in-flight-adrs-archived: [{{list of ADR filenames present in live docs/adr/ not in any archive snapshot — only populated when iteration-formula = live-CHARTER-wins}}]
based-on:
  - {{path}}@{{git-SHA-short}}: {{role — e.g., "previous root design.md"}}
  - {{path}}@(archive snapshot): {{role — when working tree was untracked at distill time}}
  - operator-trigger@{{ISO 8601 UTC}}: {{role — verbatim text from `context=` argument, if provided}}
  - ...
previous-charter: {{archive path if iteration ≥ 2, else (none)}}
old-adr-archive: docs/archive/design/{{root}}-{{date}}-iter{{N}}/adr/
new-adr-count: {{number of Draft ADRs written in Step 3}}
---

# Charter — {{root feature name}} (iteration {{N+1}})

{{Preamble. Optional in general; **REQUIRED when Proven count = 0** — must state why (typical reason: the iteration's downstream gauntlet never completed, so no ADR cleared strict e2e evidence threshold). Without this preamble, readers may misread 0 Proven as a tooling bug rather than the honest curve.}}

## Purpose (carry-over)

{{Verbatim or minimal edit from previous root design.md `## Purpose`. ≤ 6 sentences.}}

## Non-Purpose (carry-over)

{{From previous root design.md `## Non-Purpose` AND `## Out of scope` — v2 merges these two sections (they were duplicative in practice).}}

- {{non-goal 1}}
- {{non-goal 2}}
- ...

## Proven

(Gauntlet-validated. `/grill-with-docs` promotes these to Accepted without reopening the Decision body.)

| ADR | Title | Cluster summary | Mode | Gauntlet evidence |
|---|---|---|---|---|
| [ADR-0001](../adr/0001-{{slug}}.md) | {{title}} | archive 0014 (1:1, 0 wording-patch markers) | pointer | e2e: `tests/e2e/.../X_test.go` (CI #1847) |
| ... | ... | ... | ... | ... |

(Empty section legitimate, especially iter1 distill where nothing has run the gauntlet yet.)

## Probable

(Grounded but unexercised. `/grill-with-docs` promotes with the gap acknowledged; `/to-implementation` should carry gauntlet completion as an explicit AC.)

| ADR | Title | Cluster summary | Mode | Grounding evidence | Gap |
|---|---|---|---|---|---|
| [ADR-0002](../adr/0002-{{slug}}.md) | {{title}} | archive 0007 (1:1) | pointer | archive `.../children/X/implementation.md:120 @ Fn` | No e2e journey covers Pause/Resume lifecycle |
| [ADR-0006](../adr/0006-{{slug}}.md) | gpdb-replication wire | archive 0006 (1:1) + Provenance: 0014 D3 wording-patch + D5.2 additive | redraft | archive `.../children/replication-channel/design.md:42` | 0 e2e |
| [ADR-0003](../adr/0003-{{slug}}.md) | SubspaceType enum | archive 0011 (1:1, candidate merge with ADR-0004 per topic overlap — defer to iter N+1 grill) | pointer | archive `.../children/*/design.md` (6 leaves) | No compile validation |
| ... | ... | ... | ... | ... | ... |

## Suspect

(Open or contradicted. `/grill-with-docs` MUST resolve before `/decompose-design` runs — see `## Open grills`.)

| ADR | Title | Cluster summary | Mode | Open question | Grill name |
|---|---|---|---|---|---|
| [ADR-0003](../adr/0003-{{slug}}.md) | {{title}} | archive 0003 (Draft + Partial double signal) | redraft | wire format unpromoted across 2 iterations; consumed by 2 leaves | grill #1 — `/grill-with-docs ADR-0003-{{slug}}` |
| ... | ... | ... | ... | ... | ... |

## Discarded

(Old ADRs explicitly overturned by gauntlet; **not** carried into the new `docs/adr/`. Listed for audit only. External references to these old numbers resolve only via archive path.)

| Old ADR (archive) | Title | Reason for discard |
|---|---|---|
| `archive/.../adr/0009-cdc-engine-schema.md` | cdc engine schema + applier_progress table | Full superseded by ADR-0014 (state moved to FDB KV); no new cluster |
| ... | ... | ... |

(Empty section legitimate.)

## Architecture sketch

{{High-level prose paragraph (≤ 8 sentences) walking the reader through major modules and how they collaborate. The FRAME the next decomposition starts from — NOT leaf-level detail.}}

```mermaid
graph TD
  %% ≤ 10 nodes — major modules only.
  %% Edges:
  %%   solid (-->)   = proven seam (gauntlet evidence exists)
  %%   dashed (-.->) = still-speculative seam (no gauntlet evidence yet)
  A[Module A] -->|RPC| B[Module B]
  B -.->|FDB KV| C[Module C]
```

**Proven seams** (gauntlet evidence exists): {{name them — e.g., "Source Catalog Server → applier Pull/Ack"}}.
**Still-speculative seams** (highest-risk surfaces for iter N+1): {{name them — e.g., "placeholder Subscriber lifecycle during CreateMirror failure window"}}.

## Open grills

(Ordered list. `/grill-with-docs` must promote every Draft / Pointer ADR before `/decompose-design` runs. Suspect-layer ADRs are mandatory; Probable-layer ADRs may grill or carry forward as Draft at user's discretion. Each entry tags its mode so grill knows whether to write Decision body from scratch or rewrite/inline an archived one.)

1. **ADR-0003** ({{slug}}) — Suspect / redraft; grill must resolve {{open question}}. Blocks: iter N+1 leaves consuming this decision.
2. **ADR-0005** ({{slug}}) — Probable / pointer; grill must rewrite (if gauntlet truth changed) or inline archive Decision (if survived). Blocks: ...
3. ...

(Empty section only legitimate when all new ADRs entered as Proven and ratified-from-archive — rare.)

**Mode legend:**
- `redraft` — distill already wrote a clean Decision body in Step 3; grill ratifies as-is OR pushes back if Decision text needs further work.
- `pointer` — distill wrote a structural shell; grill must produce the Decision body (rewrite if gauntlet truth changed, inline archive Decision if survived).

## Lessons from previous iteration

({{≤ 7 lessons}}. Each lesson states what the previous pipeline missed + where the new iteration should catch it. Cited from `## Implementation-Driven Design Changes`, retrofit markers, cross-cutting ADR clusters, pivot logs, **and git history** (DISTILLATION-RULES.md source #5) when implementation.md was purged.)

1. **{{Lesson title, ≤ 10 words}}**
   - Missed by: {{decompose-design root self-grill / to-implementation Convergence Check #N / etc.}}
   - Catch next time: {{specific hint}}
   - Source: {{file:line citation OR git-history reference}}

2. ...

(If iteration ≥ 2: merge with previous CHARTER's lessons; dedupe; keep only lessons previous iteration didn't internalize.)
```

## Rules

- **Frontmatter `iteration: N` ALWAYS means "primer-target iteration".** N is the iteration that `/decompose-design` will start AFTER `/grill-with-docs` promotes the Draft ADR set. After this CHARTER's iter N+1's `/decompose-design` runs, root `<root>/design.md` frontmatter `iteration: N+1` MUST match this CHARTER's `iteration: N+1`. **NOT** "the iteration that was just distilled" (a common convention-drift pitfall; live CHARTERs in older repos may use this wrong convention — distill Step 0's two-signal formula `live_iter = max(charter_iter, root_iter)` defends against it but CHARTERs going forward should follow the primer-target convention strictly).
- **Frontmatter `iteration-formula` records which Step 0 branch dominated.** Two legal values: `archive-count-only` (formula `archive_count + 1`; live CHARTER absent or live_iter ≤ archive_count) OR `live-CHARTER-wins` (formula `live_iter + 1`; live CHARTER existed with `iteration: N` AND in-flight ADRs accumulated on top). When the field is omitted the live-CHARTER-wins branch is assumed iff a live CHARTER existed at distill time — but distill SHOULD always populate the field for cross-iteration audit clarity. CONVERGENCE-CHECKLIST.md #2 enforces.
- **Frontmatter `in-flight-adrs-archived`** lists by filename every ADR present in live `docs/adr/` at distill time but absent from the most recent archive snapshot's `adr/` directory (= ADRs added during the iteration being archived). Empty list legitimate only when `iteration-formula = archive-count-only`. Non-empty list with `iteration-formula = archive-count-only` is a bug — those in-flight ADRs were silently archived without counter advance.
- **`based-on` operator-trigger entry**: when SKILL was invoked with `context=<string>` argument, distill SHOULD append one entry `- operator-trigger@<distill timestamp>: <verbatim context string>` to `based-on`. This documents WHY user invoked distill (separately from the mechanical gauntlet-cruft signals SKILL Step 0 scans).
- **Frontmatter `based-on` SHOULD include git SHAs.** When working tree was untracked at distill time (common after revert / purge), `@(archive snapshot)` is the legitimate fallback — the archive directory becomes the content authority. CONVERGENCE-CHECKLIST.md check #3 accepts either form.
- **`@(archive snapshot)` semantics — temporal note.** CHARTER is written in Step 5 BEFORE the archive move happens in Step 6. So the archive paths cited in `based-on` (e.g., `docs/archive/design/<root>-<date>-iter<N>/...`) do NOT exist on disk at the moment CHARTER is written. They become resolvable after Step 6 completes. The `@(archive snapshot)` annotation means "this file will live at the cited path post-Step-6" — readers and CONVERGENCE-CHECKLIST should treat the path as a post-archive identity, not as a write-time fact. (Step 6 mid-failure is caught by CONVERGENCE-CHECKLIST #11; a half-archived state plus a CHARTER pointing at incomplete archive paths is itself a recoverable error state, not silent corruption.)
- **`## Probable` / `## Suspect` table "Cluster summary" column carries merge candidates.** When two ADRs have topic overlap that LLM proposed as a merge but user kept separate at Step 3 checkpoint (or vice-versa), annotate inline in the Cluster summary cell: `archive NNNN (1:1, candidate merge with ADR-MMMM per topic overlap — defer to iter N+1 grill)`. This keeps merge-candidate information in CHARTER (where iter N+1's grill reads) rather than embedded in the ADR body (which would pollute the per-ADR concern). The new ADR file itself should NOT contain "Note on cluster mode" or similar meta-commentary about merge candidates.
- **Preamble required when Proven count = 0.** See template note. Without an explicit "why 0 Proven" preamble, readers default to thinking the layering is broken.
- **No leaf-level detail.** Charter is for root + level-1 architecture. Leaf-level (Files to Modify, Acceptance Criteria, KeyBuilders) belongs in iter N+1's design.md / implementation.md, not CHARTER.
- **No verbatim ADR text.** Charter lists ADRs by ID + link. The ADR file (Draft, in `docs/adr/`) is authoritative; charter is the index + the gauntlet-layer classification.
- **Mermaid optional but encouraged.** A 10-node diagram conveys structure in 20 lines that prose would need 60 for. Proven seams use solid arrows; still-speculative use dashed. The annotation paragraph below names which is which (helps readers scan without parsing the diagram visually).
- **400-line cap is hard.** Trim Lessons to top 5, drop Probable rows with single-leaf grounding, compress Architecture sketch. Never expand cap.
- **Lessons accumulate across iterations.** Iter N+1's distill reads iter N's `## Lessons` and merges (dedupe; keep lessons iter N+1 didn't internalize).
- **CHARTER versioned with its iteration.** When iter N+1 archives iter N's tree, iter N's CHARTER also moves to `docs/archive/design/<root>-<date>-iter<N>/CHARTER-iter<N>.md`. Fresh CHARTER written for iter N+1.
- **Cluster summary cites archive paths, not bare ADR numbers.** Old `ADR-0014` reference in a CHARTER cluster summary would be ambiguous after renumbering — always write `archive 0014` or full path. The new numbering (ADR-0001+) is what the live `docs/adr/` uses.
- **Old ADR numbers never get reused in the new set.** If the cluster lineage includes archive 0014, the new ADR is whatever cluster-order position it takes (probably 0001 or 0002); never `ADR-0014` again. Discarded numbers also stay retired in the live set.
