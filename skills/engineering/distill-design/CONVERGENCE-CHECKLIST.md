# Convergence Checklist — distill-design

CHARTER.md is written, tree + ADRs are archived, new Draft ADR set is in place, and hand-off happens only when ALL boxes tick. One unchecked box blocks — loop to the indicated step.

## The checks

### 1. User confirmed cruft is real

**Pass:** Step 0 reported gauntlet-cruft signal counts to user (implementation.md purge count, spec-version churn, partial-supersede ADR count, etc.); user explicitly answered "proceed". Reason captured in CHARTER frontmatter or skill log.
**Fail:** User said "cancel"; OR indicator counts are all zero and user proceeded anyway (suspicious — distill is heavy machinery; check "When to use" again).
**Fix:** Halt. If cruft is genuinely low, recommend `/decompose-design` from scratch, `/pivot-design` (if one decision is wrong), or inline edits.

### 2. Iteration counter correct (live-CHARTER-wins rule, two-signal)

**Pass:** `iteration` field in CHARTER frontmatter = `max(archive_count, live_iter) + 1` per SKILL.md Step 0, where:
- `archive_count` = `count(docs/archive/design/<root>-*)`
- `charter_iter` = parsed `iteration:` from the live `docs/design/CHARTER.md` (0 if none)
- `root_iter` = parsed `iteration:` from live `docs/design/<root>/design.md` (0 if none)
- `live_iter` = `max(charter_iter, root_iter)` — root design.md is the authoritative signal when the two disagree (see CHARTER-FORMAT.md Rules on convention drift)

Legitimate cases:
- **Greenfield iter 1**: archive_count = 0, no live CHARTER → iteration = 1
- **iter N-1 → N distill** (archive-count-only branch): archive_count = N-1; no live CHARTER OR live_iter ≤ N-1 → iteration = N
- **iter N → N+1 distill** (live-CHARTER-wins branch): archive_count = N-1; live CHARTER exists with `iteration: N`; in-flight ADRs present in live `docs/adr/` not in any archive snapshot → iteration = N+1

The formula branch that dominated MUST be surfaced at Step 0 to the user before proceeding (per SKILL.md Step 0). For audit, CHARTER frontmatter SHOULD record the branch via `iteration-formula:` field (see CHARTER-FORMAT.md frontmatter rules).

**Fail:** Off-by-one (e.g., used bare `archive_count + 1` when live CHARTER said iter N AND post-CHARTER ADRs exist — this is the dry-run-author-mode pitfall surfaced 2026-05-30); OR used `charter_iter` alone when `root_iter > charter_iter` (CHARTER convention drift not handled — this is the Patch H pitfall surfaced 2026-05-30 on umbrella2 live CHARTER); OR user manually set a wrong value; OR formula branch disagreement was not surfaced to user at Step 0; OR `iteration-formula:` field missing from frontmatter when both branches were plausible.
**Fix:** Re-run Step 0 two-signal formula. If `charter_iter ≠ root_iter`, root design.md wins — note CHARTER frontmatter convention drift in `## Lessons` for the new CHARTER. If `live_iter > archive_count`, verify there are in-flight ADRs (live `docs/adr/` files whose filename has no counterpart in the most recent archive snapshot's `adr/` directory); if yes, iter N → N+1 case is correct. If no in-flight signal, live CHARTER may be a stale leftover — flag to user and consider archive-count-only branch.

### 3. Input artifacts captured in `based-on`

**Pass:** CHARTER frontmatter `based-on` lists every file Step 1 read. Each entry has EITHER `@<git-SHA-short>` OR `@(archive snapshot)` — the latter is legitimate when the file was untracked at distill time (common after revert / purge); the archive directory then becomes the content authority.
**Fail:** Missing entries; OR entries with neither SHA nor archive-snapshot marker.
**Fix:** For tracked files: `git log -1 --format=%h -- <path>`. For untracked: confirm the file moved into the archive in Step 6 and mark `@(archive snapshot)`.

### 4. ADR layers user-reviewed (Proven / Probable / Suspect / Discarded)

**Pass:** Step 2 produced 4-layer classification; user confirmed at checkpoint (accepted as-is or moved entries between layers). Every ADR in `docs/adr/` (pre-archive) appears in exactly one layer. Proven entries each cite gauntlet evidence (e2e test / E2E-DESIGN journey / integration CI commit). User overrides + reasons recorded in CHARTER `based-on` notes.
**Fail:** Some ADR not classified; OR Proven entry lacks gauntlet evidence citation; OR LLM classification was emitted without user checkpoint.
**Fix:** Re-run Step 2 with user prompt. For any Proven entry without evidence, demote to Probable (Proven is evidence-bound).

### 5. ADR clusters user-reviewed (Step 3 cluster shape + mode + numbering)

**Pass:** Step 3 cluster proposal was checkpointed with user. ALL of:

**Cluster shape**:
- Topic-bound merges only — wording-patch chains crossing topics (e.g., umbrella2 archive 0014 wording-patching 0002/0006/0010/0012 across topics) NOT merged; each got its own 1:1 cluster
- Discarded-layer ADRs do NOT appear in any cluster
- Cluster-build order (which becomes ADR-0001, 0002, ...) confirmed
- Cluster layer follows DISTILLATION-RULES.md rule (LOWEST-constituent layer applies unless user overrides)

**Cluster mode** (DISTILLATION-RULES.md "Cluster mode" table enforced mechanically per cluster):
- 1:1 cluster picked `pointer` → archive predecessor satisfies ALL 4 preconditions: (a) 0 wording-patch markers; (b) 0 Cross-references inbound from other archive ADRs; (c) 0 sibling additive amendments (no new methods / fields / sub-decisions added by another archive ADR); (d) no outbound `## Supersedes` block (archive ADR is not itself a supersedor)
- 1:1 cluster picked `redraft` → at least one of (a)/(b)/(c)/(d) violated
- N:1 cluster → `redraft` always (integration needed)
- HARD RULE: pointer + sibling additive amendments is NEVER valid (see DISTILLATION-RULES.md callout). If LLM proposed pointer for such a cluster, must flip to redraft regardless of user preference.

**Fail:** Any of:
- Cluster shape inferred without user checkpoint; OR wording-patch chain merged across topics; OR mode picked without checkpoint; OR Discarded ADR seeded a cluster; OR cluster layer doesn't match lowest constituent without recorded override
- Pointer mode picked for a cluster where archive predecessor has any of: wording-patch markers, inbound Cross-references, sibling additive amendments, outbound `## Supersedes` block — these are spec violations, NOT user-override-eligible
- User override of pointer→redraft acceptable; redraft→pointer override blocked unless ALL 4 preconditions independently re-verified at checkpoint

**Fix:** Re-run Step 3 cluster proposal. For each cluster mode that defaulted to redraft per the 4 preconditions, surface WHICH precondition triggered redraft so user can spot-verify. For any user override of the layer-inheritance / topic-overlap / cluster-mode rule, record reason in new ADR's `## Provenance` or in CHARTER `based-on` notes.

### 6. Each new ADR populated per mode

**Pass:** Every new ADR in `docs/adr/` has:
- `## Provenance` listing every archived predecessor by full archive path with one-line inheritance shape (REQUIRED for both modes).
- `## Validation evidence` matching its layer (REQUIRED for both modes — never deferred to grill).
- **Redraft mode** (no frontmatter `adr-mode`): `## Status: Draft`; `## Decision` / `## Rationale` / `## Consequences` populated with post-gauntlet body, clean of `Partially Superseded by...` / Cross-references / inline-patched language.
- **Pointer mode** (frontmatter `adr-mode: pointer`): `## Status: Pointer — Draft`; `## Decision` / `## Rationale` / `## Consequences` are placeholder text referencing the archive predecessor (NOT inline archive content — that's grill's job at promotion).

**Fail:** Provenance missing or points to live `docs/adr/` paths (those have been moved in Step 6 — must use archive paths); OR Validation evidence missing or generic ("works fine"); OR redraft Decision body still has cross-reference / partial-supersede noise; OR pointer Decision section has inline content instead of placeholder; OR mode flag conflicts with body shape.
**Fix:** Re-emit the ADR per [ADR-DISTILL-FORMAT.md](./ADR-DISTILL-FORMAT.md) (Redraft template or Pointer template, matching the cluster's mode pick).

### 7. Lessons capped at ≤ 7, each actionable

**Pass:** CHARTER `## Lessons` has 1-7 entries. Each has: title (≤ 10 words), `Missed by:` (specific previous-pipeline step), `Catch next time:` (specific hint), `Source:` (file:line OR git-history reference per DISTILLATION-RULES.md source #5). When iteration suffered downstream churn (implementation.md purged ≥ 2 times), at least 1 lesson comes from git-history source.
**Fail:** > 7 lessons; OR a lesson has no `Catch next time` hint; OR matches an anti-pattern from DISTILLATION-RULES.md; OR iteration had downstream churn but 0 lessons cite git history.
**Fix:** Re-rank per DISTILLATION-RULES.md "Cap at 7" rules; sharpen vague hints; ensure git-history lessons surface when implementation evidence on disk is missing.

### 8. Architecture sketch high-level + proven/speculative seam annotation

**Pass:** Sketch paragraph ≤ 8 sentences; mermaid (if present) ≤ 10 nodes; no `file:line` anchors; no implementation-level types/functions. Proven seams use solid arrows; still-speculative use dashed. Annotation paragraph below the diagram explicitly names which seams are proven and which are speculative.
**Fail:** Sketch leaks leaf-level detail; OR no seam annotation; OR all arrows same style (information missing).
**Fix:** Strip detail; annotate seams.

### 9. CHARTER.md ≤ 400 lines

**Pass:** Total line count ≤ 400.
**Fail:** Over cap.
**Fix:** Trim per CHARTER-FORMAT.md "400-line cap is hard" rules. Never expand cap.

### 10. Open grills section ordered + complete

**Pass:** CHARTER `## Open grills` lists every Suspect-layer Draft ADR (mandatory) plus any Probable-layer Drafts the user explicitly chose to grill. Each entry names the grill target + one-line description of what must be resolved + dependency note ("blocks iter N+1 leaves consuming this decision"). Order reflects dependency — foundational decisions first.
**Fail:** A Suspect ADR is missing; OR ordering puts a dependent grill before its blocker; OR descriptions are vague ("review this ADR").
**Fix:** Re-emit `## Open grills` with all Suspect entries included and dependency-correct order.

### 11. Archive move was clean

Apply paths relative to the **effective target root** = `output-dir/` if `output-dir` arg set (dry-run mode), else working-dir. In dry-run mode the working-dir is NOT mutated — Pass conditions check `<output-dir>/docs/...` paths, not the working-dir's `docs/...`. (This check is skipped entirely if `no-archive=true` OR Step 6 was halted by `stop-after`.)

**Pass:** All of (paths relative to effective target root):
- `docs/design/<root>/` no longer at original location; `docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/<root>/` exists with the moved tree (in dry-run: copied tree under `<output-dir>/docs/archive/...`)
- `docs/adr/` (the OLD set) moved to `docs/archive/design/<root>-<date>-iter<N>/adr/`. **A fresh `docs/adr/` exists at the working location containing the new Draft set written in Step 3.**
- `IMPLEMENTATION-DAG.md` / `REVIEW.md` / `OVERVIEW.md` / `CODEBASE-SURVEY.md` / `E2E-DESIGN.md` (if existed) are inside the archive directory
- `docs/design/pivots/` (if existed) moved into the archive as `docs/archive/design/<...>/pivots/`
- `docs/design/CHARTER.md` exists at the live `docs/design/` root (in dry-run: `<output-dir>/docs/design/CHARTER.md`)

**Fail:** Original tree still present at non-archive location; OR old `docs/adr/` still at live location; OR new Draft ADR set was placed inside archive by mistake; OR CHARTER inside archive (wrong location); OR pivots/ left behind (would create dangling cross-refs); OR dry-run output flattened to `<output-dir>/CHARTER.md` + `<output-dir>/adr/` instead of preserving `docs/...` subtree.
**Fix:** Manual fix via `git mv` (normal mode) or `cp -R` re-layout (dry-run). Re-verify after.

### 12. Iteration N CHARTER (if any) moved into iteration N's archive

**Pass:** If iteration ≥ 2, previous CHARTER.md (iter N's primer) is now at `docs/archive/design/<root>-<previous-date>-iter<N>/CHARTER-iter<N>.md`. For iteration 1, this check vacuously passes.
**Fail:** Previous CHARTER got overwritten without archiving.
**Fix:** Recover from git history (`git show HEAD:docs/design/CHARTER.md`), place in correct archive location, then re-write current CHARTER.

### 13. Hand-off explicit

**Pass:** Step 7 checkpoint completed. User picked option (a) `/grill-with-docs` (recommended), (b) `/decompose-design` (only after grill, OR with explicit override accepting carry-forward Draft risk), (c) pause, or (d) revise charter. Choice recorded; skill exits with explicit status. If any new ADR is in pointer mode, option (b) without (a) first is BLOCKED — pointer ADRs have no Decision body until grill runs, so `/decompose-design` would read empty Decisions.
**Fail:** Skill exits without checkpoint; OR auto-invokes (a) or (b) without consent; OR user picks (b) before (a) with pointer-mode ADRs present (hard block); OR user picks (b) before (a) with only redraft ADRs and no override reason recorded.
**Fix:** Re-render CHARTER inline + prompt for option choice. If pointer-mode ADRs exist, surface the block explicitly and require (a) → (b) sequence. Never auto-hand-off.

### 14. ADR-worthiness review (Step 2.5) — every retained ADR passes

**Pass:** Every ADR layered as Proven / Probable / Suspect (i.e., redrafted into the new `docs/adr/` set) has passed Step 2.5 ADR-worthiness review per [pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md):
- Verdict ∈ {Worthy, Borderline}. Borderline verdicts have `worthiness: borderline — <reason>` annotation inline in CHARTER `## Probable` / `## Suspect` Cluster summary cell.
- ADRs flagged Over-tagged or Placeholder-only have been moved to Discarded layer with the reason recorded in CHARTER `## Discarded` table.
- User overrides (Borderline → Worthy, or Over-tagged → Worthy) carry named ADR-TRIGGERS category + 2 named alternatives + rejection reasons (hand-wave-bar cleared); reason recorded in CHARTER `based-on` notes.

**Fail:** Some retained ADR was not run through Step 2.5; OR an ADR matching edge-case reject list (per ADR-TRIGGERS.md "Edge cases") is in Proven/Probable/Suspect without recorded user override; OR a `Status: Proposed` ADR carrying ≥ 2 iterations is in Proven/Probable/Suspect (should be Discarded as placeholder-only unless grill is on the calendar); OR override reason fails the named-alternatives bar.

**Fix:** Re-run Step 2.5 for the failing ADRs. For each Worthy verdict, name the ADR-TRIGGERS category match in CHARTER notes. For each Borderline verdict, surface the reason in CHARTER Cluster summary. For each Over-tagged / Placeholder-only verdict, move to Discarded with reason. User override path requires explicit alternatives-and-rationale write-up per ADR-TRIGGERS.md "hand-wave failure mode" rules.

## Note on partial outcomes

`/distill-design` is essentially all-or-nothing per iteration — partial outcomes are rare. Legitimate partial states:

- **Charter written, archive done, grill deferred (option c)**: CHARTER + archive + new Draft set are durable; user invokes `/grill-with-docs` later. Skill ends cleanly.
- **Charter written, user revises after rendering (option d)**: loop back to Step 2 or Step 3 per user instruction; do NOT re-archive (archive is already done by Step 6 which preceded Step 7).

If Step 6 fails mid-archive (e.g., `git mv` errors due to filesystem permissions OR new Draft ADR set conflicts with old at the same path), HALT — do NOT write CHARTER.md, because a half-archived state plus a charter would be confusing. Surface error to user; recover; re-run from Step 6.

If Step 3 produced Draft ADRs but the user then rejects the cluster shape at checkpoint, the Drafts can be discarded (they're new files at `docs/adr/0001+`; `rm` is safe since the OLD set hasn't been archived yet at that point). Only commit to the archive move in Step 6 after Step 2 + Step 3 checkpoints both ratified.
