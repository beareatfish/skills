---
name: design-sketch
description: Generate a single `docs/design/SKETCH.md` that lets a *from-zero* reader build a complete mental model of a system's **form** — how it's measured, who operates it and through what surfaces, its modules, its flows (autonomous loops + operator workflows), its cross-cutting concerns (经线) each tagged to a measurement dimension, plus operational and local decisions. Sourced by **three independent lenses** (form / measurement / actor-interface) over **multiple evidence sources** (`design.md`, ADRs, CONTEXT, DAG, and the actual code + tests) — NOT by document extraction — so concerns that are "too obvious to write down" (platform-substrate limits, object-store semantics, resource bounds) still get surfaced via the measurement-dimension completeness gate. Read-only — writes only `docs/design/SKETCH.md`. Fifth reader-question companion to `/design-overview` (narrative reasonableness), `/design-review` (drift), `/verification-overview` (status), `/interrogate-design` (Q&A). Use when a new joiner / reviewer needs to grasp a system's shape from zero, or the user mentions "design sketch", "设计素描", "系统形态 / 骨架", "how does this whole thing work and what shapes it", or invokes `/design-sketch`. Stage-agnostic — runs whenever ≥ 1 `design.md` exists.
spec-version: 1
spec-history:
  v1: initial release
---

Shared protocols: [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (frontmatter on emitted `SKETCH.md`; version-skew detection is mild — see "Version skew" below).

# Design Sketch

Produce a single document that a person who has **never seen this system** can read top-to-bottom and walk away with a complete mental model of its **form**: what it is, how you'd judge it, who operates it, how it runs, and which decisions hold it up. The reader's job after reading is to *understand the shape* — not to judge reasonableness (`/design-overview`), find drift (`/design-review`), check status (`/verification-overview`), or ask questions (`/interrogate-design`).

**Read-only.** Never modifies `design.md`, `implementation.md`, ADRs, or CONTEXT.md. Writes only `docs/design/SKETCH.md` (overwritten each run — snapshot, not history).

**Output language matches the source docs** (Chinese / English / mixed — follow `CONTEXT.md` and the root `design.md`).

## The core idea: lens-driven generation, not document extraction

The trap this skill exists to avoid: **extracting from documents inherits the documents' silences.** The most fundamental constraints (platform transaction limits, object-store semantics, resource bounds) are exactly the things "too obvious to write down" — so they have no ADR, no design section, and an ADR-walk / module-walk / flow-walk never surfaces them.

The fix is to **generate** the concern set from three independent lenses, asked from first principles regardless of what the docs mention, then **ground** each finding in evidence (`design.md`, ADRs, **and the actual code + tests**):

1. **Form lens** — what are the parts and how do they move? → modules, flows.
2. **Measurement lens** — how is this system judged good / bad / unable-to-run? → quality dimensions → the concerns each demands.
3. **Actor-interface lens** — who touches it, through what surfaces, in what workflows? → operational concerns & operator flows.

The measurement lens is the completeness spine: **every measurement dimension must yield at least one cross-cutting concern (经线); a dimension with none is a hole** — go find it, including in code/tests, not just docs. See [COMPLETENESS-GATE.md](./COMPLETENESS-GATE.md).

## When to use

Stage-agnostic; minimum is **one `design.md`** under `docs/design/`. Good moments:

- A new contributor / reviewer needs to understand an unfamiliar system's shape from zero.
- After `/decompose-design` or `/to-implementation` — a form-level orientation alongside `/design-overview`.
- Before onboarding / handoff — the "read this first" artifact.

Not a build gate. The user is always free to proceed without it.

## Inputs

**Required**: every `docs/design/**/design.md` reachable from the root.

**Strongly recommended (this skill reads more widely than its pure-docs siblings)**:
- `docs/adr/*.md` — decisions (classify each as invariant / 经线 / operational / local / flow-mechanism; an ADR represented nowhere = a gap).
- **The actual source code + tests** — worker loops, CLI subcommands, RPC handlers, hooks, routines, GUCs. This is where flows and platform-given constraints are grounded. For a large tree, delegate a flow-enumeration sweep to an `Explore` agent (return: flows with trigger / path / nature / primary-secondary / grounding).
- `docs/design/IMPLEMENTATION-DAG.md` (usually at the **design root**, not under the specific tree, and may be shared across trees — don't report it "missing" just because it isn't under `<tree>/`), `CONTEXT.md`, the Q11a–d lenses in `design.md`.

Missing recommended inputs → still produce `SKETCH.md`; note absences in passing.

**Docs-only degraded mode.** If the code sweep is skipped (no code access, or a fast run), ground flows from each `design.md`'s happy-path narrative + ADRs and mark would-be code anchors `〔grounded in design.md / ADR〕`. The gate's "flows grounded in code/tests" check then downgrades to "grounded in `design.md` happy-path + ADR"; record the downgrade in the emitted `method:` frontmatter. Prefer the code sweep when possible — it is what catches *present-but-undocumented* flows and *platform-given* constraints.

## Process

1. **Gather evidence (multi-source).** Read the `design.md` tree, ADRs, DAG, CONTEXT. Sweep the code + tests for real flows (delegate to `Explore` if large). Hold this as *evidence to ground*, not as the enumeration itself.
2. **Measurement lens first.** Derive the dimensions by which this system is judged (start from the menu in COMPLETENESS-GATE.md; add domain-specific ones). This frame is independent of doc silence — it is what catches the "obvious" constraints.
3. **Actor-interface lens.** Enumerate roles, users, operational surfaces (CLI / config / GUC / RPC / files / queries / observability), and operator workflows.
4. **Form lens.** Modules + invariants; flows split into **autonomous loops** vs **operator workflows**; pick the primary steady-state loop and trace it as one clean happy-path with pins.
5. **Derive 经线 (cross-cutting concerns), each tagged to a measurement dimension.** Run the completeness gate: every dimension has ≥ 1 经线, every ADR is placed, every operator workflow exists. Holes → search code/tests for the missing platform-given.
6. **Separate the decisions by shape:** operational decisions (single list) vs local decisions (3-beat cards: 直觉 → 会坏在 → 所以). Promote anything recurring across flows to a 经线 instead.
7. **Ground, then hide the grounding.** Each concern/decision carries an evidence anchor (`file:line` / ADR id / test), kept in line-end markers and the drill-down footer — **never** cluttering the prose.
8. **Emit `SKETCH.md`** from [SKETCH-DOC-TEMPLATE.md](./SKETCH-DOC-TEMPLATE.md). Obey the layout rules (bullet落点, no `·`-run paragraphs, breathing room).
9. **Run [COMPLETENESS-GATE.md](./COMPLETENESS-GATE.md)**, then checkpoint with the user.

## Layout discipline (learned the hard way)

- Each 经线: heading (with its dimension) → one "why" sentence → **落点 as a bullet list** → optional "→ 于是" punchline. Never a dense paragraph with inline `·`-separated lists.
- Convert every `·`-run enumeration into a vertical bullet list.
- Introduce vocabulary at first use (the reader is from zero).
- Tables for lookup (measurement dimensions, modules, surfaces); prose/bullets for reading.

## What this skill does NOT do

- **No status / progress** (done, partial, blocked, AC counts) — that's `/verification-overview`. SKETCH is form, not state.
- **No drift signals / severity tags** — that's `/design-review`.
- **No reasonableness verdict, no "is this a good design"** — that's `/design-overview`.
- **No file:line anchors in the prose** — grounding lives in line-end markers + the drill-down footer.
- **No full ADR text** — distil to the concern and where it lands.
- **It is not a build gate** — it produces understanding, not judgment.

## Companion positioning

Fifth reader-question over the same `docs/design/` tree:

| Reader's question | Skill | Output |
|---|---|---|
| "Does this design make sense?" | `/design-overview` | `OVERVIEW.md` — narrative |
| "Is it consistent enough to build?" | `/design-review` | `REVIEW.md` — drift |
| "What's built / tested vs not?" | `/verification-overview` | `VERIFICATION.md` — status |
| "Let me ask the design questions." | `/interrogate-design` | (interactive, no file) |
| **"Help me grasp its whole form from zero."** | **`/design-sketch`** | **`SKETCH.md` — form** |

`/design-overview` is a ≤ 300-line prose read for *judging* a design in one sitting; `/design-sketch` is a structured *teaching* artifact whose completeness is gated by measurement dimensions and which reads code, not just docs. Different reader, different method.

## Version skew

Forgiving on input spec-versions (a sketch is a narrative, not a contract). Note material skew in a passing sentence. If `SKETCH.md` itself exists at a higher `spec-version` than this skill (downgrade), stop and alert.
