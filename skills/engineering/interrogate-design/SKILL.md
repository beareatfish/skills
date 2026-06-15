---
name: interrogate-design
description: User-driven reverse grill over a design corpus — the mirror of `/grill-me` and `/grill-with-docs`. Instead of the LLM grilling the user about a plan being formed, the user interrogates an already-written design tree: the LLM ingests `docs/design/**/design.md`, ADRs, the DAG, and CONTEXT.md, then proposes a categorised, signal-grounded menu of high-value review questions (sourced from contradictions, doc silence, blast radius, and lost rationale — never trivia), the user picks one or asks their own, and the LLM answers with cited anchors while explicitly tagging each claim `[docs say]` vs `[my inference — docs silent]`. Strictly read-only and pure-docs — never opens source code, never writes any file; durable findings are delegated to the owning skill (`/grill-with-docs` for ADRs / open questions, `/design-overview` for narrative, `/pivot-design` for wrong decisions, `/decompose-design` for boundary problems). Fourth reader-question companion to `/design-review` (mechanical drift), `/design-overview` (narrative), and `/verification-overview` (status) over the same source tree. Use when the user wants to understand or pressure-test an existing design by asking questions *of* it — interactively, rather than reading a generated summary — or wants the LLM to propose what's worth reviewing. Triggers: "interrogate the design", "ask the design", "let me grill the design" / "I want to grill the design" (note the direction: "grill me" / "grill me on X" is the opposite arrow → `/grill-me`), "what should I be reviewing / asking about this design", "what questions does this design raise", "what do the design docs say about X", "where is X specified in the design", "why did we decide Y", or invokes `/interrogate-design`. Distinct from `/design-overview`, which generates a narrative document to read — this skill is interactive Q&A and writes nothing. Stage-agnostic — runs whenever at least one `design.md` exists.
spec-version: 1
spec-history:
  v1: initial release
---

Shared protocols: [ANCHOR.md](../pipeline-shared/ANCHOR.md) (`file:line @ symbol` format — here anchors are **quoted as the design's claim, not verified against code**; see "Pure-docs discipline"). [SPEC-VERSION.md](../pipeline-shared/SPEC-VERSION.md) (forgiving — see "Version skew"). [ADR-TRIGGERS.md](../pipeline-shared/ADR-TRIGGERS.md) (defines what counts as a foundational decision — used both to seed questions and to classify a finding for handoff).

# Interrogate Design

The **mirror of the grill family**. `/grill-me` and `/grill-with-docs` point the questions at the user to stress-test a plan that's still being formed. This skill inverts the arrow: the user points the questions at an **already-written design corpus**, and the LLM is the one being questioned — it proposes what's worth asking, then answers from the docs.

Secondary framing: the **fourth reader-question companion**. The trio over the same `docs/design/` tree answers fixed questions and emits a snapshot; this one answers an *open-ended, user-chosen* question and emits nothing.

| Reader's question | Skill | Output |
|---|---|---|
| "Is it consistent enough to start AFK build?" | `/design-review` | `REVIEW.md` — mechanical drift |
| "Does the design make sense as a whole?" | `/design-overview` | `OVERVIEW.md` — narrative |
| "What's built / tested and what isn't?" | `/verification-overview` | `VERIFICATION.md` — status tree |
| **"How exactly does X work / why is it this way?"** | **`/interrogate-design`** | **none — ephemeral Q&A; findings delegated** |

**Strictly read-only. Writes no file at all.** Unlike the three siblings (each owns one snapshot), this skill owns no artifact — the Q&A session is the value. All persistence is delegated to the skill that owns the relevant doc (see Step 5).

**Pure-docs.** Answers come *only* from the design corpus. The skill never opens source code. When `implementation.md` cites a `file:line @ symbol`, the answer quotes that anchor as **the design's claim**, not as verified behaviour. "Design says X but the code does Y" is `/design-review`'s drift job, not this skill's — keeping the truth-source single and auditable.

## When to use

Stage-agnostic. Minimum requirement: **at least one `design.md`** under `docs/design/`. Useful moments:

- **Onboarding to a design tree** — a new contributor (or the author returning after weeks) wants to rebuild a mental model by asking, not by reading everything.
- **Pre-review sanity pass** — before a stakeholder meeting, surface "what would someone ask about this, and can the docs answer it?"
- **Suspicion-driven probing** — "I think the trigger path is underspecified" → ask it directly and find out whether the docs actually decide it.
- **After `/design-overview` / `/design-review`** — the snapshot raised a question; drill into it interactively instead of regenerating the snapshot.

Not a gate. The user is always free to proceed without it; it produces understanding, not a verdict.

## Inputs

**Required**: at least one `docs/design/**/design.md` reachable from the root. If none exists → refuse with "no design corpus to interrogate yet — run `/decompose-design` first".

**Optional, consulted if present** (richer questions + answers):
- `docs/adr/*.md` — the "why" behind decisions; rejected alternatives.
- `docs/design/**/implementation.md` — `Files to Modify/Create`, anchors, `## Open Items`, resolved/unresolved `[ADR candidate]` tags. Anchors are quoted, never opened.
- `docs/design/IMPLEMENTATION-DAG.md` — dependency direction, build order.
- `CONTEXT.md` — domain language (and output-language source).
- `docs/design/CODEBASE-SURVEY.md` — brownfield context.
- Snapshot artifacts `REVIEW.md` / `OVERVIEW.md` / `VERIFICATION.md` — **as question sources only, never as truth.** They're terminal snapshots; treat their content as "a question someone already framed", not as the design itself.

Missing optional inputs → still run; note the absence when it limits an answer.

## Process

### 1. Ingest + orient

BFS from `docs/design/<root>/`. Read every `design.md` (especially `## Purpose`, `## Non-Purpose`, `## Boundary & Interface`, `## Dependencies`, `## Open Questions`). Read all ADRs in full. Skim `IMPLEMENTATION-DAG.md` for dependency direction. Note where `implementation.md` exists and what it grounds — but do **not** open the cited source files.

Open the session with the fixed **three-block orientation**, in the source-doc language:

1. **大图 (big picture)** — 2-3 sentences: what this design is and the shape of the tree.
2. **核心点 (core points)** — the 3-5 highest-weight decisions / modules, one line each.
3. **建议你 review 的主题清单 (topics I suggest *you* review)** — the categorised question menu from Step 2. (This is the grill family's "topics I'm about to ask you", inverted: topics *you* might want to ask *me*.)

### 2. Propose questions — the differentiating step

The whole value rides on proposing questions worth the user's attention. **The failure mode is trivia** ("what framework is this?") that the user already knows.

Every proposed question must be grounded in a **signal**, ranked by non-obviousness:

- **Contradiction** — reuse `/design-review`'s drift signals (boundary leak, unapplied ADR, DAG mismatch, responsibility mismatch, spec skew) as first-class question seeds. "Leaf A and B both modify `foo.go` — which one owns it?"
- **Silence** — `[ADR candidate]` tags, unresolved `## Open Questions`, a control flow described in no `design.md`. "Where is the applier's trigger path actually specified?"
- **Blast radius** — high fan-in modules; decisions whose alternatives would reshape the system. Use ADR-TRIGGERS.md to judge weight.
- **Lost rationale** — "why X not Y?" where the alternative has vanished from the record but the choice is load-bearing.

**Hard rule: never propose a question whose answer is the first sentence of a `design.md`.** If a question can be answered by quoting `## Purpose` verbatim, it's trivia — cut it.

Render the menu as a **numbered list grouped by category** (not `AskUserQuestion` — questions are long, and the user frequently free-asks instead of picking):

```
你可能想 review 的问题（选编号，或直接问你自己的）：

框架 / 结构
  1. <question> — 信号: <contradiction|silence|blast-radius|lost-rationale>
某控制流
  2. <question> — 信号: ...
横切关注点
  3. ...
why-not (决策理由)
  4. ...
gap / 未定
  5. ...
```

Tag each with its signal so the user can see *why* it's worth asking. Cap the menu at ~8 items — rank and cut the tail, noting "(还有 N 个较弱的，可让我展开)".

### 3. Answer with discipline

When the user picks a number or asks their own question, answer from the corpus with two non-negotiable disciplines:

1. **Cite anchors per [ANCHOR.md](../pipeline-shared/ANCHOR.md).** Point at the `design.md` section, ADR-ID, or `implementation.md` `file:line @ symbol` the claim rests on. The anchor is quoted as *the design's stated claim* — not opened or verified.
2. **Tag every claim** `[docs say]` (the corpus states this — cite where) vs `[my inference — docs silent]` (the corpus does not decide this; I'm reasoning from what's there). **The inference tag is the high-value output** — it marks exactly where the documentation has a gap.

If a question can *only* be answered by reading code (the corpus genuinely doesn't specify the behaviour), that is itself the finding: say so, tag `[my inference — docs silent]`, and offer the Step 5 handoff. Do not open the file to "just check".

Keep answers tight: lead with the answer, then the citation, then the inference caveat. Offer 1-2 natural follow-up questions the answer exposes.

### 4. Follow-up loop + exit

Loop: answer → follow-ups → user picks / free-asks / ends. The user drives depth. At any point the user can end the session; nothing needs to be written to "save" it.

### 5. Handoff on gap — never just answer

When a Q&A's root finding is durable — "the docs don't actually decide this", "two docs contradict", "this decision has no recorded rationale" — **frame the finding and hand it to the skill that owns the relevant artifact.** This skill writes nothing; it prepares the finding well enough that the receiving skill can act.

| Finding | Hand off to | What that skill does |
|---|---|---|
| Undocumented / under-decided foundational choice (per ADR-TRIGGERS.md) | `/grill-with-docs` | writes the ADR or `## Open Questions` entry |
| Narrative gap — the architecture story doesn't hold together | `/design-overview` | regenerates `OVERVIEW.md` |
| Two docs contradict and the root is a *wrong* decision | `/pivot-design` | coordinates the reversal |
| Module boundary / responsibility is unclear | `/decompose-design` | re-decomposes the parent |
| Mechanical drift the user wants the full report on | `/design-review` | emits `REVIEW.md` |

Offer the handoff; don't auto-invoke. The user decides whether the finding is worth pursuing now.

### 6. Convergence (per-answer + session)

Run [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) — unlike the snapshot siblings, it gates **each answer** (citation present, inference tagged, no code opened, no trivia) and the **session** (zero files written). An answer that fails a check is reworked before it's shown, not after.

### 7. Checkpoint

The session is conversational, so the checkpoint is offered whenever the user pauses or after a handoff:
- (a) **Ask another** — back to the menu (refreshed if anything was handed off) or a free question.
- (b) **Pursue a handoff** — user picks a finding from Step 5; recommend the owning skill. This skill ends on that finding.
- (c) **Done** — user is satisfied; session ends. Nothing to write.

## Pure-docs discipline (the load-bearing constraint)

- **Never opens source code.** Not to verify an anchor, not to elaborate a control flow, not "just to check". The corpus is the entire universe of truth.
- **Anchors are claims, not facts.** `foo.go:42 @ Bar` in `implementation.md` means "the design says Bar lives here and does this" — quote it as such.
- **Code-only questions are findings.** If the honest answer is "you'd have to read the code", that's a documented gap → tag + handoff, never a file read.
- **Drift is out of scope.** "Design says X, code does Y" belongs to `/design-review`. This skill stays inside the docs so its answers remain auditable against a fixed, citable source set.

## What this skill does NOT do

- **Writes no file.** Owns no artifact; all persistence delegated (Step 5). The end-of-session filesystem diff must be empty.
- **Reads no source code.** Pure-docs (see above).
- **No verdict, no gate.** Never blocks `/to-build`; produces understanding, not judgment.
- **No drift report.** That's `/design-review`. This skill may *seed questions* from drift but does not enumerate or sever it.
- **No narrative doc.** That's `/design-overview`. This skill answers point questions, not "explain the whole system".
- **No ADR authoring.** Delegates to `/grill-with-docs`.
- **No training-data answers.** Where the corpus is silent it says so (`[my inference — docs silent]`) rather than filling in from general domain knowledge.

## Version skew

Forgiving, like `/design-overview`. Missing or outdated `spec-version` frontmatter on inputs does not stop the session — answers are conversational, not a contract. Note the skew in passing if it materially changes an answer (e.g., an `## Open Questions` block in an old format). This skill emits no artifact, so there is no downgrade-scenario to guard.

## Companion positioning

| Direction | Skill | Who asks | Subject |
|---|---|---|---|
| LLM → user | `/grill-me`, `/grill-with-docs` | LLM grills user | a plan being formed |
| user → design | **`/interrogate-design`** | user grills design | a corpus already written |

Same three-block orientation as the grill family; inverted arrow. Among the reader-question companions, this is the only interactive, artifact-free one — reach for the snapshot siblings when you want a durable document, this one when you want a conversation.
