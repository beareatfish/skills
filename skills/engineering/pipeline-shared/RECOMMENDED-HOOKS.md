# Recommended Hooks (optional, project-level)

**Scope**: this file lists optional Claude Code hooks (`.claude/settings.json`) that a project can install to **shift mechanical convergence checks left** — from "next pipeline skill discovers the error" (hours / days / weeks later) to "file save / commit time" (immediate, same context).

Skills cannot install hooks themselves — hooks live in `settings.json`, which is project state. This doc is a **menu**, not a mandate. Pick what your project's drift history justifies.

## What hooks buy

The architectural property: **hooks fire deterministically on the events they're bound to.** LLM self-check (the current convergence-checklist approach in every pipeline SKILL) fires only when the LLM remembers to verify a given item — no firmware guarantee.

The practical effect: errors that get caught at write/commit time get fixed **while the context for fixing them is still warm.** Errors caught at "next pipeline skill" time require reopening the leaf, re-orienting, sometimes re-grounding — costlier even if the actual fix is the same.

**Caveat**: hook ROI depends on how often the LLM actually misses the mechanical check in inline self-grading. If miss rate is < 1% the hook is mostly tax (maintenance + occasional false positive). If miss rate is ≥ 10% the hook pays for itself on the first save it catches. **Pick hooks based on errors you've actually observed recurring in this project's pipeline history, not aspirationally.**

## Candidate hooks

### 1. ANCHOR format validator (`PostToolUse` on Edit/Write)

**What it catches**: `implementation.md` entries that use `file:line` without the mandatory `@ symbol` suffix per [ANCHOR.md](./ANCHOR.md).

**When**: every Edit/Write to a path matching `docs/design/**/implementation.md`.

**Logic** (sketch): grep the file for lines matching `` `[a-zA-Z0-9_./-]+:\d+`(?!.*` @ ) `` under `## Files to Modify` or `## Files to Create`. Non-empty result = block the save with the offending lines.

**Without hook**: malformed anchor sits until `/to-build` pre-flight fingerprint check (DRIFT-PROTOCOL category 1) → escalates back to `/to-implementation` → round trip.

**Trade-off**: needs the regex to keep pace with ANCHOR.md format evolution. Cheap to maintain (one regex per pipeline version).

### 2. spec-version frontmatter validator (`PostToolUse` on Edit/Write)

**What it catches**: produced docs missing or malforming the `spec-version` integer frontmatter required by [SPEC-VERSION.md](./SPEC-VERSION.md).

**When**: every Edit/Write to paths in the table at SPEC-VERSION.md "Where it applies" (`design.md`, `implementation.md`, `IMPLEMENTATION-DAG.md`, `CODEBASE-SURVEY.md`).

**Logic**: parse the YAML frontmatter; if `spec-version:` is absent or non-integer, block the save with the missing field name.

**Without hook**: missing frontmatter is detected at the **next** skill invocation's Resume Detection — the doc gets flagged as work-item, augment runs, the missing frontmatter gets added eventually. The hook just makes it immediate.

**Trade-off**: low value if frontmatter is always written by skills (skills do write it). Higher value if humans hand-edit docs and forget. **Probably skip unless humans edit pipeline docs directly.**

### 3. ADR-candidate qualifier checker (`PreToolUse` on Bash for `git commit`)

**What it catches**: commits that contain `implementation.md` files with `[ADR candidate]` or `[ADR candidate (foundational|cross-leaf|user-facing)]` tags that haven't been resolved (i.e., no corresponding ADR file exists or the tag wasn't downgraded to `(leaf-local)` / `(uncertain)`).

**When**: PreToolUse on Bash commands matching `git commit*`.

**Logic** (sketch): grep all staged `*.md` for the blocking-qualifier tags listed in [ADR-TRIGGERS.md](./ADR-TRIGGERS.md). For each hit, check if `docs/adr/` contains an ADR whose `## Decision` references the same area (heuristic — exact match isn't required, but a recent ADR in the right ADR-TRIGGERS category should exist). Mismatch = block commit with the unresolved tags.

**Without hook**: caught by `/to-build` Convergence Check #7 — refuses `done` on the leaf, escalates to `/grill-with-docs`. Round trip.

**Trade-off**: the "ADR exists for this tag" check is heuristic — false positives possible. Set to **warn-not-block** initially; promote to block after tuning.

### 4. Execution Log freshness (`Stop` hook)

**What it catches**: sessions that modified `implementation.md` but did not append a new `### Run:` block to its `## Execution Log` (per [../to-build/EXECUTION-LOG-FORMAT.md](../to-build/EXECUTION-LOG-FORMAT.md)).

**When**: Stop hook (session end).

**Logic**: for every `implementation.md` modified during the session (git diff against session start), confirm the `## Execution Log` section gained a new `### Run:` heading. Mismatch = warn at session end with the file path.

**Without hook**: caught by `/verification-overview` or `/design-review` on the next pass, which surfaces as a three-way Status disagreement (Execution Log says one thing, DAG says another, frontmatter says a third). Cheap to fix mechanically, but the symptom is confusing for a reader.

**Trade-off**: false-positive risk if the session legitimately edited `implementation.md` for non-Run reasons (e.g., a `/to-implementation` augment pass adding new acceptance criteria). Configure to skip when the edit is from `/to-implementation` itself (PreToolUse marker, or check the diff for `## Code Grounding Log` additions = augment pass = no Run needed).

## When to install vs skip

| Signal | Recommended action |
|---|---|
| You've seen the same mechanical drift catch the same kind of file repeatedly across iterations | Install the matching hook |
| You've seen drift caught at `/to-build` / `/design-review` time but the **fix** is always a 1-line edit | Install the hook — the fix is cheap but the round trip is the cost |
| You've never seen the corresponding drift | **Skip.** Maintenance overhead without payback |
| Humans hand-edit pipeline docs (not just LLM) | Install hooks #1, #2 (cheap correctness floor) |
| Pure-LLM-managed pipeline | Hooks #1, #2 mostly redundant — skill SKILL.md already prescribes the format. Higher ROI on #3, #4 |

## How to install

Use the `/update-config` skill — it knows the `settings.json` schema, will pick the right scope (project vs user), and route hook scripts through `.claude/hooks/` directory.

This doc only describes **what** to install and **why**. The **how** is `/update-config`'s job.

## Cross-references

- [ANCHOR.md](./ANCHOR.md) — anchor format the hook #1 validates against.
- [SPEC-VERSION.md](./SPEC-VERSION.md) — frontmatter schema the hook #2 validates against.
- [ADR-TRIGGERS.md](./ADR-TRIGGERS.md) — tag taxonomy the hook #3 checks.
- [../to-build/EXECUTION-LOG-FORMAT.md](../to-build/EXECUTION-LOG-FORMAT.md) — format the hook #4 checks freshness of.
