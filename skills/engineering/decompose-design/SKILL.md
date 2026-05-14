---
name: decompose-design
description: Recursively decompose a feature into a hierarchical, ready-for-work design-doc tree under `docs/design/`. Self-grills each module against a fixed question list, pauses at a per-module user checkpoint, and stops when leaves are small enough to feed `/to-issues`. Use when user wants to decompose a feature into a design tree, prepare a large feature for `/to-issues`, mentions "design tree", "decompose design", "hierarchical design doc", or invokes `/decompose-design`.
spec-version: 1
spec-history:
  v1: 'initial release; pipeline-shared/ refactor (anchor format + spec-version frontmatter conventions)'
---

Shared protocols: [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md) for any `file:line @ symbol` code citation in design.md / CODEBASE-SURVEY.md. [../pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) for frontmatter conventions. [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) when reviewing module Open Questions for ADR-worthiness.

# Decompose Design

Produce a hierarchical design-doc tree by recursive top-down decomposition. Each module is self-grilled by the LLM, then approved at a user checkpoint before recursion continues. Leaves hand off to `/to-issues`.

## When to start vs. resume

On invocation, look for `docs/design/`:

- **Absent** — fresh decomposition. Ask the user for the root feature name and one-sentence purpose, then create `docs/design/<root-slug>/design.md` and begin the self-grill on the root.
- **Present** — walk the tree breadth-first; find the first `design.md` whose *Convergence Check* has unchecked boxes OR whose *Open Questions* is non-empty. Resume there. If everything is converged, look for parents whose approved children haven't been started yet. If the tree is fully done, print the leaf list (Step 6) and stop.

Never ask the user where to resume — the filesystem is authoritative.

## Process

### 0. Survey the codebase (brownfield only, once per session)

On a fresh decomposition where source code already exists (`src/`, `app/`, `packages/`, or similar), produce `docs/design/CODEBASE-SURVEY.md` (≤ 100 lines) **before** starting the root self-grill:

- Major modules and their roles, using `CONTEXT.md` / `CONTEXT-MAP.md` vocabulary if present.
- Architectural seams the new feature will plug into vs the parts it leaves alone.
- Constraints visible only in code: data shapes, framework choices, perf-sensitive paths, existing ADRs.
- A short "where the new feature will live" hypothesis.

Skip when the project is greenfield (no source code) or when resuming an existing tree (the survey already exists). Subsequent self-grills MUST consult this file when answering interface and dependency questions.

### 1. Self-grill the current module

Walk the nine questions in [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md), answering each in the draft `design.md` using the template in [LEVEL-DOC-TEMPLATE.md](./LEVEL-DOC-TEMPLATE.md). Answer sources, in order: parent design doc → `CONTEXT.md` + `docs/adr/` → codebase → conversation → HITL (append to *Open Questions*, never guess).

When a domain term is resolved, update `CONTEXT.md` inline using the format in [../grill-with-docs/CONTEXT-FORMAT.md](../grill-with-docs/CONTEXT-FORMAT.md). Lazy-create the file on first term.

### 2. Run the convergence checklist

Fill in the checklist in [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) as the final section of the module's `design.md`. **One unchecked box → loop back to step 1.** Do not surface the module to the user with failing checks.

### 3. Present the checkpoint

Render and show the user:

1. The filled-in `design.md` (rendered inline, not just a path).
2. The convergence checklist with check marks.
3. Proposed child modules as a numbered list.
4. *Open Questions* called out separately.

Then offer five options:

- **(a) Approve** — enqueue children at depth+1, move on.
- **(b) Adjust boundary / purpose** — re-run the self-grill.
- **(c) Merge children N and M** — re-run sibling-overlap check.
- **(d) Split child N further** — schedule it for recursion (effectively recurses one extra level on N).
- **(e) Mark child N as leaf** — skip recursion for N; add it to the leaf list.

The user may also answer *Open Questions* inline; fold answers into the doc before continuing.

### 4. Offer ADRs sparingly

If a load-bearing trade-off was decided during the self-grill, offer an ADR using [../grill-with-docs/ADR-FORMAT.md](../grill-with-docs/ADR-FORMAT.md). All three must be true: hard to reverse, surprising without context, real alternatives existed. If any one is missing, skip.

### 5. Recurse breadth-first

Maintain a FIFO **work queue** keyed by depth. On approval, push approved children at depth+1 onto the queue. Process the queue in order: every sibling at the same depth gets its own self-grill + checkpoint before any of them goes deeper. This catches sibling-overlap and vocabulary drift early.

A module is a **leaf** when ANY holds (recommend at checkpoint, user confirms):

- Convergence checklist passes AND candidate children are 0 or 1.
- Purpose is implementable as a single vertical slice.
- User picked option (e).

Leaves have no `children/` subdirectory on disk — the absence is the leaf marker.

### 6. Hand off to `/to-issues`

When the queue is empty and every `design.md` has a fully ticked convergence check, emit a final summary listing all leaf design docs in breadth-first order with their paths. Tell the user to invoke `/to-issues` with that list — **do not auto-invoke it**.

## File layout on disk

```
docs/design/
└── <root-module>/
    ├── design.md
    └── children/              ← only when first child is written
        ├── <child-a>/
        │   ├── design.md
        │   └── children/...
        └── <child-b>/
            └── design.md      ← leaf
```

`design.md`, not `README.md` — GitHub auto-renders the latter and would conflate the design with directory documentation. Lazy-create every directory.

## Size discipline

The 150-line cap on each `design.md` is the primary defense against implementation detail leaking into the wrong level. When a doc threatens the cap, extract a child rather than expanding the doc. The *Boundary & Interface* section is "what callers see," never "how it works".
