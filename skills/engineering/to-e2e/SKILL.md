---
name: to-e2e
description: Design and prepare e2e tests for a pipeline-produced design tree. Two interleaved modes that can re-enter as wire-smoke surfaces new constraints. **Phase A** (e2e env ADR generation) — runs whenever there are "open ADR candidates" for the e2e environment, whether initial (6-question checklist: topology / backend reality / fixture lifecycle / fault-injection / CI cadence / auth) or post-wire-discovered (wire smoke revealed an ADR-worthy bug like mirror tenant inheritance — see cdc/ADR-0019). Drafts proposals + yields to `/grill-with-docs` for actual ADR text. **Phase B** (e2e test plan) — runs whenever there are ungrounded journey candidates AND ≥1 e2e env ADR Accepted AND wire landed. Triangulates from 6 sources (Q11 anomaly / Q11a lifecycle / Q11d concurrency / PHASE.md cross-phase invariants / wire-smoke regression / post-wire ADR-driven journeys). Produces tree-wide `docs/design/E2E-DESIGN.md` with: per-journey Given/When/Then + real `file:line @ symbol` anchors, **Cross-leaf coverage map** (top-level required section: leaf `[ ]` AC ↔ journey), and **Uncovered e2e-only AC list** (any non-empty forces explicit user defer-to-phase-N+1 decision). Does NOT write test code — that's `/to-build` + `/tdd`. Use when user wants to design e2e tests for a pipeline-produced design tree, mentions "e2e test plan", "e2e environment", "integration test design", "journey design", or invokes `/to-e2e`.
spec-version: 6
spec-history:
  v1: initial draft (in-progress)
  v2: '(post-cdc-retrofit 2026-05-26) Phase A rolling (multi-entry as wire reveals new constraints — e.g., cdc/ADR-0019 emerged from smoke 3); Phase B 6th source (post-wire-discovered ADRs route back to Phase A); Cross-leaf coverage map promoted to top-level required section; Uncovered-e2e-only-AC list explicit in convergence; A4 bundle-suggestion UI; cap split (per-internal ≤ 5 cross-leaf + ≤ 15 leaf-internal anomaly + ≤ 30 tree-wide total); --exemplar=<N> mode; ADR status validation in frontmatter; Phase A/B are interleaved modes (not strict sequence).'
  v3: '(post-umbrella-catalog-region-cache dogfood 2026-05-27) F-E2E-1: resolved Phase-A-persistence contradiction — Phase A now writes the E2E-DESIGN.md stub (frontmatter + `## Open ADR candidates`, status=phase-a-pending) as the re-entry anchor (was "writes nothing", which contradicted resume-detection reading that section). Phase A still does NOT write ADR files (/grill-with-docs) or journeys (Phase B). F-E2E-2: A1 degrades gracefully on pre-build trees — relies on design.md + ADR + existing-repo test-dir scan, not landed test patterns. F-E2E-3: when A1 finds zero existing test infrastructure (after the F-E2E-4 broad scan), D1 (framework choice) auto-elevates to blocking-first; other D candidates marked depends-on-D1. F-E2E-4 (re-entry correction, same day): A1 test-infra scan MUST root at the umbrella/parent repo + sibling submodules, not the feature submodule alone — the original run scanned only `catalog_extension` and falsely concluded zero-infra; a re-entry rooted at the umbrella found `database/src/test/regress_cloud` + `isolation2`, disarming the false F-E2E-3 escalation. The bug was the scan root, not the rule.'
  v5: '(umbrella2 2026-06-10 restore-filter drift) Wire contract gate — every detected wire item must have a `## Wire item:` section in `docs/design/WIRE-CONTRACTS.md` (produced by `/to-implementation --wire`) before `/to-build` executes it; detection flags missing contracts and recommends `/to-implementation --wire` (reflux shape mirrors B5a). Closes the wire-up grounding gap: wire items were second-class DAG rows with no contract, so AFK build improvised. Companion table gains the `/to-implementation --wire` → WIRE-CONTRACTS.md step before wire code lands.'
  v6: 'Seam-keyed detection (2026-06-10 dogfood: the real restore-filter drift seam lived INSIDE the `mirror-create-restore` leaf (catalog-Go ↔ dbaas-Python), not as a standalone DAG row — v5''s row-only heuristic would have missed the very drift it targets). "Wire-item detection" → "Seam detection": adds leaf-internal seam sniff (a leaf whose `## Files to Modify/Create` span ≥2 modules or ≥2 languages carries an internal seam; module/language inferred from path prefix + extension). Contract gate now covers both `dag-row` and `leaf-internal` seams.'
  v4: '(post-umbrella Phase-B FORWARD run 2026-05-27 — first real forward Phase B; cdc was forensic retrofit) F-E2E-5: journey blockers are not only ADRs — added `drafted (blocked-on: <prerequisite>)` state for downstream code work items (esp. testability hooks the feature must expose); when all journeys share one blocker it is the critical-path unblock, ranked above deploy. umbrella: all 9 journeys blocked on the ops SQL counter accessor (ADR-0002 D3). F-E2E-6: e2e→feature reflux — when grill/journey design reveals the feature lacks a testability hook (SQL accessor / metric / fault-injection point), record it in `## Downstream code work items` and route back to `/to-implementation` to add a leaf AC; the e2e plan never invents the hook. Phase B is now forward-validated (B1-B9 ran end-to-end producing 9 journeys + coverage map + uncovered list, no manual rescue beyond surfacing F-E2E-5/6).'
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format for journey anchors). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (Phase A's foundational tag is mandatory). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted artifacts).

# To E2E

Help **design** e2e tests for a pipeline-produced design tree. Two **interleaved** modes (not strict sequence): **Phase A** generates / extends e2e environment ADRs; **Phase B** designs journeys. cdc/phase-1 dogfood (2026-05) proved they co-evolve — ADR-0017 went through 5 amendments + 1 reversal as wire smoke surfaced new constraints, and ADR-0019 was discovered **after** Phase B journeys ran by smoke 3 → Phase A re-entered for that ADR → Phase B added new journeys closing it.

**Read-mostly.** Phase A writes **only** the E2E-DESIGN.md stub — frontmatter + `## Open ADR candidates` section, `status: phase-a-pending` — as the re-entry anchor (v3; resolves the v2 contradiction where Phase A "wrote nothing" yet resume-detection read that section). Phase A does **not** write ADR files (that's `/grill-with-docs`) or journeys (that's Phase B). Phase B fills in `## Journeys` + `## Cross-leaf coverage map` (overwriting the stub's status to `partial` / `ready`).

**No test code.** That's `/to-build` + `/tdd`. This skill produces journey design + anchors; code emission is downstream.

## Resume detection

`/to-e2e` runs whichever phase has open work; both phases can be invoked in sequence within one run. Filesystem is authoritative — never ask the user where to resume.

### Entry filter (must pass)

Refuse to run if:
- Any leaf has `Status: blocked` or `Status: partial` with non-empty `Blocked on` → recommend `/to-implementation` first.
- IMPLEMENTATION-DAG.md absent → recommend `/to-implementation` to emit it.

### Phase A enters when ANY:

- `E2E-DESIGN.md` absent AND all leaves `Status: ready` (initial entry — drives the 6-question checklist).
- `E2E-DESIGN.md` exists with `## Open ADR candidates` non-empty (re-entry for unresolved candidates).
- User explicit `/to-e2e --phase=A` (forced re-entry — typical when smoke surfaces an ADR-worthy bug; see F5 source in Phase B).

### Phase B enters when ALL:

- ≥ 1 e2e env ADR in `e2e-adrs` frontmatter has status `(Accepted)`.
- All "wire items" (non-leaf rows in IMPLEMENTATION-DAG.md `## Leaf Status` whose names match wire-pattern — see Wire-item detection below) have status `landed` or `verified`.
- `E2E-DESIGN.md` is absent OR has `Status: partial` with ungrounded journey candidates AND those candidates' depended-on ADRs are all Accepted.

### Idle when ALL:

- `E2E-DESIGN.md` exists with `Status: ready`.
- `## Open ADR candidates` empty.
- `## Uncovered e2e-only AC` empty OR all entries carry explicit `defer-to-phase-N+1: <reason>` lines.

Idle → recommend `/to-build` + `/tdd` to emit test code; cite `E2E-DESIGN.md` as the spec they consume.

### Seam detection (v6 — was "Wire-item detection")

A **seam** is a cross-module / cross-language behavior boundary needing a wire contract. Two shapes — detect both:

- **`dag-row` seams**: scan `IMPLEMENTATION-DAG.md ## Leaf Status` rows; rows whose name doesn't appear in the BFS of `docs/design/` are "non-leaf work items". Of those, mark as seams any whose name or notes match patterns: `wire` / `glue` / `csrpc` / `rpc` / `bridge` / `integration` / `apply` / `dispatch` / `spike step` / `smoke verified`.
- **`leaf-internal` seams (v6)**: for each leaf, scan its `implementation.md` `## Files to Modify` + `## Files to Create` — a leaf whose files span **≥ 2 modules or ≥ 2 languages** (e.g. catalog-Go + dbaas-Python in one leaf) carries an internal seam. The 2026-06-10 dogfood proved this is the shape the v5 row-only heuristic missed: the restore-filter drift seam lived inside `mirror-create-restore` (catalog-Go restore ↔ dbaas-Python `mirror_cleanup`), which is **not** a standalone DAG row, so v5 would never have flagged it. Module/language is inferred from path prefix + extension (`plugins/catalog/**/*.go` vs `plugins/dbaas-command/**/*.py`).

User override: `/to-e2e --wire-items=<comma-separated>` (also accepts leaf names for leaf-internal seams).

**Wire contract gate (v5, seam-broadened v6)**: every detected seam — `dag-row` or `leaf-internal` — must have a `## Wire item:` section (with `Seam-kind`) in `docs/design/WIRE-CONTRACTS.md` (produced by `/to-implementation --wire`) **before** `/to-build` executes code touching it — that contract is what gives wire-up its grounding (Seam + Behavior ownership + DO-NOT list), closing the free-hand gap behind the 2026-06-10 restore-filter drift. When detection finds a seam with no contract section, surface it and recommend `/to-implementation --wire` — same reflux shape as B5a downstream code work items. `/to-e2e` does not write the contract itself (grounding is `/to-implementation`'s job); it only flags the absence.

## Phase A — e2e env ADR generation (rolling)

### Inputs

- Every leaf's `implementation.md` (frontmatter `Status: ready` required — read the **impl.md frontmatter Status**, not the DAG `## Leaf Status` row; the two can disagree on a leaf that `/to-build` marked `partial` while its impl doc stays `ready`. Phase A keys on the impl doc per the "build = impl ready" definition). For built leaves: actual code surface, frameworks in use, test patterns landed. For **pre-build** leaves (no Execution Log yet): the runtime model from `design.md` + ADRs is the source — Phase A does **not** require landed code (F-E2E-2; a pre-wire tree is a normal Phase A target).
- `IMPLEMENTATION-DAG.md ## Build context` — repo / build env / deploy env (drives topology decision).
- `CONTEXT.md` + `CODEBASE-SURVEY.md`.
- Existing test directories (BFS for `test/` / `tests/` / `*_test.*`).
- `docs/adr/` — match Phase A's `e2e-adrs` frontmatter; classify by status.
- **Post-wire signals** (re-entry only) — `IMPLEMENTATION-DAG.md ## Leaf Status` rows tagged `smoke` / `verified` whose notes mention "bug" / "discovered" / "amendment" / "design gap" — these flag potential ADR-worthy findings.

### A1. Scan test infrastructure (initial entry only)

Identify: test framework(s), fixture patterns (Docker Compose / Testcontainers / in-process), topology actually buildable (single-process / multi-host / containers), existing smoke / integration tests, external dependencies (DB / OSS / RPC peer).

On a **pre-build tree** (leaves designed but `/to-build` mostly not run), this scan leans on the existing-repo test-dir BFS + the parent repo's frameworks rather than landed test patterns — that's expected, not a blocker (F-E2E-2).

**Scan scope — root at the umbrella / parent repo, NOT the leaf's submodule (F-E2E-4)**: the feature code often lives in a submodule (e.g., `plugins/catalog_extension`) while the test framework lives in the **parent / umbrella repo** (e.g., `database/src/test/regress_cloud`, `isolation2`). BFS for test infra MUST root at the umbrella checkout and cover sibling submodules — scanning only the feature's own submodule will falsely conclude "zero infrastructure". This is the most common monorepo trap. Concrete signals to grep across the whole umbrella: `regress*/` / `isolation2/` / `*_test.*` / `pg_regress` / `GNUmakefile` + `parallel_schedule` / `installcheck` make targets / existing `results/*.out` for sibling features.

> **Worked example (umbrella/catalog-region-cache, 2026-05-27)**: a first A1 scan limited to the `catalog_extension` submodule found no tests → wrongly concluded "zero infrastructure" → wrongly elevated D1 to blocking-first. A re-entry scan rooted at the umbrella found `database/src/test/regress_cloud` + `isolation2` + a `catalog_cdc_*.out` precedent → D1 became "reuse regress_cloud" and the zero-infra escalation correctly **did not** fire. The bug was the scan root, not the rule.

**Zero-infra escalation (F-E2E-3)** — only after the broad (F-E2E-4) scan: if the umbrella-rooted scan finds **genuinely no test framework anywhere** (no `regress*/` / `isolation2/` / `*_test.*` in the umbrella or any sibling submodule), then **D1 (test framework choice) auto-elevates to blocking-first**: it's a hard prerequisite for D2-D5, so mark D1 `⚠ blocking-first` and tag the other D candidates `depends-on-D1`. Otherwise (framework exists somewhere in the umbrella) D1 is a "reuse which framework + add what" decision, NOT blocking-first. **Always** surface a "investigate parent-repo framework reuse (pg_regress / isolation2 / etc.) before greenfield-building one" note — most forks already ship one, and the submodule-only scan hides it.

### A2. Decision checklist — every yes gates an `[ADR candidate (foundational)]`

Initial entry runs the full 6 questions. Re-entry runs only post-wire-discovered candidates (skip to A3 with the new candidate).

1. **Topology**: e2e needs different topology from unit (multi-cluster / multi-process)? → `[ADR candidate (foundational)] e2e topology`.
2. **Backend reality**: must use real external systems (DB / OSS / RPC peer) or are mocks acceptable? → `[ADR candidate (foundational)] e2e backend strategy`.
3. **Fixture lifecycle**: per-test / per-run / shared? Spin-up mechanism? → `[ADR candidate (foundational)] e2e fixture lifecycle`.
4. **Fault injection mechanism**: process-kill / network-partition / disk-fail / clock-skew? → `[ADR candidate (foundational)] e2e fault injection harness`. **cdc retrofit caught this as a real gap** — verify projects don't punt it by-construction without an ADR.
5. **CI integration**: every PR / nightly / on-demand? Duration constraints? → `[ADR candidate (foundational)] e2e CI cadence`. **cdc retrofit caught this as a real gap**.
6. **Auth / secrets** (if cross-host): reuse dev tokens / per-run mint / shared secret? → `[ADR candidate (foundational)] e2e auth fixture`.

**Trim aggressively**: if a question has an obvious answer from existing infrastructure (e.g., project already runs Docker Compose smoke nightly), record the de-facto decision in `## Implementation-Driven` notes — don't manufacture an ADR. **Don't skip silently though**: project explicitly using unit-test framework ad-hoc for fault injection still counts as a recorded decision; the ADR is "we don't have one, and that's the explicit choice".

### A3. Draft proposal text per ADR candidate

For each candidate that survived A2, write ≤ 5 sentences:
- The choice being made.
- 2-3 named alternatives.
- The decisive constraint (e.g., "twin-cluster only viable in Docker Compose since prod is private-network").
- Pointers to constraining code / build-context lines.

Tag with `(initial)` or `(post-wire-discovered: <smoke-row-name>)`.

### A4. Bundle-suggestion UI + handoff to `/grill-with-docs`

Render the candidate list inline + a **bundle-suggestion table** scoring each pair of candidates on 4 dimensions:
- Same lifecycle decision span? (e.g., topology + fixture both decided at deploy posture choice)
- Same orchestration layer? (e.g., dbaas / Docker / mirror_control share)
- Same blast radius? (e.g., both touch source-cluster auth)
- Would `/grill-with-docs` naturally cover both in one round?

Score ≥ 3/4 → recommend bundle into one ADR (with sub-decisions D1/D2/...). cdc precedent: A2 produced 6 candidates → 3 were bundled into ADR-0017 D1/D8/D9, 2 into ADR-0019 D1, 1 stopgap to ADR-0018.

**Write the Phase A stub (v3, F-E2E-1)**: before the checkpoint, persist the candidate list to `docs/design/E2E-DESIGN.md` — frontmatter (`status: phase-a-pending`, `e2e-adrs: (none yet)`, `entry-note`) + `## Open ADR candidates` (each with its A3 draft + `pending-grill` / `bundle:Dn` / `depends-on-D1` tags) + the A1 scan conclusion. **No `## Journeys` section yet** (that's Phase B). This stub is the re-entry anchor that resume-detection reads.

User picks final cut. Offer:
- (a) **Drive candidate(s) through `/grill-with-docs`** — recommended; each candidate stays `pending-grill` in the stub's `## Open ADR candidates` until its ADR is Accepted.
- (b) **Accept as already-decided** (point at existing ADR or CONTEXT.md note) — close as resolved; remove from `## Open ADR candidates`.
- (c) **Bundle** N candidates → recommend `/grill-with-docs` with the bundle scope.
- (d) **Defer a candidate** — record explicitly with target phase + rationale.
- (e) **Stop until grill round completes** — Phase A exits; user re-invokes `/to-e2e` when ADRs are Accepted (resume-detection re-reads the stub's `## Open ADR candidates`).

Phase A **never** advances to Phase B in the same run when initial-entry — wire must land in between. **Re-entry Phase A** (post-wire-discovered): allowed to interleave with Phase B in the same run, since wire already exists.

## Phase B — e2e test plan

### Inputs

- All Phase A inputs (still valid).
- e2e env ADR(s) — ≥ 1 must be `(Accepted)` to enter; `(Proposed)` ADRs **allowed** but each journey depending on a Proposed ADR is marked `pending-adr-accept` and **not** `ready-for-test-code`.
- `IMPLEMENTATION-DAG.md ## Leaf Status` (incl. wire items).
- `PHASE.md ## Cross-phase invariants honored`.
- Each internal node's `design.md` (Q11 / Q11a / Q11d).
- Each leaf's `implementation.md` (Acceptance Criteria + `## Execution Log` `[ ]` items tagged `e2e-only` / `e2e-PR carry-over`).
- **Wire-item execution evidence** — bugs found in pre-wire / wire-time smoke (each is a candidate regression-journey or post-wire ADR seed).

### B1. Source triangulation (6 sources)

| # | Source | Produces |
|---|---|---|
| 1 | Q11a lifecycle phases | First-time bootstrap / Long-running drift / Sunset journey |
| 2 | Q11 anomalies | One fault-injection journey per in-phase `## Error modes` not "free-via-primitive" |
| 3 | Q11d concurrency | One race journey per single-owner scenario not trivially proven by FDB primitives |
| 4 | PHASE.md cross-phase invariants | One invariant-preservation journey per `Owned by:` that crosses ≥ 2 leaves |
| 5 | Wire-smoke regression | One journey per distinct hidden bug found in pre-wire smoke (each becomes regression-asserting journey) |
| 6 | **Post-wire-discovered ADRs** | If a smoke finding became an Accepted ADR (e.g., cdc ADR-0019 born of smoke 3), each ADR `D<n>` decision gets one journey verifying the fix lands |

Tag each candidate with source(s). One journey may cover multiple sources.

### B1.5 — Route post-wire bugs that aren't yet ADRs back to Phase A

For each wire-smoke bug in source #5 that's **architecturally significant** (matches [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) categories: foundational / cross-leaf / user-facing), recommend a Phase A re-entry to surface it as an ADR candidate **before** writing the regression journey. The journey then closes the ADR's `D<n>` decisions rather than a one-off bug.

cdc precedent: smoke 3 found `pg_tablespace` inheritance bug → Phase A re-entry → ADR-0019 → Phase B added J20/J21/J22 closing ADR-0019. Without this step, the journey would have been "regression test for one bug" without the architectural framing.

### B2. Triage — two-dimensional caps + scope decisions

| Dimension | Cap |
|---|---|
| Cross-leaf journeys per internal node | ≤ 5 |
| Leaf-internal anomaly journeys (fault-inject single-leaf) | ≤ 15 tree-wide |
| Total journeys (sum) | ≤ 30 |

If any cap exceeded → user checkpoint to either defer (phase N+1) or split internal node via `/decompose-design`. cdc retrofit produced 26 journeys at ≤ 30 total cap; this is the realistic upper bound for a phase-1 of moderate complexity.

**Priority order when cutting**:
1. Anomaly + smoke-regression journeys (highest — they catch real bugs)
2. Cross-phase invariant journeys (preserve seams for next phase)
3. Concurrency journeys (most "free via primitives" — verify rather than worry)
4. Lifecycle happy-path (often already half-covered by unit tests)

### B3. Journey grounding

For each in-scope journey, fill the per-journey template:

```markdown
### J<N>: <name> — <one-line purpose>
**Source**: <Q11a / Q11 / Q11d / invariant / smoke-regression / post-wire-ADR>
**Crosses**: <leaf-a>, <leaf-b>, ... (from BFS leaf names)
**Depends on e2e ADR**: <ADR-XXXX (Accepted)> or <ADR-XXXX (Proposed-phase-N) → pending-adr-accept>
**Given**: <starting state — concrete KV values / tenant existence / process states>
**When**: <action — RPC call / process kill / network event / time advance>
**Then**: <assertion — observable boundary fact: log / KV / RPC response / exit code>
**Anchors**: <file:line @ symbol> ×N — pointing into the leaves the journey exercises
**Fault injection** (if Source = Q11): <mechanism, e.g., kill -9 / iptables drop / clock skew>
**Status**: planned / drafted / `drafted (blocked-on: <prerequisite>)` / ready-for-test-code / pending-adr-accept
**Closes**: <leaf>.AC<N>, ... (back-references to leaves' `[ ]` items)
```

Anchors are **mandatory** for `Status: ready-for-test-code`. Use [ANCHOR.md](../pipeline-shared/ANCHOR.md). If grounding cannot complete, flip status to `drafted` and surface in convergence.

**Journey blockers — ADR is not the only gate (v4, F-E2E-5)**: a journey can be un-`ready` because of a **downstream code prerequisite**, not just an unaccepted ADR. Two distinct blocked states:
- `pending-adr-accept` — depends on a `(Proposed)` e2e ADR not yet Accepted.
- `drafted (blocked-on: <prerequisite>)` — depends on a **downstream code work item** that doesn't exist yet — most commonly a **testability hook** the e2e needs but the feature doesn't expose (a SQL counter accessor, a metric endpoint, a `gp_inject_fault` injection point, a debug view). The prerequisite is named inline.

**Critical-path callout**: if **all** (or most) journeys share one `blocked-on:` prerequisite, that prerequisite is the e2e critical-path unblock — surface it prominently (its own line in `## 下游码层工作项 / downstream code work items` + the frontmatter `phase-b-blockers`), ranked **above** deploy/cadence work, because no journey reaches `ready-for-test-code` until it lands. umbrella/catalog-region-cache 2026-05-27: all 9 journeys were `drafted (blocked-on: ops SQL counter accessor)` — the accessor (ADR-0002 D3) gated the entire suite.

### B4. Cross-leaf coverage map (top-level required section — promoted in v2)

Produce a table in E2E-DESIGN.md as a **dedicated top-level section** (not buried in per-journey cards):

| Leaf | AC | Rationale | Closed by |
|---|---|---|---|
| `<leaf-a>` | `AC<n>` | `e2e-only` / `process-kill-harness` / etc. | J<N> or **未覆盖** |

This table directly answers the question that `/verification-overview` `## NOT-done` block can't: "this [ ] AC will be closed by which journey?". Cross-reference flow: `implementation.md` AC `[ ]` ↔ E2E-DESIGN.md journey ↔ VERIFICATION.md NOT-done entry.

### B5. Uncovered e2e-only AC list (explicit in convergence — promoted in v2)

Any leaf `[ ]` AC tagged `e2e-only` / `process-kill-harness` / `concurrent-load-harness` that **isn't** matched by a journey → list explicitly:

```markdown
## Uncovered e2e-only AC

- `<leaf>.AC<n>` — <criterion text>. **Resolution required**: either ground a new journey (add J<N+1>) OR explicitly defer to phase <N+1> with rationale.
```

Non-empty → convergence FAIL until user resolves each (either adds journey or accepts defer). cdc retrofit found 3 such uncovered ACs (fanout-worker AC4/AC5/AC6), all gated on a fault-injection ADR not yet landed — example resolution: add J27 journey + accept blocking on the fault-injection ADR.

### B5a. Downstream code work items — testability-hook reflux (v4, F-E2E-6)

e2e design routinely discovers that the feature **doesn't expose what the test needs to assert on** — a counter that's log-only with no SQL accessor, a state with no observable surface, a fault path with no injection point. Whether surfaced in Phase A grill (e.g., ADR-0002 D3 decided to ADD a SQL counter accessor) or in Phase B journey design, the resolution is the same: it's a **feature-side code work item**, not an e2e artifact.

Record these in a `## 下游码层工作项 / Downstream code work items` section, and **route each back to `/to-implementation`** to add a new AC to the owning leaf (then `/to-build` implements it). This is the e2e→feature reflux: designing the test reveals a missing testability hook in the feature. A journey that asserts through a not-yet-built hook stays `drafted (blocked-on: <hook>)` (B3) until the hook lands. Do **not** invent the hook inside the e2e plan — it belongs to the leaf.

### B6. Emit `docs/design/E2E-DESIGN.md`

Sections in order:
1. Frontmatter (spec-version, produced-by, produced-at, phase, **e2e-adrs (each tagged `(Accepted)` / `(Proposed-phase-N)` / `(Superseded by ADR-XX)`)**, phase-a-gaps-discovered if any, **phase-b-blockers if any journeys `blocked-on`**, status)
2. Purpose paragraph
3. E2E environment summary (1 paragraph + ADR links + fault-injection / CI cadence "⚠ no ADR" notes if applicable)
4. **Open ADR candidates** (if any active — used by Phase A re-entry)
5. Journeys (one section per fully-grounded journey)
6. Triaged journey candidates (table of all journeys w/ status — supports exemplar mode below)
7. **Cross-leaf coverage map** (required, top-level)
8. **Uncovered e2e-only AC** (required if any uncovered; otherwise render heading with `(none)`)
9. **Downstream code work items** (B5a — testability hooks routed to `/to-implementation`; flag the critical-path one if all journeys block on it)
10. Phase-2 deferred consolidated register (cross-link to PHASE.md)

Output language matches CONTEXT.md + root design.md dominant language.

### B7. Exemplar mode (`--exemplar=<N>` — v2 explicit)

Default mode grounds every in-scope journey fully. For large trees (≥ 15 journeys) or first-pass dogfood, exemplar mode grounds only N journeys (one per source class, prioritized by Source order in B1's table) and leaves the rest as `Status: drafted`. cdc retrofit used `--exemplar=5`.

- Exemplar mode does NOT skip B4/B5 — coverage map and uncovered AC list still complete.
- Subsequent runs convert `drafted` → `ready-for-test-code` one at a time on user direction.

### B8. Convergence

Self-check before writing:
- [ ] Every in-scope journey has all template fields filled.
- [ ] Every journey `ready-for-test-code` has ≥ 2 anchors verified by grep per [ANCHOR.md](../pipeline-shared/ANCHOR.md).
- [ ] Every journey depending on an ADR has the ADR's status in frontmatter matching (`Accepted` for `ready-for-test-code`; `Proposed` permits only `pending-adr-accept`).
- [ ] Cross-leaf coverage map present + non-empty (top-level section, not buried).
- [ ] Uncovered e2e-only AC list resolved: empty OR every entry has explicit defer-to-phase-N+1 OR a new journey added.
- [ ] Every PHASE.md `cross-phase invariant` with `Owned by` crossing ≥ 2 leaves has a journey OR explicit deferral.
- [ ] Caps respected: ≤ 5 cross-leaf per internal node, ≤ 15 leaf-internal anomaly tree-wide, ≤ 30 total.
- [ ] `e2e-adrs` frontmatter — every entry carries explicit `(Accepted)` / `(Proposed-phase-N)` / `(Superseded by ADR-XX)`. No bare ADR IDs.
- [ ] If exemplar mode used, "Triaged journey candidates" table lists all candidates with status (`drafted` / `ready-for-test-code` / `pending-adr-accept` / `drafted (blocked-on: ...)`).
- [ ] **Blocked-on prerequisites surfaced (v4)**: every journey at `drafted (blocked-on: <X>)` has `<X>` recorded in `## Downstream code work items`; if all/most journeys share one `<X>`, it's flagged critical-path in frontmatter `phase-b-blockers` + routed to `/to-implementation`.

Unchecked → loop back or flip `Status: partial` with gaps listed.

### B9. Checkpoint with user

Render `E2E-DESIGN.md` inline. Offer:
- (a) **Approve** → hand off to `/to-build` + `/tdd`.
- (b) **Adjust a journey** → re-grounding pass.
- (c) **Add a journey** → triage; re-run B8.
- (d) **Defer a journey** → move to "Deferred" + cross-update PHASE.md.
- (e) **Accept as `partial`** → record gaps; `/to-build` runs only `ready-for-test-code`.
- (f) **Promote a `drafted` journey** (exemplar mode follow-up) → run B3 grounding on that journey only.

## What this skill does NOT do

- **No e2e test code.** `/to-build` + `/tdd`'s job.
- **No ADR text.** `/grill-with-docs` authors ADRs; Phase A drafts proposals only (into the stub's `## Open ADR candidates`).
- **No journey invention.** Every candidate traces to a B1 source.
- **No journeys in Phase A.** Phase A writes only the E2E-DESIGN.md stub (frontmatter + `## Open ADR candidates`); `## Journeys` is Phase B's exclusive output. A pre-build / pre-wire tree gets a Phase A stub, never journeys (F-E2E-1).
- **No journey work before wire.** Phase B refuses until ≥ 1 e2e ADR Accepted AND wire landed. Phase A, by contrast, runs as soon as impl docs are `ready` — including pre-build trees (F-E2E-2).
- **No code emission for fault-injection harness or fixtures.** That's a separate leaf — if missing, surface as a `[ADR candidate (foundational)] e2e fault injection harness` and recommend new leaf via `/decompose-design`.
- **No PHASE.md / CHARTER.md modification.**

## Companion skill positioning

| Step | Skill | Output |
|---|---|---|
| Each leaf grounded | `/to-implementation` | `<leaf>/implementation.md` |
| Pre-build drift gate | `/design-review` | `REVIEW.md` |
| Each leaf built | `/to-build` (calls `/tdd`) | code + `## Execution Log` |
| Leaves all ready; wire pending | **`/to-e2e` Phase A initial** | open ADR candidates → `/grill-with-docs` |
| ADR grilling | `/grill-with-docs` | accepted ADRs in `docs/adr/` |
| Wire item grounded (before its code lands) | `/to-implementation --wire` | `WIRE-CONTRACTS.md` section (Seam + ownership + DO-NOT) |
| Wire-item code lands | `/to-build` (reads the wire contract) | wire code + DAG `## Leaf Status` rows |
| Wire smoke discovers a new ADR-worthy bug | **`/to-e2e` Phase A re-entry** | new ADR candidate → grill → land |
| Journeys design (after ≥ 1 ADR Accepted + wire landed) | **`/to-e2e` Phase B** | `E2E-DESIGN.md` |
| Test-code emission | `/to-build` + `/tdd` (consuming E2E-DESIGN.md) | e2e tests in code |
| Verification snapshot | `/verification-overview` | `VERIFICATION.md` — should cross-link to E2E-DESIGN.md journey IDs (v3+ candidate) |

`--phase=A|B` flag is optional — resume detection determines phase automatically; flag is for forced re-run / debugging.

## Open design questions (v5 candidates)

Resolved in v3 (2026-05-27 umbrella dogfood + same-day re-entry): F-E2E-1 (Phase A persistence anchor), F-E2E-2 (A1 pre-build degradation), F-E2E-3 (D1 blocking-first on zero infra — gated on broad scan), F-E2E-4 (A1 scan roots at umbrella/parent repo).

Resolved in v4 (2026-05-27 Phase-B forward run): F-E2E-5 (`drafted (blocked-on: <prerequisite>)` state for downstream-code/testability-hook blockers + critical-path callout), F-E2E-6 (e2e→feature reflux: testability hooks routed to `/to-implementation` via `## Downstream code work items`). **Phase B forward-validated** — the unvalidated half of the skill ran end-to-end on catalog-region-cache.

**Graduation note (v4, 2026-05-27)**: graduated from `in-progress/` to `engineering/` after Phase A (dogfooded 2× + re-entry, self-corrected via F-E2E-4) and Phase B (forward-validated on catalog-region-cache: B1-B9 produced 9 journeys + coverage map + uncovered list). **Caveat — the execution tail is not yet closed on any tree**: journey → `/to-build`+`/tdd` test code → installcheck → leaf AC flips `[x]` has not run end-to-end (catalog-region-cache's journeys are all `drafted (blocked-on: ops SQL counter accessor)` + pending deploy). The skill's *design* output (Phase A ADR candidates + Phase B journey plans) is validated; the *downstream consumption* by `/to-build` is exercised only at the spec level. Close this on the next tree that reaches post-deploy installcheck.

Still open:

1. **Wire-item detection robustness** — heuristic name-pattern match has false positives (ADR-landing rows mistaken for wire). v4 candidate: require `wire: true` tag in DAG row notes.
2. **Journey IDs `J1...JN`** — collide cross-project; v4 candidate: `J-<root-short>-<seq>` prefix.
3. **`/verification-overview` ↔ `E2E-DESIGN.md` cross-link** — VERIFICATION.md NOT-done block should reference E2E-DESIGN.md journey IDs when an `[ ]` AC is closed by a journey. Partially dogfood'd in `/verification-overview` (manual → J<N> cross-link on cdc 2026-05-26); needs both-skills spec lock.
4. **Phase A re-entry from leaf modification** — if leaves are modified between Phase A and Phase B (e.g., bug fixes via `/to-build`), should Phase A ADRs auto-re-check? v4 candidate: spec-version bump on touched leaves triggers Phase A re-check.
5. **Companion `E2E-DOC-TEMPLATE.md` + `CONVERGENCE-CHECKLIST.md`** — inline in v1/v2/v3; extract to standalone once stable.
6. **Multi-phase scope** — current spec assumes single-phase scope at a time. v4 candidate: per-phase `E2E-DESIGN-phase<N>.md` w/ archive flow.
7. **Bundle-suggestion algorithm** — A4's 4-dimension scoring is currently spec heuristic; v4 candidate: drive it from `[ADR candidate]` qualifier tags (foundational ↔ cross-leaf ↔ user-facing) per ADR-TRIGGERS.md.
8. **Entry-filter Status source** (surfaced 2026-05-27) — entry filter + Phase A read impl.md frontmatter `Status`, but DAG `## Leaf Status` can disagree (a leaf `/to-build` marked `partial` while its impl doc stays `ready`). v3 keys on impl.md frontmatter; v4 candidate: reconcile or document precedence explicitly in a shared protocol (same class as `/verification-overview`'s three-way Status disagreement).
