# Anchor Format — `file:line @ symbol`

The unified format used whenever any pipeline doc (`design.md`, `implementation.md`, `CODEBASE-SURVEY.md`, ADRs that cite code, Code Grounding Logs, Prior Art references) points at a location in code.

## Format

```
<file>:<line> @ <symbol>
```

Or, for ranges:

```
<file>:<line-start>-<line-end> @ <symbol>
```

Examples:

- `plugins/catalog/src/catalog/access/archive_routines.go:15-20 @ DefaultRoutines`
- `database/contrib/storage_am/backend/replication/hd_data_sync.c:796 @ sync_oss_data_files_internal`
- `src/replication/fanout_worker.go @ FanoutWorker (new)` (file doesn't exist yet)

## Semantics

- **`symbol` is the identity.** When verifying an anchor against current code, grep for `symbol` first; the line is just where the producer last saw it.
- **`line` is a hint, not a contract.** Code moves between when a doc is produced and when it's consumed. The line range tells the consumer where to start reading.
- **Prefer ranges over points.** `:15-20` (function body) is more drift-tolerant than `:15` (single line). Use a point only for entities that are single-line declarations (e.g., a constant, a one-line struct definition).

## When to omit line

- The symbol is unique-in-repo and trivially greppable: `internal/util/helper.go @ ParseConfig` is acceptable if `ParseConfig` only appears once.
- The file doesn't exist yet (Files to Create): `src/foo.go @ NewThing (new)` — line meaningless.

For long files or non-unique symbols, always include line.

## Drift handling

Line will drift. The fingerprint protocol handles this mechanically:

### Producer time (e.g., `/to-implementation` writes the anchor)
Grep for `symbol`, find its current location, record line range it spans.

### Consumer time (e.g., `/to-build` reads the anchor before editing)
Re-grep for `symbol` near the cited line range, then apply the **drift severity matrix**:

| Cited | Found | Severity | Action |
|---|---|---|---|
| `foo.c:135 @ canArchive` | `foo.c:135 canArchive` | none | proceed |
| `foo.c:135 @ canArchive` | `foo.c:142 canArchive` | **soft** (within ±20) | auto-update anchor in-doc; log under `#### Drifts encountered` |
| `foo.c:135 @ canArchive` | `foo.c:250 canArchive` | **moderate** (> ±20 but still in same file) | pause; surface to user; decide update vs escalate |
| `foo.c:135 @ canArchive` | (not found in `foo.c`) | **hard** | escalate to `/to-implementation` for re-grounding (DRIFT-PROTOCOL category 1) |

The ±20 line tolerance is the canonical threshold. Skills MAY widen it if a leaf is known to touch a large file undergoing heavy churn, but should record the widening in the doc.

### Symbol-not-in-cited-file but found elsewhere
Treat as **hard** drift — the symbol moved files, which means the producer's assumption may be wrong. Don't silently update; escalate.

## Range vs point quick reference

- `:15 @ DefaultRoutines` — single-line declaration; pointed at the declaration row
- `:15-20 @ DefaultRoutines` — function body; the full block
- `:135-139 @ canArchive` — specific code block within a longer function (e.g., where a new hook will be inserted)
- `:1-200 @ NewTxnLogArchiverRoutine` — broad file region (use sparingly; prefer narrower)

## Anti-patterns

- `foo.c:135` (no symbol) — line alone, no fingerprint, fails verification on any drift
- `@ canArchive` (no file:line) — symbol alone, ambiguous if it appears in multiple files
- `foo.c:135 (canArchive)` — parentheses instead of `@` — non-standard, breaks grep-by-format
- Stale anchor never re-verified — see "freshness" in [SPEC-VERSION.md](./SPEC-VERSION.md) for retrofit-pass markers
