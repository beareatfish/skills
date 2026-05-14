# Spec Version Protocol

Every doc produced by a pipeline skill carries a `spec-version` integer in YAML frontmatter. This enables **mechanical** drift detection across spec evolutions — no more "did the checklist item count change?" heuristics.

## Frontmatter format

At the top of every produced doc:

```yaml
---
spec-version: 4
produced-by: to-implementation
produced-at: 2026-05-14T10:30:00Z
---
```

Required field: `spec-version` (integer).
Recommended: `produced-by` (skill name), `produced-at` (ISO 8601 UTC).

## Where it applies

| Doc | spec-version frontmatter? |
|---|---|
| `design.md` (decompose-design) | yes |
| `implementation.md` (to-implementation) | yes |
| `IMPLEMENTATION-DAG.md` (to-implementation Step 6) | yes |
| `CODEBASE-SURVEY.md` (decompose-design Step 0) | yes |
| Execution Log section appended by /to-build | runs inherit the implementation.md's version |
| `CONTEXT.md` | no — managed by grill-with-docs separately |
| `docs/adr/*.md` | no — ADRs don't migrate |

## Each skill declares its current spec-version

In `SKILL.md` frontmatter:

```yaml
---
name: to-implementation
description: ...
spec-version: 4
---
```

This is the version the skill produces. When the skill is upgraded, this bumps.

## Drift detection

On invocation, for each candidate work item (design.md / implementation.md / etc.):

1. Read the doc's `spec-version` from its frontmatter.
2. Read the skill's own `spec-version` from `SKILL.md` frontmatter.
3. Compare integers:
   - `doc == skill` → no drift, normal resume.
   - `doc < skill` → **spec drift**, treat as work item, augment per Augment-Don't-Rewrite (preserve content; add what new spec requires; bump frontmatter).
   - `doc > skill` → **skill out of date**, stop and alert user; don't downgrade docs.

This replaces the heuristic "checklist item count differs" check used before this protocol existed.

## Bump rules

**Bump (next integer):**
- New required section in a template
- Renamed section
- Changed required-field semantics (e.g., format of an entry inside a section)
- New convergence checklist item or removed item
- Trigger-list expansion or definition change that affects how items are passed/failed

**Don't bump:**
- Prose clarification of existing sections
- Tightened wording with the same intent
- Expanded examples
- New optional sections that don't affect resume behavior
- Internal refactoring that doesn't reach the output format

## Augment + bump

When a doc is augmented to a newer spec version:

1. **Update frontmatter** `spec-version` (replace old integer).
2. **Append a retrofit-pass marker** in the doc's grounding/audit section (per each skill's convention):
   ```
   - **Retrofit pass (2026-05-14, spec v3 → v4)**: {what was added}
   ```
3. **Preserve existing content** per the augment-don't-rewrite rule.

The retrofit marker is the audit trail. Multiple retrofits accumulate as separate marker lines — they're cheap and load-bearing for future maintainers tracing why the doc looks the way it does.

## Skill-level version history

Optional but recommended in `SKILL.md` frontmatter:

```yaml
---
name: to-implementation
description: ...
spec-version: 4
spec-history:
  v1: initial release
  v2: '@ symbol fingerprints + Convergence Check #8 ADR review'
  v3: 'Depends on split into Build-time / Runtime'
  v4: 'ADR trigger categories + cross-language deps + foundational type ownership'
---
```

`spec-history` is a YAML map. Reading the latest entry tells future maintainers (and LLMs) the most recent semantic change without reading git log.

## When two skills disagree on version

If a downstream skill expects a higher spec-version than the doc it's reading was produced under:

- **Auto-augment** if the skill's own `SKILL.md` references the upgrade path (typical case — e.g., `/to-build` reads an `implementation.md` at v3 but its own spec expects v4; if /to-implementation owns the v3→v4 upgrade, `/to-build` should pause and recommend running `/to-implementation` to retrofit first).
- **Block** if no clear upgrade path exists; surface to user.

Never silently consume an outdated doc — the missing features are likely load-bearing for the downstream skill.
