# implementation.md Template

Every `implementation.md` produced by this skill uses this exact structure. Do not invent sections; do not omit sections. The audience is an AFK Claude Code agent — every entry must be operational, not narrative.

## Template

```md
---
spec-version: 6
produced-by: to-implementation
produced-at: {ISO 8601 UTC, e.g. 2026-05-14T10:30:00Z}
phase: {N if PHASE.md exists; omit otherwise}
phase-status: {full | partial; omit if PHASE.md absent}
---

# {Leaf Name} — Implementation

## Status

`ready` | `partial`

## Blocked on

(Required when Status = partial. Otherwise omit.)

- {Specific unresolved item} — {why blocked, what's needed to unblock}

## Implementation-Driven Design Changes

(Optional. Include only if grounding revealed a constraint that altered the design — e.g., a path the design hypothesised turned out to be infeasible against existing code. Otherwise omit.)

- {Discovered constraint, with grounding evidence: `file:line`} → {resulting design lock or change}
- `design.md` updated: {one-line description; ideally a commit hash or paragraph reference}

## Code Grounding Log

For this implementation prep, the following was read or grep'd:

- `src/foo.c:1-200` (read) — confirmed `Add/Remove` API shape; relevant entry at L126
- grep `WrapperDesc` → 12 hits in `plugins/catalog/rpc/`; read `rpc_wrapper.go` (full)
- `src/bar.go` (read) — prior art for goroutine + GUC wiring

(Minimum: ≥ 3 greps, ≥ 3 file reads, ≥ 1 prior-art match.)

## Files to Modify

Anchor format: `file:line @ symbol` per [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md). Symbol is identity; line is hint.

| File:line @ symbol | What |
|---|---|
| `src/foo.c:126 @ canArchive` | Add fanout-progress check inside `TxnArchiveManager.canArchive` |
| `src/init.go:88 @ RegisterHandlers` | Register new RPC handler `gpdb-replication.{Pull,Ack,Register,Unregister}` |

(Each `file:line` must have been Read during grounding. If insertion point unknown → put in `Blocked on`, not here.)

## Files to Create

| File | Key types / functions | Purpose |
|---|---|---|
| `src/replication/fanout_worker.go` | `FanoutWorker` struct; `func (w) Run(ctx)`; `func (w) processOne(tx) error` | Leader-only goroutine reorganizing OBC → outgoing buffer; idempotent across restart |
| `src/replication/rpc.go` | `PullHandler`, `AckHandler`, `RegisterHandler`, `UnregisterHandler` | Wrap with existing `WrapperDesc`; register at init |

(Key surface only — 3-7 types/functions/signatures. Never full bodies. **If a leaf needs > 7 signatures, the leaf is probably too big — loop back to `/decompose-design` and split.**)

## Prior Art (mirror this)

- `src/inval/ipc_invalmsg.go:200` — similar outgoing-buffer pattern with watermark. **Mirror** the truncate-via-min-ack pattern. **Differ** in per-tenant subspace prefix and `OutOfRange` semantics.
- `src/wal/change_reader.go` — cursor-pull pattern; replication-applier should follow this loop structure. **Mirror** retry+ack semantics.

(Every `Files to Create` entry needs ≥ 1 prior-art reference, OR an explicit `(no close prior art)`.)

## Build / Test / Run

```bash
# Build
make -C catalog_server                                            # (verified)
make -C database all                                              # (assumption)

# Unit test
go test ./plugins/catalog/replication/... -run TestFanoutWorker   # (assumption)

# Local smoke
./scripts/dev-cluster up                                          # (needs human confirm)
./bin/cdc-cli mirror create --src=... --dst=...                   # (needs human confirm)
```

(Every line tagged exactly one of `(verified)` / `(assumption)` / `(needs human confirm)`. No untagged commands.)

## Acceptance Criteria

(In-scope items for current phase only — if `PHASE.md` exists and this leaf is `partial`, only in-scope items appear here. Deferred items go to `## Phase <N+1> Acceptance Criteria (deferred)` below.)

- [ ] `RegisterSubscriber(t, "m1", init=current_max_walkey)` returns OK
- [ ] After N OBC commits, `Pull(t, "m1", N, max=100)` returns N items with strictly increasing versionstamp
- [ ] Killing `fanout-worker` mid-batch and restarting: `fanout_progress` does not regress and no duplicate outgoing entries are written
- [ ] `TxnArchiveManager.canArchive` returns false when `fanout_progress < walkey_version` of candidate
- [ ] OBC step 11 hot path: zero additional FDB writes (verify via FDB write counter or mocked KV store)

(Each criterion is yes/no checkable, no "and also Y" conjunction, no compound scenarios. The implementing agent translates these 1:1 into test cases.)

## Phase {N+1} Acceptance Criteria (deferred)

(Optional — only present when `PHASE.md` exists AND this leaf is `partial`. Stubs for items deferred to the next phase. Each item: brief description + target phase + 1-line rationale. NOT grounded with `file:line` anchors — those happen when `/phase` promotes the item to in-scope and `/to-implementation` re-runs.)

- [ ] {deferred criterion description} — target: phase **{N+1}**. Rationale: {1-line, e.g., "Pause/Resume CLI defers to phase 2; phase 1 ships Create/Delete only"}.
- ...

(If this leaf is `full` in current phase, OR PHASE.md is absent, OMIT this section entirely.)

## Cross-Phase Invariants Honored

(Optional — only present when `PHASE.md` exists AND ≥ 1 invariant from PHASE.md `## Cross-phase invariants honored` names this leaf or its modules. Each entry: verbatim invariant text + 1-line statement of how this leaf's `Files to Modify` / `Files to Create` preserve it.)

- **{invariant verbatim from PHASE.md}** — preserved by: {1-line, e.g., "`mirror_meta` KeyBuilder (Files to Create #2) declared as composite `(mirror_id, source_tenant)` though phase 1 uses `source_tenant=default` literal — not bare `mirror_id` key"}.
- ...

(If no invariant from PHASE.md applies to this leaf, OMIT this section.)

## Depends on (other leaves)

### Build-time dependencies

(Hard deps: X must merge before this leaf can be compiled or its tests can pass. **Only these become DAG edges.** A clean test: "would the implementation compile and its unit tests link if X were not yet merged?" If no → build-time.)

- `subscriber-registry` — provides `HasActiveSubscriber` + `AckUpTo` interfaces; without these symbols this leaf won't link.

### Runtime pairings

(Not build deps. System-level couplings that don't block compilation. Listed for orchestration/observability; **not** edges in the DAG and **not** considered by `/to-tickets` ordering.)

- `pull-rpc-handler` — consumer of the outgoing buffer this leaf writes; coordinated at runtime via the shared chunk schema, not via a build-time symbol dependency.

(Real leaf names from the same design tree. `None` is valid for either subsection. If both are empty → leaf has no inter-leaf relationships.)

## Convergence Check

- [ ] Grounding Log meets minimum (≥ 3 greps / ≥ 3 reads / ≥ 1 prior-art match)
- [ ] Files to Modify all verified (each Read during grounding) AND fingerprinted (`@ <symbol>`)
- [ ] Files to Create has 3-7 skeleton signatures per file
- [ ] Prior Art covers every new file (or explicit `(no close prior art)`)
- [ ] Build / Test / Run every line tagged `(verified)` / `(assumption)` / `(needs human confirm)`
- [ ] Acceptance Criteria atomic and independently testable
- [ ] Depends on properly split into `### Build-time dependencies` and `### Runtime pairings`; build-time items pass the "won't link without it" test
- [ ] ADR candidates surfaced — Open Items reviewed; each tag carries one of `(foundational)` / `(cross-leaf)` / `(user-facing)` / `(leaf-local)` / `(uncertain)` per [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) "Tagging convention"; bare `[ADR candidate]` is forbidden
- [ ] Status field matches reality (`ready` or `partial` + `Blocked on`)
- [ ] **Phase-aware (when PHASE.md exists)**: frontmatter `phase` + `phase-status` filled; Acceptance Criteria contains only in-scope items per PHASE.md; if `partial`, `## Phase N+1 Acceptance Criteria (deferred)` lists every deferred item with target phase + rationale; if any PHASE.md cross-phase invariant names this leaf, `## Cross-Phase Invariants Honored` section is present + cites each applicable invariant verbatim with preservation statement
```

## Rules

- **No untagged anchors.** Every `file:line`, command, prior-art reference must be either verified or explicitly marked as assumption / TBD.
- **Anchor format** for all code citations (Files to Modify, Prior Art, Code Grounding Log) follows [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md): `file:line @ symbol`, symbol is identity, line is hint. Drift severity matrix and ±20-line tolerance defined there.
- **Skeleton, not body.** `Files to Create` shows what types and functions the file contains, not their implementation. 3-7 signatures per file; > 7 → re-decompose.
- **Atomic acceptance criteria.** No "X then Y" conjunctions; the agent should be able to write one test per criterion.
- **Honest status.** `partial` + `Blocked on` is preferred to `ready` with hidden gaps.
- **Surface design feedback.** If grounding revealed a design-level constraint (e.g., the planned path is blocked by existing code), use the `## Implementation-Driven Design Changes` section to record the discovery + the design lock, and update `design.md` accordingly.
- **Flag ADR candidates with qualifier** per [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md). Every Open Item touching the 5 categories gets one of `[ADR candidate (foundational)]` / `(cross-leaf)` / `(user-facing)` / `(leaf-local)` / `(uncertain)`. Bare `[ADR candidate]` without a qualifier is forbidden — picking a qualifier forces the producer to think about downstream severity (foundational/cross-leaf/user-facing = `[BLOCKING]`; leaf-local/uncertain = `[ADVISORY]`). Under-tagging is still the primary failure mode; when in doubt, escalate to a higher-severity qualifier and let `/grill-with-docs` downgrade.
- **Cross-language build deps** use the codegen / shared-header / static-lib rules in [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md) "Cross-language dependency classification". RPC protocol agreement = runtime; codegen consumption = build-time.
- **Foundational type ownership**: when a new shared type is used by multiple sibling leaves, follow [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md) "Foundational type ownership". Mark the producer's `Files to Create` entry with `(foundational — owned by this leaf, used by: <siblings>)`. Ambiguous ownership → surface as `[ADR candidate (cross-leaf)] foundational type ownership`.
- **Leaf-name vocabulary.** `Depends on` uses the same leaf names that exist as directories under `docs/design/`.
- **Build-time vs runtime dependency split.** `## Depends on` must split into `### Build-time dependencies` (true compile/link-time hard deps — these become DAG edges) and `### Runtime pairings` (system-level couplings that don't block compilation). Mixing them creates false DAG cycles. Apply the "won't link without it" test to decide.
