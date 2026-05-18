# REVIEW.md Template

The literal structure of `docs/design/REVIEW.md`. Five sections, in this order, hard-capped at **200 lines total**.

```markdown
---
spec-version: 1
produced-by: design-review
produced-at: {{ISO 8601 UTC timestamp}}
tree-root: docs/design/{{root-slug}}
inputs:
  design-md-count: {{N}}
  implementation-md-count: {{M}}
  adr-count: {{K}}
  dag-spec-version: {{integer}}
---

# Design Review — {{root feature name}}

## Verdict

**{{one of: `ready for /to-build` | `N blocking drift signals to resolve` | `tree incomplete: ...` | combined}}**

{{If not ready: one-paragraph (≤ 4 lines) explaining the top one or two reasons. Link to the relevant Drift Signals or partial leaves. If ready: one line — "All N leaves grounded, M decisions surfaced, 0 blocking drift signals."}}

## Module Map

{{Indented bullet tree, ≤ 30 lines. Format per node:}}

- **{{name}}** ({{one-line purpose}}) — [design]({{path/to/design.md}})
  - **{{child}}** (...) — [design](...)
    - **{{leaf-name}}** `[{{status}}]` `({{N modify, M create}})` — [design](...) [impl](...)

{{If tree exceeds 30 nodes, collapse subtrees below depth 3 as `…(N more leaves under this subtree)`. Root + first two depth levels always render fully.}}

## Key Decisions

| ID | Decision | Applies to | Link |
|---|---|---|---|
| {{ADR-001}} | {{≤ 15 words}} | {{module / leaf name(s)}} | [adr]({{path}}) |
| {{impl-resolved-1}} | {{≤ 15 words}} | {{leaf name}} | [impl]({{path}}#section) |

{{Hard cap: 15 rows. If overflow, prioritise ADRs over inline resolutions, then by recency. Truncate by removing rows, never by shortening decision text.}}

## Drift Signals

### (A) Boundary leak — `[BLOCKING]` if found
{{`(none found)` OR a list of:}}
- `[BLOCKING]` Leaves `{{leaf-a}}` and `{{leaf-b}}` both modify `path/to/file.ts:L120-150 @ symbol`. Both are siblings under `{{parent}}`. → `/decompose-design` on `{{parent}}`.

### (B) Unapplied ADR — `[ADVISORY]`
{{`(none found)` OR:}}
- `[ADVISORY]` `{{ADR-007}}` (status: accepted) — not referenced by any implementation.md. Possibly stale; confirm intent.

### (C) Unresolved foundational decision — severity by qualifier
{{`(none found)` OR a list grouped by severity. Severity follows the `[ADR candidate (<qualifier>)]` tag per DRIFT-CHECKS.md (C) matrix.}}

**Blocking (qualifier = foundational | cross-leaf | user-facing | bare):**
- `[BLOCKING]` Leaf `{{leaf}}` has `[ADR candidate (foundational)]` at `path/to/implementation.md:L42`: "{{quoted item}}". Category: persistent schema/wire format. → `/grill-with-docs` to write the ADR before `/to-build`.

**Advisory (qualifier = leaf-local | uncertain):**
- `[ADVISORY]` Leaf `{{leaf}}` has `[ADR candidate (leaf-local)]` at `path/to/implementation.md:L88`: "{{quoted item}}". Internal implementation strategy — implementer's call.
- `[ADVISORY]` Leaf `{{leaf}}` has `[ADR candidate (uncertain)]` at `path/to/implementation.md:L102`: "{{quoted item}}". Borderline — surface for human triage.

### (D) Responsibility / grounding mismatch — `[BLOCKING]`
{{`(none found)` OR:}}
- `[BLOCKING]` Leaf `{{leaf}}` (parent: `{{parent}}` — purpose: "{{parent purpose}}") modifies `{{file outside the stated boundary}}`. → `/to-implementation` re-grounding on `{{leaf}}`.

### (E) DAG / design-tree mismatch — `[BLOCKING]`
{{`(none found)` OR:}}
- `[BLOCKING]` `IMPLEMENTATION-DAG.md` shows `{{leaf-a}} → {{leaf-b}}` (build-time) but `{{leaf-a}}/design.md` lists `{{leaf-b}}` under runtime, not build-time. → `/to-implementation` to fix the `Depends on` split.

### (F) Spec skew — `[ADVISORY]`
{{`(none found)` OR:}}
- `[ADVISORY]` `{{leaf}}/implementation.md` is at `spec-version: 3`; to-implementation is now at v4. → re-run `/to-implementation` to retrofit before `/to-build`.
```

## Rules

- **200-line hard cap.** Hitting it means the project's drift signals are too dense to triage in this format — the right response is to fix some signals and re-run, not to enlarge the template.
- **No prose paragraphs outside Verdict.** Every other section is structured (bullets, tables, code-block trees).
- **Every signal cites file paths or `file:line @ symbol` anchors.** Per ANCHOR.md. No vibes-based entries.
- **`(none found)` is mandatory when a check ran clean.** The reader must distinguish "we checked and found nothing" from "we forgot to check".
- **Decision text never silently shortened.** If a decision doesn't fit in 15 words, summarise mechanically and link to source — don't paraphrase to fit.
- **No "TODO" or "tbd" in the output.** If something can't be determined, that's a drift signal of its own — surface it under the appropriate category, not as a hand-wave placeholder.
