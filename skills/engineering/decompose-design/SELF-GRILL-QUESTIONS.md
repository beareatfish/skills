# Self-Grill Questions

The fixed question list the skill walks for each module before the user checkpoint. Answer each one in the draft `design.md`. No improvisation, no skipping.

**Organized by the 3-step methodology in [SKILL.md](./SKILL.md):**

- **Step A — Imagine the system**: Q1 Purpose, Q2 Non-Purpose, Q3 Boundary & Interface (happy path), Q6 Invariants & failure modes (anomaly catalogue), Q7 Risks & unknowns
- **Step B — Decompose by happy path**: Q4 Upstream deps, Q5 Downstream callers, Q8 Candidate child modules, Q9 Sibling-overlap, **Q10 Cleanliness gate** (cohesion + interface + blast-radius)
- **Step C — Stress-test with multiple lenses** (each lens probes a different class of hidden cross-leaf decision):
  - **Q11 Error mode allocation** (failure-mode lens) — mandatory
  - **Q11a Lifecycle walk** (time-dimension lens) — mandatory
  - **Q11b Evolution walk** (anti-ossification lens) — strongly recommended
  - **Q11c Observability walk** (debuggability lens) — strongly recommended
  - **Q11d Concurrency walk** (multi-actor race lens) — strongly recommended when multi-actor scenarios exist

The ordering matters. Do not start Q4-Q10 before Q1-Q3+Q6-Q7 are stable; do not start Q11-Q11d before Q10 has passed for every proposed child. Each Step C walk follows the same STOP rule: anything that can't be cleanly allocated → SURFACE AS `## Open Question`, do not patch the children.

## Answer sources (in order)

For every question, exhaust each source before falling back to the next:

1. **Parent design doc** — the level above this module. The parent's *Boundary & Interface* and *Child Modules* sections constrain what this module is allowed to do.
2. **`CONTEXT.md`, `docs/adr/`, and `docs/design/CODEBASE-SURVEY.md`** — domain vocabulary, prior decisions, and the existing-code snapshot (for brownfield).
3. **Codebase** — grep and read real code to ground claims.
4. **Conversation context** — what the user has said in this session.
5. **HITL escape** — if none of the above resolve it, append the unresolved question to the draft's `## Open Questions` section. **Never guess.**

### Brownfield rule (mandatory)

When existing source code is present:

**1. Pre-grill code touch (per module, every recursion level).**
Before opening the nine questions, do a fresh code lookup for this module's keywords:

- ≥ 1 grep for terms in the module's name / hypothesised purpose.
- ≥ 1 file read on what grep surfaces (or on a clearly-relevant existing file).
- Record findings in a `## Code Touched` block at the top of the draft `design.md`, using the anchor format from [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol`):

  ```
  ## Code Touched
  - src/orders/Repository.ts — OrderRepository.save() / findById() exist
  - src/orders/types.ts — Order has {id, lineItems, status, customerId}
  - (no hits for "PriceCalculator" — likely new)
  ```

Do **not** skip this just because Step 0 already produced `CODEBASE-SURVEY.md` — the survey is a global summary; this is per-module and per-recursion-depth. Drift over depth is exactly the failure mode this catches.

**2. Citation tagging (mandatory for Q3 / Q4 / Q5).**
Every name in *Boundary & Interface*, *Upstream Dependencies*, and *Downstream Callers* must carry one of:

- `→ <file:line>` — verified in code you just read.
- `(new)` — explicitly a new module/type/seam.
- `(assumption: <one-sentence reason>)` — believed but not verified; also goes into *Open Questions*.

Naming without any tag is forbidden — that's the failure mode. If naming differs from existing code, reuse the real name or propose a renaming ADR.

**3. New-plumbing birth certificate.**
Any design that adds a field / pipe / protocol layer to "carry value X to Y" must first prove **X is not already reachable at Y today** — run the refutation-framed hop-by-hop trace per [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) check 8c. "The value isn't there" is the most expensive class of false claim: it births a whole new protocol layer where a few-line Assert sufficed, and unlike an `(assumption)` it bypasses user adjudication once "grounded". Same family as the prior lesson: M3.0a once reinvented `ObjectAM.Put` because access primitives weren't grepped first.

## The fifteen questions

### 1. Purpose
One sentence. No "and". If you can't fit it in a single sentence without compound clauses, the module is doing two things — split it.

### 2. Non-Purpose
2–4 concrete things callers might reasonably assume this module does but it explicitly does NOT. This is the strongest tool against scope creep. Generic non-purposes ("not a database") are useless; reach for things a caller would actually mistake.

### 3. Boundary & Interface
The minimal input/output contract that captures the purpose. Inputs, outputs, invariants, error modes. This is the test surface — if you can't sketch the test from this section, the boundary isn't sharp enough.

### 4. Upstream dependencies
What this module calls or consumes, named by their `CONTEXT.md` terms (not file paths). If a dependency isn't in `CONTEXT.md` yet, add it there first or flag it as an Open Question.

### 5. Downstream callers
Who invokes this and what they need to know to call it correctly. If callers need to know implementation details, the interface is leaking — push the detail into the module.

### 6. Invariants & failure modes
What must always be true. What can go wrong. How failures surface to callers (return type, exception, error event).

### 7. Risks & unknowns
The speculative parts. Anything you're not sure about belongs here — it informs the Open Questions list at checkpoint time.

**Embedded suggestions need their own grounding.** If an Open Question carries a leaning ("suggest extending struct X"), the suggestion itself must carry an anchor — the fact that makes it viable, `→ file:line` — or be explicitly marked `(ungrounded preference)`. Downstream must not treat an ungrounded suggestion as half a decision. The question half of an OQ is policed by 8a; the suggestion half was previously a vacuum — field case: "suggest extending RPCError struct" wasn't grounded against the RPC channel (the error field was a plain string; the response was dropped on error), and build reversed it.

### 8. Candidate child modules
2–5 names, each with a one-line purpose. Apply the **deletion test** from `improve-codebase-architecture`: if you imagine removing this child and the complexity simply moves elsewhere, fold it back into the parent — it wasn't a real module.

A module with zero strong children is a candidate **leaf** — recommend leaf status at the checkpoint.

### 9. Sibling-overlap check
For each proposed child, one sentence stating what it does NOT do relative to its siblings. The sentence must reference a specific sibling by name. If two siblings have overlapping responsibility, merge them (checkpoint option (c)).

### 10. Boundary cleanliness + interface clarity (gate before child proposal)

For **each proposed child module from Q8**, answer in writing:

- **Cohesion** (one sentence): what cohesively belongs inside this child? If you need "and" or "etc.", boundary may be wrong.
- **Anti-scope** (one sentence): what's deliberately NOT in this child?
- **Interface** (one sentence per sibling-pairing): how do they talk? If you need "depends on internals of X" or "it's complicated", the interface is leaking.
- **Blast radius if core decision is wrong**: 1 leaf, OR > 1 leaf?
  - If > 1 leaf: is the cross-cutting concern (i) lifted to ADR via `[ADR candidate (cross-leaf | foundational)]` per [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md), OR (ii) refactored into this parent's own responsibility, OR (iii) explicitly accepted with a one-sentence rationale recorded here?

**If any of cohesion / anti-scope / interface / blast-radius answer is fuzzy or undecidable — STOP.** Do NOT propose this child. Add the undecidability as `## Open Question` at THIS module's level. Do not propose children until resolved. Do not punt to `/to-implementation` to figure it out. Boundary uncertainty caught here costs minutes; deferred, it costs hours-to-days.

Q10 is the **gate of Step B in the [Decomposition methodology](./SKILL.md#decomposition-methodology)** — every Q8 candidate must pass Q10 before Step C runs.

### 11. Error mode allocation (Step C stress-test — happy-path-first principle)

Walk the parent module's `## Error modes` from Q6 (the anomaly catalogue from Step A). For **each anomaly**:

- **Owning module**: name ONE child from Q8 (already filtered through Q10) that owns detection + handling + reporting of this anomaly class.
  - If an error mode requires coordinated handling across ≥ 2 children: smell. Either (a) consolidate handling in one child, OR (b) factor a small dedicated handler module IF the anomaly class is common AND large, OR (c) accept with explicit one-sentence rationale.
  - If a rare corner case (probability << 1% in normal operation) seems to need a new top-level child: REJECT. Push it inside an existing child's error path.
- **Probability anchoring** (anti-LLM-vibes-estimation): for each anomaly tagged anything other than `hypothetical-only`, **name a real-world operational scenario** where it fires at the tagged frequency. If you can't name one (a concrete trigger story), the frequency tag is wrong — re-classify down (often to `hypothetical-only`, which then does NOT influence the architecture).
- **Placement layer by probability** (where exactly does the handling LIVE):
  - `daily+` → part of happy-path; not a corner case at all, must be in Q3 Boundary & Interface
  - `monthly` to `quarterly` → owning module's `design.md ## Error modes` — acknowledge in one sentence, do NOT expand implementation here
  - `hypothetical-only` or never-seen → `## Open Questions` or omit entirely; does NOT influence architecture
  - Rare-but-real → owning module's `implementation.md` — one acceptance criterion + a later implementation step. Often handled "for free" by an existing architectural primitive (look for this first before designing a dedicated handler).
- **Free handling via primitive** (find this before designing): does an existing architectural choice (a parent's invariant, an ADR, a prefix scheme, an idempotency property) implicitly cover this anomaly without dedicated code? If yes — record as "handled by [primitive] per [ADR/section]". This is the highest-quality outcome.

**If an anomaly's ownership is undecidable AT THIS LEVEL** — default action is **SURFACE AS `## Open Question`** at this module level, NOT "patch the children to handle it." Only return to Step B (revise Q8 children) if **multiple anomalies fail in a way that suggests the happy-path axis itself is wrong**.

**Example (good)**: cdc rebootstrap + existing subscriptions — owning module is `bootstrap-clone`; handled "for free" by ADR-0004's `replication/` prefix skip (bootstrap doesn't touch subscriber state; post-restore replay just works); only surface is one acceptance criterion in bootstrap-clone's `implementation.md`. Zero top-level architectural impact.

**Example (bad)**: minting `subscription-rebootstrap-handler` as a top-level child to coordinate this — distorts the happy-path data flow diagram for an event that fires once a quarter. Reject.

### 11a. Lifecycle walk (Step C — time-dimension lens, MANDATORY)

Beyond steady-state happy path, walk each lifecycle phase. For each, name the owning child(ren) + coordination story OR mark "Not applicable: <reason>":

- **First-time bootstrap** — who coordinates initial setup? Are there child-startup ordering dependencies? Does any child assume prior state exists?
- **Steady-state upgrade** (v_N → v_N+1) — can a single child be upgraded independently, or must siblings move in lockstep? Are wire formats / persistent schemas backward-compatible (one-version skew tolerated)?
- **Rollback** (v_N+1 → v_N) — is there a backward path for any persistent state change? If not, surface as Open Question — "rollback-unsafe" is a foundational decision worth ADR-tagging.
- **Long-running drift** (system runs for months) — what accumulates (queue depth, log volume, KV size, file cardinality)? Who owns cleanup / GC / quota enforcement?
- **Sunset / wind-down** — graceful shutdown story? How do dependents detect this module is going away?

**Each phase that's not "Not applicable" should map to an owning child OR surface as Open Question if undecided.** The classic miss: lifecycle phases (especially rollback + long-running drift) are deferred to "we'll deal with it later" — that "later" is when corner cases emerge into your top-level architecture.

**Example (good catch)**: cdc's rebootstrap + Outgoing Buffer truncate race — surfaced via lifecycle walk (bootstrap-clone phase against truncate-policy steady-state) → led to ADR-0015 placeholder Subscriber proposal at design time, not at to-implementation time.

### 11b. Evolution walk (Step C — anti-ossification lens, STRONGLY RECOMMENDED)

List **3 plausible next features** the user / team might want in the next 6 months. For each, walk it against the proposed children:

- **{plausible feature N}** — implementation requires: `extend only` (fits current decomposition) | `re-cut children X+Y` (current boundary needs adjustment) | `add new top-level child` (current scope didn't anticipate this axis).

If **≥ 2 of 3** require `re-cut` or `new top-level child`, the current decomposition is over-fit to the current spec. Surface as Open Question: "decomposition may be too narrow — consider widening child X's responsibility, OR accept that future feature Y will require restructuring".

This walk catches **premature commitment** — over-specializing children to current feature set leaves no seam for future extension. Don't go to the other extreme (don't design for hypothetical features), but DO check that 2-3 obvious-next-step features don't immediately require restructure.

### 11c. Observability walk (Step C — debuggability lens, STRONGLY RECOMMENDED)

For **each child**, answer:

- **Failure signal** (one sentence): how does an operator detect THIS child is broken (vs a sibling)?
- **Correlation** (one sentence): can a single request / operation be traced across this child and its peers via shared trace ID, correlation ID, or sequence number?
- **Owned metrics** (1-2 metrics): which observable values does this child own and emit?

If any child's failure signal is "operator just sees the symptom downstream and guesses" — interface widening is needed (the child should expose status / health / metric explicitly). That widening often crosses module boundary → surface as Open Question or ADR candidate.

This walk often reveals **invisible coupling** — when a problem in module X surfaces only as a symptom in module Z, X's interface is missing observability surface.

### 11d. Concurrency walk (Step C — multi-actor race lens, STRONGLY RECOMMENDED when applicable)

Skip if the system has no multi-actor scenarios (rare). Otherwise, list **3-5 scenarios where multiple actors interact concurrently**. For each:

- **Scenario** (one sentence): e.g., "two operators issue `delete` on same resource simultaneously"; "user request lands while background worker is mid-commit"; "system restart mid-transaction".
- **Owning child** (single point that serializes / arbitrates): where is the mutex / single-leader / FDB transaction boundary?
- **Race risk** (one sentence on what's still possible): even with the serializer, what races remain? acceptable or surface?

**Always walk this scenario — cross-time ownership transfer** (it falls in the crack between the anomaly and concurrency lenses): can the same resource / key change owner along a failure path? When cleanup logic (rollback / GC / sweep) deletes it, **what guarantees it still belongs to this transaction**? Field case: the loser's idempotent rollback deleted a key that by then belonged to the concurrent winner (clobber) — a dual-anchor evidence chain had "verified" the reuse path and still missed it. Honest expectation: design-time recall for this class has a ceiling; this scenario raises the odds, build-time remains the final review.

If no clear single-owner for a scenario → racing children → surface as Open Question. Concurrency-without-owner is the recipe for "occasionally produces inconsistent state and we can't reproduce it" production bugs.

## When you've answered enough

Proceed to the checkpoint only when:

- Q1–Q3 + Q6 (Purpose, Non-Purpose, Boundary, Invariants & failure modes) have crisp answers — Step A complete
- Q8 (children) survives the deletion test AND Q10 (cleanliness gate) passes for every candidate — Step B complete
- Q11 (anomaly) + Q11a (lifecycle) walked for every entry, each with owning module + placement / coordination story — Step C **minimum** complete
- Q11b (evolution) + Q11c (observability) walked (strongly recommended; document "Not applicable: <reason>" if user opts out)
- Q11d (concurrency) walked if multi-actor scenarios exist
- The convergence checklist (`CONVERGENCE-CHECKLIST.md`) is fully ticked, or every unchecked item is captured in Open Questions

Otherwise loop back to the weakest answer's step (A / B / C) and re-grill. **Skipping Step C — any of its lenses — is the dominant failure mode**. Every cdc-iteration cross-leaf surprise was a Step C insight that wasn't done at decompose time. The 4 lenses (anomaly + lifecycle + evolution + observability + concurrency) cover orthogonal failure modes; missing one lens = missing one class of hidden cross-leaf decision.
