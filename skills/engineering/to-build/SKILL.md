---
name: to-build
description: Execute one `implementation.md` leaf in an AFK-disciplined way — verify dependency gates and `@ symbol` fingerprints, delegate red-green-refactor to `/tdd`, polish via `/simplify`, route failures through `/diagnosing-bugs`, walk acceptance criteria as a binary checklist, escalate (never silently "make it work") on grounding drift per [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md), and write back an Execution Log + update `IMPLEMENTATION-DAG.md`. Use when user wants AFK execution of a leaf produced by `/to-implementation`, mentions "AFK build", "execute leaf", or wraps in `/loop /to-build` for unattended DAG completion.
spec-version: 8
spec-history:
  v1: 'initial release; pipeline-shared/ refactor (anchor format + spec-version frontmatter conventions)'
  v2: 'pre-flight Anchor build context step; refuses on missing or mismatched repo/branch/build/deploy block in IMPLEMENTATION-DAG.md; adds drift category 6 + convergence check 11'
  v3: 'ADR-candidate tag qualifier-aware: refuses `done` only on (foundational|cross-leaf|user-facing) or bare tags; allows `done` with (leaf-local)/(uncertain) tags remaining. Requires to-implementation v5+ inputs.'
  v4: '(post-cdc-dogfood 2026-05-26) Scoped Run blocks allowed — `### Run: <ts> — (scope: AC<n>, ...)` marker; `#### Acceptance walk` becomes optional when scoped. New required `## Acceptance walk — current state (<date>)` top-level section when ≥ 1 scoped Run exists; consolidates per-Run walks + cross-source evidence (DAG smoke rows, ADR amendments); is the authoritative cumulative AC state. /to-build writeback step owns this section (in-place editable, single heading per leaf). See EXECUTION-LOG-FORMAT.md v2.'
  v5: 'Prelude OBL sweep step — reads pipeline-shared/OBLIGATIONS.md and discharges rows owned by to-build (currently OBL-01 DAG Layer field + OBL-02 stale-DAG-after-pivot refuse). Path A: Run-block `#### Status decision` no longer carries N/M totals; current-state section mandatory for any Run (full or scoped). See EXECUTION-LOG-FORMAT.md v3.'
  v6: 'Pending-premise ADR gate — pre-flight refuses when a cited ADR carries `Status: proposed` + non-empty `## Pending premises` (decompose-design v9 gear-2 output that /to-implementation v10 never flipped); Convergence #7 backstop. Closes the skip-station bypass: without it, skipping /to-implementation let AFK build ship leaves founded on unverified premises. Never verify-and-flip inline.'
  v7: 'AFK-throughput triad (umbrella2 2026-06-03/05 loop dogfood: 5 dep-gate overrides + 18 repeated command confirms + every-leaf-partial stalls). (1) Dep-gate symbol-level satisfaction — hard dep `partial` no longer auto-refuses: named imported symbols grep+build-verified on disk → proceed with Run-block note; unnamed or missing → refuse. (2) Build/Test/Run tag promotion in place on successful run — second sanctioned in-place edit; Run-block note remains the audit trail; never demote in place. (3) `partial (unit-ceiling)` status — zero [!] and all [ ] environment-gated → loop auto-continues; leaf selection skips unit-ceiling leaves. EXECUTION-LOG-FORMAT v4 (to-build v7+) updated accordingly.'
  v8: 'Seam-aware grounding + drift category 7 (umbrella2 2026-06-10 restore-filter drift postmortem: wire-up / e2e-smoke had no grounding contract, so AFK improvised a per-cluster filter that revived a reverted approach and put cleanup in the wrong module). (1) Seam-aware target — a run touching a seam loads its `docs/design/WIRE-CONTRACTS.md` section (`/to-implementation --wire`), feeding fingerprint/AC-walk/DO-NOT checks; `Seam-kind: dag-row` (target IS a non-leaf wire row) OR `leaf-internal` (normal leaf owning a cross-module/-language seam — the 2026-06-10 drift shape; leaf impl.md stays primary, contract adds the guardrail); detected seam with no contract → refuse (no free-hand seam build). (2) DRIFT-PROTOCOL category 7 — 7a ownership drift (edit adds 2nd owner for a single-owner behavior → fix at seam or /pivot-design), 7b reverted-approach revival (edit re-introduces a reverted/superseded ADR approach → STOP). (3) Symptom-vs-seam pre-check in "When tests fail" — before editing product code to pass a wire/e2e smoke, confirm harness orchestration order matches the contract; mis-ordered harness is a test bug.'
---

Shared protocols: [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md) (anchor format + drift severity matrix — used by pre-flight fingerprint check). [../pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on doc reads; consumes `implementation.md` spec-version on entry). [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (refuses leaf `done` when blocking-qualifier `[ADR candidate (foundational|cross-leaf|user-facing)]` or bare `[ADR candidate]` tags remain unresolved; `(leaf-local)` and `(uncertain)` are advisory and don't block `done`). [../pipeline-shared/OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md) — prelude sweep discharges OBL-01 (DAG `Layer` field) + OBL-02 (stale-DAG-after-pivot refuse). [../pipeline-shared/RECOMMENDED-HOOKS.md](../pipeline-shared/RECOMMENDED-HOOKS.md) — optional hooks #3 (ADR-candidate qualifier on commit) + #4 (Execution Log freshness on session stop) shift to-build's CONVERGENCE #6/#7 left from "next pre-flight" to "commit/session end".

# To Build

Execute one `implementation.md` leaf with AFK discipline. **Most work is delegated** — this skill is a thin supervisor around `/tdd`, `/simplify`, `/diagnosing-bugs`, `/grill-with-docs`, `/handoff`. Its unique value is: dep gating, fingerprint verification, drift escalation, acceptance walk, status writeback.

**One invocation = one leaf.** For tree-wide AFK, wrap with `/loop /to-build`.

## Pre-flight

### Obligation sweep (v5)

Read [../pipeline-shared/OBLIGATIONS.md](../pipeline-shared/OBLIGATIONS.md). Select rows where `Owner(s)` includes `to-build`. Currently:

- **OBL-02 first** — if latest pivot log frontmatter `dag-regen-deferred-until` past date AND DAG `produced-at` < pivot log `produced-at` → **refuse main flow** with the discharge action's surface message; user runs `/to-implementation` DAG emission to clear.
- **OBL-01 second** — for each leaf in DAG `## Leaf Status` with `Layer != shipped`, run the trigger check (`git log -1 --format=%H -- <each Files-to-Modify/Create path>` reachable from `main`). For passing leaves, write back `Layer: shipped` to that DAG row. git unreachable (`.git` missing / no `main` ref / path missing) → skip that leaf + warn; main flow continues.

### Resolve the leaf
- Explicit path arg → use that leaf directory.
- Otherwise → read `docs/design/IMPLEMENTATION-DAG.md`'s `## Topological order` + `## Leaf Status`; pick the first leaf in topo order that is **not yet `done`**, **not `partial (unit-ceiling)`** (unit-layer ceiling reached — nothing further achievable until an e2e environment lands or a human reopens the row), AND whose hard deps are each either `done` OR `partial` passing the dep gate's symbol-level satisfaction check (below). If none qualifies, print "no ready leaves" and stop.

### Seam-aware target (v8)
Check `docs/design/WIRE-CONTRACTS.md` (produced by `/to-implementation` wire mode) for a `## Wire item:` section whose seam this run touches. A seam contract comes in two `Seam-kind`s and both bind here:

- **`dag-row`** — the resolved target *is* the wire item (a non-leaf `## Leaf Status` row, no `design.md` / `implementation.md`). The contract section **is** this run's grounding source.
- **`leaf-internal`** — the resolved target is a normal leaf that owns a cross-module / cross-language seam (its contract names this leaf). The leaf's own `implementation.md` stays the primary grounding; the seam contract is loaded **additionally** as the category-7 guardrail. This is the shape the 2026-06-10 restore-filter drift took (`mirror-create-restore`: catalog-Go restore ↔ dbaas-Python `mirror_cleanup`) — a leaf build, not a standalone wire row.

In both cases: `### Anchors` feed the fingerprint check, `### Smoke acceptance criteria` feed the acceptance walk, and `### Behavior ownership` + `### DO-NOT` feed the [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md) category-7 check.

- **Contract present** → load it per its `Seam-kind` as above; everything else in this skill applies unchanged.
- **Contract absent** but the target is a detected seam (`dag-row` wire item, OR a leaf whose `## Files to Modify/Create` span ≥ 2 modules or ≥ 2 languages — `/to-e2e` seam detection) → **refuse**. A seam without a contract is exactly the ungrounded free-hand path category 7 exists to close. Tell the user to run `/to-implementation --wire` to ground it first. Don't build the seam from the DAG row / leaf doc alone.

### Read context
`implementation.md`, sibling `design.md`, parent chain of `design.md` up to root, `CONTEXT.md`, `IMPLEMENTATION-DAG.md`, `CODEBASE-SURVEY.md`.

### Anchor build context
Read `## Build context` from `IMPLEMENTATION-DAG.md` (format in [../to-implementation/DAG-FORMAT.md](../to-implementation/DAG-FORMAT.md)). The block names the **Target repo**, **Target branch**, **Build env + method**, **Deploy env + method** that this design tree is committed to.

- **Block missing or any field blank** → **refuse**. Print which fields are absent; tell the user to run `/to-implementation` (or hand-edit `IMPLEMENTATION-DAG.md`) to add the block before AFK execution. Drift category 6.
- **Target repo mismatch** (current `git rev-parse --show-toplevel` does not contain the cited remote, or the local path doesn't match) → **refuse**. Don't `cd` or `git clone` automatically — the user must confirm they're invoking `/to-build` against the right working copy.
- **Target branch mismatch** (current branch is not the target trunk and doesn't follow the stated feature-branch convention) → **refuse**. Suggest the expected checkout; never auto-switch — uncommitted work may be on the current branch.
- **Build env / method, Deploy env / method**: record as the operating envelope for this run. Any `(assumption)` / `(needs human confirm)` command in `Files to Modify`'s `Build / Test / Run` that contradicts these (e.g., assumes Docker when env says host-toolchain) → flag and route via drift category 6.

A leaf-level override (multi-repo or polyglot tree) lives in that leaf's `implementation.md` `## Build / Test / Run` with an explicit `# overrides DAG Build context: ...` comment. Without that comment, the DAG block is authoritative.

### Dep gate
Every hard dep listed in `## Depends on (other leaves)` must be `done` in `## Leaf Status`. When a hard dep is **`partial`** (including `partial (unit-ceiling)`), run the **symbol-level satisfaction check** before refusing:

- The dependency entry names the imported symbols / artifacts (per [GROUNDING-PROTOCOL](../to-implementation/GROUNDING-PROTOCOL.md) "Foundational type ownership", consumer entries name the imported symbol). For each named symbol: verify it exists on disk (grep the producer leaf's `Files to Create` / `Files to Modify` paths) AND the producer's code builds (build exit 0, or the symbol lives in a committed / generated artifact).
- **All named symbols land** → proceed; record `symbol-level dep satisfaction: <dep> partial, but <symbols> landed (grep + build verified)` in this Run block right after the build-context header.
- **Entry names no symbols, OR any symbol missing / build fails** → **refuse**, print blocking deps, suggest user run those first. If the entry lacks symbol names, also suggest a `/to-implementation` retrofit to name the imported symbols — without names the check can't be mechanical.
- **`blocked` deps always refuse** — blocked means an escalation is pending, not merely incomplete.

Rationale: umbrella2 loop dogfood (2026-06-03/04) — 5 of the loop's human interventions were exactly this judgment ("dep `partial` but `ReplicationSubspace` / codegen already landed, verified on disk"). The check is mechanical; the human shouldn't be the one running it.

### Pending-premise ADR gate
Grep this leaf's `design.md` + `implementation.md` for ADR references (`ADR-\d{4}` / `docs/adr/` paths). If any referenced ADR carries `Status: proposed` with a non-empty `## Pending premises` block (written by `/decompose-design`'s gear-2 ADR offering, meant to be verified + flipped by `/to-implementation` Convergence #8) → **refuse**. The leaf would be built on facts nobody verified. Print the ADR + its unverified premises; tell the user to run `/to-implementation` on this leaf — its grounding verifies the premises and flips the ADR to `accepted`, or escalates a refuted premise. **Never verify-and-flip inline here** — premise verification is judgment + trace work that belongs at a checkpointed station; AFK build must not self-authorize its own foundation.

### Fingerprint check
For every entry in `## Files to Modify` with `file:line @ symbol`: Read the file at the cited line range; confirm `symbol` is present at or adjacent. Mismatch → [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md) category 1. **Never silently update an anchor.**

All gates pass → proceed.

## Implementation (delegated)

### Red → Green → Refactor
Use `/tdd`'s red-green-refactor (see `../tdd/SKILL.md`). Treat each `## Acceptance Criteria` entry as a Red-phase test target — one criterion → one test, 1:1.

- **Red**: failing tests for all criteria first.
- **Green**: implement using skeletons in `## Files to Create` and patterns in `## Prior Art`. If you can't implement against the cited prior art, that's drift category 2 — escalate.
- **Refactor**: invoke `/simplify` on the changed set after green.

### When tests fail
**Forbidden**: modifying tests to pass, adding skip-flags, "I'll come back to this." 
**Required**: invoke `/diagnosing-bugs` (reproduce → minimise → hypothesise → instrument → fix). Diagnose results go to the Execution Log.

**Wire / e2e smoke failures — symptom-vs-seam pre-check first (v8)**: before editing any product code to make a failing wire/e2e smoke pass, run [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md) category-7's symptom-vs-seam check — confirm the smoke's orchestration order matches the wire contract's `### Orchestration order`. A mis-ordered harness is a **test bug**: fix the script, not the product. Only after the order is confirmed correct do you `/diagnosing-bugs` the product code — and any candidate fix is checked against the contract's `### DO-NOT` list (category 7a ownership, 7b reverted-revival) before it lands.

### When commands fail
Build/Test/Run commands tagged `(assumption)` / `(needs human confirm)` may fail. Tag the actual result in Execution Log (`promote to (verified)`, `failed with: ...`, `still-unverified`). Don't paper over a wrong `(assumption)`.

## Acceptance walk

After Green + Refactor, walk `## Acceptance Criteria` as a binary checklist:

- `[x]` — verified passing by a test that was just run
- `[!]` — failed; logged in Execution Log; leaf can't be `done`
- `[ ]` — unverified (test infeasible / harness missing); leaf can't be `done`

**No subjective `[x]`.** A criterion has a green test or it doesn't.

### Scope: full vs scoped run (v4)

If this invocation broadly touches the leaf (initial landing, major refactor, etc.) → walk every AC in this Run's `#### Acceptance walk` subsection — the full-Run shape from [EXECUTION-LOG-FORMAT.md](./EXECUTION-LOG-FORMAT.md).

If this invocation targets a known subset of ACs (closing a single carry-over, wiring one feature) → mark the Run header `(scope: AC<n>, ...)`; `#### Acceptance walk` becomes optional; **but then you must update the leaf's top-level `## Acceptance walk — current state (<date>)` section** with the new cumulative state. Don't leave a scoped Run without the current-state section — that creates the staleness gap discovered in the 2026-05-26 cdc dogfood (manifest-file-sync displaying `0/8 [x]` when actual was `6/8 [x]`).

### Unit-ceiling determination (v7)

After the walk: if there are **zero `[!]`** AND every `[ ]` carries an explicit **environment-gated** reason (needs e2e harness / live FDB / deploy env / integration-only counter), the leaf has reached its **unit-layer ceiling** — nothing further is achievable in the unit harness. Status decision is **`partial (unit-ceiling)`**, and under `/loop` the next ready leaf starts immediately — do NOT wait for user confirmation of an expected partial. An `[ ]` whose reason is "test not written yet" / "didn't get to it" is NOT environment-gated — that leaf is plain `partial` and stays in the queue. Rationale: umbrella2 dogfood — 46/49 ACs were e2e-gated, so every leaf's best unit-phase outcome was `partial`; without this status the loop stalled on each one asking a human "is this partial acceptable?".

## Selective triggers

- **ADR write-back**: any Open Item tagged `[ADR candidate (foundational)]` / `(cross-leaf)` / `(user-facing)` / bare `[ADR candidate]` → after Green, invoke `/grill-with-docs` to write the ADR(s) to `docs/adr/`. Don't ship a leaf with unresolved blocking ADR candidates. `(leaf-local)` and `(uncertain)` tags are advisory — leave them in place; they do not block `done`.
- **Security review**: if `Files to Modify` / `Code Touched` includes auth / crypto / RBAC / cross-cluster comm paths → invoke `/security-review` before declaring done.
- **Handoff**: if context usage ≥ 70% OR ≥ 3 leaves processed in this session → invoke `/handoff` and stop. Don't let context exhaustion corrupt work silently.
- **Lost in code**: if 3+ consecutive greps fail to locate position in system → invoke `/zoom-out` once; if still lost → escalate per drift category 4.

## Escalation

[DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md) governs. Summary:

| Drift category | Escalate to |
|---|---|
| 1. Fingerprint (line moved, symbol gone) | `/to-implementation` for re-grounding |
| 2. Prior art missing / unfit | `/to-implementation` |
| 3. Boundary violated | `/decompose-design` |
| 4. Architectural (shallow / tightly coupled) | `/improve-codebase-architecture` |
| 5. Test infeasible | mark `[ ]`; if ≥ 2 → leaf becomes `partial` |
| 6. Build context (missing block / wrong repo / wrong branch / env contradiction) | refuse pre-flight; user fixes `IMPLEMENTATION-DAG.md` or checks out the right repo/branch |
| 7. Documented-decision (wire/smoke: ownership drift / reverted-approach revival) | STOP; fix at documented seam, or `/pivot-design` if the seam itself is wrong |

**Never push through.** Honest STOP < fake green.

## Write back

### Append `## Execution Log` to `implementation.md`
Per [EXECUTION-LOG-FORMAT.md](./EXECUTION-LOG-FORMAT.md): timestamp + build-context header (repo / branch / commits / build env+method / deploy env+method) + tests + (acceptance walk — full Run only) + drifts + escalations + status decision.

### Update `## Acceptance walk — current state` (v4 — when scoped Runs exist)
If this Run is scoped, also update the leaf's top-level `## Acceptance walk — current state (<date>)` section per [EXECUTION-LOG-FORMAT.md](./EXECUTION-LOG-FORMAT.md). Single heading per leaf — bump the date, edit AC lines in place, refresh the `**Status**:` summary + `**Supersedes**:` clause. This is the **only** section in `implementation.md` that allows in-place edits — Run blocks remain append-only.

If this leaf has zero scoped Runs (all Runs are full), the current-state section is optional; latest full-Run walk is authoritative.

### Promote verified command tags (v7)

Any `## Build / Test / Run` command tagged `(assumption)` / `(needs human confirm)` that **actually ran and succeeded** in this Run: edit the tag in place to `(verified — <date> Run)`. The Run block's `#### Tests run` line records the promotion — that's the mandatory audit trail, so the flip is never silent. One success = promoted for all subsequent runs. Rationale: umbrella2 dogfood — 18 `docker exec` build commands were re-confirmed leaf after leaf because promotions lived only in Run-block notes while the body stayed `(needs human confirm)` forever. **Never demote `(verified)` in place** on a failure — log the failure in the Run block and surface; demotion is a judgment call.

In-place edits in `implementation.md` are sanctioned at exactly two targets: the current-state section (above) and these tag promotions. Run blocks remain append-only.

### Update `IMPLEMENTATION-DAG.md`
Maintain a `## Leaf Status` section (create on first run if absent). For this leaf write one of:
- `done` — convergence checklist all `[x]`, acceptance all `[x]`
- `partial` — some `[!]` / `[ ]` with reasons
- `partial (unit-ceiling)` — zero `[!]`, every `[ ]` environment-gated; unit-layer ceiling reached. Leaf selection skips it; reopens when an e2e environment lands (`/to-e2e` journeys) or a human edits the row back to `partial`
- `blocked` — escalation triggered, awaiting upstream

Include timestamp. After update, **echo the next ready leaf** for `/loop /to-build` or for the user.

## Convergence

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes tick → `done`. Otherwise `partial` / `blocked` per allowed combinations table in that file.
