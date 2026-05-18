# Convergence Checklist — design-review

REVIEW.md is emitted only when ALL boxes tick. One unchecked box blocks emission — loop back to the indicated step.

## The checks

### 1. Tree fully walked
**Pass:** Every `design.md` under `docs/design/` was opened; every leaf's `implementation.md` either opened or recorded as missing. Counts in REVIEW.md frontmatter match the actual filesystem.
**Fail:** Skipped subtrees, stale counts, "I'll come back to that branch".
**Fix:** Re-run Step 1. The tree is small enough that full-walk is mandatory; no sampling.

### 2. Module map ≤ 30 lines and covers root + depth-2
**Pass:** Output is ≤ 30 bullet lines. Root and its direct children + grandchildren all appear in full. Deeper nodes either appear or are collapsed as `…(N more)` under their parent.
**Fail:** Over 30 lines, OR a depth-1/depth-2 node hidden under a `…(N more)` rollup.
**Fix:** Collapse deeper subtrees first. If root+depth-2 alone exceeds 30, the tree is unusually wide — note in Verdict and collapse depth-2 selectively, surfacing the widest branches.

### 3. Key decisions table ≤ 15 rows, no shortened decisions
**Pass:** Table is ≤ 15 rows. Every row's "Decision" cell is the source's own wording (or a structural summary) within 15 words; no decision was rewritten to fit a smaller cell.
**Fail:** Decision text paraphrased to compress; > 15 rows.
**Fix:** Drop rows from the bottom (least recent / inline before ADR) until 15. Don't shorten the surviving rows.

### 4. All six drift checks executed
**Pass:** Each of (A)-(F) appears in REVIEW.md's Drift Signals section, with either concrete entries or `(none found)`.
**Fail:** A category heading omitted; OR a category present but neither entries nor `(none found)`.
**Fix:** Re-run that specific check per [DRIFT-CHECKS.md](./DRIFT-CHECKS.md).

### 5. Every drift entry is anchor-cited
**Pass:** Each listed signal cites `file:line` (or `file:line @ symbol`) per ANCHOR.md, OR names specific leaf / ADR IDs that resolve to a real file.
**Fail:** "There seems to be overlap somewhere"; "an ADR might be stale"; any entry that doesn't point at a concrete artifact.
**Fix:** Drop the entry or re-run the check until it produces something concrete. Vibes are never emitted.

### 6. Severities match the table in DRIFT-CHECKS.md
**Pass:** (A), (C), (D), (E) entries tagged `[BLOCKING]`; (B) and (F) entries tagged `[ADVISORY]`. No promoted / demoted / merged severities.
**Fail:** Subjective re-grading ("this boundary leak is small so [ADVISORY]").
**Fix:** Restore mechanical severities. The whole point is that the verdict is computed from mechanical inputs.

### 7. Verdict computed from rules, not authored
**Pass:** Verdict line follows the four-rule precedence in SKILL.md's "Verdict rules" section verbatim. The first matching rule decides; co-occurring conditions are listed.
**Fail:** Verdict says "looks fine to me" / "probably ready" / any phrasing not from the rule set.
**Fix:** Recompute. The verdict is the only sentence the user often reads; it must be deterministic.

### 8. Output ≤ 200 lines
**Pass:** Total REVIEW.md line count ≤ 200.
**Fail:** Over the cap.
**Fix:** Collapse long drift lists by category and link out to source. Do NOT shrink module map below depth-2 or trim decisions below 15. The drift section is where compression happens; if drift is so dense it can't fit, the verdict has already said "N blocking signals", which is the actionable info.

### 9. No source documents modified
**Pass:** Filesystem diff at end of run shows only `docs/design/REVIEW.md` written. No edits to `design.md`, `implementation.md`, `IMPLEMENTATION-DAG.md`, ADRs, or CONTEXT.md.
**Fail:** Any other file changed.
**Fix:** Revert. This skill is read-only on every input by design — any "small fix" belongs to its respective producing skill.

### 10. Frontmatter present and complete
**Pass:** REVIEW.md starts with `spec-version`, `produced-by: design-review`, `produced-at` (ISO 8601 UTC), `tree-root`, and `inputs.{design-md-count, implementation-md-count, adr-count, dag-spec-version}`.
**Fail:** Missing fields, wrong timestamp format, counts don't match Step 1.
**Fix:** Re-emit frontmatter from Step 1's recorded numbers.
