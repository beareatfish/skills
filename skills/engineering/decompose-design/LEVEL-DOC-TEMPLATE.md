# Level Doc Template

Every `design.md` produced by this skill uses this exact structure. Do not invent sections; do not omit sections. If a section has nothing to say, write "None" — that itself is a signal.

## Template

```md
---
spec-version: 5
produced-by: decompose-design
produced-at: {ISO 8601 UTC}
---

# {Module Name}

## Code Touched

(Brownfield only. Greenfield: "Greenfield — no existing code yet.")

- {file:lines} — {what was learned}
- {file} — {what was learned}
- (no hits for "{term}" — likely new)

## Purpose

{One sentence. No "and".}

## Non-Purpose

(**Hard never-goals** — out of scope across ALL iterations of this project. Distinct from `## Deferred` below. 2–4 items.)

- {Concrete thing this module does NOT do — permanently}
- {Another one}

## Deferred (phase 2+)

(Items in **eventual** project scope, deliberately NOT in this iteration. Each entry MUST carry a **cross-phase invariant** — what does THIS iteration's design need to preserve so a future phase can pick this up without restructuring? — AND a **deferral basis** — why is it deferred. Only `cost`-based deferrals must name the mechanism the cost estimate assumes: phase economics is a function of mechanism, and an unverified mechanism makes the economics sand.)

- **{Item description, ≤ 10 words}** — target phase: `{phase 2 | phase 3 | phase 2+ | unknown}`.  
  Cross-phase invariant: {one sentence — what this iteration's design / schema / interface must preserve so the deferred work can land cleanly later (e.g. "current `mirror_meta` key must be `(mirror_id, source_id)` composite, not bare `mirror_id`, to allow phase-2 multi-source")}.  
  Basis: {`cost(mechanism assumption: <the assumed mechanism, one sentence>)` | `risk(<blast-radius / maturity concern>)` | `dependency(<what must land first>)`}
- **{...}** — ...

(Or "None — this iteration is the only intended phase." for single-phase projects.)

**Don't confuse with `## Non-Purpose`**: if you'd consider doing X in a future phase, it's Deferred (capture invariant); if you'd never do X regardless of phase, it's Non-Purpose. The wrong categorization loses information at distill time.

## Boundary & Interface

(Output of Step A — Imagine the system. Sketch happy-path narrative first: a 3-7 step paragraph reading "X happens → Y processes → Z results". Then list the formal contract below.)

**Happy path (narrative, 3-7 steps):**
{Prose paragraph describing normal operation. Not a list. Reading it should answer "what does this module do, in time?".}

Tag every name below: `→ <file:line>` (verified), `(new)` (explicitly new), or `(assumption: …)` (unverified).

**Inputs:** {term, tagged} — {desc}
**Outputs:** {term, tagged} — {desc}
**Invariants:** {claim, tagged}

## Error modes

(Output of Step A's anomaly catalogue + Step C's Q11 allocation. Each entry below is one anomaly. Probability tags: `daily` / `monthly` / `quarterly` / `hypothetical-only`.)

- **{anomaly}** — probability: `{tag}`. Trigger scenario: {one-line concrete real-world trigger; required for any non-`hypothetical-only` tag}.
  - **Owned by:** {child module name from Child Modules below, OR "this module itself"}.
  - **Placement:** {happy-path | this design.md (acknowledged here, not expanded) | child's implementation.md (acceptance criterion + later step) | Open Question}.
  - **Handling:** {free via primitive: [ADR-NNNN section X]} OR {one-line implementation hint} OR {"see Open Questions"}.

(Or "None at this level — error modes belong to children." for thin parent modules.)

## Dependencies

Tag every module name as above.

**Upstream (what this calls):**
- {Module name, tagged} — {why}

**Downstream (who calls this):**
- {Module name, tagged} — {how they use it}

## Child Modules

(Output of Step B — Decompose by happy path. Each child carries a Q10 cleanliness block. Q10 fields must all be present; an undecidable field means the child should NOT be proposed — move to `## Open Questions` instead.)

1. **{Child name}** — {one-line purpose}. See [./children/{child-slug}/design.md](./children/{child-slug}/design.md)
   - **Cohesion** (Q10): {one sentence — what cohesively belongs inside}.
   - **Anti-scope** (Q10): {one sentence — what's deliberately not inside}.
   - **Interface to siblings** (Q10): {one sentence per sibling-pairing — how they talk}.
   - **Blast radius if wrong** (Q10): {1 leaf | > 1 leaf — resolution: (i) `[ADR candidate (cross-leaf | foundational)]` for <decision>, OR (ii) refactored into this parent, OR (iii) accepted with rationale: <one sentence>}.
2. **{Child name}** — {one-line purpose}. See ...
   - **Cohesion** ...
   - ...

(Or "Leaf — no children." for leaf modules; Q10 block is skipped for leaves since they have no sub-decomposition to gate.)

## Stress-test walks

(Output of Step C — multi-lens stress-test. Each lens probes a different class of hidden cross-leaf decision. Lens output below; STOP rule: anything that fails any lens defaults to `## Open Question`, not "patch the children".)

### Anomaly lens (Q11) → see ## Error modes above
(Q11 output already structured in `## Error modes` section above — each anomaly carries owning child + probability + placement.)

### Lifecycle lens (Q11a) — MANDATORY

- **First-time bootstrap**: {owning child + 1-sentence coordination story | "Not applicable: <reason>"}
- **Steady-state upgrade** (v_N → v_N+1): {single-child-upgradeable? wire/persistence backward-compat? | OQ if rollback-unsafe}
- **Rollback** (v_N+1 → v_N): {backward path exists? | OQ + `[ADR candidate (foundational)]` if rollback-unsafe}
- **Long-running drift** (months): {what accumulates? owning child for cleanup/GC/quota?}
- **Sunset / wind-down**: {graceful shutdown story | "Not applicable: <reason>"}

### Evolution lens (Q11b) — STRONGLY RECOMMENDED

3 plausible next features:

1. **{feature description, ≤ 10 words}** — `extend only` | `re-cut children X+Y` | `add new top-level child`. Reason: {≤ 1 sentence}.
2. **{...}** — ...
3. **{...}** — ...

(If ≥ 2 of 3 require re-cut → surface as Open Question: decomposition may be over-fit to current spec.)

Or: "Q11b deferred — reason: <one-liner>".

### Observability lens (Q11c) — STRONGLY RECOMMENDED

Per child:

- **{child name}** — Failure signal: {how operator detects this child broke vs sibling}. Correlation: {trace ID / sequence number that ties cross-sibling}. Owned metrics: {1-2 key metrics}.
- ...

(If any child's failure signal is "operator sees symptom downstream and guesses" → surface as Open Question or ADR candidate for interface widening.)

Or: "Q11c deferred — reason: <one-liner>".

### Concurrency lens (Q11d) — STRONGLY RECOMMENDED when multi-actor

3-5 multi-actor scenarios:

- **{scenario, ≤ 12 words}** — Owning child (serializer / arbitrator): {single-point name + mechanism: mutex / FDB tx / single-leader}. Race risk remaining: {≤ 1 sentence}.
- ...

(If any scenario has no clear single-owner → surface as Open Question. Concurrency-without-owner = production race bugs.)

Or: "Q11d Not applicable — reason: system is single-actor / strictly batch / etc."

## Testability

Given {setup}, when {action}, expect {observable outcome}.

(One sentence. If you need more than one, the boundary is too wide.)

## Open Questions

- {Question that needs user input before this module can converge}
- {Another one}

(Or "None." if everything was resolved during self-grill.)

## Convergence Check

- [ ] Purpose fits in one sentence, no "and"
- [ ] Non-purpose has ≥ 2 concrete items
- [ ] Interface uses CONTEXT.md vocabulary (no drift terms)
- [ ] Each child module passes the deletion test
- [ ] No two siblings share responsibility
- [ ] Independently testable (the Testability sentence stands alone)
- [ ] Open Questions is empty OR all entries flagged for user
- [ ] Brownfield grounding (a): every Dependencies / Boundary name tagged `→ file:line` / `(new)` / `(assumption)`
- [ ] Brownfield grounding (b): `(new)` + `(assumption)` items ≤ 50% of named items in this doc
- [ ] Size budget respected (≤ 150 lines, ≤ 5 children, ≤ 3 nested bullet levels)
- [ ] Deferred items (if any) each carry a target phase + concrete cross-phase invariant + deferral basis (`cost(mechanism assumption: …)` / `risk(…)` / `dependency(…)`); none are actually never-goals in disguise (those belong in `## Non-Purpose`)
- [ ] Q10 cleanliness gate passed for every child (cohesion + anti-scope + interface + blast-radius resolution all filled; no child proposed despite fuzzy Q10)
- [ ] Q11 (anomaly lens) error mode allocation: every entry in `## Error modes` has owning child + probability tag + (for non-hypothetical tags) concrete trigger scenario + placement layer + handling note. No corner case (probability << 1%) elevated to top-level child.
- [ ] Q11a (lifecycle lens) mandatory walk: all 5 phases (bootstrap / upgrade / rollback / drift / sunset) covered in `## Stress-test walks → Lifecycle` — each is owning-child-named OR explicit "Not applicable: <reason>" OR Open Question
- [ ] Q11b/c/d (evolution / observability / concurrency lenses) walked OR explicitly deferred with rationale in `## Stress-test walks`. Q11d auto-`Not applicable` only when no multi-actor scenarios exist.
- [ ] 3-step methodology evidence: happy-path narrative in `## Boundary & Interface` written BEFORE Child Modules; `## Error modes` anomaly catalogue authored at Step A (not back-filled from chosen children); `## Stress-test walks` written AFTER Q10 passed; no silent omission of any Step C lens.
```

## Rules

- **Code citations** use the `file:line @ symbol` anchor format per [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md). Symbol is identity, line is hint. In `Code Touched`, citing `src/foo.go:42-58 @ ParseConfig` is preferred to bare `src/foo.go`.
- **No file paths in prose** outside the structured anchor format. The only links allowed are to child `design.md` files.
- **No code blocks** except schemas, state machines, or type shapes where prose loses precision (mirrors `to-spec`).
- **Use `CONTEXT.md` vocabulary** for every module/concept name. If a term isn't there yet, add it to `CONTEXT.md` at the moment of resolution — use the format in [../grill-with-docs/CONTEXT-FORMAT.md](../grill-with-docs/CONTEXT-FORMAT.md).
- **150-line ceiling.** If the doc would exceed it, the level is doing too much — extract a child.
- **Leaf modules** still fill in every section; they just write "Leaf — no children." under *Child Modules* and omit the `children/` directory on disk.
