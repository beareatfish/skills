# IMPLEMENTATION-DAG.md Format

Produced by `to-implementation` Step 6 when all leaves are converged. Lives at `docs/design/IMPLEMENTATION-DAG.md`.

## Template

```md
# Implementation DAG — <root feature>

## Build context

(Tree-wide anchor. `/to-build` reads this in pre-flight and refuses on mismatch. Per-leaf overrides — if a leaf targets a different repo / branch / env — go in that leaf's `implementation.md` under `## Build / Test / Run` with an explicit note.)

- **Target repo**: `git@github.com:acme/catalog.git` (local path on dev: `~/workspace/catalog`)
- **Target branch**: `main` (feature branches: `cdc/<leaf-name>` off `main`)
- **Build env**: host toolchain — Go 1.22, gcc 13, `make` (no Docker required). Verified on macOS 14 + Ubuntu 22.04.
- **Build method**: `make -C catalog_server` (server) and `go build ./...` (plugins). CI uses `.github/workflows/ci.yml`.
- **Deploy env**: dev cluster via `scripts/dev-cluster up` (single-node FDB + catalog binary). Staging via Helm chart `charts/catalog`. No prod deploy from this branch policy.
- **Deploy method**: `helm upgrade --install catalog charts/catalog -n catalog-staging` for staging; dev is local-only.

(Each field must be either concrete or explicitly `N/A` with one-line reason — `N/A — library leaf, no deploy` is acceptable, blank is not.)

## Topological order

(Blocker-first. `/to-tickets` should publish in this order so each `Blocked by` references a real issue.)

1. subscriber-registry
2. table-subscription
3. fanout-worker
4. pull-rpc-handler
5. ...

## Leaf Status

(One row per leaf. `Layer: unit | shipped` per [OBLIGATIONS.md OBL-01](../pipeline-shared/OBLIGATIONS.md) — keeps git-state ↔ DAG consistent. Lazy-fill: leaves without `Layer` default to `unit` until OBL-01 sweep promotes them.)

| Leaf | Status | Layer | Updated | Notes |
|---|---|---|---|---|
| subscriber-registry | done | unit | 2026-MM-DDT... | ... |
| ... | ... | ... | ... | ... |

## Adjacency list

- subscriber-registry → (none)
- table-subscription → (none)
- fanout-worker → subscriber-registry, table-subscription
- pull-rpc-handler → subscriber-registry, fanout-worker
- ...

## Mermaid

\`\`\`mermaid
graph TD
  subscriber-registry --> fanout-worker
  table-subscription --> fanout-worker
  subscriber-registry --> pull-rpc-handler
  fanout-worker --> pull-rpc-handler
\`\`\`

## Partial leaves

None.

(Or, when some leaves are partial:)

- `<leaf-name>` — Blocked on: <one-line summary of why not yet handoffable>

## Cycles

None.

(Or, when cycles exist:)

- `<leaf-a>` ↔ `<leaf-b>` (sibling-overlap — investigate via `/decompose-design`)
```

## Rules

- Leaf names match directory names under `docs/design/`.
- Adjacency edges come **only** from each leaf's `### Build-time dependencies` subsection — `### Runtime pairings` entries are **not** edges and do not appear in the DAG. No inference beyond what implementation.md files state.
- Cycles must be surfaced explicitly — silently dropping a back-edge to break a cycle is forbidden. A cycle is always a real design problem.
- Partial leaves stay in the topological order at their natural position; the orchestrator decides whether to skip or wait.
- **Build context is required**, not optional. `/to-build` refuses any leaf whose `IMPLEMENTATION-DAG.md` is missing the `## Build context` block or has blank fields. The block is the single source of truth for *where this design's code lives* and *how it gets built and deployed*; without it AFK execution can't verify it is operating on the right repo / branch / environment.
- **`Layer` field on `## Leaf Status` rows** — 2-tier `unit | shipped`. `unit` = code on feature branch only; `shipped` = leaf's `Files to Modify` + `Files to Create` paths' latest commits all reachable from `main`. Promotion handled by [OBLIGATIONS.md OBL-01](../pipeline-shared/OBLIGATIONS.md); legacy rows without `Layer` field default to `unit`. Other layer concepts (e.g., `integration-done`) are internal to `pivot-design` Step 0.5's done-gate triage — they do not live in DAG.
