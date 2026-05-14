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
**Pass:** Either no open questions remain, or each remaining question is phrased as a yes/no or pick-one decision the user can answer at the checkpoint.
**Fail:** Open Questions contains vague worries ("might be a problem with caching") that aren't actionable.
**Fix:** Sharpen each item into a decision request, or resolve it by exploring code/docs.

### 8. Brownfield grounding (when existing code is present)

Two sub-checks, both must pass.

**8a. Citation tagging.**
**Pass:** Every name in *Dependencies* and *Boundary & Interface* carries one of `→ <file:line>`, `(new)`, or `(assumption: …)`. The `## Code Touched` block at the top of the doc lists at least one real grep / file read for this module.
**Fail:** Bare names with no tag, or `Code Touched` is empty / generic. Means the LLM didn't bother to look (or admit).
**Fix:** Redo the pre-grill code touch (see [SELF-GRILL-QUESTIONS.md](./SELF-GRILL-QUESTIONS.md) "Brownfield rule"). Add a tag to every name. If something can't be verified, mark it `(assumption: …)` and copy the assumption into *Open Questions*.

**8b. Grounding density.**
**Pass:** Combined `(new)` and `(assumption: …)` count is ≤ 50% of named items in *Dependencies* and *Boundary & Interface*.
**Fail:** More than half the names are speculative — the module is greenfield-disguised, or pre-grill was too shallow.
**Fix:** Grep harder — most names probably do exist under a near-variant naming. If they really don't, write a single sentence in *Open Questions* acknowledging "this module is largely new vs the rest of the tree; user should sanity-check whether it belongs at this layer."

(Skip both checks for greenfield projects — no codebase to ground against yet.)

### 9. Size budget respected
**Pass:**
- `design.md` ≤ 150 lines
- ≤ 5 children proposed
- ≤ 3 levels of nested bullets anywhere in the doc

**Fail:** Any threshold breached.
**Fix:** Over 150 lines means implementation detail is leaking into a high-level doc — extract a child. Over 5 children means the level is doing too much — group children under a deeper sub-level or split this module's purpose. Deep nesting usually signals prose trying to be a tree — flatten or extract.

## Calibration note

Sizes (150 lines, 5 children, 3 nesting levels) are starting guesses. After a few real uses, tune them to what actually produces useful documents in this codebase.
