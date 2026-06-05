# Convergence Checklist

Before presenting any module to the user at a checkpoint, the LLM fills in this checklist and includes it as the final section of that module's `design.md`. **A single unchecked box blocks the checkpoint** — loop back and re-grill.

The four user-stated criteria (reasonable complexity, clear details, clear interface, independently testable) are operationalized below as binary checks.

## The checks

### 1. Purpose fits in one sentence, no "and"
**Pass:** A reader can repeat the purpose from memory after one read.
**Fail:** The sentence uses "and" to glue together two activities (e.g., "parse markdown and emit lint warnings" — that's two modules).
**Fix:** Split the module, or pick the dominant activity and demote the other to a child.

### 2. Non-purpose has ≥ 2 concrete items
**Pass:** Each item names something a real caller might assume this does.
**Fail:** Items are generic ("not a database", "not a UI component") or empty.
**Fix:** Imagine the most plausible misuses and write them down.

### 3. Interface uses `CONTEXT.md` vocabulary
**Pass:** Every type, module, or concept named in *Boundary & Interface* and *Dependencies* exists in `CONTEXT.md`.
**Fail:** New jargon appears without being added to the glossary.
**Fix:** Add the term to `CONTEXT.md` using the format in [../grill-with-docs/CONTEXT-FORMAT.md](../grill-with-docs/CONTEXT-FORMAT.md), or replace the term with the existing canonical one.

### 4. Each child module passes the deletion test
**Pass:** Removing the child would force its responsibility back into the parent, creating real bloat — i.e., the child encapsulates something.
**Fail:** Removing the child would just shift code to a sibling or barely change anything — the child is a shallow wrapper.
**Fix:** Fold the failing child back into the parent or into a sibling that genuinely owns the work.

### 5. No two siblings share responsibility
**Pass:** Section 9 of the self-grill (sibling-overlap) names a specific sibling each child does NOT overlap with.
**Fail:** Two children could both plausibly handle the same scenario.
**Fix:** Merge them (checkpoint option (c)) or sharpen the boundary line — usually by asking "who owns the data" or "who is the source of truth".

### 6. Independently testable
**Pass:** The *Testability* section's one-sentence test sketch can be written and run without booting a sibling module or constructing complex parent state.
**Fail:** The test sketch requires "and also run the X service" or "and assume Y has happened".
**Fix:** Either narrow the interface (push the prerequisite into a fixture/seam) or admit this module is not yet a real boundary and absorb it into its parent.

### 7. Open Questions is empty OR all entries are explicitly flagged for the user
**Pass:** Either no open questions remain, or each remaining question is phrased as a yes/no or pick-one decision the user can answer at the checkpoint. Any leaning / recommendation embedded in an entry carries its own anchor (`→ <file:line>` for the fact that makes it viable) or is explicitly marked `(ungrounded preference)`.
**Fail:** Open Questions contains vague worries ("might be a problem with caching") that aren't actionable, OR an entry embeds a recommendation ("suggest extending struct X") that is neither anchored nor marked `(ungrounded preference)` — downstream treats ungrounded suggestions as half-decisions.
**Fix:** Sharpen each item into a decision request, or resolve it by exploring code/docs. For embedded suggestions: ground the fact that makes the suggestion viable, or tag it `(ungrounded preference)`.

### 8. Brownfield grounding (when existing code is present)

Three sub-checks, all must pass.

**8a. Citation tagging.**
**Pass:** Every name in *Dependencies* and *Boundary & Interface* carries one of `→ <file:line>`, `(new)`, or `(assumption: …)`. The `## Code Touched` block at the top of the doc lists at least one real grep / file read for this module.
**Fail:** Bare names with no tag, or `Code Touched` is empty / generic. Means the LLM didn't bother to look (or admit).
**Fix:** Redo the pre-grill code touch (see [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md) "Brownfield rule"). Add a tag to every name. If something can't be verified, mark it `(assumption: …)` and copy the assumption into *Open Questions*.

**8b. Grounding density.**
**Pass:** Combined `(new)` and `(assumption: …)` count is ≤ 50% of named items in *Dependencies* and *Boundary & Interface*.
**Fail:** More than half the names are speculative — the module is greenfield-disguised, or pre-grill was too shallow.
**Fix:** Grep harder — most names probably do exist under a near-variant naming. If they really don't, write a single sentence in *Open Questions* acknowledging "this module is largely new vs the rest of the tree; user should sanity-check whether it belongs at this layer."

**8c. Negative-claim dataflow grounding.**
Applies to **runtime-value claims** of the form "X is dropped / X is always N / X doesn't exist / X is already available" — when the claim is the reason a new field / pipe / protocol layer exists, or the reason some work is omitted.
**Pass:** Every such claim carries a **hop-by-hop trace chain** — the value's full path from producer to this feature's consumption point (`→ produced <file:line> → every intermediate assignment / copy / serialization <file:line> → consumed <file:line>`), each hop confirmed to be the same copy of the same value. OR the claim is downgraded to `(assumption: …)` and copied into *Open Questions*.
**Fail:** Such a claim has only a single anchor or two endpoint anchors. A one-line grep proves "this line writes -1"; endpoint anchors prove "both code sites exist" — neither proves the middle is the same value (field case: `-1` was written to a hash-key *copy* while the wire carried the live object — both anchors true, claim false).
**Fix:** Delegate a **refutation-framed trace** to a general-purpose subagent — task phrased as "try to prove the value IS still reachable at the consumption point", not "find evidence supporting the claim". Traces ≤ 2 hops within one file may be done inline in main context. If the trace stalls → mark `(assumption)` and let 8a route it into *Open Questions* for user adjudication.
**Rationale:** A false claim with a true anchor is MORE dangerous than an `(assumption)` — assumptions get user adjudication via 8a; "grounded" false facts bypass every human review point and become foundation. A false "X isn't there" births an entire protocol layer (proto fields + dual paths + compat matrix + a dedicated leaf + an Accepted ADR) where a 5-line Assert sufficed. New plumbing's birth certificate must survive one refutation attempt.

(Skip checks 8a–8c for greenfield projects — no codebase to ground against yet.)

### 9. Size budget respected
**Pass:**
- `design.md` ≤ 150 lines
- ≤ 5 children proposed
- ≤ 3 levels of nested bullets anywhere in the doc

**Fail:** Any threshold breached.
**Fix:** Over 150 lines means implementation detail is leaking into a high-level doc — extract a child. Over 5 children means the level is doing too much — group children under a deeper sub-level or split this module's purpose. Deep nesting usually signals prose trying to be a tree — flatten or extract.

### 10. Cleanliness gate (Q10) passed for every proposed child
**Pass:** For each child in Q8, the design.md captures all 4 of: cohesion sentence, anti-scope sentence, interface sentence per sibling-pairing, blast-radius assessment. Any child where blast-radius > 1 leaf has its cross-cutting concern either (i) ADR-tagged `[ADR candidate (cross-leaf | foundational)]`, (ii) refactored into the parent's responsibility, or (iii) explicitly accepted with one-sentence rationale. No child was proposed despite a fuzzy / undecidable Q10 answer — fuzzy cases were surfaced as `## Open Questions` instead.
**Fail:** A child appears in Q8 but its Q10 has missing fields, OR its blast-radius > 1 leaf has no resolution (i/ii/iii), OR an undecidable boundary was committed to a child rather than raised as Open Question.
**Fix:** Re-run Q10 per [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md) "Q10 Boundary cleanliness". For children that fail, either tighten boundary, ADR-tag the cross-cut, refactor up to parent, or **convert to Open Question** (preferred over patching). Boundary uncertainty surfaced here costs minutes; deferred to `/to-implementation`, it costs hours.

### 11. Anomaly allocation (Q11) passed for every error mode (Step C — failure-mode lens)
**Pass:** Every error mode listed in Q6 / `## Error modes` has exactly one owning child module named in Q11. Each anomaly carries a probability tag (`daily` / `monthly` / `quarterly` / `hypothetical-only`) AND for non-hypothetical tags, a concrete real-world scenario justifying the frequency. Each anomaly's placement layer (happy-path / `design.md ## Error modes` / `implementation.md` / Open Questions) is recorded. "Free handling via primitive" — anomalies covered by an existing architectural choice without dedicated code — are explicitly noted as such with citation. No corner case (probability << 1%) has been promoted to a top-level architectural concern (no top-level child exists solely to handle a hypothetical-or-rare anomaly).
**Fail:** An anomaly is unallocated, OR has multiple owning children (coordination smell), OR has a probability tag without anchoring scenario, OR a corner case has its own top-level child without happy-path role, OR an anomaly's allocation forced a Q10 violation that wasn't surfaced.
**Fix:** Re-run Q11 stress-test per [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md). For unallocatable anomalies, **default to surfacing as `## Open Question`** at this module level rather than patching the children. Only revise Q8 children if multiple anomalies fail in a way that suggests the happy-path axis itself is wrong.

### 11a. Lifecycle walk (Q11a) passed for every phase (Step C — time-dimension lens, MANDATORY)
**Pass:** All 5 lifecycle phases (bootstrap / steady-state upgrade / rollback / long-running drift / sunset) have an entry in `## Stress-test walks → Lifecycle`. Each phase is either: (a) named owning child + 1-sentence coordination story, OR (b) explicit "Not applicable: <reason>", OR (c) surfaced as `## Open Question` because undecidable. Backward-compatibility / rollback-unsafe decisions (if any) carry an `[ADR candidate (foundational)]` tag or are explicit Open Questions.
**Fail:** A phase is missing, OR carries vague "TBD" without rationale, OR has > 1 owning child without coordination story, OR a rollback-unsafe persistent change wasn't surfaced as foundational decision.
**Fix:** Re-run Q11a per [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md) "11a Lifecycle walk". Time-dimension issues caught here are 10x cheaper than caught at upgrade / rollback / production-drift event.

### 11b. Strongly-recommended lenses (Q11b/c/d) walked OR explicitly deferred (Step C — extensibility / debuggability / concurrency lenses)
**Pass:** For each of Q11b (evolution), Q11c (observability), Q11d (concurrency): the doc's `## Stress-test walks` section contains EITHER a completed walk result OR an explicit deferral with rationale (e.g., "Q11d concurrency walk: Not applicable — system is strictly single-actor batch process"). Q11d is auto-`Not applicable` only when no multi-actor scenarios exist; if any multi-actor scenario exists (typically: multi-user CLI, scheduled job + user request, primary+replica coordination), Q11d is required.
**Fail:** A lens is silently skipped (no walk, no deferral note), OR the deferral rationale is empty / "we didn't think about it", OR Q11d was skipped despite multi-actor scenarios existing.
**Fix:** Run the missing lens(es). Deferral is acceptable for Q11b/c/d, but must be explicit and reasoned. **Silent omission is what caused cdc's iter1 cross-leaf surprises** — each lens covers an orthogonal failure class.

### 12. 3-step methodology was followed in order
**Pass:** `design.md` shows evidence the LLM did Step A (happy path + anomaly catalogue) BEFORE Step B (child proposals), and Step C (all lenses Q11-Q11d as applicable) AFTER Q10 passed. The `## Boundary & Interface` section reads as a coherent narrative (Step A output), not a list of fields invented to fit pre-decided children. The `## Error modes` section was authored from imagination at Step A, not back-filled from children's responsibilities at Step B. The `## Stress-test walks` section's contents (Q11a-d output) were produced AFTER children were proposed in Step B.
**Fail:** Children were proposed before happy path was settled (Step B-first); OR anomaly catalogue was generated alongside children (Step A and B mixed); OR any Step C lens was skipped silently (the dominant failure mode); OR `## Error modes` only lists anomalies that conveniently fit the chosen children (anomaly cherry-picking); OR `## Stress-test walks` content was clearly written to justify children rather than to probe them.
**Fix:** Restart from Step A. The methodology separation exists because mixing the steps consistently produces decompositions that look fine at decompose time but surface cross-leaf surprises at `/to-implementation` time. Take the time hit here — it pays back 10x later.

### 13. Deferred items carry cross-phase invariants (phase-aware decomposition)
**Pass:** `## Deferred` section is either (a) "None — this iteration is the only intended phase.", OR (b) every entry carries: brief description + target phase tag (`phase 2 | phase 3 | phase 2+ | unknown`) + **concrete cross-phase invariant** — one sentence describing what THIS iteration's design / schema / interface must preserve so the deferred work can land cleanly in a future iteration — + **deferral basis**: `cost(mechanism assumption: …)` (the assumed mechanism named in one sentence) OR `risk(…)` OR `dependency(…)`. Entries do not duplicate `## Non-Purpose` items (never-goals).
**Fail:** A deferred item is named without a target phase, OR without a cross-phase invariant, OR with a vague invariant ("keep things flexible" / "design extensibly" / "leave room for it"), OR without a deferral basis, OR with a `cost` basis that doesn't name the assumed mechanism, OR the item is actually a never-goal that should be in `## Non-Purpose`.
**Fix:** For each deferred item, articulate the SPECIFIC invariant — e.g., "current schema must reserve byte 0 for `origin_cluster_id`", "current `mirror_meta` key must be composite `(mirror_id, source_id)` not bare `mirror_id`", "current RPC namespace must not commit to single-source semantics in field names". If genuinely no invariant is needed for a deferred item, that's suspicious — verify it isn't actually a never-goal (move to `## Non-Purpose`) or a leaf-local implementation detail (drop entirely; not at design layer). For the basis: **phase economics is a function of mechanism** — when a `cost`-based deferral's assumed mechanism is later contradicted by `/to-implementation` grounding, its Convergence #11 forces re-review ("mechanism changed — does the phase split still hold?"). Field case: tombstone's phase-2 deferral assumed "separate guard entry + read-write txn merge = expensive"; the real mechanism (a Put-op attribute) made marginal cost ≈ 0 and the deferral evaporated same-day — painlessly, because the cross-phase invariant held.

## Calibration note

Sizes (150 lines, 5 children, 3 nesting levels) are starting guesses. After a few real uses, tune them to what actually produces useful documents in this codebase. The Q10/Q11/Q11a/Q11b/methodology/Deferred checks (#10-#13) are NOT tunable — they encode the v3+v4+v5 design principles and are gates, not knobs.
