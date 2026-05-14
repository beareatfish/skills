# IMPLEMENTATION-DAG.md Format

Produced by `to-implementation` Step 6 when all leaves are converged. Lives at `docs/design/IMPLEMENTATION-DAG.md`.

## Template

```md
# Implementation DAG — <root feature>

## Topological order

(Blocker-first. `/to-issues` should publish in this order so each `Blocked by` references a real issue.)

1. subscriber-registry
2. table-subscription
3. fanout-worker
4. pull-rpc-handler
5. ...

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
