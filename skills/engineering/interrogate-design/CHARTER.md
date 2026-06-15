# Charter — `interrogate-design`

> Draft charter, not a shippable SKILL.md. Defines boundaries + interaction shape so we can argue about scope before writing the full process spec, templates, and convergence checklist.

**Primary identity: the mirror of the grill family** (user grills the design, instead of the LLM grilling the user). Secondary framing: a fourth *reader-question* companion to the review/overview/verification trio. When the eventual `description` / trigger has to pick one axis, the grill-mirror axis wins — hence the name `interrogate-design`.

## One-liner

User-driven **reverse grill**: the user interrogates the current design corpus, the LLM proposes high-value review questions grounded in the docs, answers the chosen (or user-supplied) questions with cited anchors, and clearly separates "what the docs say" from "what I'm inferring where the docs are silent." **Strictly read-only — zero writes, all persistence is delegated.** Routes real gaps back into the pipeline.

## Why it exists (the gap)

The pipeline already has three *reader-question* companions over the same source tree:

| Reader's question | Skill | Output |
|---|---|---|
| "Is it consistent enough to start AFK build?" | `/design-review` | `REVIEW.md` — mechanical drift |
| "Does the design make sense as a whole?" | `/design-overview` | `OVERVIEW.md` — narrative |
| "What's built / tested and what isn't?" | `/verification-overview` | `VERIFICATION.md` — status tree |
| **"How exactly does X work / why is it this way?"** | **`interrogate-design`** | **(ephemeral Q&A — no artifact; findings delegated)** |

And it has two *grill* skills — but those run the other direction (LLM grills the user about a **plan being formed**). This skill is the mirror: the user grills an **already-written design corpus**, with the LLM as the one being questioned.

Without it, the only way to explore "wait, how does the applier actually get triggered?" is freeform chat — which has no ingestion discipline, no citation discipline, and no routing back into the pipeline when a question exposes a documented gap.

## Why NOT fold into `design-review`

`design-review`'s charter is read-only, **mechanical**, **single-pass**, ≤200-line `REVIEW.md`, AFK pre-build gate, "never subjective" (its SKILL.md §18, §120, §131-137). This skill is multi-turn, human-in-loop, explanatory, with no fixed artifact. Opposite interaction model on every axis. It is a **fourth sibling**, not a mode of an existing one.

## Positioning vs the grill skills

| | `grill-me` / `grill-with-docs` | `interrogate-design` |
|---|---|---|
| Who questions whom | LLM grills user | User grills the design |
| Subject | a plan still being formed | a design corpus already written |
| Goal | stress-test / reach shared understanding | understand the current state + expose gaps |
| Opening | three-block orientation (大图 + 核心点 + 提问主题清单) | **same** three-block orientation, but the "提问主题清单" becomes *"主题 I suggest **you** review"* |

Shares the orientation convention; inverts the arrow.

## Inputs

**Required**: at least one `docs/design/**/design.md`.

**Optional, consulted if present**: `docs/design/**/implementation.md`, `docs/adr/*.md`, `docs/design/IMPLEMENTATION-DAG.md`, `CONTEXT.md`, `docs/design/CODEBASE-SURVEY.md`, and the snapshot artifacts (`REVIEW.md` / `OVERVIEW.md` / `VERIFICATION.md`) **as question sources only**, never as truth — they're terminal snapshots (per project memory).

Stage-agnostic like `/design-overview`. Not a gate.

## Core interaction loop (high level — full step spec is TODO)

1. **Ingest + orient.** BFS the design tree, read ADRs in full, skim DAG. Open with the three-block orientation.
2. **Propose questions — the differentiating step.** Present a *categorised, signal-grounded* menu (see heuristic below). User picks, or asks their own.
3. **Answer with discipline.** Every answer:
   - cites `file:line @ symbol` / ADR-ID per `pipeline-shared/ANCHOR.md`;
   - **explicitly tags** each claim `[docs say]` vs `[my inference — docs silent]`. The inference tag is the high-value output — it marks a documentation gap.
4. **Offer follow-ups + exit.** Loop, or end.
5. **Handoff on gap.** When an answer's root finding is "docs don't actually decide this" or "docs contradict each other," route — don't just answer:
   - gap / undocumented decision → `/grill-with-docs` (write the ADR)
   - contradiction whose root is a wrong decision → `/pivot-design`
   - unclear module boundary → `/decompose-design`

## Question-proposal heuristic (the part most likely to fail)

The failure mode is proposing **trivia** the user already knows ("what framework?"). Proposed questions must be grounded in *signals*, ranked by non-obviousness:

- **Contradiction** — reuse `design-review`'s drift signals (A–F) as first-class question seeds.
- **Silence** — `[ADR candidate]` tags, unresolved `## Open Questions`, control flow described nowhere.
- **Blast radius** — high fan-in modules; decisions whose alternatives reshape the system.
- **Lost rationale** — "why X not Y" where the alternative is gone from the record.

Hard rule: **never** propose a question whose answer is the first sentence of a `design.md`. Group the menu by category: `框架/结构 · 某控制流 · 横切关注点 · why-not(决策理由) · gap/未定`.

## Output / artifact policy — zero writes, full delegate

**Writes nothing. Ever.** Unlike the review/overview/verification siblings (which each own one snapshot file), this skill owns no artifact at all — the Q&A session itself is the value, and it's ephemeral like a conversation (consistent with project "pipeline ephemeral outputs" stance). This keeps it purely read-only and removes the temptation to edit source docs that every sibling refuses.

**Durable findings are handed off, never written here.** When a Q&A surfaces something worth keeping, the skill hands the *prepared finding* to whichever skill owns that artifact, and that skill does the writing:
- undocumented / under-decided → `/grill-with-docs` (writes the ADR or `## Open Questions` entry)
- narrative gap in the architecture story → `/design-overview` (regenerates `OVERVIEW.md`)
- wrong foundational decision → `/pivot-design`
- boundary / structure problem → `/decompose-design`

The skill's job is to *frame the finding well enough that the receiving skill can act* — not to touch the file itself.

## Output language

Matches the source docs — same rule as `/design-overview` and `/verification-overview`: follow `CONTEXT.md` and the root `design.md` (Chinese / English / mixed). The question menu, answers, and orientation block all render in that language.

## Non-goals

- Not a gate; never blocks `/to-build`.
- **Writes no file at all** — owns no artifact; all persistence is delegated (see Output / artifact policy).
- Not a doc generator (that's `/design-overview`); not a drift report (that's `/design-review`).
- Does not write ADRs itself — delegates to `/grill-with-docs`.
- Does not execute code or run tests.
- **Does not read source code.** Pure-docs skill — answers come strictly from the design corpus (`design.md` / `implementation.md` / ADRs / DAG / CONTEXT.md). When `implementation.md` cites `file:line @ symbol`, the answer *quotes the anchor as the design's claim* but does not open the file to verify or elaborate. If a control-flow question can only be answered by reading code, that itself is a finding: the design corpus doesn't specify it → tag `[my inference — docs silent]` or route to `/grill-with-docs`. (Rationale: keeps the skill's truth-source single and auditable; "design says X but code does Y" is `/design-review`'s drift job, not this skill's.)
- Does not answer from training-data assumptions about the domain — answers come from *this* corpus; where the corpus is silent, it says so rather than filling in.

## Open questions for this charter (resolve before writing SKILL.md)

1. ~~Name.~~ **RESOLVED: `interrogate-design`** — pairs with the grill family (the primary identity).
2. ~~Codebase grounding.~~ **RESOLVED: pure-docs skill.** Answers stay strictly within the design corpus; never opens source files. See Non-goals. "Design says X / code does Y" stays `/design-review`'s job.
3. ~~Output policy.~~ **RESOLVED: zero writes, full delegate.** Owns no artifact; findings handed off to the owning skill. See Output / artifact policy.
4. ~~Slash-command UX for question selection.~~ **RESOLVED: numbered menu** (not `AskUserQuestion`). Validated in the umbrella2 dry-run — questions run long and the user picks by number / free-asks. See SKILL.md Step 2.
5. ~~Spec-version stance.~~ **RESOLVED: forgiving** like `/design-overview` — outdated input frontmatter never blocks a session; no downgrade guard (emits no artifact). See SKILL.md "Version skew".

**Promoted to `engineering/` 2026-06-02** after a dry-run on `hashdata-enterprise-umbrella2/docs` (orientation + 8-item signal-grounded menu + one full answer with handoff). All charter opens resolved.
