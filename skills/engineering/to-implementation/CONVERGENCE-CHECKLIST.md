# Convergence Checklist — to-implementation

Each leaf's `implementation.md` is presented at the user checkpoint only when ALL boxes tick. One unchecked box blocks the checkpoint — loop back and ground more.

## The checks

### 1. Grounding Log meets minimum
**Pass:** Log lists ≥ 3 greps and ≥ 3 file reads, each with a one-line takeaway. ≥ 1 prior-art match identified.
**Fail:** Empty, generic, or below thresholds.
**Fix:** Do the grounding work (see [GROUNDING-PROTOCOL.md](./GROUNDING-PROTOCOL.md)). This skill's entire value depends on it.

### 2. Files to Modify all verified + fingerprinted
**Pass:** Every `file:line` was Read during grounding; the symbol / hook / function at that line was confirmed present; each entry carries `@ <expected symbol>` so the implementing agent can re-verify before editing.
**Fail:** Citation carried over from `design.md` without re-reading; claim of "L126" not actually verified; OR no `@ symbol` fingerprint provided.
**Fix:** Re-read each cited line. Append `@ <symbol>` from the actual code. If a needed insertion point can't be found, move it to `Blocked on` and switch status to `partial`.

### 3. Files to Create has skeleton signatures
**Pass:** Each new file lists 3-7 key types/functions/signatures (or a single-line surface statement when only 1-2 items are appropriate, e.g., a single constructor added to a shared file).
**Fail:** Bare path with no skeleton; full pseudocode body; or > 7 signatures (leaf is too big).
**Fix:** Sketch the surface, not the body. If overflowing 7, loop back to `/decompose-design` and split the leaf.

### 4. Prior Art covers every new file
**Pass:** Each `Files to Create` entry has ≥ 1 prior-art reference with `file:line` and a "mirror / differ" one-liner, OR an explicit `(no close prior art in this repo — first of its kind)`.
**Fail:** New file with no analog cited and no explicit "no prior art" marker.
**Fix:** Grep harder. Most new files have at least one near analog in any non-trivial codebase. Only mark "no prior art" after honest searching.

### 5. Build / Test / Run every line tagged
**Pass:** Every command line carries `(verified)`, `(assumption)`, or `(needs human confirm)`.
**Fail:** Untagged commands.
**Fix:** Tag them. `(needs human confirm)` is always a safe default if uncertain — better than silent assumption.

### 6. Acceptance Criteria are atomic
**Pass:** Each criterion is yes/no checkable; no "and also Y" conjunctions; no scenario-style "(i) … (ii) … (iii) …" packed into one bullet.
**Fail:** Criteria written as scenarios or compound assertions.
**Fix:** Split each compound bullet into atomic checks. The implementing agent translates one criterion into one test case.

### 7. Depends on references real leaves AND distinguishes build-time vs runtime
**Pass:** `## Depends on` is split into two subsections:
- `### Build-time dependencies` — each entry is a real leaf AND passes the "won't link without it" test (the implementation would fail to compile or unit tests would fail to link if this leaf were not yet merged).
- `### Runtime pairings` — system-level couplings (shared schemas via separate files, runtime RPC consumers, event-driven pairings). Each entry is a real leaf but **does not** block compilation.

**Fail:** Vague reference, wrong name, non-leaf module, OR build-time and runtime mixed in one bucket — the latter creates false DAG cycles when `to-implementation` emits `IMPLEMENTATION-DAG.md`.

**Fix:** Apply the "won't link without it" test to each entry. Move anything that passes only as "system coupling" out of build-time. If a real cycle remains in build-time after honest classification, the design has a real circular dependency — escalate to `/decompose-design`.

### 8. ADR candidates surfaced

Review Open Items AND any decision in `## Implementation-Driven Design Changes` against the three-condition ADR test (hard-to-reverse + surprising-without-context + real-alternatives, per [../grill-with-docs/ADR-FORMAT.md](../grill-with-docs/ADR-FORMAT.md)).

**Default-ADR-worthy categories** — any decision touching the following is **presumed** to satisfy "hard-to-reverse" automatically. Tag `[ADR candidate]` unless you can explicitly argue away both "surprising" AND "real alternatives":

- **Persistent schema or wire format** — SQL DDL, FDB key layout, binary encoding (chunk headers, message framing), file format, protobuf field numbers. Once data is written under this format, change requires migration.
- **External identifier format** — any ID baked into FDB keys / RPC payloads / operator scripts / monitoring dashboards (e.g., separator characters, length conventions). Changing it post-ship is a coordinated breaking change.
- **User-facing surface** — SQL grammar, CLI subcommand shape, REST endpoint URL, GUC name. Deprecation has user-visible cost.
- **Cross-language / cross-process ABI** — codegen contract (`.proto`, `.yml`), serialization format, message numbering. Both producer and consumer build against the same source.
- **Novel infrastructure choice with no in-tree precedent** — first CREATE TABLE in a namespace that previously had only views/functions; first goroutine in a new role; first GUC of a new class. Sets the path future leaves will follow.

The "hand-wave argue away" is the failure mode: clean-run LLMs tend to say "real alternatives are weak" to dismiss candidates in these categories. That's the failure mode this rule fixes — when the category applies, the LLM **must** name two concrete alternatives + evidence-based reason for the choice, OR tag.

**Pass:** Open Items + `## Implementation-Driven Design Changes` reviewed against the category list; qualifiers tagged `[ADR candidate]`; non-qualifiers have one-line explicit reasoning (not just "implementation detail" — name two alternatives and why they were rejected).

**Fail:** Items in the category list shipped untagged; OR argued-away with hand-wave like "mechanical lock" / "implementation detail" / "operational tuning" without naming alternatives.

**Fix:** Tag the items, or write the alternatives-and-rationale one-liner. If genuinely uncertain, use `[ADR candidate (uncertain)]` — better to over-surface than under-surface.

When `[ADR candidate]` items exist, the checkpoint protocol offers to write the ADR via `/grill-with-docs` before declaring leaf `done`. Don't ship an unresolved candidate.

### 9. Status field matches reality
**Pass:** `Status: ready` is present and `Blocked on` is absent OR omitted, OR `Status: partial` is present with a non-empty `Blocked on` list.
**Fail:** Claims `ready` but checks 1-7 had gaps that were papered over; or `partial` with no `Blocked on`.
**Fix:** Be honest. Partial-with-blockers is the right state when grounding hit limits — surface it instead of forcing a green check.

## Note on partial leaves

A leaf marked `Status: partial` still goes through the checkpoint. The user may:

- Resolve blockers inline (provide the missing info) → re-run grounding, flip to `ready`.
- Accept partial as the final state for now → leaf is recorded as not-yet-handoffable in the final dependency DAG output.
- Send back to `/decompose-design` if the gap is actually a design-level problem (e.g., the boundary turned out to be unimplementable without re-decomposing).
