# Convergence Checklist — phase

PHASE.md is emitted and skill exits only when ALL boxes tick. One unchecked box blocks — loop back to the indicated step.

## The checks

### 1. Design tree pre-flight passed
**Pass:** `docs/design/<root>/` exists; every leaf has `design.md` containing v5+ `## Stress-test walks` section.
**Fail:** Design tree absent, OR a leaf design.md missing Q11/Q11a-d sections.
**Fix:** If absent → run `/decompose-design` first. If pre-v5 → retrofit design.md via `/decompose-design` augment-pass OR refuse `/phase` and surface the missing-Q11-section files to user.

### 2. Phase number correct
**Pass:** `target-phase` in frontmatter = `count(docs/archive/phases/PHASE-*-phase<N>.md) + 1`. For phase 1, archive count = 0.
**Fail:** Off-by-one OR user set wrong value.
**Fix:** Recount archives; correct frontmatter.

### 3. Phase definition + success criteria user-authored
**Pass:** `## Phase definition` is one substantive sentence (not "TBD"); `## Success criteria` has 3-5 concrete observable bullets. Both reflect user voice (not generic LLM-generated).
**Fail:** Empty / placeholder text / vague phrasing like "make the system work".
**Fix:** Re-prompt user. These two fields are the **product/engineering contract** for this phase; refuse to emit without substantive content.

### 4. Every Q11/Q11a/c/d item classified
**Pass:** Each Q11 anomaly + Q11a lifecycle phase + Q11c observability surface entry + Q11d concurrency scenario from the design tree appears EITHER in `## In-scope items` OR `## Out-of-scope items` — no item silently dropped. Mechanical: union of (in-scope items, out-of-scope items) = items extracted in Step 1.
**Fail:** An item exists in design.md's Q11/Q11a/c/d sections but doesn't appear in PHASE.md anywhere.
**Fix:** Re-run Step 3 user checkpoint on missing items; classify each.

### 5. Each out-of-scope item has target phase + rationale
**Pass:** Every entry in `## Out-of-scope items` has both: (a) `target: phase <N+M>` for some specific M, OR `target: phase 3+` for "later but unscheduled"; AND (b) one-line rationale (NOT "we'll do later" — must explain why deferral is safe).
**Fail:** Missing target phase, OR rationale is generic.
**Fix:** Re-prompt user per item. Vague deferrals are how items get forgotten across phases.

### 6. In-scope leaves identified + status correctly tagged
**Pass:** Every leaf in `## In-scope leaves` has status `full` (all Q11/Q11a/c/d items in-scope) OR `partial` (some items in-scope, some deferred) + explicit list of in-scope items for partial leaves.
**Fail:** Status missing, OR `partial` leaf doesn't enumerate which items in-scope.
**Fix:** Cross-check leaf items against the in-scope-items list; tag accordingly.

### 7. Cross-phase invariants harvested + owned-by allocated
**Pass:** `## Cross-phase invariants honored` lists every cross-phase invariant from design tree `## Deferred` sections that's relevant to current phase. Each entry has all 4 fields populated: **Invariant** (verbatim text) + **Source** (design.md path) + **Owned by** (≥ 1 in-scope leaf name from `## In-scope leaves` table) + **Why these owners** (one-sentence rationale tying owners to specific code/schema embodying preservation).
**Fail:** Design tree `## Deferred` items missing from PHASE.md OR any invariant has empty/missing `Owned by` OR `Owned by` names out-of-scope leaves OR `Why these owners` is vague ("preserves invariant" without naming specifics).
**Fix:** Re-walk design tree `## Deferred` sections; for each invariant, run Step 5a per [SKILL.md](./SKILL.md) — LLM propose owners + user confirms at checkpoint. If an invariant truly has no in-scope owning leaf this phase, **surface as Open Question** ("should this invariant have a leaf-side guard, or accept phantom preservation?") rather than shipping with empty `Owned by`.

### 8. Previous PHASE.md properly archived (iteration ≥ 2)
**Pass:** If iteration ≥ 2: previous PHASE.md at `docs/design/PHASE.md` moved to `docs/archive/phases/PHASE-<previous-date>-phase<N-1>.md`. For iteration 1: no archive needed; archive dir lazy-created on first phase rollover.
**Fail:** Previous PHASE.md overwritten without archiving, OR archive path mis-named (wrong date / phase number).
**Fix:** Recover from git history if needed (`git show HEAD:docs/design/PHASE.md`); move to correct archive path; rewrite current PHASE.md.

### 9. Phase budget sanity (advisory, not blocking)
**Pass:** In-scope items count < 70% of total items (typical for non-final-phase) OR user explicit ack "phase covers majority of items".
**Soft fail (warn, don't block):** In-scope items > 70%, AND not phase N where N = final-phase-of-project.
**Fix:** Surface count + warning to user. "Phase 1 has 28 of 35 items in-scope (80%); typical MVP is < 50%. Confirm scope?" — accept user override.

This is **soft warning** because some projects have legitimately large MVPs. Don't block; just nudge.

### 10. No design.md modifications during phase work
**Pass:** Filesystem diff at end of skill run shows only `docs/design/PHASE.md` created/modified + `docs/archive/phases/PHASE-*` if archived. NO design.md touched.
**Fail:** Any design.md modified.
**Fix:** Revert. Design tree changes belong to `/decompose-design` augment-pass or `/pivot-design`, not `/phase`.

## Note on user override

If user explicitly chooses to ship a phase with > 70% items, OR with vague rationale on some deferred item (e.g., during exploratory project where deferral rationale isn't yet clear), checks 5/9 can be soft-overridden with documented user ack. Document the override at the bottom of PHASE.md under a `## Overrides` section.

User judgment trumps mechanical checks for this skill — phasing is fundamentally a product/engineering decision; convergence is mechanical sanity but not architectural truth.
