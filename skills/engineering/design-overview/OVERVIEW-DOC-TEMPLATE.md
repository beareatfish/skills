# OVERVIEW.md Template

The literal structure of `docs/design/OVERVIEW.md`. Five sections, hard-capped at **300 lines total** (mermaid diagram counts).

```markdown
---
spec-version: 1
produced-by: design-overview
produced-at: {{ISO 8601 UTC}}
tree-root: docs/design/{{root-slug}}
source-language: {{zh | en | mixed — match source docs}}
---

# {{Root feature name}} — Architecture Overview

## Purpose

{{One paragraph, 4-6 sentences. What is this system, what real-world problem does it solve, who uses it, what does success look like.

In the language of the source docs. Domain terms defined inline on first use. No section headings or sub-bullets — just prose.}}

## Architecture

{{A paragraph (≤ 8 sentences) walking the reader through how the modules collaborate. Use the design tree's parent-child shape as the spine; do not enumerate every leaf. Focus on:
- What the major modules are and what each owns.
- What flows between them (data / RPC / events / control).
- Where boundaries lie (process / cluster / language).}}

```mermaid
graph TD
  %% ≤ 15 nodes. One primary axis (data flow OR deployment OR control flow — pick one).
  %% Use subgraph to cluster a module's children when worth showing.
  %% Label arrows when the kind of flow matters (RPC, KV, event, sync, async).

  subgraph SourceCluster
    A[Module A] -->|RPC| B[Module B]
    B -->|FDB KV| C[Module C]
  end
  subgraph MirrorCluster
    D[Module D]
  end
  C -->|cross-cluster pull| D
```

{{Optional: 1-2 sentences below the diagram pointing at the "load-bearing" edge or junction the reader should hold onto. Often the seam between subsystems, or the place where the design's main novelty lives.}}

## Key Design Choices

The 3-5 decisions with the highest blast radius — alternatives would meaningfully change the system's shape.

1. **{{Decision title — 6-10 words}}**
   - Chosen: {{one sentence — what was chosen}}.
   - Alternatives: {{one sentence — name 1-2 concrete alternatives that were rejected, e.g. "(a) extend the existing X facility; (c) FDB cluster-level backup"}}.
   - Why: {{one sentence — the decisive reason}}.
   - Commitment: {{one sentence — what this locks us into; what a reviewer should hold onto when judging reasonableness}}.
   - ([ADR-NNNN]({{adr-link}}) | `(undocumented — see /grill-with-docs)`)

2. **{{...}}**
   - ...

{{Repeat 3-5 times total. No more. If 6+ feel important, you haven't ranked by blast radius hard enough.}}

## Tradeoffs & Non-goals

What the system **deliberately does not do** — and what is gained by not doing it. The reader needs this to avoid mistaking intentional edges for incompleteness.

- {{Non-goal stated as a verb phrase: "Does not support cross-mirror cascading."}} — {{1-2 sentences explaining what is gained, and when revisiting might be warranted: "Keeps data flow strictly source→mirror, ruling out feedback loops; revisit if a real A→B→C scenario emerges."}}
- {{...}}
- {{...}}

{{3-7 items. Pull from each design.md's `## Non-Purpose` sections, but rank by impact — not all non-goals deserve overview-level surface.}}

## Open Questions / Risks

Top items the design has not yet resolved that matter at the architecture level.

1. **{{Question — 8-12 words}}**
   - At stake: {{one sentence — what changes depending on the answer}}.
   - Resolves by: {{one sentence — who / what would close this; e.g. "/grill-with-docs once a second consumer of the format appears", "stakeholder decision on alerting model", "ADR-pending"}}.

2. **{{...}}**

{{3-5 items max. If 6+ feel essential, the design isn't ready for overview-level review yet — note "(N more in source docs)" at the end and surface only the top 5 by impact.}}
```

## Rules

- **300-line hard cap.** Includes the mermaid diagram. If you hit it, trim Key Choices count or shorten paragraphs — never the structural shape.
- **Prose first.** Tables, bullet lists, and headings support the prose; they do not replace it. The Architecture paragraph must read as continuous text, not as a list of module names.
- **No `file:line` anchors anywhere.** If you find yourself wanting to cite code, you are writing the wrong document.
- **No counts, statuses, severities.** `mod=3 new=4`, `[ready]`, `[BLOCKING]` belong in `/design-review`'s REVIEW.md.
- **No full ADR quotes.** Distil to what / alternatives / why / commitment. The ADR file is authoritative; this doc just makes it readable in context.
- **Match source-doc language.** If `design.md` is in Chinese, OVERVIEW.md is in Chinese (with English technical terms preserved as in the source). If mixed, mirror the mix.
- **One mermaid diagram, one axis.** Multi-axis diagrams become noise. If two axes feel essential, the design has two stories — surface that as an Open Question.
- **3-5 Key Choices, hard.** Not 7, not "a few". Forcing the rank exposes what really matters.
- **No verdict, no recommendation.** This skill explains; it does not gate. The reader judges reasonableness, not the skill.

## When prose isn't flowing

If you find yourself writing "the X module does Y. The Z module does W. The Q module does R" — stop. That is an enumeration, not an explanation. Step back and ask: *what is the through-line that connects these modules?* The Architecture paragraph should answer "if I had to tell a colleague what this system does in 5 sentences over coffee, what would I say?" — write that, then add structural detail.
