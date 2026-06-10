# Drift Protocol

The failure mode this protocol prevents is "make it work anyway." A wrong-but-plausible workaround is worse than an honest STOP — it ships under a fake green checkmark and accumulates landmines for future readers and agents.

## Drift categories

### 1. Fingerprint drift

The cited `file:line @ symbol` doesn't match. Apply the drift severity matrix in [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md):

| Severity | Found | Action |
|---|---|---|
| **none** | symbol at cited line | proceed |
| **soft** | symbol within ±20 lines | auto-update anchor in `implementation.md` + log under `#### Drifts encountered` |
| **moderate** | symbol > ±20 lines but same file | STOP, surface to user, decide update vs escalate |
| **hard** | symbol not in cited file (or anywhere) | STOP, escalate to `/to-implementation` for re-grounding |

**Never improvise a new anchor.** Symbol is the identity per ANCHOR.md — when symbol is gone, the anchor's contract is broken and the design's assumption about that hook may also be wrong.

### 2. Prior-art drift

A referenced prior-art file doesn't exist, or the pattern doesn't actually match what the leaf needs to do.

**Action:**
- STOP. Don't implement against a missing or misleading model.
- Flip leaf `Status: partial`; populate `Blocked on` with the specific prior-art issue.
- Recommend the user re-run `/to-implementation` to find better prior art (or admit "no close prior art" honestly).

### 3. Boundary drift

Skeleton signatures from `## Files to Create` can't be implemented within the leaf's stated boundary — implementation needs to call something the leaf claimed not to depend on, or sibling overlap surfaces.

**Action:**
- STOP. Boundary problems are design problems.
- Escalate to `/decompose-design`. The leaf may need re-decomposition; its parent's boundary may need adjustment.

### 4. Architectural drift

Implementation reveals the leaf is a shallow wrapper, or surrounding code is so tightly coupled that the leaf can't be cleanly inserted.

**Action:**
- STOP. Don't bury the discovery in a workaround.
- Escalate to `/improve-codebase-architecture` for a deepening pass on the affected area.
- If the deepening is small and in scope, do it as part of this leaf and document under `## Implementation-Driven Design Changes`. If larger → defer; mark leaf `blocked`.

### 5. Test infeasibility

An acceptance criterion can't be unit-tested in the available harness (needs e2e, hardware, multi-process orchestration, FDB write counter, etc.).

**Action:**
- Don't write a fake test that asserts `true == true`.
- Mark the criterion `[ ]` in acceptance walk with a "test infeasible in unit harness; needs <what>" note.
- If ≥ 2 criteria are infeasible → flip leaf to `partial`; call out which require integration-env follow-up.

### 6. Build-context drift

The `## Build context` block in `IMPLEMENTATION-DAG.md` is missing, has blank fields, or contradicts what `/to-build` observes in the working copy. Sub-cases:

| Sub-case | Found | Action |
|---|---|---|
| **6a. Block missing / blank fields** | no `## Build context`, or one of repo/branch/build/deploy is blank | STOP at pre-flight. Print which fields are missing. Tell user to run `/to-implementation` (or hand-edit) before retrying. |
| **6b. Wrong repo** | `git rev-parse --show-toplevel` is not the cited target repo / local path | STOP. Never `cd` or `git clone` automatically — the user may have invoked `/to-build` from the wrong working copy. |
| **6c. Wrong branch** | current branch is not the cited trunk and doesn't match the cited feature-branch convention | STOP. Suggest the expected checkout; never auto-switch — uncommitted work may be on the current branch. |
| **6d. Env contradiction** | A `Build / Test / Run` command in `implementation.md` requires a different toolchain than the DAG `Build env` says is available (e.g., Docker required vs host-only env, wrong language runtime version) | STOP. The leaf and the tree-level context disagree; either the leaf needs an explicit `# overrides DAG Build context: ...` note, or the DAG block is stale. Surface to user to reconcile. |

**Why STOP, not auto-fix**: silently `git checkout`-ing or cloning could lose uncommitted work, run code against the wrong dependencies, or push to the wrong remote. Build-context drift is a *which universe are we in* question — the agent never decides this on its own.

### 7. Documented-decision drift (wire / e2e-smoke)

Fires when executing a **wire item** or debugging an **e2e / wire smoke** failure — the activities that have no per-leaf fingerprint to catch improvisation, so without this category they are pure free-hand. The **wire contract** (`docs/design/WIRE-CONTRACTS.md`, produced by `/to-implementation` wire mode) is the grounding input: its `### Behavior ownership` table and `### DO-NOT` list are the mechanical drift inputs, the way `file:line @ symbol` anchors are for a leaf. No contract for the wire item under work → that's a missing-grounding STOP (recommend `/to-implementation --wire` first), not a license to improvise.

| Sub-case | Found | Action |
|---|---|---|
| **7a. Ownership drift** | the edit adds a SECOND owner for a behavior the contract assigns to one module/seam (or the edit lands in a module other than the documented owner) | STOP. Fix at the **documented seam**, not at the point of pain. If the documented seam itself is wrong → escalate to `/pivot-design` — that's a design reversal, not a local fix. |
| **7b. Reverted-approach revival** | the edit re-introduces an approach a cited ADR records as tried-and-reverted / superseded — matches a `### DO-NOT [auto: reverted-ADR]` entry, OR a fresh grep of cited ADRs hits `reverted` / `superseded` / `rolled back` / `回退` near the approach | STOP. The ADR is authoritative; a reverted dead-end stays reverted. Surface the ADR + its revert rationale; do not re-litigate it inline. |

**Symptom-vs-seam pre-check (mandatory before editing product code to make a failing smoke pass)**: confirm the smoke's orchestration order matches the contract's `### Orchestration order`. A smoke that runs steps out of documented order is a **harness bug** — fix the script; do NOT edit product code to compensate for a mis-ordered test.

> **Worked example — 2026-06-10 restore-filter drift.** A cleanup-before-restore e2e script (reversed vs the documented `mirror-create restore → catalog init` order) made "restore needs a per-cluster classid filter" look true. An agent added `isPerClusterObjectKey` in the Go restore loop — which (i) put per-cluster cleanup in catalog-Go when the design assigns it to dbaas-Python `mirror_cleanup` post-restore (**7a**), and (ii) revived the `bundle-filter` approach ADR-0017 D1 records as reverted after a tombstone panic (**7b**). All three checks would have caught it: symptom-vs-seam (the script was reversed), 7a (wrong owner module), 7b (reverted approach). The real fix was the script order, not product code.

**Why STOP**: live debug output (a `RESTORE_DEBUG` print, a red assertion) is always more salient in the moment than a static ADR. Without 7a/7b the agent fixes where it's standing instead of where the design put the seam — fix-at-point-of-pain beats fix-at-documented-seam — and a reverted dead-end gets walked a second time. See memory `feedback_no_reverted_artifacts`.

## Forbidden moves

- Silently update an anchor without recording in Execution Log
- Modify a test to make it pass when the implementation has a real bug
- Add `// TODO: this is wrong` and ship as `done`
- Skip an acceptance criterion as "not really needed"
- Invent prior art that doesn't exist to make the implementation feel grounded
- Pretend `(needs human confirm)` commands worked when they weren't actually run
- Auto-`git checkout` / `git clone` / `cd` to make a build-context mismatch go away (category 6) — always surface and stop instead
- Backfill the `## Build context` block in `IMPLEMENTATION-DAG.md` from guesses or `git remote -v` output without the user confirming each field — missing block means STOP, not auto-populate
- Edit product code to make a failing wire/e2e smoke pass without first running the category-7 symptom-vs-seam pre-check — a mis-ordered harness is a test bug, and fixing it at the product-code point-of-pain re-implements behavior the design owns elsewhere (category 7a) or revives a reverted approach (category 7b)

Each of these is a future-debt landmine. Honesty + STOP is always cheaper than discovery later.
