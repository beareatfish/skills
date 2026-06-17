# Completeness gate — three lenses + the measurement spine

The point of this gate: **document extraction inherits document silence.** Walking ADRs / modules / flows only surfaces what someone chose to write down. The most load-bearing constraints are "too obvious to document" and slip through. The gate generates the concern set from three independent lenses and forces every measurement dimension to produce a concern — so the silences get filled.

Run all three lenses, then the convergence checks. A failed check points back to a lens.

---

## Lens A — Measurement (the completeness spine)

Ask, independent of what the docs say: **how is this system judged good / bad / unable-to-run?** Each "yes, that matters" dimension demands at least one cross-cutting concern (经线). **A dimension with no 经线 is a hole — go find the concern, searching code + tests, not just docs.** (The missing one is usually a platform-given.)

Starting menu (add/remove per system):

| Dimension | The question it asks | Concerns it typically demands |
|---|---|---|
| Correctness | consistent, no loss/dup/reorder, internally non-contradictory | ordering, idempotency, isolation of incompatible state |
| Durability / crash-safety | survive crash/restart on any side without loss | progress watermarks, idempotent replay |
| Liveness / lag | keeps making progress, bounded lag | self-heal, lag observability |
| Non-interference | doesn't slow/disturb the thing it observes | async/out-of-band, backpressure |
| **Viability** | *can it even run on this substrate?* | **platform txn/size/time limits, external-store semantics** ← classic blind spot |
| Operability | bootstrap / teardown / recovery / diagnosis | lifecycle flows, observability, concurrency safety |
| Isolation & security | bounded blast radius, controlled access | trust boundary, auth, read-only gates |
| Bounded resource | memory / disk / queues don't grow unbounded | GC, caps, batch limits |
| Evolvability | grows to next phase without breaking | versioning, reserved seams |

The two dimensions most often missed by doc-extraction are **Viability** and **Bounded resource** — precisely because their constraints (transaction limits, store semantics, memory caps, un-wideable id widths) are environmental givens nobody "decided," so they have no ADR.

**Ordering for emission (the 功能要害 / 工程关注点 cut the template asks for):** functional concerns — correctness, durability, liveness, non-interference of the *core data path* — come first; engineering concerns — viability, operability, isolation, bounded resource, evolvability — come after the divider.

---

## Lens B — Actor / interface

Enumerate, regardless of what the docs emphasize:

- **Roles** — every actor, including *autonomous* ones (workers, supervisors, GC routines, schedulers), not just humans.
- **Users** — who drives it, who consumes it.
- **Operational surfaces** — CLI subcommands, config/deploy files, GUCs/flags, RPC namespaces, artifact files, query interfaces, observability surfaces. (This whole class is usually absent from design docs.)
- **Operator workflows** — for each thing a user can do, is there a flow? A surface with no workflow, or a workflow with no surface, is a gap. Watch especially for a missing **observe/inspect-health** workflow.

Interface/operational decisions surfaced here (two-step orchestration, CLI shape, config dispatch, deploy-time invariants) go in the SKETCH's **Operational decisions** section, not mixed into data-plane concerns.

---

## Lens C — Form

- **Modules** — each with one-line responsibility; one collaboration diagram.
- **Flows** — split **autonomous loops** (run themselves) from **operator workflows** (human-driven). Pick the primary steady-state loop and trace it as a clean happy-path with pins.
- **Decisions by shape:** point decision (one step, one flow) → local 3-beat card; recurring across flows → promote to a 经线; whole-system rule → invariant.

---

## Convergence checks

Tick all before writing. A failure points to the lens to revisit.

- [ ] Every **measurement dimension** (Lens A) has ≥ 1 经线; none is empty (or the empty one is explicitly justified as N/A).
- [ ] Every **ADR** is placed somewhere (invariant / 经线 / operational decision / local card / flow mechanism). An unplaced ADR = a missing element.
- [ ] Every **operational surface** (Lens B) is reachable by some flow; every operator workflow has a surface. Health-inspection workflow exists.
- [ ] Each **经线** is tagged with the dimension it serves and lists its落点 as bullets across ≥ 2 flows (if it touches only one step, it's a local decision, not a 经线).
- [ ] **Flows** are grounded in code/tests, not only in `design.md` happy-path prose (catches "designed but absent" and "present but undocumented"). *Docs-only degraded mode:* downgrades to "grounded in `design.md` happy-path + ADR", recorded in `method:` frontmatter — acceptable for a fast run, but prefer the code sweep.
- [ ] The primary loop is traced once, clean, with pins; other flows are one-liners.
- [ ] No status/drift/verdict content leaked in (those are sibling skills).
- [ ] Grounding anchors are at line-ends / footer, never mid-prose.
- [ ] Layout: no `·`-run paragraphs; 经线 use bullet落点; terms introduced at first use.
- [ ] Output language matches source docs.

If a check fails, loop to its lens — do not paper over it. The whole value of this skill is that the gate refuses to let a silent gap pass as "covered."
