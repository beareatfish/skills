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

### 8. ADR candidates surfaced — with qualifier

Review Open Items AND any decision in `## Implementation-Driven Design Changes` against the trigger list in [../pipeline-shared/ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md). The shared file defines the 5 default-ADR-worthy categories (persistent schema/wire format, external identifier, user-facing surface, cross-language ABI, novel infrastructure), the hand-wave failure modes to avoid, and the 5-qualifier tagging convention.

**Pass:** every ADR-candidate item carries exactly one of `[ADR candidate (foundational)]` / `(cross-leaf)` / `(user-facing)` / `(leaf-local)` / `(uncertain)`. Qualifier was picked using the "Picking the qualifier" 5-step decision tree in ADR-TRIGGERS.md. Items dismissed instead of tagged carry explicit named alternatives (not hand-waves like "implementation detail" / "mechanical lock").

**Fail:** any of:
- Bare `[ADR candidate]` without a qualifier — producer must commit to a downstream severity.
- Multiple qualifiers on one tag — pick the first match per the decision tree.
- `(leaf-local)` applied to an item that is read or written by another leaf (use `(cross-leaf)` instead).
- `(uncertain)` used as an escape from picking — must include a "why borderline" one-liner.
- Items in any category shipped untagged.
- Dismissals without naming two concrete alternatives.

**Fix:** apply the decision tree in ADR-TRIGGERS.md "Picking the qualifier". When genuinely torn between two qualifiers, pick the higher-severity one (`foundational > cross-leaf > user-facing > uncertain > leaf-local`) — `/grill-with-docs` can downgrade later; silently under-flagging cannot be recovered.

When `[ADR candidate (foundational | cross-leaf | user-facing)]` items exist, the checkpoint protocol offers to write the ADR via `/grill-with-docs` before declaring leaf `done`. `(leaf-local)` and `(uncertain)` items do not block `ready` status but surface in `/design-review` as `[ADVISORY]`.

**Pending-premise flip (proposed ADRs).** If this leaf cites an ADR whose `Status: proposed` carries a `## Pending premises` block (written by `/decompose-design`'s gear-2 ADR offering when a factual premise was an unverified assumption):

- During grounding, verify each listed premise with a **refutation-framed hop-by-hop dataflow trace** (same standard as decompose-design CONVERGENCE 8c: producer → every intermediate copy/serialization → consumer, each hop the same value).
- **All premises verified** → flip the ADR to `accepted`; record the verifying anchors in the ADR's `## Status` block (≤ 2 lines) and in this leaf's Grounding Log.
- **Any premise refuted** → STOP. Surface at the checkpoint; do NOT silently redesign around it — the ADR and every leaf citing it need user adjudication (typically `/grill-with-docs` re-grill, or `/pivot-design` if the decision already shaped ≥ 3 artifacts).
- A cited pending-premise ADR that was neither verified nor escalated is a **Fail** for this check.

### 9. Status field matches reality
**Pass:** `Status: ready` is present and `Blocked on` is absent OR omitted, OR `Status: partial` is present with a non-empty `Blocked on` list.
**Fail:** Claims `ready` but checks 1-7 had gaps that were papered over; or `partial` with no `Blocked on`.
**Fix:** Be honest. Partial-with-blockers is the right state when grounding hit limits — surface it instead of forcing a green check.

### 10. Phase-awareness (when PHASE.md exists)

**Pass** (only enforced if `docs/design/PHASE.md` exists at invocation time):
- Frontmatter has `phase: <N>` matching PHASE.md's `target-phase`.
- Frontmatter has `phase-status: full` OR `phase-status: partial` matching this leaf's row in PHASE.md `## In-scope leaves`.
- `## Acceptance Criteria` section contains **only** items listed as in-scope for this leaf in PHASE.md.
- If `phase-status: partial`, a `## Phase <N+1> Acceptance Criteria (deferred)` section exists listing every deferred item with target phase + 1-line rationale.
- **(v7+ with PHASE.md phase v2+)**: every PHASE.md `## Cross-phase invariants honored` entry whose `Owned by` list contains this leaf MUST appear in this implementation.md's `## Cross-Phase Invariants Honored` section — verbatim invariant text + 1-sentence `preserved by:` statement tied to specific `Files to Create` / `Files to Modify` entry. Mechanical: union(invariants where Owned-by ∋ this leaf) = invariants listed in this leaf's section.
- **(v7+ with PHASE.md phase v1, legacy)**: content-matching fallback — any invariant naming this leaf, or a file/symbol/decision in this leaf, must appear. Warning surfaced to user recommending PHASE.md regenerate via phase v2+.

**Fail:** Any of the above missing or contradicting PHASE.md.

**Fix:** Re-read PHASE.md; ensure frontmatter + Acceptance Criteria + Phase N+1 stub section + Cross-Phase Invariants section all reflect what PHASE.md says about this leaf. Out-of-scope leaves should never reach this check — they shouldn't have `implementation.md` at all this phase.

(This check is a no-op when PHASE.md is absent — single-phase projects or pre-phase invocations skip phase-awareness entirely.)

### 11. Deferred cost-basis re-review (mechanism changed?)

Enforced **regardless of PHASE.md presence** (unlike #10) — `## Deferred` entries live in design.md.

**Pass:** For each `## Deferred` entry in this leaf's ancestor design.md chain whose `Basis:` is `cost(mechanism assumption: …)`: either the mechanism this leaf's grounding actually landed on matches the recorded assumption, OR the mismatch is surfaced at the checkpoint as "mechanism changed — does the phase split still hold?" for user re-adjudication. No-op when no cost-based deferrals touch this leaf's scope.
**Fail:** Grounding landed a mechanism that contradicts or replaces a deferral's recorded mechanism assumption, and the deferral was not flagged — the phase economics silently became sand.
**Fix:** List the affected deferred item(s) at the checkpoint. Do NOT auto-pull deferred work into scope or rewrite PHASE.md — phasing is the user's call. (Field case: tombstone deferred on "separate guard entry + read-write txn merge = expensive"; mechanism became a Put-op attribute, marginal cost ≈ 0, item moved into phase 1 — painless because the cross-phase invariant held.)

## Note on partial leaves

A leaf marked `Status: partial` still goes through the checkpoint. The user may:

- Resolve blockers inline (provide the missing info) → re-run grounding, flip to `ready`.
- Accept partial as the final state for now → leaf is recorded as not-yet-handoffable in the final dependency DAG output.
- Send back to `/decompose-design` if the gap is actually a design-level problem (e.g., the boundary turned out to be unimplementable without re-decomposing).
