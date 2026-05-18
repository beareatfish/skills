# Convergence Checklist — design-overview

OVERVIEW.md is emitted only when ALL boxes tick. One unchecked box blocks emission — loop back to the indicated step.

## The checks

### 1. Purpose paragraph is one paragraph, not a section tree
**Pass:** ≤ 6 sentences of continuous prose answering: what is this, what problem, who uses it, what does success look like. In source-doc language.
**Fail:** Bulleted list; sub-headings under `## Purpose`; > 6 sentences; reads as a paste from `design.md` `## Purpose` rather than a re-distillation.
**Fix:** Re-distil from the root `design.md` + `## Non-Purpose` (for what to exclude). Read it aloud — if it doesn't flow, rewrite.

### 2. Architecture has a paragraph AND a mermaid diagram, with one axis
**Pass:** ≤ 8 sentences of prose explaining how the modules collaborate, followed by one mermaid diagram (≤ 15 nodes, one primary axis — data flow OR deployment OR control flow).
**Fail:** Diagram only (no prose); prose only (no diagram); a diagram with > 15 nodes; two diagrams trying to show different views.
**Fix:** Pick the axis that best explains the system's main novelty. If two axes feel essential, surface "this system has two stories" as an Open Question; do not draw two diagrams.

### 3. Key Design Choices: 3-5 entries, each with 4 fields
**Pass:** Between 3 and 5 numbered entries. Each entry has: Chosen / Alternatives / Why / Commitment, each ≤ 1 sentence. ADR link present, OR `(undocumented — see /grill-with-docs)` tag.
**Fail:** Fewer than 3 (under-ranked) or more than 5 (over-included); any entry missing one of the 4 fields; "alternatives: we considered options" placeholder text; full ADR quote pasted in.
**Fix:** Rank by blast radius — which decisions would change the system's shape if flipped? Cut to 3-5. For each, force yourself to name a concrete alternative (not "we considered options").

### 4. Tradeoffs & Non-goals: 3-7 entries with explicit tradeoff explanation
**Pass:** Each non-goal stated as a verb phrase + 1-2 sentences explaining what is gained by not doing it (and optionally when to revisit).
**Fail:** Pure list of non-goals with no "what is gained"; > 7 entries (un-ranked); pulled verbatim from `## Non-Purpose` without distillation.
**Fix:** For each item, ask "if I didn't say this, what would a reviewer wrongly conclude was missing?" — keep only the ones where the answer is "yes, they'd think it was a gap".

### 5. Open Questions: 3-5 entries each with stake + resolver
**Pass:** 3-5 numbered questions. Each: the question (≤ 12 words), what's at stake (≤ 1 sentence), how it resolves (≤ 1 sentence, names a skill / stakeholder / ADR).
**Fail:** Long flat list of every unresolved item from every `design.md`; entries with no "at stake" or "resolves by" lines.
**Fix:** Rank by impact at the architecture level. If 6+ feel essential, add a closing "(N more in source docs)" line and surface only the top 5.

### 6. No forbidden content
**Pass:** Zero occurrences of: `file:line @ symbol` patterns; `[BLOCKING]` / `[ADVISORY]` tags; `Status: ready / partial / blocked`; `mod=N new=M` counts; full ADR quoted text; `Files to Modify` / `Acceptance Criteria` lifted from `implementation.md`.
**Fail:** Any of the above present — this content belongs in `/design-review`'s output, not here.
**Fix:** Strip. The doc is for human understanding, not machine-checkable claims.

### 7. Output ≤ 300 lines
**Pass:** Total line count ≤ 300 (mermaid diagram counts).
**Fail:** Over the cap.
**Fix:** Cut Key Choices from 5 → 3 if needed. Tighten Architecture paragraph. Never trim the diagram below the modules a reader genuinely needs to understand collaboration.

### 8. Frontmatter present
**Pass:** OVERVIEW.md opens with `spec-version: 1`, `produced-by: design-overview`, `produced-at` (ISO 8601 UTC), `tree-root`, and `source-language`.
**Fail:** Missing fields or wrong skill name.
**Fix:** Add.

### 9. Language matches source docs
**Pass:** If `docs/design/cdc/design.md` is in Chinese, OVERVIEW.md is in Chinese (with English technical terms preserved as in source). If English, English. If mixed, mirrors the mix proportionally.
**Fail:** Translated to a different language than the source.
**Fix:** Rewrite in source language. The audience reads the source docs in their native language; the overview is no place to context-switch.

### 10. No source documents modified
**Pass:** Filesystem diff at end of run shows only `docs/design/OVERVIEW.md` written.
**Fail:** Any other file changed.
**Fix:** Revert. Read-only by design.

## Note on partial inputs

This skill is forgiving on input completeness. If `implementation.md` is absent for some leaves, simply skip those leaves' "implementation-driven" inputs to Key Choices and Open Questions — note the partial state in the Purpose paragraph if it affects the narrative. Never refuse to emit OVERVIEW.md just because the tree isn't fully grounded.
