# Topic Tagging — condense-adr Step 1

Tag each sub-decision (Step 0 inventory) with 1-5 topic tags. Tags drive the Step 2 graph; bad tags → bad components.

## Seed vocabulary

The LLM tags from a seed set first, falls back to net-new tags only with explicit flagging. Seed sources, in priority order:

1. **CONTEXT.md domain terms** (highest priority). Specifically:
   - Headings under `## Domain language` / `## Glossary` / `## Vocabulary` (any of those — patterns vary by project).
   - Bolded terms in the doc body (`**term**`) — usually the project's named concepts.
   - Code-fenced names that recur ≥ 3 times.
2. **ADR-TRIGGERS.md 5 categories** — `foundational`, `cross-leaf`, `user-facing`, `leaf-local`, `uncertain`. These are not topics in the domain sense but are useful axis tags: a sub-decision whose category is `foundational` is unlikely to merge with a `leaf-local` one even if topic words overlap.
3. **Root `design.md` Purpose / Boundary nouns** — multi-word noun phrases from `## Purpose` and `## Boundary & Interface`. Surfaces project-specific seams (e.g., "subscriber registration", "wire-format negotiation").
4. **`seed-vocab` arg file** (if supplied) — verbatim term list, one per line. User-curated overrides.

The combined seed list is rendered to the user at Step 1 open: "Seed vocabulary: N terms — proceed / edit / cancel". Editing here is rare but supported (user removes generic terms like "system" that would over-merge).

## LLM tagging prompt structure

For each sub-decision in the inventory, the LLM is given:
- Sub-decision ID + title + body verbatim.
- The parent ADR's title (for the umbrella theme — see below).
- The full seed vocab list.
- This rule set:
  - Pick 3-5 tags total. Aim for 4 on average.
  - Tags are partitioned into 3 disjoint roles (see RECLUSTER-RULES.md):
    - **Axis** (exactly 1) — ADR-TRIGGERS category: `foundational` / `cross-leaf` / `user-facing` / `leaf-local` / `uncertain`. Default to `uncertain` when the sub-decision body doesn't clearly fit one of the other four. Tagged with prefix `axis:` for clarity (e.g. `axis:foundational`).
    - **Umbrella** (exactly 1) — the parent ADR's primary concept, drawn from the parent ADR's title and condensed to a domain term (e.g. parent ADR "gpdb-replication.* RPC namespace + chunk-opaque pull/ack contract" → umbrella `gpdb-replication-rpc`). Tagged with prefix `umbrella:` (e.g. `umbrella:gpdb-replication-rpc`). All sub-decisions of one ADR share the same umbrella by construction — this is what makes Step 2's edge rule connect within-family pairs reliably.
    - **Facets** (1-3) — specific aspects of THIS sub-decision drawn from seed vocab. No prefix. These are what form cross-family edges at Step 2 (≥ 2 shared facets at same axis → edge).
  - Prefer seed terms over net-new. Tag with a seed term when its sense matches; rephrase only if no seed term covers the concept.
  - Net-new facet tags MUST be flagged: prefix with `*` (e.g. `*type-erasure`). User checkpoint surfaces these for confirmation or rename-to-seed.
  - Do NOT tag the source ADR number or title verbatim — the umbrella tag captures parent identity; full title is already in the inventory.

Output (LLM): per sub-decision, a tag list rendered into the inventory table.

### Why the umbrella theme rule

Surfaced by dry-run on umbrella2 iter4-distill-archived (2026-05-31). Without an explicit umbrella tag, within-ADR sub-decisions often share only ONE domain tag (the umbrella) which the LLM may or may not pick. The RECLUSTER-RULES edge rule (`axis-equal + domain ≥ 1`) needs that domain overlap to be reliable. Mandating umbrella tagging guarantees within-family cohesion by construction; cross-family merging then requires deliberate cross-cut (a sub-decision tagged with both its own umbrella AND another family's umbrella, OR a third shared facet).

## User checkpoint

After LLM tagging completes, surface:

### Tag histogram

Three sub-tables (one per tag role), each sorted by occurrence count descending:

```
# Axis distribution
| axis: tag | Count |
|---|---|
| axis:foundational | 23 |
| axis:leaf-local | 21 |
| axis:user-facing | 9 |
| axis:cross-leaf | 4 |
| axis:uncertain | 1 |

# Umbrella distribution (one per parent ADR — count = sub-decision count in that ADR)
| umbrella: tag | Count |
|---|---|
| umbrella:mirror-control-bundle | 9 |
| umbrella:applier-placement | 7 |
| umbrella:per-cluster-catalog | 7 |
| ... |

# Facets (the cross-cut signal — strong facets ≥ 3 likely to form cross-family edges)
| facet | Count | Sub-decisions |
|---|---|---|
| chunk-framing | 5 | 0005/D1, 0005/D3, 0005/D5, 0006/H3, 0012/D3 |
| placeholder-subscriber | 5 | 0013/D2, 0013/D3, 0013/D4, 0015/D4, 0015/D5 |
| wire-format | 4 | 0004/H1, 0004/H2, 0005/D1, 0006/H2, 0006/H3, 0007/H3 |
| *type-erasure | 1 | 0014/D5 |
```

Facets occurring ≥ 3 times are **strong cross-cut candidates** — likely to form Step 2 cross-family edges (need at least 2 shared between any pair). Facets occurring 1-2 times are **weak** — won't drive merges, likely fine as-is.

### Checkpoint actions

User may:

1. **Rename a tag** — e.g. `*cycle-break` → `rpc-wrapper` (merge into stronger tag). LLM re-emits affected sub-decision tag lists.
2. **Remove a tag** — drop it entirely from all sub-decisions (e.g. removing `foundational` if it's so dominant it's not informative).
3. **Add a tag** — apply to specific sub-decisions the LLM missed.
4. **Split a sub-decision's tag set** — if user thinks a sub-decision conflates two topics, they tag both; Step 2 graph will then pull it toward both components (and likely emit it as a bridge node — surface this for user review at Step 2).
5. **Accept as-is** — proceed to Step 2.

Override reasons (free text per action) recorded in `.condense-staging/checkpoint-tagging.md` for the Step 4 audit log.

## Anti-patterns

- **Generic noise tags** — `system`, `design`, `architecture`, `component`, `module`. These tag everything and contribute zero clustering signal. LLM should not propose these; if a seed list contains them, drop them at the "seed vocab" render step.
- **One-shot tags from sub-decision title** — e.g. tagging `0014/D5` with `cycle-break-ownership` when no other sub-decision shares the topic. These produce 1-count tags that don't form edges. Acceptable IF combined with at least one ≥ 3-count tag (the sub-decision will still join the right component via the shared tag); flag for user review if the sub-decision has ONLY 1-count tags (it'll be a singleton).
- **Over-tagging with categories** — applying 3 ADR-TRIGGERS axis tags to one sub-decision dilutes the topical signal. Cap: exactly one axis tag per sub-decision (the strongest match). Other category considerations move to the sub-decision body, not the tag set.
- **Tagging from the surrounding ADR title rather than the sub-decision body** — sub-decisions inherit ADR-level context but their tags must reflect their OWN content. LLM prompt explicitly disallows reading sibling sub-decisions' bodies to inform a given sub-decision's tags.
