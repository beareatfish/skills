# Execution Log Format

After `to-build` executes a leaf, append `## Execution Log` to the leaf's `implementation.md`. Format is structured so a future agent or human can:

1. Resume cleanly when the leaf was left `partial` or `blocked`
2. Know which `(assumption)` / `(needs human confirm)` tags should be promoted to `(verified)` next pass
3. See actual commits / branches that landed this leaf

## Template

```md
## Execution Log

### Run: 2026-05-13T14:32:08Z
Repo: `git@github.com:acme/catalog.git` (working copy `~/workspace/catalog`) · Branch: `cdc/fanout-worker` (off `main`) · Commits: `abc1234..def5678` (4 commits)
Build env: host toolchain (Go 1.22, gcc 13) · Build method: `make -C catalog_server` · Deploy env: dev cluster · Deploy method: `scripts/dev-cluster up` (smoke only; no staging promotion this run)
Build context anchored to `IMPLEMENTATION-DAG.md` `## Build context` — matched.

#### Tests run
- `go test ./catalog/access/ -run TestFanoutWorker` — **PASS** (was `(assumption)` → promote to `(verified)`)
- `make -C catalog_server` — **FAIL** with `undefined: Routine`; was `(assumption)`; root cause: missing import; fixed in `bcd2345`
- `journalctl -u catalog --since "1 min ago" | grep replication-fanout` — **not run** (no systemd in dev env); leave as `(needs human confirm)`

#### Acceptance walk
- [x] `newReplicationFanoutRoutine` registered in `DefaultRoutines()` — verified by `TestFanoutWorker_Register`
- [x] Without active subscriber, routine no-ops — verified by `TestFanoutWorker_Idle`
- [!] OBC step 11 hot path: zero additional FDB writes — **could not verify**; no FDB write counter in unit harness; flagged for integration env
- [ ] Concurrent OBC during fanout — test not written; needs e2e harness

#### Drifts encountered
- `catobj_archive_txn.go:135 @ canArchive` — drift: line moved to `:138` after upstream merge `1234abc`; symbol unchanged. Updated anchor in implementation.md; verified by re-read.

#### Escalations
- Invoked `/grill-with-docs` for ADR-0003 on chunk encoding — written and accepted.

#### Status decision: `partial`
1 `[!]` + 1 `[ ]` in acceptance walk; needs integration-env follow-up before flipping to `done`.
```

## Rules

- **One `### Run:` block per `to-build` invocation.** Append, never overwrite. Multiple runs build a history (useful when a leaf goes `partial` → `partial` → `done` over several sessions).
- **Always include all four subsections** (Tests / Acceptance walk / Drifts / Escalations) even when "None."
- **Status decision line is mandatory** and must match the `## Leaf Status` written to `IMPLEMENTATION-DAG.md`.
- **Tag promotion suggestions explicit.** Never silently flip a tag in `implementation.md`'s body; record the suggestion here and let a future `/to-implementation` pass (or human edit) promote it.
- **Repo + branch + commit range** record so the orchestrator (or `/to-issues`) can correlate runs with PRs.
- **Build-context header is mandatory.** The three header lines (`Repo / Branch / Commits`, `Build env / method / Deploy env / method`, `Build context anchored …`) prove pre-flight check 11 actually ran. A run block missing these is a convergence failure — treat as if the Execution Log weren't written.
- **Spec version compatibility**: on entry, `/to-build` reads `implementation.md`'s `spec-version` frontmatter per [../pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md). If lower than what `/to-build` requires (e.g., missing `@ symbol` fingerprints for fingerprint check), refuse and recommend running `/to-implementation` to retrofit before AFK execution.
