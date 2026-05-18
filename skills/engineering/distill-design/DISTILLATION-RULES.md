# Distillation Rules

Heuristics for Step 2 (ADR stickiness classification) and Step 3 (lesson extraction). LLM applies these mechanically; user adjusts at checkpoint.

## ADR stickiness classification

### Sticky tier — carry forward as fixed constraints

ALL must hold:

1. `## Status: Accepted` (NOT `Draft`, `Proposed`, `Partially Superseded`, `Superseded`).
2. Referenced (by ID `ADR-NNNN` OR by named constraint term) in ≥ 2 `implementation.md` files in current tree.
3. No `## Cross-references` entry pointing to a newer ADR partially superseding it.
4. NOT named in any pivot log's `## Open items left after pivot` as candidate for further reversal.
5. NOT named in user's "deliberately reopened" list at Step 2 checkpoint.

User can override LLM's classification — common reasons: "this ADR was rushed, I want to re-grill" → demote to Reviewable; "this ADR's rationale matters more than I marked, lock it" → promote to Sticky.

### Reviewable tier — soft references, may revisit

ANY ONE of these signals demotes from Sticky to Reviewable:

- `## Status: Draft` or `Proposed`
- `## Status: Partially Superseded by ADR-NNNN` (a partial supersede is a signal the decision wasn't quite right)
- Referenced in only 1 implementation.md (low usage might mean stale)
- Last modified within the previous iteration's lifecycle (recent change = decision still settling)
- Mentioned in pivot log "Open items" as candidate for further pivot

### Deprecate tier — drop without replacement

User decides at Step 2 checkpoint that the ADR should be dropped — but **no new ADR will replace it** (otherwise that's `/pivot-design` territory). Triggers:

- The problem the ADR solved no longer exists (architecture evolved past it).
- The decision was over-specified — team wants implementer freedom restored.
- A higher-level decision (in another ADR or in CHARTER's Architecture sketch) made this one redundant.
- LLM flags "Accepted but 0 references after N iterations" (dead letter) and user confirms it was speculative.

**Distill mechanically edits** the ADR's `## Status` line:

```markdown
## Status
Accepted — <original date>
**Deprecated — <today's date>, reason: <one-line rationale from user>**
```

ADR file is **not deleted** — audit trail preserved. ADR is NOT carried into CHARTER (neither Sticky nor Reviewable table).

### Supersede vs Deprecate vs Reviewable — pick by "what replaces it?"

| Question | Answer | Tier |
|---|---|---|
| What replaces this decision? | A new ADR with a different decision | Not Deprecate — use `/pivot-design` instead; it writes new ADR + sets old to `Superseded by ADR-NNNN` |
| What replaces this decision? | Nothing — implementer should choose freely now | **Deprecate** |
| What replaces this decision? | We're not sure — next iteration's grill should decide | **Reviewable** |
| What replaces this decision? | Same decision, holds | **Sticky** |

Deprecation is **the rare outcome**. > 2-3 Deprecates per iteration = signal that the pipeline is over-flagging items as ADR-worthy at decompose / to-implementation time. Surface to user as a meta-observation.

### Superseded tier — historical only (already done by /pivot-design)

`## Status: Superseded by ADR-NNNN` (full supersede). Already marked by a prior `/pivot-design` invocation. NOT carried forward in CHARTER. The newer ADR replaces it; the older one stays in `docs/adr/` for audit trail but is invisible to next iteration's primer. Distill does not re-touch these.

### Edge cases

| Situation | Classification |
|---|---|
| ADR Accepted but never referenced in any implementation.md (dead letter) | **Reviewable** + flag in user checkpoint: "Was this ADR actually applied? Reopen, supersede, or Deprecate?" |
| ADR Draft for ≥ 2 iterations (never moved to Accepted) | **Reviewable** + recommend grill in next iteration; or Deprecate if no longer relevant |
| Two ADRs with overlapping decisions (e.g., one general + one specific) | Both Sticky if both still referenced; flag for user — they may want to Deprecate one or consolidate via `/pivot-design` |
| ADR referenced by 5+ files but with `Partially Superseded` marker | **Reviewable**; partial supersede + heavy usage = the decision is structurally important AND currently in flux. Highest-priority for user attention. |

## Lesson extraction rules

Sources, in order of priority:

### 1. Cross-cutting ADR candidate clusters (highest priority)

From `IMPLEMENTATION-DAG.md ## Cross-cutting ADR candidates` section. Each cluster that took multiple iterations to crystallize is a lesson — the previous decomposition didn't surface this dependency early enough.

**Lesson form**: "Decompose-design root-level self-grill should explicitly enumerate {{category}} decisions to catch them in iteration 1."

Example (from cdc retrofit experience): "Decompose-design root self-grill missed `applier process placement` as a category-5 decision — buried in Non-Purpose. Lesson: enumerate process-placement / language-placement decisions explicitly during root self-grill."

### 2. Implementation-Driven Design Changes (medium priority)

From every `implementation.md ## Implementation-Driven Design Changes` section. These document constraints discovered DURING grounding — i.e., things `decompose-design` couldn't have anticipated without code.

**Lesson form**: "Grounding-time constraint {{description}} could have been caught earlier by {{specific decompose-design or to-implementation step}}."

Skip if the constraint was already absorbed into a sticky ADR (then the lesson is "ADR-NNNN, hold").

### 3. Retrofit-pass markers (low priority)

From `## Code Grounding Log` retrofit markers. Each retrofit indicates the original implementation.md missed something. If ≥ 3 retrofits per leaf, the leaf's design probably was insufficient.

**Lesson form**: "Leaf {{name}} needed N retrofit passes — its design.md was missing {{what category of detail}}."

### 4. Pivot log lessons (lowest priority — already explicit lessons)

From `docs/design/pivots/*.md ## Open items left after pivot` sections. These are issues already escalated; lessons are "the pivot itself was needed because…".

**Lesson form**: "Pivot {{slug}} happened because {{root cause}}. Next iteration should {{specific prevention hint}}."

### Deduplication

After extracting candidates from all 4 sources, dedupe by topic. Keep the version with the strongest evidence (highest source priority + most specific "catch next time" hint).

### Cap at 7

If > 7 candidate lessons, rank by:
1. Cross-cutting impact (affects ≥ 2 leaves) — keep
2. Architectural category (1/4 foundational > 5 novel-infra > 3 user-facing > 2 identifier) — keep
3. Source priority (Cross-cutting cluster > Implementation-driven > Retrofit > Pivot)

Drop the tail; the surviving 7 should be the highest-ROI guidance for iteration N+1.

### Anti-patterns (do NOT emit as lessons)

- "Don't forget to write tests" — too generic; not iteration-specific.
- "ADRs should have rationale" — that's already encoded in ADR-TRIGGERS / grill-with-docs.
- "Don't decompose too shallow" — vague; doesn't tell next iteration what to do differently.
- Verbatim copy of a retrofit marker — distill the **takeaway**, not the diff.

Good lesson form (concrete + actionable):

> 5. **Registration-point files are not boundary problems**
>    - Missed by: design-review (A) check classified Makefile / DefaultRoutines / _PG_init overlaps as `[BLOCKING]` boundary leaks
>    - Catch next time: design-review (A) needs an "additive registry" carve-out — additive append-only edits to shared registries are advisory, not blocking
>    - Source: `IMPLEMENTATION-DAG.md:30-44` analysis; pivot log `2026-05-15-applier-on-mcs.md` consequences

Bad lesson form (vague):

> 5. **Don't over-flag boundary leaks**
>    - We had too many false positives last iteration.

The bad one gives the next iteration nothing actionable.

## When user adjusts at Step 2 checkpoint

Acceptable user overrides:

- **Promote Reviewable → Sticky** when user has out-of-band confidence (e.g., team consensus this ADR is solid even if undocumented).
- **Demote Sticky → Reviewable** when user wants the next iteration to revisit (typically because they suspect the original rationale was weak).
- **Add to "Deliberately reopened"** even for items that LLM classified Sticky.
- **Drop from charter entirely** if user judges the ADR is so foundational it's now infrastructure (e.g., "everyone knows we use FDB"); rare.

Unacceptable user overrides:

- Promote a `Superseded` ADR to Sticky (the newer ADR is the truth).
- Demote a Draft ADR that hasn't been touched in 2 iterations to "carried forward" without grilling — it must be either Accepted via grill or dropped.

When user disagrees with LLM's classification, the user's decision wins, but the override + reason go into CHARTER frontmatter `based-on` or as a footnote — future readers can reconstruct.
