# Drift Checks

Six checks the skill runs in Step 4. Each must produce concrete, anchor-cited findings or the explicit string `(none found)`. **No vibes-based entries.** Severity assignments are mechanical, not subjective.

## (A) Boundary leak — `[BLOCKING]`

**Definition.** Two sibling leaves (same parent module) declare overlapping `Files to Modify` entries — same file, overlapping line ranges, or the same `@ symbol`.

**Why blocking.** AFK `/to-build` running these in parallel (or in topo order without knowing about the overlap) will produce merge conflicts or one leaf will silently clobber the other. The design boundary is wrong.

**Detection.** For each pair of leaves with the same parent, compare normalized `Files to Modify` entries. Match on file path AND (overlapping line range OR same `@ symbol` fingerprint).

**Output format.**
```
- [BLOCKING] Leaves `<leaf-a>` and `<leaf-b>` both modify `<file>:L<start>-L<end> @ <symbol>`.
  Parent: `<parent>`.
  → /decompose-design on `<parent>` to redraw the boundary.
```

**Don't flag.** Identical references to a *shared* type-definition file when one leaf is the owner (per `to-implementation` foundational-type-ownership rule) and the others only read — overlap with read-only intent isn't a leak. Check the `Files to Modify` vs `Prior Art` distinction.

## (B) Unapplied ADR — `[ADVISORY]`

**Definition.** An ADR file exists with status `accepted` (or any active status — not `superseded` / `rejected`) but its ID, title, or named constraint appears in **zero** `implementation.md` files across the tree.

**Why advisory not blocking.** An unreferenced ADR may be (i) stale and forgotten, (ii) implicitly enforced by code structure, or (iii) genuinely orphaned. The skill can't distinguish — surface for human triage.

**Detection.** For each non-superseded ADR, grep all `implementation.md` files for: ADR ID string, ADR title substring, or any explicit constraint terms named in the ADR's decision section.

**Output format.**
```
- [ADVISORY] `<ADR-NNN>` (status: <status>) — not referenced by any implementation.md.
  Title: "<title>".
  Possibly stale, or applies implicitly; confirm intent. Remedies: archive, supersede, or `/to-implementation` to ground.
```

**Don't flag.** ADRs in status `proposed` / `draft` / `superseded` / `rejected`.

## (C) Unresolved foundational decision — severity by qualifier

**Definition.** Any `[ADR candidate (<qualifier>)]` tag remains in any `implementation.md`'s Open Items or `Implementation-Driven Design Changes` section. Severity is assigned **mechanically by the qualifier**, per the canonical taxonomy in [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) "Tagging convention".

**Severity matrix.**

| Qualifier | Severity | Rationale |
|---|---|---|
| `(foundational)` | `[BLOCKING]` | persistent schema / wire format / cross-process ABI — once written, change requires migration |
| `(cross-leaf)` | `[BLOCKING]` | multiple leaves coordinate on the decision — change cost is multiplicative |
| `(user-facing)` | `[BLOCKING]` | CLI / GUC / API / error-recovery semantics — deprecation has user cost |
| `(leaf-local)` | `[ADVISORY]` | implementation strategy contained in one leaf — implementer's call, no ADR required |
| `(uncertain)` | `[ADVISORY]` | borderline — surface for review, do not block |
| **no qualifier** (bare `[ADR candidate]`, pre-v5 docs) | `[BLOCKING]` | presumed foundational pending retrofit; also raises drift signal **(F) spec skew** |

**Why blocking when blocking.** Building on an unmade foundational / cross-leaf / user-facing choice is the most expensive class of rework — block here, not at code-review.

**Why advisory when advisory.** `(leaf-local)` and `(uncertain)` items are documented "implementer is free to choose" or "we couldn't decide if this matters" — neither should gate `/to-build`. Surfacing as advisory keeps them visible for human triage without inflating the BLOCKING count.

**Detection.** Grep all `implementation.md` files for `[ADR candidate`. For each match, extract the qualifier (substring inside the parentheses); look up severity in the matrix. Bare matches (no parentheses) get `[BLOCKING]` severity AND are independently noted under drift signal (F).

**Output format (per-item).**
```
- [BLOCKING] Leaf `<leaf>` has `[ADR candidate (<qualifier>)]` at `<implementation.md>:L<N>`:
  "<quoted item, ≤ 25 words>".
  Category (per ADR-TRIGGERS.md): <category>.
  → /grill-with-docs to write the ADR before /to-build.

- [ADVISORY] Leaf `<leaf>` has `[ADR candidate (leaf-local)]` at `<implementation.md>:L<N>`:
  "<quoted item, ≤ 25 words>".
  Internal implementation strategy — implementer's call; no ADR required, no /to-build block.

- [ADVISORY] Leaf `<leaf>` has `[ADR candidate (uncertain)]` at `<implementation.md>:L<N>`:
  "<quoted item, ≤ 25 words>".
  Borderline ADR-worthiness — surface for human triage.
```

**Output format (grouping).** When `[BLOCKING]` items > 5, group by qualifier and list top 3 per group with `(+ N more in source docs)` footer for the tail. `[ADVISORY]` items always group with a count + 1 representative example.

**Don't flag.** Resolved Open Items without the tag. Tags with `(leaf-local)` or `(uncertain)` qualifier are advisory, not findings to remove — they are emitted as `[ADVISORY]`, not omitted.

**Verdict contribution.** Only `[BLOCKING]` (C) entries count toward the verdict's "N blocking drift signals" tally. `[ADVISORY]` (C) entries are listed but do not change the verdict from `ready for /to-build` to `N blocking signals`.

## (D) Responsibility / grounding mismatch — `[BLOCKING]`

**Definition.** A leaf's `Files to Modify` paths sit outside the directory / module space implied by its parent's stated purpose.

**Why blocking.** Either the design tree's boundary description is wrong, or the leaf is grounded in the wrong place. Either way the AFK agent will work on the wrong subsystem.

**Detection.** Heuristic — for each leaf, compare top-level path components of `Files to Modify` against parent's purpose-line keywords and any module-path hints in the parent's `design.md` (e.g., "owns `src/auth/`"). Flag when (i) the parent names an explicit path prefix the leaf violates, OR (ii) the leaf modifies files under three or more distinct top-level dirs and no rationale is given.

**Output format.**
```
- [BLOCKING] Leaf `<leaf>` (parent `<parent>`, purpose: "<parent purpose, ≤ 12 words>")
  modifies files under `<unexpected path>` (e.g., `<file>:L<N>`).
  Either parent's boundary is stale, or leaf is grounded in the wrong subsystem.
  → /to-implementation re-grounding on `<leaf>`, or /decompose-design if parent is wrong.
```

**Don't flag.** When the parent explicitly lists cross-cutting paths in its own `design.md` (e.g., "this module's tests live under `tests/integration/`") — that's documented intent, not drift. Heuristic is conservative; false-negatives are preferable to false-positives.

## (E) DAG / design-tree mismatch — `[BLOCKING]`

**Definition.** An edge in `IMPLEMENTATION-DAG.md`'s build-time adjacency list contradicts the `Depends on` subsections of the involved leaves' `implementation.md` files. Symmetrically, a runtime pairing classified as a build-time edge (or vice versa).

**Why blocking.** The DAG is what `/to-build` reads for dep-gating. A wrong edge means leaves will be unblocked prematurely (and fail at link/test) or blocked indefinitely.

**Detection.** Parse `IMPLEMENTATION-DAG.md` topo order + adjacency. For each edge `A → B`: confirm `B` appears in `A`'s `### Build-time dependencies`. Cross-check: anything in `### Runtime pairings` must NOT appear as a DAG edge.

**Output format.**
```
- [BLOCKING] DAG edge `<A> → <B>` not backed by `<A>/implementation.md` Build-time deps.
  Source says: <verbatim section excerpt>.
  → /to-implementation to re-emit the DAG after fixing the `Depends on` split.
```

**Don't flag.** Order-only mismatches that don't contradict an edge — DAG topo order is a permitted linearization; multiple valid orders exist.

## (F) Spec skew — `[ADVISORY]`

**Definition.** An input doc's `spec-version` frontmatter is lower than the producing skill's current `spec-version`.

**Why advisory not blocking.** Older docs still encode real decisions; missing-from-newer-spec fields are usually additive. But running `/to-build` on a stale spec means the executor may look for sections that aren't there.

**Detection.** Read `spec-version` from each input's frontmatter. Compare with each producing skill's current version (read `SKILL.md` of `decompose-design` for `design.md`, `to-implementation` for `implementation.md` / `IMPLEMENTATION-DAG.md`).

**Output format.**
```
- [ADVISORY] `<path>` is at spec-version <N>; <producing-skill> is now at v<M>.
  Missing fields (compared to current spec): <list, if known>.
  → re-run /<producing-skill> to retrofit before /to-build.
```

**Don't flag.** When `spec-version` equals or exceeds the producing skill's version. If it exceeds — the skill stops earlier in Step 1, no REVIEW.md emitted.

## Severity assignment is mechanical, never re-graded

| Check | Severity | Notes |
|---|---|---|
| (A) Boundary leak | `[BLOCKING]` | every concrete sibling overlap |
| (B) Unapplied ADR | `[ADVISORY]` | always |
| (C) Unresolved foundational decision | **by tag qualifier** | `(foundational)` / `(cross-leaf)` / `(user-facing)` / bare → `[BLOCKING]`; `(leaf-local)` / `(uncertain)` → `[ADVISORY]`. See (C) section's severity matrix. |
| (D) Responsibility / grounding mismatch | `[BLOCKING]` | always |
| (E) DAG / design-tree mismatch | `[BLOCKING]` | always |
| (F) Spec skew | `[ADVISORY]` | always |

The skill does not subjectively promote, demote, or merge entries. (C) is the only check where severity is per-item-determined — and that determination follows the qualifier in the `[ADR candidate (<qualifier>)]` tag, which is itself mechanically picked by `/to-implementation`'s Convergence Check #8 decision tree. No skill in the pipeline subjectively grades severity; the qualifier choice is the single locus of judgment, made once at production time.

If a finding fits two checks (rare), emit it under both — the duplication is cheap and the cross-listing is informative.
