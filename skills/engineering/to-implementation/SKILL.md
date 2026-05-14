---
name: to-implementation
description: Take a `/decompose-design` output (or any leaf `design.md`) and produce a sibling `implementation.md` per leaf — code-grounded file anchors, prior art with `file:line`, tagged build/test/run commands, binary acceptance criteria, and inter-leaf dependency order — so an AFK Claude Code agent can pick up a leaf and start implementing without re-doing codebase archaeology. Use when user wants to prepare design-tree leaves for implementation, hand a design off to Claude Code or `/to-issues`, mentions "implementation docs", "ready for Claude Code", "ground the design", or invokes `/to-implementation`.
spec-version: 4
spec-history:
  v1: initial release
  v2: '@ symbol fingerprints + Convergence Check #8 ADR review + Implementation-Driven Design Changes section'
  v3: 'Depends on split into Build-time / Runtime; cross-language litmus test'
  v4: 'ADR trigger categories + foundational type ownership rules; pipeline-shared/ refactor'
---

Shared protocols: [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format + drift severity), [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (5 default-ADR-worthy categories), [../pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter version + augment protocol).

# To Implementation

Take leaf `design.md` files and produce sibling `implementation.md` files that AFK Claude Code can directly act on. **Every anchor grounded in real code** by mandatory grep + read (see [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md)).

## When to start vs resume

On invocation, walk `docs/design/` breadth-first:

- A **leaf** = a `design.md` whose directory has no `children/` subdirectory.
- A leaf is a **work item** if ANY of:
  1. `implementation.md` is missing.
  2. Its `## Convergence Check` has unticked boxes.
  3. Its `## Status` is `partial`.
  4. **Spec drift**: its `## Convergence Check` items don't match the current [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) set (item count or wording diverged because the skill spec evolved). The leaf was produced under an older spec and needs retrofit.

Resume = the first work-item leaf in breadth-first order. If no leaves left → print the dependency DAG (Step 5) and stop. Never ask the user where to resume — filesystem is authoritative.

If invoked with an explicit leaf path argument, process only that leaf (bypass the work-item filter).

### Augment, don't rewrite

When a leaf is a work item because of cases 2-4 (the doc already exists), **augment** the existing `implementation.md` rather than regenerating from scratch:

- Preserve existing decisions, prior-art notes, Open Items, and acceptance criteria already there.
- Add only what the current spec requires (e.g., `@ symbol` fingerprints if missing, new checklist items like ADR-candidate review).
- Re-verify, don't re-invent: if `Files to Modify` cites `foo.c:126`, re-Read that line and confirm — but don't replace the entry just to "refresh."
- Document the retrofit at the top of the Code Grounding Log: "Retrofit pass: adding fingerprints per spec v2."

## Process per leaf

### 1. Read context

Read, in order: this leaf's `design.md`, its parent `design.md`, `docs/design/CODEBASE-SURVEY.md`, `CONTEXT.md` if present. Note any `(new)` / `(assumption)` markers from the design — these get extra grounding attention.

### 2. Per-leaf code grounding (mandatory)

Drive directly from each named entity in the design:

- For each `→ <file:line>` citation → re-Read and confirm the symbol still exists at that line.
- For each `(new)` → grep for similar existing modules to find prior art.
- For each function / RPC / type mentioned → grep for both definition and ≥ 1 caller.
- For new code locations → find the exact `file:line` insertion point (new hook, new handler register site, new GUC line).

Record findings in `## Code Grounding Log` at the top of `implementation.md`. Minimum: ≥ 3 greps, ≥ 3 file reads, ≥ 1 prior-art match. See [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md) for the full protocol.

If grounding cannot complete (insertion point truly unknown after honest search), do NOT guess — switch *Status* to `partial`, list the gap under `Blocked on`. The convergence check (#8) explicitly allows this.

### 3. Fill the IMPL-DOC template

Use [IMPL-DOC-TEMPLATE.md](./IMPL-DOC-TEMPLATE.md). Required sections in order: Status, (Blocked on if partial), Code Grounding Log, Files to Modify, Files to Create, Prior Art, Build / Test / Run, Acceptance Criteria, Depends on.

Strict rules:
- Every `Files to Modify` entry has a verified `file:line`.
- Every `Files to Create` has 1-3 skeleton signatures (not bodies) plus ≥ 1 prior-art reference.
- Every Build/Test/Run line tagged `(verified)` / `(assumption)` / `(needs human confirm)`.
- Every Acceptance Criterion is atomic (one binary check, no compound).
- `Depends on` splits into `### Build-time dependencies` (won't-link-without-it) and `### Runtime pairings` (system coupling, not a build edge). Mixing them creates false DAG cycles.

### 4. Run the convergence checklist

Fill [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) at the end of the doc. One unchecked box blocks the checkpoint — loop back to step 2 or flip *Status* to `partial`.

### 5. Checkpoint with user

Render the `implementation.md` inline and offer five options:

- (a) **Approve** → move to next leaf in breadth-first order.
- (b) **Adjust anchors** → specific `file:line` was wrong / wants different prior art → re-ground that section.
- (c) **Add / remove acceptance criterion** → fold in and re-check #6.
- (d) **Flag needs-design-update** → implementation prep revealed the design itself is wrong (boundary unimplementable, dependency misidentified); leaf goes back to `/decompose-design` and this skill stops on it.
- (e) **Accept as `partial`** → record the leaf with blockers; it gets flagged in the final DAG.

### 6. Emit `IMPLEMENTATION-DAG.md` (after all leaves done)

When the work-item queue is empty, **write** `docs/design/IMPLEMENTATION-DAG.md` with four sections:

- **Topological order** — ordered list of leaves in dependency order (blocker-first; ready for `/to-issues` to publish in this order).
- **DAG** — adjacency list + Mermaid block (both, copy-pasteable).
- **Partial leaves** — each `Status: partial` leaf with its `Blocked on` summary; called out separately so the orchestrator knows they're not yet handoffable.
- **Cycles** — explicit `None.` if clean; otherwise list each cycle. A cycle is always a sibling-overlap problem in the design — refer back to `/decompose-design`.

Use the format in [DAG-FORMAT.md](./DAG-FORMAT.md). Edges come **only** from each leaf's `### Build-time dependencies` subsection — **not** `### Runtime pairings`, which are system-level couplings, not build edges. No inference beyond what implementation.md states. Cycles must be surfaced explicitly, never silently broken. A cycle in build-time deps after the split is almost always a design problem (or a mis-classified runtime pairing leaking back into the build subsection) — escalate via `/decompose-design`.

After writing the file, echo the topological order inline so the user sees it without opening the file. The user invokes `/to-issues` next (which can read this file directly), or hands `implementation.md` files to AFK Claude Code. This skill does **not** auto-invoke `/to-issues`.

## File layout on disk

`implementation.md` lives as a sibling to `design.md`, same directory:

```
docs/design/<root>/children/<x>/
├── design.md
└── implementation.md      ← produced by this skill (leaves only)
```

Non-leaf modules (those with a `children/` subdirectory) **never** get an `implementation.md`. Decompose-design is responsible for further breakdown.

## Greenfield projects

If no source code exists (the project is greenfield), this skill is mostly out of scope — there's nothing to ground against. Run it anyway to produce skeletons for `Files to Create` + `Build / Test / Run` + `Acceptance Criteria`; mark every `Files to Modify` entry as `N/A — greenfield` and skip the prior-art check (#4) with `(no codebase yet)`.
