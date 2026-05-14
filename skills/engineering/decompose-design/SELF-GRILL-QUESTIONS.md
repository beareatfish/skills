# Self-Grill Questions

The fixed question list the skill walks for each module before the user checkpoint. Answer each one in the draft `design.md`. No improvisation, no skipping.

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

## The nine questions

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

### 8. Candidate child modules
2–5 names, each with a one-line purpose. Apply the **deletion test** from `improve-codebase-architecture`: if you imagine removing this child and the complexity simply moves elsewhere, fold it back into the parent — it wasn't a real module.

A module with zero strong children is a candidate **leaf** — recommend leaf status at the checkpoint.

### 9. Sibling-overlap check
For each proposed child, one sentence stating what it does NOT do relative to its siblings. The sentence must reference a specific sibling by name. If two siblings have overlapping responsibility, merge them (checkpoint option (c)).

## When you've answered enough

Proceed to the checkpoint only when:

- Q1–Q3 (Purpose, Non-Purpose, Boundary) have crisp answers
- Q8 (children) survives the deletion test for every candidate
- The convergence checklist (`CONVERGENCE-CHECKLIST.md`) is fully ticked or every unchecked item is captured in Open Questions

Otherwise loop back to the weakest answer and re-grill.
