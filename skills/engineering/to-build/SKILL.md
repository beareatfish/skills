---
name: to-build
description: Execute one `implementation.md` leaf in an AFK-disciplined way — verify dependency gates and `@ symbol` fingerprints, delegate red-green-refactor to `/tdd`, polish via `/simplify`, route failures through `/diagnose`, walk acceptance criteria as a binary checklist, escalate (never silently "make it work") on grounding drift per [DRIFT-PROTOCOL.md](./DRIFT-PROTOCOL.md), and write back an Execution Log + update `IMPLEMENTATION-DAG.md`. Use when user wants AFK execution of a leaf produced by `/to-implementation`, mentions "AFK build", "execute leaf", or wraps in `/loop /to-build` for unattended DAG completion.
spec-version: 1
spec-history:
  v1: 'initial release; pipeline-shared/ refactor (anchor format + spec-version frontmatter conventions)'
---

Shared protocols: [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md) (anchor format + drift severity matrix — used by pre-flight fingerprint check). [../pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on doc reads; consumes `implementation.md` spec-version on entry). [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (refuses leaf `done` when `[ADR candidate]` tags remain unresolved).

# To Build

Execute one `implementation.md` leaf with AFK discipline. **Most work is delegated** — this skill is a thin supervisor around `/tdd`, `/simplify`, `/diagnose`, `/grill-with-docs`, `/handoff`. Its unique value is: dep gating, fingerprint verification, drift escalation, acceptance walk, status writeback.

**One invocation = one leaf.** For tree-wide AFK, wrap with `/loop /to-build`.

## Pre-flight

### Resolve the leaf
- Explicit path arg → use that leaf directory.
- Otherwise → read `docs/design/IMPLEMENTATION-DAG.md`'s `## Topological order` + `## Leaf Status`; pick the first leaf in topo order that is **not yet `done`** AND whose hard deps are all `done`. If none qualifies, print "no ready leaves" and stop.

### Read context
`implementation.md`, sibling `design.md`, parent chain of `design.md` up to root, `CONTEXT.md`, `IMPLEMENTATION-DAG.md`, `CODEBASE-SURVEY.md`.

### Dep gate
Every hard dep listed in `## Depends on (other leaves)` must be `done` in `## Leaf Status`. If not → **refuse**, print blocking deps, suggest user run those first.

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
**Required**: invoke `/diagnose` (reproduce → minimise → hypothesise → instrument → fix). Diagnose results go to the Execution Log.

### When commands fail
Build/Test/Run commands tagged `(assumption)` / `(needs human confirm)` may fail. Tag the actual result in Execution Log (`promote to (verified)`, `failed with: ...`, `still-unverified`). Don't paper over a wrong `(assumption)`.

## Acceptance walk

After Green + Refactor, walk `## Acceptance Criteria` as a binary checklist:

- `[x]` — verified passing by a test that was just run
- `[!]` — failed; logged in Execution Log; leaf can't be `done`
- `[ ]` — unverified (test infeasible / harness missing); leaf can't be `done`

**No subjective `[x]`.** A criterion has a green test or it doesn't.

## Selective triggers

- **ADR write-back**: any Open Item tagged `[ADR candidate]` → after Green, invoke `/grill-with-docs` to write the ADR(s) to `docs/adr/`. Don't ship a leaf with unresolved ADR candidates.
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

**Never push through.** Honest STOP < fake green.

## Write back

### Append `## Execution Log` to `implementation.md`
Per [EXECUTION-LOG-FORMAT.md](./EXECUTION-LOG-FORMAT.md): timestamp + branch + commits + tests + acceptance walk + drifts + escalations + status decision.

### Update `IMPLEMENTATION-DAG.md`
Maintain a `## Leaf Status` section (create on first run if absent). For this leaf write one of:
- `done` — convergence checklist all `[x]`, acceptance all `[x]`
- `partial` — some `[!]` / `[ ]` with reasons
- `blocked` — escalation triggered, awaiting upstream

Include timestamp. After update, **echo the next ready leaf** for `/loop /to-build` or for the user.

## Convergence

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md). All boxes tick → `done`. Otherwise `partial` / `blocked` per allowed combinations table in that file.
