---
name: decompose-design
description: Recursively decompose a feature into a hierarchical, ready-for-work design-doc tree under `docs/design/`. Self-grills each module against a fixed question list, pauses at a per-module user checkpoint, and stops when leaves are small enough to feed `/to-implementation`. Use when user wants to decompose a feature into a design tree, prepare a large feature for downstream pipeline skills, mentions "design tree", "decompose design", "hierarchical design doc", or invokes `/decompose-design`.
spec-version: 9
spec-history:
  v1: 'initial release; pipeline-shared/ refactor (anchor format + spec-version frontmatter conventions)'
  v2: 'Charter-primed mode — recognizes `docs/design/CHARTER.md` (produced by /distill-design) as a primer for iteration N+1. Sticky ADRs from charter are immutable; Lessons section feeds into self-grill questions.'
  v3: 'Explicit Design principles (3) + Decomposition methodology (3-step: Imagine → Decompose → Stress-test); SELF-GRILL-QUESTIONS adds Q10 (cleanliness gate) and Q11 (error allocation with placement-layer + probability anchoring); CONVERGENCE-CHECKLIST adds 3 corresponding checks.'
  v4: 'Step C expanded from single anomaly lens to multi-lens stress-test: Q11a (lifecycle walk — mandatory) + Q11b (evolution walk) + Q11c (observability walk) + Q11d (concurrency walk). Template adds ## Stress-test walks umbrella section. CONVERGENCE adds checks #11a and #11b for additional lenses.'
  v5: 'Phase-aware decomposition — template adds ## Deferred section (distinct from ## Non-Purpose: deferred = later phase, non-purpose = never). Each deferred item requires a cross-phase invariant. Optional Roadmap-aware mode reads `docs/design/ROADMAP.md` if present. CONVERGENCE check #13 enforces deferred items carry invariants. Phasing = iteration, not separate pre-step.'
  v6: 'Session handoff trigger — between-module `/handoff` at ≥70% context OR ≥3 modules processed in this session; mirrors `/to-build`''s same-named trigger. Closes the fact-2 (context budget) asymmetry: filesystem-as-substrate already supports cross-session resume via BFS Resume Detection, but recursion was previously single-session implicit. New ## Selective triggers section.'
  v7: 'Brownfield codebase survey delegated to general-purpose subagent — main context no longer reads `src/` raw; subagent writes `docs/design/CODEBASE-SURVEY.md` (≤100 lines) directly to filesystem, main reads the resulting file once. Closes fact-3 (sub-agent context isolation) gap for the heaviest read step in the skill.'
  v8: 'Adapts to /distill-design v2 charter format — Proven/Probable/Suspect/Discarded validation layers replace Sticky/Reviewable. ALL ADRs in charter are Accepted (because /grill-with-docs runs between distill and decompose per v2 hand-off chain) — there is no Reviewable sub-tier to re-grill at decompose time. Validation layer is informational (steers ## Code Touched gap-tagging + Acceptance Criteria depth) not behavioral.'
  v9: 'Fact-premise grounding layer (catalog-version-guard lesson: decomposition shape was zero-drift, 100% of drift came from false fact premises). CONVERGENCE 8c — negative/existence runtime-value claims ("X is dropped / X is always N / X already available") that justify new plumbing require a refutation-framed hop-by-hop dataflow trace (subagent-delegated) or downgrade to (assumption); Brownfield rule adds new-plumbing birth certificate. ADR offering gains two gears — any 8c-downgraded premise caps the ADR at `proposed` + `## Pending premises`; flip to `accepted` happens at /to-implementation (its v10 Convergence #8). Deferred entries require `Basis: cost(mechanism assumption: …)|risk|dependency` (CONVERGENCE #13; /to-implementation v10 #11 re-reviews cost-based deferrals on mechanism change). OQ embedded suggestions need own anchor or (ungrounded preference) tag (CONVERGENCE #7). Q11d adds mandatory cross-time ownership-transfer scenario. Step 5 hand-off states the cost of skipping /to-implementation + /design-review.'
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) for `file:line @ symbol` citations. [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) for frontmatter + drift detection. [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) for ADR-worthiness review.

# Decompose Design

Produce a hierarchical design-doc tree by recursive top-down decomposition. Each module is self-grilled by the LLM, then approved at a user checkpoint before recursion continues. Leaves hand off to `/to-implementation`.

## Resume detection

On invocation, look for `docs/design/`:

- **Absent, no `CHARTER.md`** → fresh greenfield decomposition. Ask the user for the root feature name and one-sentence purpose. Create `docs/design/<root-slug>/design.md` and begin self-grill on the root.
- **`docs/design/CHARTER.md` present but no `<root>/` tree** → **iteration N+1 decomposition** (charter-primed). Charter was produced by `/distill-design`; read it before root self-grill. The CHARTER's `## Proven` / `## Probable` / `## Suspect` ADR tables list constraints that `/grill-with-docs` already promoted to Accepted between distill and this invocation — all are immutable (do NOT re-grill at decompose time); validation layer steers attention but does not gate behavior. Lessons section steers self-grill questions. Apply per "Charter-primed mode" section below.
- **Tree present** → walk the tree breadth-first; a module is a **work item** if ANY:
  1. Its `design.md` has unchecked Convergence Check boxes.
  2. Its `## Open Questions` is non-empty.
  3. **Spec drift**: doc's `spec-version` frontmatter < this skill's `spec-version`. Augment per SPEC-VERSION.md.
  4. A child was approved at checkpoint but hasn't been started yet.

Resume = first work-item module in BFS order. Tree fully converged → emit leaf list (Step 5) and stop. Never ask the user where to resume — filesystem is authoritative.

### Charter-primed mode

When `docs/design/CHARTER.md` exists at invocation time (produced by `/distill-design`):

1. **Read CHARTER.md first**, before any self-grill. Extract:
   - **Purpose / Non-Purpose** — verbatim into root design.md.
   - **Proven ADRs** — immutable; gauntlet-validated; treat as battle-tested. No re-grill.
   - **Probable ADRs** — immutable at decompose time (already grilled to Accepted by `/grill-with-docs` between distill and this invocation), but each row's "Gap" column names what's still unexercised → feed into the relevant leaf's `## Acceptance Criteria` as explicit gauntlet-completion AC (e.g., "e2e journey covers Pause/Resume lifecycle"). The Gap doesn't reopen the Decision; it directs `/to-implementation` + `/to-build` to close it.
   - **Suspect ADRs** — also Accepted by now (grill ran), but flagged because their Open Question carries forward as "Decision held under grill, but downstream gauntlet hasn't validated"; same Gap-as-AC treatment as Probable, with extra weight.
   - **Discarded ADRs** — old archive-only references; if a leaf cites an old `ADR-NNNN` that's in this section, the citation must be updated to the new ADR number (per new docs/adr/) or removed.
   - **Architecture sketch** — `## Proven seams` vs `## Still-speculative seams` annotation steers initial child-module proposal; speculative seams deserve higher decomposition resolution.
   - **Open grills** — should be empty by the time decompose runs (grill ran before decompose per v2 hand-off). If non-empty, halt and surface to user: "Charter has unfinished grills; run `/grill-with-docs` first."
   - **Lessons** — each lesson's "Catch next time" hint modifies the relevant self-grill question.
2. **Root self-grill** proceeds with charter constraints binding answers. Validation-layer attention budget: Suspect-layer ADRs get deeper grounding pass; Proven ones can be cited and moved past quickly.
3. **Charter Lessons feed into Convergence Check** — if a lesson said "previous iteration missed cross-leaf RPC namespace candidate", the root self-grill's Convergence must explicitly answer "have we identified cross-leaf RPC namespaces?".
4. **CHARTER.md stays in place** during iteration N+1; it's the cross-iteration reference. When iteration N+2 happens (if it happens), `/distill-design` archives it into the iteration-N+1 archive folder alongside the rest of the tree + that iteration's `docs/adr/`, then writes a fresh CHARTER + new Draft ADR set.

Charter-primed mode does NOT skip CODEBASE-SURVEY.md generation — both inputs work together (charter = design memory; survey = current code state).

### Roadmap-aware mode (optional, multi-phase projects)

**Phasing = iteration**: this skill's output IS the current phase's scope; deferred items go to future iterations. No separate pre-decompose phasing step exists — the decomposition itself decides scope through child-approval at checkpoints.

For **multi-phase projects** wanting explicit cross-iteration tracking, an optional `docs/design/ROADMAP.md` at design tree root (sibling to CHARTER.md) captures the long-term vision. When present, decompose-design:

1. **Reads ROADMAP.md** alongside CHARTER + CODEBASE-SURVEY before root self-grill — extracts "Current iteration scope" + "Planned future phases" + "Cross-phase invariants already locked".
2. **Scope-bounds at checkpoints**: when a candidate child surfaces but belongs to a future phase per ROADMAP, the child is **not decomposed** in this iteration — it's recorded under `## Deferred` in the parent design.md with the relevant cross-phase invariant.
3. **Cross-phase invariants are mandatory in deferred items** (see template + CONVERGENCE #13): every deferred entry must state what this iteration's design preserves so a future phase can land cleanly. Vague "we'll keep it flexible" fails.

If ROADMAP.md is **absent**:
- Don't auto-create — single-phase projects don't need one.
- Each design.md may still write `## Deferred` items at user discretion — deferral decisions benefit from being captured even without explicit roadmap.
- `/distill-design` (when run between iterations) optionally aggregates accumulated `## Deferred` entries into a lazy-created ROADMAP.md — this is the natural moment to formalize roadmap.

**Iter 1 envisioning** (opt-in, off by default): on greenfield invocation with no ROADMAP, the skill MAY ask user "what's the long-term vision + first slice goal?" — if user answers concretely, the answers go into a stub `docs/design/ROADMAP.md`. Default behavior: skip this prompt; let phasing emerge organically through Step A imagination + checkpoint scope decisions + `## Deferred` capture. Use this opt-in only when the user has multi-phase vision worth structuring up-front.

### Augment, don't rewrite

When a module is a work item because of cases 1-3 (the doc already exists), augment the existing `design.md` instead of regenerating:

- Preserve existing decisions, child-module proposals, Open Questions, and prior grounding.
- Add only what the current spec requires (new frontmatter fields, new checklist items, new sections).
- Record a retrofit-pass line at the top of `## Code Touched`: `- **Retrofit pass (date, spec vN→vM)**: ...`.

## Brownfield pre-step: codebase survey

On a fresh decomposition where source code exists (`src/`, `app/`, `packages/`, etc.), produce `docs/design/CODEBASE-SURVEY.md` (≤ 100 lines) **before** the root self-grill.

**Delegate to a general-purpose subagent** (Agent tool, `subagent_type: general-purpose`). The subagent scans the source tree, synthesizes the survey, and **writes** `docs/design/CODEBASE-SURVEY.md` directly (filesystem-as-substrate — main context reads the resulting file once instead of paying the read cost for the raw source tree). Closes fact-3 (sub-agent context isolation) for the heaviest read step in this skill.

Subagent prompt skeleton:

> Produce `docs/design/CODEBASE-SURVEY.md` for the upcoming `/decompose-design` of feature `<feature-name>` with purpose `<one-sentence>`. Scan the source tree (`src/`, `app/`, `packages/`, or equivalent). The file must be ≤ 100 lines and contain:
>
> 1. Major modules and roles, in `CONTEXT.md` / `CONTEXT-MAP.md` vocabulary if those files exist.
> 2. Architectural seams the new feature plugs into vs preserves unchanged.
> 3. Constraints visible only in code: data shapes, framework choices, perf-sensitive paths, existing ADRs touched.
> 4. Short "where the new feature will live" hypothesis (1-2 sentences).
>
> Add the standard frontmatter (`spec-version: 1`, `produced-by: decompose-design`, `produced-at: <ISO 8601 UTC>`). Write the file; return only "WROTE docs/design/CODEBASE-SURVEY.md, N lines" plus any non-obvious findings worth flagging (≤ 100 words). Do not paste the file contents back.

After the subagent returns, main context reads `docs/design/CODEBASE-SURVEY.md` once. Subsequent self-grills must consult this file for interface / dependency questions.

Skip on greenfield or when resuming an existing tree (the file already exists).

## Design principles

Three principles guide every decomposition decision. They are checked mechanically by [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md) Q10 + Q11 and [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) — but the principles are the *why* the checks exist.

**1. Minimize fail-blast-radius.**
When multiple decomposition shapes are possible, prefer the one where each module's wrong-decision impact is smallest (ideally contained within 1 leaf). Cross-module impact is the failure mode to minimize. Empirically: leaf-local errors cost minutes to fix; cross-leaf errors cost hours; cross-feature foundational errors cost days. Each degree of coupling reduction at decompose time pays back disproportionately later.

**2. Clean cohesion + interface clarity is the gate.**
If you cannot articulate each child's cohesion (what cohesively belongs inside, one sentence), anti-scope (what's deliberately not inside, one sentence), and interface (how it talks to each sibling, one sentence per direction), **do NOT propose the split** — surface as `## Open Question` instead. Never sacrifice cleanliness to chase blast-radius minimization. Over-fragmentation (cleanliness < blast-radius) hurts more than coarser-but-cleaner decomposition. Boundary uncertainty caught at decompose time costs minutes; caught at `/to-implementation` time costs hours; caught at `/design-review` time costs `/pivot-design`.

**3. Happy path shapes architecture; corner cases live in handlers.**
The top-level decomposition reflects the core data/control flow under normal operation. Each error mode is allocated to ONE owning module (usually an existing one). A rare corner case (probability << 1% during normal operation) must NOT mint its own top-level module — that distorts the architecture for an event nobody runs into. Probability-weight before promoting any error concern to architectural level. The best corner-case handling is often "free via an existing architectural primitive" — look for that before designing a dedicated handler.

**Cross-leaf decisions that are genuinely unavoidable** (RPC namespace, persistent schema, wire format, registration points — per [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) categories 1/4) must be ADR-tagged `[ADR candidate (cross-leaf | foundational)]` at decompose time, so they are decided once explicitly, never duplicated implicitly across children. **"Decided once" locks the decision *slot*, not the decision *content***: if any factual premise behind the decision is an 8c-downgraded `(assumption)`, the ADR can only be written as `proposed` with a `## Pending premises` block — see the two-gear ADR offering in "Process per module" step 3. An `accepted` ADR built on an unverified premise is the costliest failure mode this skill has produced: premise → responsibility → module → module reinforces premise.

## Decomposition methodology

Three steps, in order. **Do not mix.** Mixing them is the dominant LLM failure mode — every cdc-iteration cross-leaf surprise traces to a Step C insight that should have happened at decompose time but was deferred because Steps A-C were collapsed into one pass.

### Step A — Imagine the system (full picture)

Before proposing any child modules, sketch:

- **Happy path** as a 3-7 step narrative (prose, not bullets). "User does X → system receives Y → component Z transforms → ...". The story must be readable as a paragraph, not a list. This becomes the spine of `## Boundary & Interface`.
- **Anomaly catalogue** — every error / edge / corner case you can imagine. Don't filter for relevance or probability yet — just enumerate. Tag each with rough probability: `daily` / `monthly` / `quarterly` / `hypothetical-only`. This becomes `## Error modes` (and informs `## Invariants & failure modes` in Q6).

**Anti-pattern**: starting to propose children while still listing anomalies. Discipline: finish the imagination first; commit nothing structural yet.

### Step B — Decompose by happy path

With the happy-path narrative as the spine, propose children. Each child corresponds to a meaningful segment of the happy path (or a control-plane companion of it). Apply principles 1+2+3a:

- Principle 1 (blast radius): prefer cuts that contain wrong decisions to one leaf.
- Principle 2 (cleanliness): pass Q10 for each proposed child *before* moving on. If Q10 fails for any child, surface as `## Open Question` and stop — do not patch the proposal.
- Principle 3a (happy-path drives): children align with happy-path flow, not with the anomaly catalogue.

Output: a candidate set of 2-5 children.

### Step C — Stress-test with multiple lenses

Step C is **not a single walk** — it's a framework of orthogonal lenses, each probing a different class of hidden cross-leaf decision. Run each lens against the proposed children; an issue that any lens catches is cheap here and expensive later. See [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md) Q11-Q11d for the per-lens procedures.

**Mandatory lenses** (must run for every decomposition):

- **Q11 — Anomaly walk** (failure-mode lens): walk every anomaly from Step A's catalogue through the proposed children. Each anomaly gets one owning child, probability-anchored placement, and ideally "free handling via existing primitive". Default action on undecidable: surface as `## Open Question`.
- **Q11a — Lifecycle walk** (time-dimension lens): bootstrap / steady-state upgrade / rollback / long-running drift / sunset. Each phase has an owning child or coordination story. Catches what anomaly walk misses — anomaly is moment-in-time; lifecycle is across-time.

**Strongly recommended lenses** (run unless explicit "Not applicable: <reason>"):

- **Q11b — Evolution walk** (anti-ossification): pick 3 plausible next features, check whether each fits via extension or requires re-cutting children. Catches premature commitment.
- **Q11c — Observability walk** (debuggability): for each child, can operator detect THIS child broke vs sibling? Catches invisible coupling — symptoms surfacing in wrong module.
- **Q11d — Concurrency walk** (multi-actor race): for each multi-actor scenario, is there a clear serializer / arbitrator owner? Catches "occasionally inconsistent state" production bugs at design time.

**STOP rule (uniform across all lenses)**: if a lens catches an issue that doesn't cleanly fit current children, **default action is SURFACE AS `## Open Question`** at this module level, NOT "patch the children". Quick patches at Step C produce Frankenstein decompositions. Only return to Step B if **multiple lenses converge on "the dominant happy-path axis itself is wrong"**.

This step is where **hidden meta-decisions surface**. Each lens catches a different class:
- Anomaly: "what if X fails?" (failure modes)
- Lifecycle: "what about bootstrap / upgrade / rollback?" (time)
- Evolution: "what if we need feature Y next?" (extensibility)
- Observability: "if X breaks, who notices?" (debuggability)
- Concurrency: "what if 2 actors collide?" (synchronization)

The classic failure is committing to children based on happy path alone, then discovering at `/to-implementation` time that some lens-issue (a corner case, a lifecycle phase, an unanticipated feature, an unobservable failure, a race) forces a different process-placement / language / state-ownership / interface-widening decision that should have been ADR'd at decompose time. Step C with its full lens set is your one cheap shot to catch all of them.

### Iteration

Steps A-C run for each module being decomposed. When the user approves at the checkpoint, recurse into approved children — each child starts its own A-B-C from scratch using its own scope. Charter-primed mode (above) modifies Step A: charter's Architecture sketch + Lessons inform happy-path narration; charter ADRs (Proven / Probable / Suspect — all already Accepted via grill) constrain Step B; previous-iteration anomaly patterns feed Step C.

## Process per module

### 1. Self-grill

Walk the **eleven questions** in [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md), filling the structure in [LEVEL-DOC-TEMPLATE.md](./LEVEL-DOC-TEMPLATE.md), **organized per the 3-step Decomposition methodology above**: Q1-Q3 + Q6 + Q7 produce Step A's happy-path narrative + anomaly catalogue; Q4-Q5 + Q8-Q10 produce Step B's child proposal with cleanliness gate; Q11 runs Step C's anomaly stress-test against the proposed children. Code citations use `file:line @ symbol` per ANCHOR.md. Unknown answers go to `## Open Questions` — **never guess**.

When a domain term is resolved, update `CONTEXT.md` inline using [grill-with-docs/CONTEXT-FORMAT.md](../grill-with-docs/CONTEXT-FORMAT.md). Lazy-create the file on first term.

### 2. Convergence check

Fill [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) at the end of `design.md`. One unchecked box → loop back to step 1.

### 3. Checkpoint with user

Render the `design.md` inline and present:

1. The filled doc + ticked checklist.
2. Proposed child modules numbered.
3. `## Open Questions` called out separately.

Offer five options:

- (a) **Approve** — enqueue children at depth+1.
- (b) **Adjust boundary / purpose** — re-run self-grill.
- (c) **Merge children N and M** — re-run sibling-overlap check.
- (d) **Split child N further** — schedule for deeper recursion.
- (e) **Mark child N as leaf** — skip recursion; record on leaf list.

User may answer Open Questions inline; fold answers in before continuing.

**ADR offering**: if any decision in this module qualifies as ADR-worthy per [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (persistent schema / external identifier / user-facing surface / cross-language ABI / novel infrastructure), offer to write the ADR via `/grill-with-docs` before approving. Catching it here means `/to-implementation` won't have to re-surface it later. The offering has **two gears**, keyed to CONVERGENCE check 8c:

- **Gear 1 — premises verified**: every factual premise behind the decision passed 8c (hop-by-hop dataflow trace) → the ADR may go to `accepted` (previous default behavior).
- **Gear 2 — premises pending**: any premise is an 8c-downgraded `(assumption)` → the ADR is written with `Status: proposed` plus a `## Pending premises` block listing each unverified premise and where its trace stalled. It must NOT be promoted to `accepted` at decompose time. `/to-implementation` verifies the listed premises during leaf grounding (its Convergence #8) and flips the status; a refuted premise escalates to the user — never silent redesign.

Rationale: an `accepted` ADR is the tree's highest authority — crowning an unverified premise lets it mint leaves that then reinforce the premise. Gear 2 keeps the decision slot locked (no implicit cross-leaf duplication) without granting authority to unverified facts.

### 4. Recurse breadth-first

FIFO work queue keyed by depth. On approval, push approved children at depth+1. Every sibling at the same depth gets its own self-grill + checkpoint before any goes deeper — catches sibling-overlap and vocabulary drift early.

A module becomes a **leaf** when ANY: convergence passes AND ≤ 1 candidate children; purpose is implementable as a single vertical slice; user picks option (e). Leaves have no `children/` subdirectory on disk — absence is the marker.

### 5. Hand off when tree complete

When the queue is empty and every `design.md` has a fully ticked convergence check, emit a final summary of leaf paths in BFS order. Recommend the user invoke **`/phase`** next (to scope MVP / current delivery phase) — then `/grill-with-docs` for in-scope ADR candidates → `/to-implementation` for in-scope leaves. This skill does NOT auto-invoke downstream.

**The hand-off message must state the cost of skipping stations**, one line: skipping `/to-implementation` forfeits the second (and last cheap) verification point for 8c-class premises AND leaves any gear-2 `proposed` ADR's `## Pending premises` with no one to flip it — permanent `proposed` noise, an unfinished obligation, not just a missing review. Skipping `/design-review` forfeits the drift check before build. Build-time archaeology then becomes the FIRST verification — the most expensive place to discover a false premise. (Field case: tree produced, both stations skipped, design overturned by build-time archaeology the same day, no write-back.)

For single-phase projects (one shippable scope = entire tree), `/phase` is optional and user can go directly to `/to-implementation`. For any multi-phase project, `/phase` is the natural next step — it consumes the Q11/Q11a-d outputs this skill produces and decides which items ship now.

## Selective triggers

- **Session handoff**: between modules — after the checkpoint completes (step 3), before popping the next module from the work queue (step 4) — if context usage ≥ 70% OR ≥ 3 modules processed in this session → invoke `/handoff` and stop. The next session resumes via Resume Detection's BFS scan; filesystem state is authoritative, no in-context handoff payload needed. Mirrors `/to-build`'s same-named trigger. Rationale: each module costs an 11-question self-grill + full doc render + checkpoint dialogue + (optional) ADR offering via `/grill-with-docs` — order-of-magnitude comparable to a `/to-build` leaf, so the threshold is the same. Tune downward if `/grill-with-docs` is invoked at most modules (then each module is heavier than a to-build leaf).

## File layout

```
docs/design/
└── <root-module>/
    ├── design.md
    └── children/              ← only when first child is written
        ├── <child-a>/
        │   ├── design.md
        │   └── children/...
        └── <child-b>/
            └── design.md      ← leaf (no children/)
```

`design.md` (not `README.md`) — GitHub auto-renders the latter and would conflate the design with directory documentation. Lazy-create every directory.

The 150-line cap per `design.md` is the primary defense against implementation detail leaking into a higher level. When a doc threatens the cap, extract a child rather than expanding the doc itself.
