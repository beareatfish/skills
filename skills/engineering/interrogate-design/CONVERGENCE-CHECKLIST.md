# Convergence Checklist — interrogate-design

Unlike the snapshot siblings (one gate before emitting one file), this skill is interactive and writes nothing. So it has **two gates**: a per-answer gate (every answer must pass before it's shown) and a session gate (checked at exit).

## Per-answer gate — ALL must pass before the answer is shown

### A1. Grounded in a citation
**Pass:** The answer points at a `design.md` section, ADR-ID, or `implementation.md` `file:line @ symbol` (per ANCHOR.md) for each `[docs say]` claim.
**Fail:** A claim asserted with no locatable source.
**Fix:** Find the source, or downgrade the claim to `[my inference — docs silent]`.

### A2. Every claim is tagged
**Pass:** Each claim carries `[docs say]` or `[my inference — docs silent]`. No untagged assertions.
**Fail:** A confident sentence with no tag — the reader can't tell if it's from the corpus or invented.
**Fix:** Tag it. If you can't cite it, it's an inference.

### A3. No code was opened
**Pass:** The answer rests only on the design corpus. Anchors are quoted as the design's claim, never verified against the file.
**Fail:** The answer contains anything that could only be known by reading source ("the function actually returns early when…").
**Fix:** Strip it. If the question needs code to answer, that's the finding → tag `[my inference — docs silent]` + offer handoff.

### A4. Not trivia (applies to proposed questions too)
**Pass:** The question/answer addresses a real signal (contradiction / silence / blast-radius / lost-rationale).
**Fail:** The answer is the first sentence of a `design.md`; the question is something the user obviously already knows.
**Fix:** Drop the proposed question; for a user-asked trivial one, answer briefly and redirect to the signal-grounded menu.

### A5. Durable gap → handoff offered
**Pass:** If the root finding is "docs don't decide this" / "docs contradict" / "no recorded rationale", the matching Step 5 handoff is offered.
**Fail:** A gap surfaced and the answer just… ended.
**Fix:** Frame the finding and name the owning skill.

## Session gate — checked at exit

### S1. Zero files written
**Pass:** Filesystem diff for the whole session is empty. No `design.md`, `implementation.md`, ADR, OVERVIEW.md, REVIEW.md, or any other file touched.
**Fail:** Any file written.
**Fix:** Revert. This skill is strictly read-only; persistence is delegated, never performed here.

### S2. Output language matched source
**Pass:** Orientation, menu, and answers were in the source-doc language (CONTEXT.md + root design.md — Chinese / English / mixed).
**Fail:** Context-switched to a different language than the corpus.
**Fix:** (Caught mid-session) switch back for subsequent turns.

### S3. Findings landed somewhere or were explicitly dropped
**Pass:** Each durable gap surfaced during the session was either handed off (user pursued it) or explicitly acknowledged by the user as "not now".
**Fail:** A real gap was raised, then silently lost when the session ended.
**Fix:** Before ending, summarise the un-pursued findings so the user can choose to route them later. (A summary stated in chat is fine — still zero files written.)
