# Convergence Checklist — pivot-design

The pivot log is written and the skill exits only when ALL invariants hold. v4 replaces the v3 prescriptive step-by-step checklist with a **state-contract** model: a successful pivot leaves the pipeline in a known state that normal downstream skills can pick up without special handling. See SKILL.md "Post-pivot resume" for what that state guarantees.

## 7 invariants

### Invariant 1 — ADRs current

**Pass:** New / amended ADRs landed with `## Status: Accepted`. Each superseded ADR's `## Status` block carries ≤ 2-line cross-ref to the new ADR + pivot log (per ADR-FORMAT.md "ADR ≡ current decision only").
**Fail:** Old ADR carries multi-paragraph `## Amendment YYYY-MM-DD` block (anti-pattern). OR the new ADR's body exceeds 200 lines (ADR is doing multiple jobs — split).
**Fix:** Trim old ADR's status block to ≤ 2 lines + move details to pivot log. Split bloated new ADR into ≥ 2 ADRs with `## Supersedes` cross-refs.

### Invariant 2 — design.md needs-flip resolved

**Pass:** Re-grep after user signals "done": every `needs-flip` hit in design tree is either (a) edited to remove the old assertion, OR (b) explicitly wrapped in `<!-- pre-pivot reference, see ADR-NNNN -->` comment to preserve as historical context.
**Fail:** A `needs-flip` hit still asserts the old decision without a comment marker.
**Fix:** Show the user the surviving hits; loop until resolved.

### Invariant 3 — Affected leaves have retrofit marker (Step 4a)

**Pass:** Every affected leaf's `implementation.md` has, at the top of `## Code Grounding Log`, a line matching: `- **Retrofit pass (YYYY-MM-DD, ADR-NNNN architectural reversal)**: <summary>`.
**Fail:** An affected leaf was re-grounded but no retrofit marker mentions the ADR. Or the marker mentions a different ADR (stale from a prior pivot).
**Fix:** Re-invoke `/to-implementation` on the leaf with explicit instruction to install the marker. If `/to-implementation` refuses (e.g., grounding gap → `partial`), capture in the pivot log's "Leaves re-grounded" section and accept partial — but the marker itself must still be written.

### Invariant 4 — Affected leaves' `[x]` AC reviewed (Step 4b)

**Pass:** For each affected leaf, every currently `[x]` AC in `## Acceptance walk — current state` has been classified per Step 4b: kept (evidence survives) or reset to `[ ]` (evidence invalidated). User-override applied. Pivot log records per-leaf AC-review outcome (kept count + reset count + rationale per reset).
**Fail:** Affected leaf still shows pre-pivot `[x]` set with no review record. OR reset rationale missing ("evidence invalidated by pivot YYYY-MM-DD" stub on each reset line).
**Fix:** Re-run Step 4b for the leaf; record outcomes.

### Invariant 5 — impl.md frontmatter Status synced (Step 4c)

**Pass:** For each affected leaf, impl.md frontmatter `Status` reflects post-pivot reality: `partial` if any AC reset OR new `Files to Modify` / `Files to Create` / new AC added; `done` only if no such mutation.
**Fail:** Leaf has reset AC but frontmatter still `done`. OR DAG `## Leaf Status` disagrees with impl.md frontmatter.
**Fix:** Step 4c sync; rerun.

### Invariant 6 — DAG regenerated (Step 5a)

**Pass:** Either (a) DAG re-emitted (post-pivot `produced-at` > pivot log `produced-at`) AND each affected leaf's DAG `## Leaf Status` row matches impl.md frontmatter `Status`; OR (b) explicit defer with `dag-regen-deferred-until: <YYYY-MM-DD>` in pivot log frontmatter, expiration ≤ 14 days from today (or project's `dag-regen-max-defer-days` value if tighter).
**Fail:** No DAG re-emission AND no defer marker. OR defer expiration > 14 days. OR DAG Leaf Status disagrees with frontmatter post-emission.
**Fix:** Run `/to-implementation` DAG emission. If deferring, set the frontmatter field with valid expiration.

### Invariant 7 — Pivot log records every invariant's status

**Pass:** `docs/design/pivots/<date>-<slug>.md` frontmatter records:
- `gate-decision: normal-path | override-unit-done | override-integration-done` + `gate-rationale: <1 line>` (Step 0.5 outcome)
- `affected-leaves: [...]` with per-leaf done-layer classification
- `dag-regen: landed | deferred-until-<date>` (Invariant 6 outcome)
- `review-regen: landed | deferred` (Step 5b outcome, soft)
- `ac-review-summary: kept=<N> reset=<M>` (Invariant 4 outcome aggregate)
- Body sections present: TL;DR, New ADR, Blast radius, Done-gate triage, Supersession metadata, Design.md edits, Leaves re-grounded + AC-review per leaf, Drift deltas, Open items, Reviewer signoff slot.
**Fail:** Any frontmatter field unset, OR any body section missing.
**Fix:** Re-emit pivot log from template. Missing data (e.g., reviewer not yet signed) keeps the slot empty — legitimate, but slot present.

## Defer policy

Of the 7 invariants, **only Invariant 6 (DAG regen)** allows defer — with explicit expiration ≤ 14 days. All others must hold at exit.

Defer of Invariant 6 surfaces an OBL-02 trigger that, when expiration passes, refuses downstream `to-implementation` / `to-build` / next `pivot-design` until DAG regen runs. See [OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md).

Step 5b (REVIEW regen) is not an invariant — REVIEW.md is a terminal snapshot regenerated on demand. Defer at will.

## Note on "partial pivot" outcome

If Step 4a returns `partial` for one or more leaves (grounding gap), the pivot is still recorded as performed — Steps 4b/4c/5a/5b/6/7 still run, log is written. The pivot log's "Leaves re-grounded + AC-review" section flags the `partial` leaves; the reviewer signoff slot stays empty until a follow-up pass resolves them. This is a legitimate intermediate state; do NOT loop indefinitely on a partial. Invariant 5 still applies — partial leaves get frontmatter `Status: partial` which is exactly the post-pivot resume signal.

## Audit chain

A mechanical post-walk verifies: any affected `implementation.md`'s retrofit marker names the new ADR → new ADR exists with Accepted status → new ADR's Supersedes section names the old ADR(s) → each old ADR's `## Status` ≤ 2-line cross-ref points back at new ADR + pivot log → the pivot log links to all of them + records every invariant's status. Any broken link → identify which invariant's discharge skipped a step; rerun that step.

## No source documents corrupted

Filesystem diff at end of run shows new/modified files only in:
- `docs/adr/<old + new>.md` — Status block (≤ 2 lines) + Supersedes section (new ADR only)
- `docs/design/**/design.md` — user edits from Step 2
- `docs/design/**/implementation.md` — Step 4 retrofit + AC review + frontmatter Status sync
- `docs/design/IMPLEMENTATION-DAG.md` — re-emitted (Step 5a) unless deferred
- `docs/design/REVIEW.md` — re-rendered (Step 5b) unless deferred
- `docs/design/pivots/<date>-<slug>.md` — new

**NO other file touched.** Any other change → revert. If load-bearing (e.g., CONTEXT.md glossary update), surface as a Step 2 user-driven edit, not a skill auto-write.
