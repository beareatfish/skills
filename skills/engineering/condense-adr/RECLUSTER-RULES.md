# Recluster Rules — condense-adr Step 2

Build the topic-overlap graph from Step 1 tags; extract weakly-connected components; surface each component to user for accept / split / reject / merge.

## Graph construction

- **Nodes**: every sub-decision from Step 0 inventory (including singletons; excluding `skipped: pointer-mode` entries).
- **Edges**: undirected. For every pair (A, B) of sub-decisions, edge exists iff BOTH:
  1. **Axis tags equal** — `axis(A) == axis(B)` where `axis(X)` is the single ADR-TRIGGERS category tag (one per sub-decision per [TOPIC-TAGGING.md](./TOPIC-TAGGING.md) Step 1 rule). A `foundational` sub-decision never links to a `leaf-local` one regardless of topical overlap — they're at different architectural layers.
  2. **Topical match** — EITHER `umbrella(A) == umbrella(B)` (same parent-ADR theme — explicit family membership) OR `|topical(A) ∩ topical(B)| ≥ min-topical-overlap` (default 2). Here `topical(X)` = `{umbrella(X)} ∪ facets(X)` — umbrella tags count toward cross-family intersection because a sub-decision's umbrella concept may appear as a facet on another family's member (e.g., `gpdb-replication-rpc` is umbrella for 0006/* but a facet on 0012/D3 which discusses the same RPC from the applier side).

Tags are partitioned into 3 disjoint roles: **axis** (1 tag, ADR-TRIGGERS category, NEVER counted toward topical intersection), **umbrella** (1 tag, parent ADR theme — designated explicitly at Step 1), **facets** (remaining 1-3 domain tags). Umbrella and facets together form the **topical** set.

- **Edge weight** (informational, not used by extraction): `'U'` for umbrella-edges, integer for facet-edges (the size of facet intersection). Surfaced to user at checkpoint to distinguish family-cohesion edges from cross-cut edges.

### Why umbrella-OR-facets≥2

Surfaced by dry-run on umbrella2 iter4-distill-archived (58 sub-decisions across 14 ADRs, 2026-05-31). The naive "≥ N total shared tags" rules all failed:
- **≥ 2 with axis counting** → 30-node giant component (`foundational` axis chains via any single shared domain tag).
- **Strip axis entirely** → within-family disconnect (0006 RPC namespace family loses internal edges because each pair shares only the umbrella tag).
- **Axis-equal + domain ≥ 1 (intermediate patch)** → still gives 30-node giant via common design facets like `wire-format` / `namespace-design` chaining the whole foundational layer.

The correct mental model: **within-family cohesion is a separate signal from cross-family cross-cut**. Umbrella tag captures family membership directly (parent-ADR identity); facet count captures genuine cross-cuts. Conflating them via uniform "shared tag count" loses information.

Edge rule "umbrella-equal OR topical ≥ 2":
- Within-family: all members share umbrella → connected by construction (regardless of facet overlap). 0006 family's 3 foundational sub-decisions form one component.
- Cross-family: requires 2 shared topical tags at the same axis → only sub-decisions that are GENUINELY about the same cross-cut concept link. Single shared facets like `wire-format` between bootstrap-artifact and gpdb-replication-rpc no longer chain unrelated families. Umbrella tags count toward this intersection (so 0012/D3's facet `gpdb-replication-rpc` matches 0006/H3's umbrella `gpdb-replication-rpc` when computing topical overlap).
- Cross-layer: axis-equal hard-cut prevents foundational ↔ leaf-local merging even when umbrellas accidentally match (e.g. 0009 foundational H1 vs leaf-local H2-H3 split into two components, which is correct — H1 is the architectural change, H2-H3 are the implementation).

Raise `min-topical-overlap` to 3 only when inventory > 60 sub-decisions OR tagging is unusually dense (≥ 5 facets per sub-decision avg). Lowering to 1 is allowed for small inventories where cross-cuts are rare and over-merging is cheap.

## Component extraction

Standard weakly-connected-component algorithm (BFS / union-find — equivalent for undirected graphs).

Output: list of components. Each component has:
- `component-id` (1-based, in size-descending order)
- `size` (member count)
- `members` (list of sub-decision IDs)
- `shared-tags` (intersection of all member tag sets — the tags every member has)
- `union-tags` (union of member tag sets — the tags appearing in any member)
- `bridge-nodes` (members with ≥ 2 tags NOT in `shared-tags` — these are sub-decisions sitting at topic boundaries; flag for user review)

Singletons (component size = 1) are emitted to a separate list — they bypass the user-checkpoint loop but show up in the Step 4 audit log.

Per-axis subgraphs: because the edge rule hard-cuts on axis-equality, components are naturally axis-pure. The component extraction is equivalent to: partition sub-decisions by axis, then extract weakly-connected components within each partition independently. Output `components.md` MAY group component listings by axis (`## Foundational components`, `## Leaf-local components`, etc.) for readability — purely a presentation choice, doesn't affect downstream Step 3.

## User checkpoint per non-trivial component

For each component with size ≥ 2, surface:

```
Component <id> (size <N>):
  shared tags: {tag1, tag2, ...}
  members:
    - 0014/D1  ("RPC wrapper instantiation")  tags: {rpc-wrapper, foundational, type-erasure}
    - 0014/D2  ("Type-erasure boundary")       tags: {rpc-wrapper, type-erasure, foundational}
    - 0015/D3  ("Subscriber RPC dispatch")     tags: {rpc-wrapper, subscriber-lifecycle, cross-leaf}
    - 0007/M   ("Pull-based ingestion")        tags: {rpc-wrapper, foundational}
  bridge nodes: [0015/D3]  ← also touches subscriber-lifecycle, may pull toward component <other>
  Action? (a)ccept / (s)plit / (r)eject-to-singletons / (m)erge with component <other>
```

### Action semantics

- **Accept** — component becomes ONE new ADR in Step 3. Default proposal.
- **Split** — user names sub-groups (e.g. by listing `0014/D1, 0014/D2` separate from `0015/D3, 0007/M`); each sub-group becomes its own new ADR. Useful when graph extraction over-merged.
- **Reject-to-singletons** — break the component; every member becomes its own 1:1 ADR in Step 3 (same as if it had been a Step 0 singleton). Useful when user judges the topic overlap is incidental, not structural.
- **Merge with component `<other>`** — combine with an adjacent component. Useful when graph extraction under-merged. User must name the other component ID. **Cross-axis merge is allowed at user discretion** — bypasses the axis-equal edge rule when the user judges a parent ADR's architectural + implementation sub-decisions belong together (e.g., merging foundational `0009/H1` with leaf-local `0009/H2, H3` to keep the original ADR-0009 intact). Override reason MUST cite the axis-mismatch acceptance.
- **Keep-original** — preserve the parent-ADR boundary for these sub-decisions; emit a 1:1 redraft of the original ADR (same file path, no renumber) instead of generating new component-based ADR(s). Useful when condense's axis-split of a coherent original ADR (e.g. one ADR mixing foundational + leaf-local sub-decisions) doesn't surface anything actionable — the original boundary was correct. User indicates: "keep `0009` original" → all of {0009/H1, 0009/H2, 0009/H3} bypass component-based rewrite; the new `0009-applier-obc.md` mirrors the original. Step 3 Provenance for these is `inheritance: kept-original`.

Override reasons (free text) recorded in `.condense-staging/checkpoint-recluster.md`.

## Special cases

### Giant component (> 7 members)

Surface a warning at checkpoint:

> Component <id> has <N> members — larger than typical. Likely seed vocab has a too-generic term that's edge-pumping. Consider: (1) split into sub-groups now, (2) loop back to Step 1 to rename / drop the over-broad tag, then re-extract.

Do NOT silently auto-split — the user might genuinely want one large ADR. But make the choice explicit.

### Bridge nodes between two components

If a sub-decision has tags spanning two components (it appears in component A by virtue of shared-tag set S_A but its tag set also includes ≥ min-overlap with component B's union-tags), it's flagged as a **bridge node** at the A checkpoint. User options:

- Keep in A (default — A's shared-tag set is the binding axis).
- Move to B.
- **Duplicate** — sub-decision content is referenced in BOTH new ADRs via Provenance, but the body lives in only one (user picks A or B as primary; the other gets a "see new ADR <X> for full treatment" pointer paragraph). Last-resort option; logged with explicit reason.

### Singletons that should have merged

After component extraction, if a singleton's tag set has ≥ min-overlap with some component's union-tags but didn't form a direct edge to any member, flag as a **near-miss singleton** in the singleton list. User can manually attach it to the component at checkpoint. Surfaces when tagging was sparse (members had 1-2 tags each, none individually overlapped the singleton's tags ≥ min-overlap, but the union does).

## Output

The Step 2 checkpoint output is persisted to `.condense-staging/components.md`:

```yaml
---
min-overlap: 2
total-nodes: 23
total-edges: 41
component-count: 7
singleton-count: 6
---

# Components (accepted at checkpoint)

## Component 1 (Merged): new ADR-0001
shared-tags: [rpc-wrapper, foundational]
members: [0014/D1, 0014/D2, 0015/D3, 0007/M]
user-action: accept
override-reason: —

## Component 2 (Split): new ADR-0002 + new ADR-0003
...

# Singletons (1:1 redraft)

- 0009/M → new ADR-0008 (tags: [user-facing])
- 0011/D1 → new ADR-0009 (tags: [subscriber-lifecycle, uncertain])
...
```

Step 3 reads this file to drive the rewrite. Numbering assignment (which component becomes 0001 vs 0007) is fixed at Step 3 open per SKILL.md "topological order" rule, not at Step 2.
