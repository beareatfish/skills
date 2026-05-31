# Decompose Rules — condense-adr Step 0

How to extract sub-decisions from an ADR's `## Decision` body. Mechanical; no LLM judgment except on edge cases.

## 3-pass algorithm

Apply in order; **stop at the first pass that matches**.

### Pass 1 — Explicit `### D[N]` markers

If the `## Decision` body contains ≥ 1 header of the form `### D[N]` or `### D[N]: <title>`:

- Each `### D[N]` block (header + body until next `###` or next `##`) → one sub-decision.
- Stable ID: `<adr-num>/D<N>` (e.g. `0014/D1`, `0014/D2`).
- Body = everything from the `### D[N]` line through the line before the next `###` or `##`.
- Content **above** the first `### D[N]` (preamble) is appended to the FIRST sub-decision as context, NOT emitted as a separate sub-decision (it's framing, not a decision).

### Pass 2 — Structural sub-headers

If Pass 1 didn't match but `## Decision` contains ≥ 2 `### <subheader>` blocks (any subheader, not D[N] form):

- Each `### <subheader>` block → one sub-decision.
- Stable ID: `<adr-num>/H<index>` where index is 1-based in document order (e.g. `0015/H1`, `0015/H2`, `0015/H3`).
- Title for inventory = the subheader text verbatim.
- Preamble handling same as Pass 1: prepended to first sub-decision as context.

### Pass 3 — Monolithic

If Pass 1 + Pass 2 both didn't match (no sub-structure under `## Decision`):

- The entire `## Decision` body → one sub-decision.
- Stable ID: `<adr-num>/M`.
- Title for inventory = the ADR title (frontmatter `title:` or H1).

## Edge cases

### Bullet lists are not sub-decisions

A `## Decision` body shaped as a flat bullet list (e.g. "We will: - do X - do Y - do Z") is **Pass 3 monolithic**, NOT Pass 2. Bullet items are usually facets of one decision, not independent decisions. If the user disagrees at the Step 1 checkpoint, they can manually re-tag — but the default is monolithic.

Exception: if each bullet has a `**Decision N:**` or `**D-N:**` inline marker, treat as Pass 1 with the inline markers as D[N] equivalents.

### Open Questions are not sub-decisions

A `## Open Questions` section (sibling to `## Decision`) is NOT decomposed. Open Questions are unresolved by definition — they're not decisions. The decompose pass reads `## Decision` only.

Exception: if `## Open Questions` is embedded *inside* `## Decision` as a subsection, exclude it from the sub-decision body for the surrounding pass (Pass 1 or Pass 2). Note in the inventory: "Sub-decision <ID> carries Open Questions; condense Step 3 may surface these as new ADR's Open Questions section."

### Cross-references are dropped

Lines like "See ADR-0012" or "This extends 0007's framing" inside a sub-decision body are kept verbatim in the body but **not** treated as sub-decision boundaries. The new ADR's `## Provenance` table is the canonical lineage record; inline references become stale once renumbering happens.

### Rationale-as-Decision

If `## Rationale` (a sibling section) contains explicit position statements ("We rejected X because..." stated as a decision, not just supporting context), treat the rationale paragraph as an **additional sub-decision** under the parent ADR with ID `<adr-num>/R<index>`. This rare path applies only when rationale text reads as decision-making, not justification — LLM proposes at Step 0 close; user confirms at Step 1 checkpoint.

Default: rationale stays as rationale and is pulled into the new ADR's `## Rationale` section at Step 3 via provenance, not as a separate sub-decision.

### Consequences-only content is skipped

`## Consequences` section content is NOT a sub-decision — it's the outcome record. Step 3 pulls consequences into the new ADR via provenance but they don't enter the Step 0 inventory.

### Placeholder / TBD bodies

If the `## Decision` body is empty, "TBD", or contains only draft notes ("we still need to figure out X"), emit as Pass 3 monolithic with `placeholder: true` annotation. Step 1 user checkpoint surfaces placeholders separately — user typically demotes these out of the inventory (they're not real decisions, just stubs).

### Frontmatter Status: Pointer — Draft

Pointer-mode ADRs from `/distill-design` Step 3 have no Decision body. Skip entirely at Step 0 — emit a one-line "skipped: pointer-mode" entry in the inventory so the user knows the gap exists. `/grill-with-docs` must inline the body before `/condense-adr` can decompose it.

## Output format

The Step 0 inventory is rendered to the user as a markdown table (and persisted to a scratch file under `output-dir` or working-dir as `.condense-staging/inventory.md`):

```
| ID | Source ADR | Title | Pass | Body line count | Flags |
|---|---|---|---|---|---|
| 0014/D1 | 0014 | RPC wrapper instantiation | 1 | 23 | — |
| 0014/D2 | 0014 | Type-erasure boundary | 1 | 18 | — |
| 0014/D5 | 0014 | Cycle-break ownership | 1 | 12 | open-questions |
| 0015/H1 | 0015 | Subscriber registration flow | 2 | 31 | — |
| 0015/H2 | 0015 | Failure handling | 2 | 15 | — |
| 0007/M | 0007 | Pull-based ingestion | 3 | 47 | rationale-as-decision-candidate |
```

Flags surfaced:
- `open-questions` — sub-decision carries embedded `## Open Questions` content; will need explicit handling at Step 3.
- `placeholder` — empty / TBD body.
- `rationale-as-decision-candidate` — `## Rationale` reads like a decision; LLM proposes splitting at Step 1 checkpoint.
- `skipped: pointer-mode` — ADR has no body; not in graph.
