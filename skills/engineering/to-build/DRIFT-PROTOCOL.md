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

## Forbidden moves

- Silently update an anchor without recording in Execution Log
- Modify a test to make it pass when the implementation has a real bug
- Add `// TODO: this is wrong` and ship as `done`
- Skip an acceptance criterion as "not really needed"
- Invent prior art that doesn't exist to make the implementation feel grounded
- Pretend `(needs human confirm)` commands worked when they weren't actually run

Each of these is a future-debt landmine. Honesty + STOP is always cheaper than discovery later.
