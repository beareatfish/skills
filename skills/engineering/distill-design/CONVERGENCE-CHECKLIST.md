# Convergence Checklist — distill-design

CHARTER.md is written, tree is archived, and hand-off happens only when ALL boxes tick. One unchecked box blocks — loop to the indicated step.

## The checks

### 1. User confirmed cruft is real
**Pass:** Step 0 reported cruft indicator counts to user; user explicitly answered "proceed". Reason captured in CHARTER frontmatter or skill log.
**Fail:** User said "cancel" or didn't respond; OR indicator counts are all zero and user proceeded anyway (suspicious — distill is heavy machinery).
**Fix:** Halt the skill. If cruft is genuinely low, recommend `/decompose-design` from scratch (no charter needed) or `/pivot-design` (if one decision is wrong) or just inline edits.

### 2. Iteration counter correct
**Pass:** `iteration` field in CHARTER frontmatter = `count(docs/archive/design/<root>-*) + 1`. For iteration 1, the archive count is 0 → iteration = 1 (only legitimate when starting greenfield with no prior tree).
**Fail:** Off-by-one (counting current tree as already archived), OR user manually set a wrong value.
**Fix:** Re-count archive directories under `docs/archive/design/`. The count is from the filesystem, not user input.

### 3. All input artifacts captured in `based-on` with git SHAs
**Pass:** CHARTER frontmatter `based-on` lists every file Step 1 read, each with a `@<git-SHA-short>`. Future readers can `git show <SHA>:<path>` to reconstruct.
**Fail:** Missing entries, or paths without SHAs.
**Fix:** Re-walk Step 1's read list; for each file, `git rev-parse HEAD:<path>` (or `git log -1 --format=%h -- <path>` for last-modifying commit); add to frontmatter.

### 4. ADR classification user-reviewed (4 tiers)
**Pass:** Step 2 produced Sticky / Reviewable / Deprecate / User-flagged-for-reopen lists; user confirmed at checkpoint (either accepted as-is or moved entries between tiers). Every non-`Superseded` ADR appears in exactly one tier. CHARTER body has all 4 sections populated (or shows empty section explicitly — "no entries this iteration"). For every Deprecate-tier ADR, distill auto-edited its `## Status` line to add `Deprecated — <date>, reason: <user's one-liner>` AND the reason is non-empty and substantive (not "n/a" or "unused").
**Fail:** Some ADR not classified, OR LLM classification was emitted without user checkpoint, OR a Deprecate-tier ADR's Status line was not updated, OR the Deprecate reason is empty/placeholder.
**Fix:** Re-run Step 2 with user prompt. For Deprecate-tier, require user to state the "what replaces this" answer (must be "nothing" per the decision aid — if "a new ADR", that's `/pivot-design` and the user should switch tools).

### 4a. Deprecate count sanity-check
**Pass:** Deprecate-tier count ≤ 3 OR Lessons section includes a meta-observation "previous iteration over-tagged ADR candidates" (with citation).
**Fail:** > 3 Deprecates with no Lesson flagging the pattern.
**Fix:** Either reduce Deprecate count (move some to Reviewable if uncertain), OR add the Lesson — repeated mass-Deprecation across iterations is itself a signal worth surfacing for next iteration's grill.

### 5. Lessons capped at ≤ 7, each actionable
**Pass:** CHARTER `## Lessons` section has 1 to 7 entries. Each entry has: title (≤ 10 words), "Missed by" line naming a specific previous-pipeline step, "Catch next time" line with a specific hint, "Source" line with a `file:line` citation.
**Fail:** > 7 lessons (cap broken), OR a lesson has no "Catch next time" hint, OR a lesson is a verbatim retrofit marker (not distilled), OR matches an anti-pattern from DISTILLATION-RULES.md.
**Fix:** Re-rank per DISTILLATION-RULES.md "Cap at 7" rules. Drop tail. For surviving lessons, sharpen any vague "Catch next time" hints.

### 6. Architecture sketch is high-level only
**Pass:** Sketch paragraph ≤ 8 sentences; mermaid (if present) ≤ 10 nodes; no `file:line` anchors; no implementation-level types/functions; no acceptance criteria.
**Fail:** Sketch leaks leaf-level detail (Files to Modify, KeyBuilders, struct fields, etc.).
**Fix:** Strip detail; the sketch is for *frame*, not *content*. If detail keeps creeping in, the user may need to re-judge whether iteration N+1 starts fresh or just patches further.

### 7. CHARTER.md ≤ 400 lines
**Pass:** Total line count ≤ 400.
**Fail:** Over cap.
**Fix:** Trim per CHARTER-FORMAT.md "400-line cap is hard" rules: trim Lessons to top 5, drop low-reference Reviewable ADRs, compress Architecture sketch. Never expand cap.

### 8. Archive move was clean
**Pass:** `docs/design/<root>/` no longer exists at original location; `docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/<root>/` exists and contains the moved tree; `IMPLEMENTATION-DAG.md` / `REVIEW.md` / `OVERVIEW.md` / `CODEBASE-SURVEY.md` are inside the archive directory (not in `docs/design/`); `docs/design/pivots/` (if existed) was moved into the archive as `docs/archive/design/<...>/pivots/`; `docs/design/CHARTER.md` exists at root of design/; `docs/adr/` unchanged.
**Fail:** Original tree still present (move failed), OR ADRs archived (should not be), OR CHARTER.md inside archive (wrong location), OR `docs/design/pivots/` still present in current `docs/design/` (left behind — would create dangling cross-refs to archived files).
**Fix:** Manual fix via `git mv`; ensure CHARTER.md is at `docs/design/CHARTER.md` and `pivots/` directory (if any) is inside the iteration-N archive. Re-verify after fix.

### 9. Iteration N CHARTER (if any) moved into iteration N's archive
**Pass:** If iteration ≥ 2, the previous CHARTER.md (which was iteration N's primer) is now at `docs/archive/design/<root>-<previous-date>-iter<N>/CHARTER-iter<N>.md` so the audit trail tracks "which charter primed which iteration". For iteration 1, this check vacuously passes.
**Fail:** Previous CHARTER got overwritten without archiving.
**Fix:** Recover from git history (`git show HEAD:docs/design/CHARTER.md`), place in correct archive location, then re-write current CHARTER.

### 10. Hand-off explicit
**Pass:** Step 6 checkpoint completed — user picked option (a) hand-off, (b) pause, or (c) revise. Choice recorded; skill exits with explicit status (auto-invoke `/decompose-design`, OR stop, OR loop back).
**Fail:** Skill exits without checkpoint; OR auto-invokes `/decompose-design` without user consent.
**Fix:** Re-render CHARTER inline + prompt for option choice. Never auto-hand-off — `/decompose-design` is a heavy operation that deserves explicit user trigger.

## Note on partial outcomes

`/distill-design` is essentially all-or-nothing per iteration — partial outcomes are rare. The two legitimate partial states:

- **Charter written, archive done, hand-off deferred (option b)**: CHARTER + archive are durable; user invokes `/decompose-design` later. Skill ends cleanly.
- **Charter written, user wants to revise after rendering (option c)**: loop back to Step 2 or Step 3 per user instruction; do NOT re-archive (archive is already done by Step 5 which preceded Step 6 — but if user is revising charter, that's still OK because charter is the only artifact being adjusted).

If Step 5 fails mid-archive (e.g., `git mv` errors due to filesystem permissions), HALT — do NOT write CHARTER.md, because a half-archived state plus a charter would be confusing. Surface error to user; recover; re-run from Step 5.
