# Engineering

Skills I use daily for code work.

> Pipeline (per delivery phase): `/decompose-design` (once, full tree) → **`/phase`** (per-phase scoping, user-driven) → `/grill-with-docs` (in-scope ADRs) → `/to-implementation` (in-scope leaves) → `/design-review` (drift gate) → `/to-build` (per leaf). Loop back to `/phase` for next phase. `/design-overview` is a stage-agnostic narrative companion to `/design-review`. `/pivot-design` coordinates within-phase architectural reversal (ADR-first gate + supersession + audit log). `/distill-design` performs paradigm reset (rare) — full tree archive + new CHARTER. All pipeline skills share concept references under [`pipeline-shared/`](./pipeline-shared/README.md) (not a skill itself — `ANCHOR.md`, `ADR-TRIGGERS.md`, `SPEC-VERSION.md`).

## User-invoked

Reachable only when you type them (`disable-model-invocation: true`).

- **[ask-matt](./ask-matt/SKILL.md)** — Ask which skill or flow fits your situation. A router over the user-invoked skills in this repo.
- **[grill-with-docs](./grill-with-docs/SKILL.md)** — Grilling session that challenges your plan against the existing domain model, sharpens terminology, and updates `CONTEXT.md` and ADRs inline.
- **[triage](./triage/SKILL.md)** — Triage issues through a state machine of triage roles.
- **[improve-codebase-architecture](./improve-codebase-architecture/SKILL.md)** — Find deepening opportunities in a codebase, informed by the domain language in `CONTEXT.md` and the decisions in `docs/adr/`.
- **[setup-matt-pocock-skills](./setup-matt-pocock-skills/SKILL.md)** — Scaffold the per-repo config (issue tracker, triage label vocabulary, domain doc layout) that the other engineering skills consume.
- **[to-issues](./to-issues/SKILL.md)** — Break any plan, spec, or PRD into independently-grabbable GitHub issues using vertical slices.
- **[to-prd](./to-prd/SKILL.md)** — Turn the current conversation context into a PRD and submit it as a GitHub issue.
- **[prototype](./prototype/SKILL.md)** — Build a throwaway prototype to flush out a design — either a runnable terminal app for state/business-logic questions, or several radically different UI variations toggleable from one route.

## Model-invoked

Model- or user-reachable (rich trigger phrasing so the model can reach for them).

- **[diagnosing-bugs](./diagnosing-bugs/SKILL.md)** — Disciplined diagnosis loop for hard bugs and performance regressions: reproduce → minimise → hypothesise → instrument → fix → regression-test.
- **[tdd](./tdd/SKILL.md)** — Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./domain-modeling/SKILL.md)** — Actively build and sharpen a project's domain model — challenge terms, stress-test with scenarios, update `CONTEXT.md` and ADRs inline.
- **[codebase-design](./codebase-design/SKILL.md)** — Shared discipline and vocabulary for designing deep modules: small interfaces, clean seams, testable through the interface.
- **[decompose-design](./decompose-design/SKILL.md)** — Recursively decompose a feature into a hierarchical, ready-for-work design-doc tree with per-level user checkpoints. Feeds `/to-implementation`.
- **[phase](./phase/SKILL.md)** — User-driven phase scoping: partitions the design tree's Q11/Q11a-d items (anomalies, lifecycle, observability, concurrency) into in-scope (current phase) vs deferred (later phases). Outputs `docs/design/PHASE.md`. Sits between `/decompose-design` and `/grill-with-docs`. Re-run between phases (previous PHASE.md auto-archived). User-heavy (9:1) — LLM proposes, user decides.
- **[to-implementation](./to-implementation/SKILL.md)** — Take leaf `design.md` files and produce code-grounded `implementation.md` siblings (file anchors, prior art, tagged commands, atomic acceptance criteria). Ready for AFK Claude Code or `/to-issues`.
- **[design-review](./design-review/SKILL.md)** — Mandatory pre-build gate after `/to-implementation`: compresses the tree into ≤ 200-line `REVIEW.md` with mechanical drift signals (boundary leaks, unresolved foundational decisions, DAG mismatches, spec skew). Read-only.
- **[design-overview](./design-overview/SKILL.md)** — Narrative architecture description: ≤ 300-line `OVERVIEW.md` with purpose + module-collaboration mermaid + 3-5 key choices with why-and-consequence + non-goals + open questions. For humans to judge design reasonableness; companion to `/design-review`. Read-only, stage-agnostic.
- **[to-build](./to-build/SKILL.md)** — AFK-execute one `implementation.md` leaf with strict supervision: dep gate, fingerprint check, delegate to `/tdd` + `/simplify` + `/diagnosing-bugs`, escalate on grounding drift, write back Execution Log + DAG status.
- **[to-e2e](./to-e2e/SKILL.md)** — Design e2e tests in two interleaved phases: **Phase A** surfaces e2e-environment `[ADR candidate]`s (framework / topology / fixture / fault-injection / cadence) → `/grill-with-docs`; **Phase B** (after ≥1 e2e ADR Accepted + wire landed) triangulates journeys from 6 sources, writes Given/When/Then + a Cross-leaf coverage map + Uncovered-e2e-only-AC list, and refluxes testability-hook gaps to `/to-implementation`. Produces `docs/design/E2E-DESIGN.md`; does NOT write test code (`/to-build` + `/tdd` do).
- **[verification-overview](./verification-overview/SKILL.md)** — Render a ≤ 400-line `VERIFICATION.md`: traffic-light macro status tree (🟢/🟡/🟠/🔴/⚪/◻️/❔) + NOT-done block grouped by remediation owner + tiered per-leaf cards. Reads cumulative AC state from `## Acceptance walk — current state` sections; cross-links `[ ]` ACs to `/to-e2e` journeys; flags PHASE.md staleness. Read-only; third "what's verified?" companion to `/design-overview` + `/design-review`.
- **[pivot-design](./pivot-design/SKILL.md)** — Coordinate a late-stage architectural reversal when a foundational decision (already in `design.md` / `implementation.md` / ADRs / DAG) turns out wrong: blast radius scan, ADR-first gate, supersession bookkeeping, retrofit-marker enforcement, audit log under `docs/design/pivots/`. Mechanical coordinator only — delegates content to `/grill-with-docs` + `/to-implementation`. Refuses `done` leaves.
- **[distill-design](./distill-design/SKILL.md)** — Clean-restart the pipeline after multi-iteration cruft accumulates. Distills purpose / sticky ADRs / lessons into `docs/design/CHARTER.md` (≤ 400 lines), archives the old tree to `docs/archive/design/<root>-<date>-iter<N>/` (sibling location to avoid context pollution), then hands off to a fresh `/decompose-design` iteration. ADRs persist across iterations as institutional memory. User judgment triggers — no automatic threshold.
