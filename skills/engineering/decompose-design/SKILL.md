---
name: decompose-design
description: Recursively decompose a feature into a hierarchical, ready-for-work design-doc tree under `docs/design/`. Self-grills each module against a fixed question list, pauses at a per-module user checkpoint, and stops when leaves are small enough to feed `/to-implementation`. Use when user wants to decompose a feature into a design tree, prepare a large feature for downstream pipeline skills, mentions "design tree", "decompose design", "hierarchical design doc", or invokes `/decompose-design`.
spec-version: 1
spec-history:
  v1: 'initial release; pipeline-shared/ refactor (anchor format + spec-version frontmatter conventions)'
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) for `file:line @ symbol` citations. [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) for frontmatter + drift detection. [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) for ADR-worthiness review.

# Decompose Design

Produce a hierarchical design-doc tree by recursive top-down decomposition. Each module is self-grilled by the LLM, then approved at a user checkpoint before recursion continues. Leaves hand off to `/to-implementation`.

## Resume detection

On invocation, look for `docs/design/`:

- **Absent** → fresh decomposition. Ask the user for the root feature name and one-sentence purpose. Create `docs/design/<root-slug>/design.md` and begin self-grill on the root.
- **Present** → walk the tree breadth-first; a module is a **work item** if ANY:
  1. Its `design.md` has unchecked Convergence Check boxes.
  2. Its `## Open Questions` is non-empty.
  3. **Spec drift**: doc's `spec-version` frontmatter < this skill's `spec-version`. Augment per SPEC-VERSION.md.
  4. A child was approved at checkpoint but hasn't been started yet.

Resume = first work-item module in BFS order. Tree fully converged → emit leaf list (Step 5) and stop. Never ask the user where to resume — filesystem is authoritative.

### Augment, don't rewrite

When a module is a work item because of cases 1-3 (the doc already exists), augment the existing `design.md` instead of regenerating:

- Preserve existing decisions, child-module proposals, Open Questions, and prior grounding.
- Add only what the current spec requires (new frontmatter fields, new checklist items, new sections).
- Record a retrofit-pass line at the top of `## Code Touched`: `- **Retrofit pass (date, spec vN→vM)**: ...`.

## Brownfield pre-step: codebase survey

On a fresh decomposition where source code exists (`src/`, `app/`, `packages/`, etc.), produce `docs/design/CODEBASE-SURVEY.md` (≤ 100 lines) **before** the root self-grill:

- Major modules and roles, in `CONTEXT.md` / `CONTEXT-MAP.md` vocabulary if present.
- Architectural seams the new feature plugs into vs preserves unchanged.
- Constraints visible only in code: data shapes, framework choices, perf-sensitive paths, existing ADRs.
- Short "where the new feature will live" hypothesis.

Skip on greenfield or when resuming an existing tree. Subsequent self-grills must consult this file for interface / dependency questions.

## Process per module

### 1. Self-grill

Walk the nine questions in [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md), filling the structure in [LEVEL-DOC-TEMPLATE.md](./LEVEL-DOC-TEMPLATE.md). Code citations use `file:line @ symbol` per ANCHOR.md. Unknown answers go to `## Open Questions` — **never guess**.

When a domain term is resolved, update `CONTEXT.md` inline using [grill-with-docs/CONTEXT-FORMAT.md](../grill-with-docs/CONTEXT-FORMAT.md). Lazy-create the file on first term.

### 2. Convergence check

Fill [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) at the end of `design.md`. One unchecked box → loop back to step 1.

### 3. Checkpoint with user

Render the `design.md` inline and present:

1. The filled doc + ticked checklist.
2. Proposed child modules numbered.
3. `## Open Questions` called out separately.

Offer five options:

- (a) **Approve** — enqueue children at depth+1.
- (b) **Adjust boundary / purpose** — re-run self-grill.
- (c) **Merge children N and M** — re-run sibling-overlap check.
- (d) **Split child N further** — schedule for deeper recursion.
- (e) **Mark child N as leaf** — skip recursion; record on leaf list.

User may answer Open Questions inline; fold answers in before continuing.

**ADR offering**: if any decision in this module qualifies as ADR-worthy per [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (persistent schema / external identifier / user-facing surface / cross-language ABI / novel infrastructure), offer to write the ADR via `/grill-with-docs` before approving. Catching it here means `/to-implementation` won't have to re-surface it later.

### 4. Recurse breadth-first

FIFO work queue keyed by depth. On approval, push approved children at depth+1. Every sibling at the same depth gets its own self-grill + checkpoint before any goes deeper — catches sibling-overlap and vocabulary drift early.

A module becomes a **leaf** when ANY: convergence passes AND ≤ 1 candidate children; purpose is implementable as a single vertical slice; user picks option (e). Leaves have no `children/` subdirectory on disk — absence is the marker.

### 5. Hand off when tree complete

When the queue is empty and every `design.md` has a fully ticked convergence check, emit a final summary of leaf paths in BFS order. Recommend the user invoke `/to-implementation` next. This skill does NOT auto-invoke downstream.

## File layout

```
docs/design/
└── <root-module>/
    ├── design.md
    └── children/              ← only when first child is written
        ├── <child-a>/
        │   ├── design.md
        │   └── children/...
        └── <child-b>/
            └── design.md      ← leaf (no children/)
```

`design.md` (not `README.md`) — GitHub auto-renders the latter and would conflate the design with directory documentation. Lazy-create every directory.

The 150-line cap per `design.md` is the primary defense against implementation detail leaking into a higher level. When a doc threatens the cap, extract a child rather than expanding the doc itself.
