# Pipeline Obligations

Cross-skill state-sync contracts. When canonical state X becomes stale relative to state Y (another canonical input or external signal), some skill must discharge the staleness. This file is the registry of such contracts.

## Discharge model — prelude sweep

Each owning skill, on invocation, runs an **obligation sweep** as part of its prelude (before main flow). The sweep:

1. Reads this file's `## Obligations` table
2. Selects rows where `Owner(s)` includes this skill
3. For each selected row, evaluates `Trigger` against current state
4. For each fired trigger, runs the `Discharge action`
5. Then proceeds with main flow

**Multi-owner allowed.** Parallel skill invocations are rare enough that we accept the residual race: first-to-discharge wins; the second observes no trigger fire (idempotent by design).

**What's NOT in scope here:**
- Within-skill convergence checks — those live in each skill's `CONVERGENCE-CHECKLIST.md`
- Within-doc shape rules — those live in each format spec's anti-patterns section
- Hook-based fast-paths — those live in [RECOMMENDED-HOOKS.md](./RECOMMENDED-HOOKS.md); hooks may discharge earlier, but the prelude sweep is still the canonical safety net

## Obligations

| ID | What | Trigger | Owner(s) | Discharge action |
|---|---|---|---|---|
| **OBL-01** | `IMPLEMENTATION-DAG.md ## Leaf Status` 行的 `Layer: unit\|shipped` 字段保持与 git 状态一致 | leaf 的 `Files to Modify` + `Files to Create` 路径**全部**最近 commit (`git log -1 --format=%H -- <path>`) 都 reachable from `main` (`git merge-base --is-ancestor <commit> main` exit 0) AND DAG 该行 Layer ≠ `shipped` | `to-build` (prelude), `pivot-design` (Step 0.5 prelude), `phase` (Step -1 pre-flight) | 把 DAG 该行 Layer 改 `shipped`；记入下个 commit。**git 不可达** (`.git` 不在 / no `main` ref / 路径不存在) → 跳过该 leaf + warn，**不 refuse 主流程**；各 owner spec 写明 fallback（to-build 继续；pivot-design Step 0.5 退回 user prompt；phase Step -1 仅按 VERIFICATION icon 判 close） |
| **OBL-02** | Pivot 后 DAG regen 不允许长期 defer | `docs/design/pivots/*.md` 最近一份 frontmatter `dag-regen-deferred-until: <YYYY-MM-DD>` 已过日期 AND DAG `produced-at` < pivot log `produced-at` | `to-implementation` (prelude), `to-build` (prelude), `pivot-design` (prelude on next invocation) | **Refuse 主流程**；surface "stale DAG from pivot <date>; run `/to-implementation` DAG emission first" |

## Field semantics

- **ID**: stable; once assigned, never re-numbered. Deprecated obligations get marked `[DEPRECATED]` in `What` column with reason; row not deleted (audit trail).
- **What**: the canonical state being tracked. Reference exact file + section.
- **Trigger**: machine-checkable condition — Boolean over filesystem mtimes / git state / file content patterns / frontmatter fields. **No LLM judgment.**
- **Owner(s)**: comma-separated list of skill names that include this OBL in their prelude sweep. First-to-discharge wins.
- **Discharge action**: what to do when trigger fires — write file / refuse / prompt user / surface warning. **Must be idempotent** (running twice = same end state). Specify failure-mode when discharge itself can't run (e.g., git not accessible).

## Adding a new obligation

Surface a candidate OBL when ALL three:

1. The state being kept fresh is **canonical pipeline input** (read by ≥ 1 other skill, not a terminal report)
2. The state's freshness depends on a trigger **external to its writer** (git event, sibling file's mtime, content of another doc) — not just "the writer should remember to update"
3. The check is **mechanical** — no LLM judgment

If LLM judgment is needed → that's a CONVERGENCE check inside the responsible skill, not an OBL.

If the writer can keep state fresh in its own flow without external trigger → that's the skill's own writeback responsibility, not an OBL.

If the cross-skill sync is between a writer and an ephemeral output (REVIEW.md / VERIFICATION.md / OVERVIEW.md) → no OBL needed (terminal reports regen on demand per pipeline ephemeral-output convention).

## Migration / legacy data

Existing canonical state without OBL-aware fields is **lazy-migrated**:

- Missing `Layer` field in DAG `## Leaf Status` rows → assume `Layer: unit` until OBL-01 sweep upgrades it
- Pre-OBL pivot logs without `dag-regen-deferred-until` frontmatter → treated as landed (no defer)
- First prelude sweep on each leaf / pivot log fills in missing fields via normal trigger/discharge

No retro-batch migration required.

## Relationship to RECOMMENDED-HOOKS.md

[RECOMMENDED-HOOKS.md](./RECOMMENDED-HOOKS.md) may include hooks that **fast-path** certain obligations:

- Post-merge git hook → discharge OBL-01 immediately on PR merge, no wait for next skill prelude
- File-watch hook on pivot log → flag OBL-02 trigger as soon as `dag-regen-deferred-until` written

Hooks are **advisory + per-developer**. The skill prelude sweep is the **canonical safety net + portable** — every project picks up obligations via the skill spec; hook setup is optional.
