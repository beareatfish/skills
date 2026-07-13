# Execution Log Format

After `to-build` executes a leaf, append `## Execution Log` to the leaf's `implementation.md`. Format is structured so a future agent or human can:

1. Resume cleanly when the leaf was left `partial` or `blocked`
2. Know which `(assumption)` / `(needs human confirm)` tags should be promoted to `(verified)` next pass
3. See actual commits / branches that landed this leaf
4. Read **current cumulative acceptance state** in one place (not piece together from N appended Run blocks)

## Two Run-block shapes

Since v2, Run blocks come in two shapes — `full` and `scoped`. The full shape is the original; the scoped shape was added because real projects routinely run `/to-build` for a narrow purpose (close one carry-over AC, wire one feature) and forcing every such run to re-walk every AC produces busywork + noise.

### Full Run block

Use when this run touches the leaf broadly — initial landing, major refactor, etc. All 4 subsections required:

```md
### Run: 2026-05-13T14:32:08Z
Repo: `git@github.com:acme/catalog.git` (working copy `~/workspace/catalog`) · Branch: `cdc/fanout-worker` (off `main`) · Commits: `abc1234..def5678` (4 commits)
Build env: host toolchain (Go 1.22, gcc 13) · Build method: `make -C catalog_server` · Deploy env: dev cluster · Deploy method: `scripts/dev-cluster up` (smoke only; no staging promotion this run)
Build context anchored to `IMPLEMENTATION-DAG.md` `## Build context` — matched.

#### Tests run
- ... (list)

#### Acceptance walk
- [x] AC1 ... — verified by `TestX`
- [!] AC2 ... — failed; logged below
- [ ] AC3 ... — test not written; needs e2e harness
- (every AC in the leaf — full walk)

#### Drifts encountered
- ... (or `None`)

#### Escalations
- ... (or `None`)

#### Status decision: `partial` / `done` / `blocked`
... (mandatory; must match `IMPLEMENTATION-DAG.md ## Leaf Status`. **No `N/M` totals in this section** — totals only live in `## Acceptance walk — current state`. Optional narrative may follow the verdict but must not include AC counts.)
```

When Full Run completes, the producer must also write/update the leaf's `## Acceptance walk — current state` top-level section (per v3 below). The Run-block `#### Acceptance walk` is the per-Run record (what this Run touched); the current-state section is the cumulative authority.

### Scoped Run block (v2)

Use when this run targets a known subset of ACs (e.g., closing a single carry-over). Mark with `(scope: AC<n>, AC<m>, ...)` after the timestamp. `#### Acceptance walk` is **optional**; the other 3 subsections remain mandatory. When omitted, the per-AC state lives in the **current-state section** (see below).

```md
### Run: 2026-05-26T11:05:00Z — (scope: AC3 watermark wire)
Repo / Branch / Commits ... (header same as full)

#### Tests run
- ... (only tests relevant to the scoped ACs)

#### Drifts encountered / #### Escalations
- ... (or `None`)

#### Status decision: `done` (still effective; AC3 carry-over closed)
6/7 acceptance [x] (was 5/7 — AC3 promoted via current-state section update). 2/7 [ ] unchanged (AC6, AC7 — by-construction-safe).
```

When a scoped Run runs, the producer **must also update** the `## Acceptance walk — current state` section (below).

## Current-state section (v3 — required for any leaf with an Execution Log)

Lives **outside** any `### Run:` block — as a top-level `## Acceptance walk — current state (<date>)` section at the end of the leaf's `implementation.md`. This is the **authoritative cumulative AC state**, superseding per-Run-block walks.

**Heading name**: canonical is `## Acceptance walk — current state (<date>)`. The historical synonym `## Acceptance walk — consolidated re-verification (<date>)` (used by early-adopter leaves before this spec was written) is accepted as equivalent — consumers detect either via regex `^## Acceptance walk —`. New leaves should use the canonical `current state` form; existing `consolidated re-verification` sections need not be renamed.

**v3 (Path A) — required for any Run** (full or scoped). Earlier v2 made it optional for full-Run-only leaves; v3 makes it mandatory because Full Run prose was carrying drifting `N/M` totals (cdc pull-rpc-handler `5/7 → 6/7 → 5/7` off-by-one propagated through Run prose). Removing `N/M` from Run prose (above) requires the current-state section as the single home for cumulative counts.

Migration: v1/v2 leaves with only full Runs and no current-state section are read in fallback mode by consumers; producers should add the section on next Run.

### Format

```md
## Acceptance walk — current state (2026-05-26)

This section is the **current state of record** for this leaf. It supersedes per-Run `#### Acceptance walk` markers in any `### Run:` block above. Cumulative across all Runs + cross-source evidence (smoke runs cited in `IMPLEMENTATION-DAG.md ## Leaf Status`, ADR amendments) up to the date in the heading.

- [x] **AC1** {criterion verbatim} — verified by `<test-name>` (Run 2026-05-19) AND smoke 4 e2e log {file-or-pointer}
- [x] **AC2** ... — verified by ...
- [x] **AC3** ... — verified by `TestGate*` (Run 2026-05-26 scoped wire)
- [x] **AC4** ... — verified indirectly by `<test>` + Run 2026-05-26 log line
- [ ] **AC5** ... — partial; by-construction verified in code; explicit fault-inject deferred to `<remediation owner>` (e.g., chaos harness PR)
- [x] **AC6** ... — verified by 8-step smoke-4 recipe (Run 2026-05-26T15:05)
- [x] **AC7** ... — promoted 2026-05-26 after re-eval; by-construction-safe per `<code path>`
- [ ] **AC8** ... — deferred to `<remediation owner>` (e.g., metrics PR)

**Status**: 6/8 `[x]`, 2/8 `[ ]` (AC5 → chaos harness PR; AC8 → metrics PR), 0 `[!]`. **Supersedes**: the per-Run `#### Acceptance walk` markers in Run 2026-05-19 (0/8 [x]) and Run 2026-05-21 (0/8 [x]).
```

### Rules for the current-state section

- **Single heading per leaf** — `## Acceptance walk — current state (<latest update date>)`. If updated, bump the date in the heading (don't accumulate multiple dated headings).
- **All in-scope ACs listed** (per `## Acceptance Criteria` section in the leaf). Phase-deferred ACs (in `## Phase N+1 Acceptance Criteria (deferred)`) are NOT listed here — they're in a different section.
- **Each AC line ends with verification source** — `verified by <test-name>` / `verified by smoke <name>` / `cited in ADR-XXXX amendment` / `by-construction per <code-path>` / `deferred to <remediation owner>` / etc. **No bare `[x]` without source citation.**
- **Cross-source evidence allowed and encouraged** — citing DAG smoke rows, ADR amendments, sibling-leaf Execution Logs, security review reports, etc. The current-state section is where multi-source verification consolidates.
- **`**Status**:` summary line is mandatory** — `X/Y [x], Z/Y [ ] (<owners>), W/Y [!]` + an explicit `**Supersedes**: ...` listing which Run-block walks are superseded.
- **In-place edits allowed** — unlike `### Run:` blocks which are append-only, the current-state section is **the** mutable summary. When new evidence promotes an AC `[ ]` → `[x]`, edit the line in place + bump the section's date heading + add a new sentence to the relevant `### Run:` Status decision (so the history of WHEN the promotion happened is preserved in the Run block, not in this section).

### Anti-patterns

- ❌ Multiple `## Acceptance walk — current state (<date>)` headings accumulating over time. Use one heading, mutate it.
- ❌ Per-Run `#### Acceptance walk` blocks (scoped or full) that contradict the current-state section. If they exist, the current-state section wins.
- ❌ `**Status**: line` missing or without `**Supersedes**:` clause. Without this, a reader can't tell whether this section is the latest truth or stale.
- ❌ AC entries without verification source citation. Even `[ ]` lines must state why (deferred to who / which harness).
- ❌ **`N/M` totals in Run-block `#### Status decision` prose** (v3 / Path A). Status decision line carries only the verdict (`done` / `partial` / `blocked`) + optional non-numeric narrative. Totals live exclusively in the current-state section's `**Status**: X/Y [x], ...` summary line. This eliminates the propagation channel for off-by-one drift across multiple Runs.

## Template

```md
## Execution Log

### Run: 2026-05-13T14:32:08Z   ← full Run (covers all 8 ACs)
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

### Run: 2026-05-22T16:00:00Z — (scope: AC1, AC4 from twin-cluster smoke)
Repo / Branch / Commits / Build env: ... (header same shape)

#### Tests run
- (smoke commands relevant to AC1 + AC4 only)

#### Drifts encountered
- None.

#### Escalations
- None.

#### Status decision: `done` (effective; current-state section updated to 6/8 [x])

## Acceptance walk — current state (2026-05-22)

This section is the current state of record; supersedes per-Run `#### Acceptance walk` markers.

- [x] **AC1** `newReplicationFanoutRoutine` registered ... — verified by `TestFanoutWorker_Register` (Run 2026-05-13) AND twin-cluster smoke (Run 2026-05-22 `ps` output cited)
- [x] **AC2** Without active subscriber, routine no-ops ... — verified by `TestFanoutWorker_Idle` (Run 2026-05-13)
- [!] **AC3** OBC step 11 hot path: zero additional FDB writes ... — **could not verify** in unit harness; deferred to integration env (chaos PR)
- [x] **AC4** Concurrent OBC during fanout ... — verified by twin-cluster smoke 2026-05-22 (event log: 3 concurrent OBC ran; no duplicate outgoing entries; cited in `IMPLEMENTATION-DAG.md ## Leaf Status` "twin-cluster smoke" row notes)
- ... (more ACs)

**Status**: 2/4 [x], 1/4 [!] (AC3 → chaos PR), 1/4 [ ] (... → ...). **Supersedes**: Run 2026-05-13 walk (2/4 [x], 1 [!], 1 [ ]).
```

## Rules (preserved from v1 + v2 additions)

- **One `### Run:` block per `to-build` invocation.** Append, never overwrite. **Canonical header**: `### Run: <ISO-timestamp>`. A descriptive variant `### <ISO-timestamp> — <one-line summary>` is tolerated by consumers (detect via `^### (Run: )?<timestamp>`) and appears in early-adopter leaves, but new runs should emit the canonical `Run:` prefix so the run shape (full vs scoped) is greppable.
- **Run-block subsection requirements**:
  - Full Run: **all 4 subsections** (Tests / Acceptance walk / Drifts / Escalations) required — even `None.`
  - Scoped Run: 3 mandatory (Tests / Drifts / Escalations); `#### Acceptance walk` optional. If omitted, **the current-state section must exist and be updated**.
- **`(scope: ...)` marker** on Run header is required for scoped Runs. Format: `### Run: <timestamp> — (scope: AC<n>[, AC<m>...])`. Lists AC IDs only; one criterion per ID. `(scope: refactor)` / `(scope: wire-X)` / etc. is allowed for non-AC-targeted runs (e.g., pure refactor with regression assertion) but must explain in `#### Tests run` what was reverified.
- **Status decision line is mandatory and must match `## Leaf Status` written to `IMPLEMENTATION-DAG.md`.**
- **Tag promotions explicit** in Tests-run subsection. (to-build v7+) A command that ran and succeeded is promoted **in place** in the `## Build / Test / Run` body to `(verified — <date> Run)` by the writeback step — the Run-block note is the mandatory audit trail, so the flip is never silent. Failures never demote `(verified)` in place — log + surface. (Pre-v7 behavior — note-only, body flip deferred to a future `/to-implementation` pass — caused the umbrella2 re-confirmation tax: 18 commands re-confirmed leaf after leaf.)
- **Repo + branch + commit range** recorded so the orchestrator (or `/to-tickets`) can correlate runs with PRs.
- **Build-context header is mandatory** in every Run (full or scoped). Same 3 lines as v1.
- **Spec version compatibility**: on entry, `/to-build` reads `implementation.md`'s `spec-version` frontmatter per [../pipeline-shared/SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md). If lower than what `/to-build` requires, refuse and recommend running `/to-implementation` to retrofit before AFK execution.
- **Current-state section is owned by `/to-build`'s writeback step** when scoped Runs occur. Other skills (e.g., `/verification-overview`) READ this section but do not mutate it.
- **In-place edits**: two sanctioned targets — the current-state section, and `## Build / Test / Run` tag promotions (to-build v7+). `### Run:` blocks remain append-only.

## v1 → v2 → v3 migration

**v1 → v2**: pre-v2 leaves (no scoped Runs) needed no migration; current-state section was required only on first scoped Run.

**v2 → v3 (Path A)**: current-state section becomes **mandatory for any Run** (full or scoped). `N/M` totals are removed from Run-block `#### Status decision` prose. Migration:
- Existing v2 leaves with current-state section: continue normally (already conformant).
- Existing v2 leaves without current-state section: producers add it on next Run. Until then, consumers fall back to latest Run-block walk (existing tolerance per `/verification-overview` Step 1a).
- New leaves: write current-state section on first Run.

Renderers tolerate all three eras (latest Run walk → current-state section → both).
