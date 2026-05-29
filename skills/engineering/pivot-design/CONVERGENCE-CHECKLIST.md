# Convergence Checklist — pivot-design

The pivot log is written and the skill exits only when ALL boxes tick. One unchecked box blocks emission — loop back to the indicated step.

## The checks

### 1. Blast radius scan covered all artifact types
**Pass:** Step 0 scan reports hits (or explicit `0 hits`) from each of: design tree (`docs/design/**/*.md`), ADRs (`docs/adr/*.md`), CONTEXT files (if present), prior pivots (`docs/design/pivots/*.md`).
**Fail:** Scan skipped an artifact type, OR total hits < 2 (insufficient blast radius — pivot-design is overkill).
**Fix:** Re-run Step 0 with the missing source(s) included. If hits < 2 → abort `/pivot-design`; do the change inline.

### 2. Done-layer triage performed; no `shipped` leaves in scope
**Pass:** For each affected leaf, Step 0.5 has classified the done-layer (`design-locked` / `unit-done-feature-branch` / `integration-done` / `shipped`). Pivot log frontmatter has `gate-decision` ∈ {`normal-path`, `override-unit-done`, `override-integration-done`} AND a one-line `gate-rationale`. The "## Done-gate triage" section in the pivot log has one row per affected leaf.
**Fail:** Any affected leaf classified as `shipped` (merged to `main` AND user-facing). OR `gate-decision: strict-refuse` — skill should have exited at Step 0.5, not reached convergence. OR the triage table is missing / placeholders unfilled.
**Fix:** If `shipped`: halt. User must `git revert` first; recommend re-entering after revert. If triage missing: re-run Step 0.5 and re-emit pivot log.

### 3. ADR-first gate passed (Step 1)
**Pass:** The new ADR file exists, Status = `Accepted`, contains `## Decision` + `## Rationale` (with ≥ 2 named alternatives) + `## Consequences`.
**Fail:** Status = `Draft` / `Proposed`, OR Rationale section names < 2 alternatives, OR Decision section is empty/placeholder.
**Fix:** Invoke `/grill-with-docs` for the decision keyword. Pass blast radius scan as context. Loop until Accepted.

### 4. Design.md edits applied (Step 2)
**Pass:** Re-grep after user signals "done": every `needs-flip` hit in design tree is either (a) edited to remove the old assertion, OR (b) explicitly wrapped in `<!-- pre-pivot reference, see ADR-NNNN -->` comment to preserve as historical context.
**Fail:** A `needs-flip` hit still asserts the old decision without a comment marker.
**Fix:** Show the user the surviving hits; loop until resolved.

### 5. ADR supersession metadata written (Step 3)
**Pass:** Every old ADR identified in blast radius has either: (a) `## Status: Partially Superseded by ADR-NNNN` line + `## Cross-references` entry; OR (b) `## Status: Superseded by ADR-NNNN` for full supersession. The new ADR has a `## Supersedes` section listing all such old ADRs.
**Fail:** An old ADR shows up as `needs-flip` in scan but has no supersession metadata.
**Fix:** Run Step 3 mechanical writer again on the missing ADR(s).

### 6. Retrofit markers installed in re-grounded leaves (Step 4)
**Pass:** Every affected leaf's `implementation.md` has, at the top of `## Code Grounding Log`, a line matching: `- **Retrofit pass (YYYY-MM-DD, ADR-NNNN architectural reversal)**: <summary>`.
**Fail:** An affected leaf was re-grounded but no retrofit marker mentions the ADR. Or the marker mentions a different ADR (stale from a prior pivot).
**Fix:** Re-invoke `/to-implementation` on the leaf with explicit instruction to install the marker. If `/to-implementation` refuses (e.g., grounding gap → `partial`), capture in the pivot log's "Leaves re-grounded" section and accept partial — but the marker itself must still be written.

### 7. Drift deltas computed (Step 5)
**Pass:** Post-pivot `/design-review` ran successfully; deltas table in pivot log is fully populated (no `{{...}}` placeholders left).
**Fail:** `/design-review` errored (e.g., spec skew on inputs); deltas table has placeholders; or comparison skipped because pre-pivot REVIEW.md doesn't exist.
**Fix:** Run `/design-review` once before invoking `/pivot-design` next time, OR run it now and use that as pre-pivot baseline (note in pivot log that the baseline was retroactive).

### 8. Pivot log frontmatter + body complete (Step 6)
**Pass:** `docs/design/pivots/<date>-<slug>.md` exists with frontmatter (spec-version, produced-by, produced-at, decision-keyword, new-adr, superseded-adrs, affected-leaves, gate-decision, gate-rationale, reviewer-signoff) and all body sections present (TL;DR, New ADR, Blast radius, Done-gate triage, Supersession metadata, Design.md edits, Leaves re-grounded, Drift deltas, Open items, Reviewer signoff slot).
**Fail:** Any frontmatter field unset, OR any body section missing.
**Fix:** Re-emit pivot log from template. Missing data (e.g., reviewer not yet signed) keeps the slot empty — that's legitimate, but the slot must be present.

### 9. Audit chain unbroken
**Pass:** Mechanical walk passes: any affected `implementation.md`'s retrofit marker names the new ADR → new ADR exists with Accepted status → new ADR's Supersedes section names the old ADR(s) → each old ADR's Cross-references section names the new ADR → the pivot log links to all of them.
**Fail:** Any link in the chain is missing or names a different artifact.
**Fix:** Identify the broken link from Steps 3 / 4 / 6 outputs; re-run that step.

### 10. No source documents corrupted
**Pass:** Filesystem diff at end of run shows new/modified files only in: `docs/adr/<old + new>.md` (Status + Cross-references / Supersedes additions), `docs/design/**/design.md` (user edits from Step 2), `docs/design/**/implementation.md` (re-grounded via `/to-implementation`), `docs/design/IMPLEMENTATION-DAG.md` (re-emitted), `docs/design/REVIEW.md` (re-run), `docs/design/pivots/<date>-<slug>.md` (new). NO other file touched.
**Fail:** Any other file changed.
**Fix:** Revert the unintended change. If it's load-bearing (e.g., the skill needed to update `CONTEXT.md` for a glossary term flip), surface that as a Step 2 user-driven edit, not a skill auto-write.

## Note on "partial pivot" outcome

If Step 4 returns `partial` for one or more leaves (grounding gap), the pivot is still recorded as performed — Steps 5-6 run, log is written. The pivot log's "Leaves re-grounded" section flags the `partial` leaves; the reviewer signoff slot stays empty until a follow-up pass resolves them. This is a legitimate intermediate state; do NOT loop indefinitely on a partial.
