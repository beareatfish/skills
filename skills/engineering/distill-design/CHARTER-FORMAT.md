# CHARTER.md Format

The literal structure of `docs/design/CHARTER.md`. Lives at the root of `docs/design/` (NOT in archive — it is the primer that next iteration's `/decompose-design` reads).

**Hard cap: 400 lines.** Charter is a primer for the next decomposition, not a manual. Density matters more than completeness.

## Template

```markdown
---
spec-version: 1
produced-by: distill-design
produced-at: {{ISO 8601 UTC}}
iteration: {{N}}
based-on:
  - {{path}}@{{git-SHA-short}}: {{role — e.g., "previous root design.md"}}
  - {{path}}@{{git-SHA-short}}: {{...}}
  - ...
previous-charter: {{archive path if iteration ≥ 2, else (none)}}
---

# Charter — {{root feature name}} (iteration {{N}})

## Purpose (carry-over)

{{Verbatim or minimal edit from previous root design.md `## Purpose`. ≤ 6 sentences. If a previous-iteration Lessons section noted "purpose needed sharpening", apply that here.}}

## Non-Purpose (carry-over)

{{From previous root design.md `## Non-Purpose`. Bulleted; each item carries forward an intentional exclusion. Drop items whose rationale was overturned in a sticky ADR.}}

- {{non-goal 1}}
- {{non-goal 2}}
- ...

## Sticky ADRs

(Carried forward as **fixed constraints** for iteration N+1. The new decomposition treats these as decided; does NOT re-grill them. User reviewed + approved at Step 2 checkpoint.)

| ADR | Title | Why sticky |
|---|---|---|
| [ADR-{{NNNN}}](../adr/{{NNNN}}-{{slug}}.md) | {{title}} | Accepted across {{N}} iterations; referenced by {{K}} files; no supersession candidate |
| ... | ... | ... |

## Reviewable ADRs

(Carried forward as **soft references** — the new decomposition MAY revisit. User flagged at Step 2.)

| ADR | Title | Why reviewable |
|---|---|---|
| [ADR-{{MMMM}}](../adr/{{MMMM}}-{{slug}}.md) | {{title}} | Status `Draft` ({{date}}); only 1 implementation reference |
| ... | ... | ... |

## Deprecated this iteration

(ADRs the user marked Deprecate at Step 2 — dropped without replacement. Distill auto-edited their `## Status` lines. Listed here for transparency; **not** carried forward as iteration constraints.)

| ADR | Title | Reason |
|---|---|---|
| [ADR-{{KKKK}}](../adr/{{KKKK}}-{{slug}}.md) | {{title}} | {{one-liner from user — e.g., "problem solved no longer exists after replication-channel consolidation"}} |
| ... | ... | ... |

(Empty section is the common case; if > 2-3 entries appear here per iteration, the pipeline upstream is likely over-tagging ADR candidates — surface as a Lesson.)

## Architecture sketch

{{High-level prose paragraph (≤ 8 sentences) walking the reader through the major modules and how they collaborate. This is the FRAME the next decomposition starts from — it should NOT contain leaf-level implementation detail.}}

```mermaid
graph TD
  %% ≤ 10 nodes — major modules only.
  %% Edges labeled with the kind of flow (RPC / KV / events).
  A[Module A] -->|RPC| B[Module B]
  B -->|FDB KV| C[Module C]
```

{{Optional 1-2 sentences naming the load-bearing seam the next decomposition should pay attention to.}}

## Lessons from previous iteration

({{≤ 7 lessons}}. Each lesson states what the previous pipeline missed + where the new iteration should catch it. Cited from `## Implementation-Driven Design Changes` sections, retrofit markers, cross-cutting ADR clusters, and pivot logs.)

1. **{{Lesson title, ≤ 10 words}}**
   - Missed by: {{decompose-design root self-grill / to-implementation Convergence Check #N / etc.}}
   - Catch next time: {{specific hint — e.g., "decompose-design Brownfield pre-step should enumerate process-placement decisions per module"}}
   - Source: {{file:line citation that led to this lesson}}

2. ...

(If iteration ≥ 2: merge with previous CHARTER.md's lessons; deduplicate; keep only the lessons that previous iteration didn't manage to apply.)

## Deliberately reopened in this iteration

(User explicitly chose at Step 2 to revisit these despite their previous stickiness. List names the ADR + reason for reopening.)

- **[ADR-{{KKKK}}]({{path}})** — original Accepted ({{date}}); reopened reason: "{{user's rationale, ≤ 2 sentences}}". The new iteration's `/grill-with-docs` will reconsider; possibly the resulting new ADR supersedes this one.
- ...

(Empty section is legitimate — no forced reopening.)

## Out of scope (carry-over)

(From previous root design.md if it had this section, OR from `## Non-Purpose` items that should remain excluded.)

- {{out-of-scope item}}
- ...
```

## Rules

- **Frontmatter `based-on` must include git SHAs.** Future readers reading this charter must be able to `git show <SHA>:<path>` to see exactly what was distilled. Without SHAs the distillation is non-reproducible.
- **No leaf-level detail.** Charter is for root + level-1 architecture. Leaf-level details (Files to Modify, Acceptance Criteria, KeyBuilders) belong in iteration N+1's design.md / implementation.md, not in CHARTER.
- **No verbatim ADR text.** Charter lists ADRs by ID + link. The ADR file is authoritative; charter is the index.
- **Mermaid optional but encouraged.** A 10-node mermaid diagram conveys structure in 20 lines that prose would need 60 for. If diagram fights with prose, drop the diagram — clarity over completeness.
- **400-line cap is hard.** If hitting it: trim Lessons to top 5 by impact, drop Reviewable ADRs that have only 1 reference, compress Architecture sketch paragraph. Never expand cap.
- **Lessons accumulate across iterations.** If iteration N+1's distill happens, it reads previous CHARTER.md's `## Lessons` and merges (dedup, keep only the lessons that iteration N+1 didn't internalize).
- **CHARTER.md gets versioned alongside its iteration.** When iteration N+2 archives iteration N+1's tree, the iteration-N+1 CHARTER.md also gets moved into the archive (named `CHARTER-iter<N+1>.md` inside that archive folder). A fresh CHARTER.md is written for iteration N+2.
