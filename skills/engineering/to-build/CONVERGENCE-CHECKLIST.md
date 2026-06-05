# Convergence Checklist — to-build

A leaf is marked `done` in `IMPLEMENTATION-DAG.md`'s `## Leaf Status` **only when ALL boxes tick**. One unchecked → `partial` (some progress, leaf re-enters queue) or `blocked` (escalation triggered, needs upstream action).

## The checks

### 1. Pre-flight gates passed
**Pass:** Hard deps each `done` OR `partial` with the symbol-level satisfaction check passed and recorded in the Run block; fingerprint check ran on every `Files to Modify` entry and either matched or was updated per [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md); `## Build context` anchored (see check 11).
**Fail:** A hard dep missing or `blocked`, OR a `partial` dep proceeded without the recorded symbol-level check, OR fingerprints not checked, OR build-context anchor not verified.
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

### 7. Blocking ADR candidates resolved
**Pass:** No `[ADR candidate (foundational)]` / `(cross-leaf)` / `(user-facing)` / bare `[ADR candidate]` tags remain in `## Open Items` — each has been written as an ADR (via `/grill-with-docs`) or explicitly downgraded to `(leaf-local)` / `(uncertain)` with named-alternatives rationale per [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) "hand-wave failure mode". `(leaf-local)` and `(uncertain)` tags are advisory and allowed to remain. AND no ADR cited by this leaf (`design.md` or `implementation.md`) carries `Status: proposed` with a non-empty `## Pending premises` block — the pre-flight pending-premise ADR gate verified this.
**Fail:** Untouched blocking-qualifier tags (`(foundational)` / `(cross-leaf)` / `(user-facing)` / bare) shipped as `done`, OR leaf shipped `done` while citing a pending-premise `proposed` ADR — an unverified foundation (the skip-`/to-implementation` bypass).
**Fix:** Decide per candidate — write ADR, OR formally downgrade with named alternatives, OR (rare) re-classify. Don't ship hidden architectural decisions. For pending-premise ADRs: route to `/to-implementation` to verify the premises and flip the ADR — never flip inline here.

### 8. Tag promotions / corrections applied
**Pass:** Each `(assumption)` / `(needs human confirm)` command that actually ran has a tag promotion (or correction) note in the Execution Log, AND each successful one had its body tag promoted in place to `(verified — <date> Run)` per SKILL.md "Promote verified command tags".
**Fail:** Stale tags left silently, OR a successfully-run command's body tag still reads `(needs human confirm)` (forces re-confirmation on every subsequent run — the umbrella2 18-command tax).
**Fix:** Add notes in Execution Log + apply the in-place promotion. Failures never demote `(verified)` in place — log and surface.

### 9. Security review when triggered
**Pass:** If `## Files to Modify` or `## Code Touched` includes auth / crypto / RBAC / cross-cluster comm paths, `/security-review` was invoked and its result logged under `#### Escalations`.
**Fail:** Security-sensitive leaf shipped without review.
**Fix:** Run `/security-review`; record outcome.

(Skip when no security-sensitive paths involved.)

### 10. IMPLEMENTATION-DAG.md updated
**Pass:** `## Leaf Status` reflects new status (`done` / `partial` / `blocked`) with timestamp.
**Fail:** DAG not updated.
**Fix:** Update the DAG; echo next ready leaf for `/loop` or user.

### 11. Build context anchored
**Pass:** `## Build context` block in `IMPLEMENTATION-DAG.md` was read in pre-flight; every field (Target repo, Target branch, Build env, Build method, Deploy env, Deploy method) is concrete or explicitly `N/A — <reason>`; the working copy matches the cited repo + branch; the Execution Log records `repo@branch, build=…, deploy=…` for this run.
**Fail:** Block missing / blank fields / repo or branch mismatch / Execution Log missing the build-context line.
**Fix:** Stop. Route via [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md) category 6 — user fixes `IMPLEMENTATION-DAG.md` (typically via `/to-implementation`) or checks out the right repo/branch. Don't auto-fill or auto-switch.

## Allowed status combinations

| Status | When |
|---|---|
| `done` | All 11 checks pass (or #9 skipped honestly) |
| `partial` | Checks 1, 3, 5, 6, 10, 11 pass; some `[!]` / `[ ]` in acceptance with reasons |
| `partial (unit-ceiling)` | Checks 1, 3, 5, 6, 8, 10, 11 pass; **zero `[!]`**; every `[ ]` reason is environment-gated (e2e harness / live FDB / deploy env). Unit-layer ceiling reached — `/loop` auto-continues to the next ready leaf without user confirmation |
| `blocked` | A drift escalation triggered (categories 2, 3, 4, 6 in DRIFT-PROTOCOL) — leaf waits on upstream skill action |
