# Convergence Checklist — to-build

A leaf is marked `done` in `IMPLEMENTATION-DAG.md`'s `## Leaf Status` **only when ALL boxes tick**. One unchecked → `partial` (some progress, leaf re-enters queue) or `blocked` (escalation triggered, needs upstream action).

## The checks

### 1. Pre-flight gates passed
**Pass:** Hard deps all `done`; fingerprint check ran on every `Files to Modify` entry and either matched or was updated per [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md).
**Fail:** A hard dep missing OR fingerprints not checked.
**Fix:** Resolve prereqs OR re-run pre-flight properly.

### 2. Tests run via TDD (delegated)
**Pass:** Each Acceptance Criterion has a test executed in red phase (failed before code) and green phase (passes after code). Test framework chosen matches project convention.
**Fail:** Code written without tests, tests written but not run, or "vibe coding" without `/tdd`'s discipline.
**Fix:** Restart implementation via `/tdd` red-green-refactor.

### 3. Acceptance walk complete
**Pass:** Every criterion has `[x]`, `[!]`, or `[ ]` with reason; no missing entries.
**Fail:** Some criteria left unwalked.
**Fix:** Walk all criteria explicitly. Subjective "looks fine" never qualifies as `[x]`.

### 4. All criteria `[x]` if status `done`
**Pass:** Every criterion `[x]` for `done`. For `partial`, at least one `[!]` or `[ ]` is allowed and reason recorded.
**Fail:** Claiming `done` with `[!]` or `[ ]` items.
**Fix:** Fix the items or flip status to `partial`.

### 5. Drifts handled, not buried
**Pass:** Every drift logged under `#### Drifts encountered` with action taken (anchor updated / escalated / status flipped).
**Fail:** Silent anchor update OR drift discovered and ignored OR test modified to mask a real bug.
**Fix:** [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md). Even tiny drifts get a log entry.

### 6. Execution Log written
**Pass:** `## Execution Log` appended to `implementation.md` with all required subsections per [EXECUTION-LOG-FORMAT.md](./EXECUTION-LOG-FORMAT.md).
**Fail:** Log missing or incomplete.
**Fix:** Write the log.

### 7. ADR candidates resolved
**Pass:** No `[ADR candidate]` tags remain in `## Open Items` — each has been written as an ADR (via `/grill-with-docs`) or explicitly downgraded with rationale in the Execution Log.
**Fail:** Untouched `[ADR candidate]` tags shipped as `done`.
**Fix:** Decide per candidate. Don't ship hidden architectural decisions.

### 8. Tag promotions / corrections suggested
**Pass:** Each `(assumption)` / `(needs human confirm)` command that actually ran has a tag promotion (or correction) note in the Execution Log.
**Fail:** Stale tags left silently.
**Fix:** Add notes in Execution Log. Actual `implementation.md` body tag updates may come from a future `/to-implementation` pass or manual edit.

### 9. Security review when triggered
**Pass:** If `## Files to Modify` or `## Code Touched` includes auth / crypto / RBAC / cross-cluster comm paths, `/security-review` was invoked and its result logged under `#### Escalations`.
**Fail:** Security-sensitive leaf shipped without review.
**Fix:** Run `/security-review`; record outcome.

(Skip when no security-sensitive paths involved.)

### 10. IMPLEMENTATION-DAG.md updated
**Pass:** `## Leaf Status` reflects new status (`done` / `partial` / `blocked`) with timestamp.
**Fail:** DAG not updated.
**Fix:** Update the DAG; echo next ready leaf for `/loop` or user.

## Allowed status combinations

| Status | When |
|---|---|
| `done` | All 10 checks pass (or #9 skipped honestly) |
| `partial` | Checks 1, 3, 5, 6, 10 pass; some `[!]` / `[ ]` in acceptance with reasons |
| `blocked` | A drift escalation triggered (categories 2, 3, 4 in DRIFT-PROTOCOL) — leaf waits on upstream skill action |
