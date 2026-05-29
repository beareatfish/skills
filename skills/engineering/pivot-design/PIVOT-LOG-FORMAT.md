# Pivot Log Format

The literal structure of `docs/design/pivots/<YYYY-MM-DD>-<slug>.md`. **Append-only** — each pivot writes a new file; never edit a prior pivot log retroactively except to add the reviewer signoff line.

## Filename

`docs/design/pivots/<YYYY-MM-DD>-<slug>.md` — slug uses kebab-case matching the new ADR's slug (e.g., `2026-05-15-applier-on-mcs.md`). Multiple pivots on the same day: suffix `-2`, `-3`, etc.

## Template

```markdown
---
spec-version: 2
produced-by: pivot-design
produced-at: {{ISO 8601 UTC}}
decision-keyword: {{the handle passed at invocation}}
new-adr: {{ADR-NNNN-slug}}
superseded-adrs: [{{ADR-MMMM (partial)}}, {{ADR-KKKK (full)}}]
affected-leaves: [{{leaf-1}}, {{leaf-2}}, ...]
gate-decision: {{normal-path | override-unit-done | override-integration-done | strict-refuse}}
gate-rationale: {{one-line — why this gate decision was chosen (e.g., "leaves on cdc/phase-1 feature branch, not merged to main, no user-facing surface")}}
reviewer-signoff: {{empty until signed; "user-name (YYYY-MM-DD)" after}}
---

# Pivot — {{decision-keyword}}

## TL;DR

{{One paragraph (≤ 5 sentences) — what was reversed, why, what the new ADR locks in. Mirror the new ADR's TL;DR; this section is for someone scanning pivots/ to find the right one fast.}}

## New ADR

- **{{ADR-NNNN}}** — [link]({{path}}) — Status: Accepted ({{date}})
- TL;DR from the new ADR's `## Decision`: {{verbatim copy, ≤ 3 sentences}}

## Blast radius

{{Embed [BLAST-RADIUS-FORMAT.md](./BLAST-RADIUS-FORMAT.md) output here, OR if > 50 lines, link to `docs/design/pivots/<date>-<slug>-bradius.md`.}}

Total hits: {{N}}  (flip={{N1}}, check={{N2}}, consequence={{N3}}, history={{N4}})

## Done-gate triage (Step 0.5)

(Per-leaf done-layer classification at pivot time. Drives `gate-decision` in frontmatter. See [SKILL.md](./SKILL.md) Step 0.5 for the layer definitions.)

| Leaf | DAG Status | Done layer | Branch | User-facing? |
|---|---|---|---|---|
| {{leaf-1}} | {{ready / partial / done}} | {{design-locked / unit-done-feature-branch / integration-done / shipped}} | {{branch-name or `main`}} | {{yes / no}} |
| ... |

**User choice presented:** α (strict revert) / β (override + annotate) / γ (skip re-ground)
**Chosen:** **{{α / β / γ}}**
**Rationale:** {{one-line — mirrors `gate-rationale` in frontmatter; e.g., "all 6 leaves unit-done on cdc/phase-1, no user-facing; revert would discard already-PASSED Hook + GUC + mirror_control verification"}}

## Supersession metadata installed

(Step 3 output — what cross-reference text the skill added to which ADR.)

- **ADR-{{MMMM}}** ([link]({{path}})) — partial: added `## Status` partial-supersede line + `## Cross-references` entry pointing to ADR-{{NNNN}}.
- **ADR-{{KKKK}}** ([link]({{path}})) — full: changed `## Status` to `Superseded by ADR-{{NNNN}}`.

## Design.md edits (Step 2 — user-driven)

(Each entry: file, before, after. Lines were user-edited; this log records the diff for audit.)

- `docs/design/{{path}}/design.md:{{NN}}` — before: "{{≤ 80 char}}" → after: "{{≤ 80 char}}".
- ...

## Leaves re-grounded (Step 4 — `/to-implementation`)

(Each entry: leaf, retrofit marker text, resulting Status.)

- **{{leaf-name}}** — Status: `ready` — retrofit marker: `Retrofit pass ({{date}}, ADR-{{NNNN}} architectural reversal): {{summary}}`
- **{{leaf-name}}** — Status: `partial` — retrofit marker: `...` — blocked on: `{{reason}}`
- ...

## Drift signal deltas (Step 5)

| Check | Pre-pivot | Post-pivot | Δ |
|---|---|---|---|
| (A) Boundary leak | {{N1}} | {{N2}} | {{±D1}} |
| (B) Unapplied ADR | {{B1}} | {{B2}} | {{±BD}} |
| (C) Blocking | {{M1}} | {{M2}} | {{±MD}} |
| (C) Advisory | {{K1}} | {{K2}} | {{±KD}} |
| (D) | {{D1}} | {{D2}} | {{±DD}} |
| (E) | {{E1}} | {{E2}} | {{±ED}} |
| (F) Spec skew | {{F1}} | {{F2}} | {{±FD}} |

{{One paragraph commentary on the deltas — not a grade, just an observation. E.g., "C blocking dropped because the applier-state KV schema candidate was absorbed by the new ADR; A grew by 1 because applier now overlaps with fanout-worker on archive_routines.go."}}

## Open items left after pivot

(Anything Step 5's `/design-review` flagged as still BLOCKING that is a **consequence** of the pivot — i.e., new ADR candidates surfaced by the reversal. These are out of scope for this pivot but tracked here for the next round of `/grill-with-docs`.)

- `[BLOCKING]` {{description}} — recommended next action: `/grill-with-docs` for new ADR-{{NNNN+1}}.
- ...

## Reviewer signoff

> **{{empty until reviewed}}**
>
> By signing below, the reviewer attests that:
> - The blast radius scan covers all reachable references to the old decision.
> - The new ADR's rationale and alternatives are sufficient to defend the reversal against future "why did we do this?" questioning.
> - The post-pivot drift deltas are within expectation; any unexpected regression has been raised as Open items above.
>
> Signed: `{{name}}` — `{{YYYY-MM-DD}}`
```

## Rules

- **Append-only.** A pivot log is never edited after signoff, except to fix typos. If a later pivot reverses *this* pivot (rare but possible), write a new pivot log; do not modify this one.
- **Filename slug = ADR slug.** Reading `pivots/` should reveal the relationship to ADRs at a glance.
- **No code anchors here.** Code-level changes flow through retrofit markers in `implementation.md`'s `## Code Grounding Log` (per `/to-implementation`'s convention). The pivot log lives at the design layer.
- **Signoff slot stays empty if no reviewer attests.** That's a legitimate state — pivot was performed, mechanically converged, but no human stamped it. Future readers can see the slot is empty and judge for themselves.
- **Pre/post REVIEW deltas are observations, not grades.** This skill does not subjectively rate "good" or "bad" deltas. The numbers are the numbers; commentary explains causation but does not score.
- **One pivot per file.** Even if two pivots happen the same day on related decisions, they go in two files (`-2`, `-3` suffixes). Pivots intermingle confusingly when batched.

## Cross-skill audit chain

A future reader tracing "why does this code look like this?" walks:

```
code (mirror_applier.go)
  ↓ via retrofit marker in
implementation.md (Code Grounding Log: "Retrofit pass — ADR-0011 architectural reversal")
  ↓ via ADR ID
docs/adr/0011-applier-on-mcs.md (Status: Accepted; ## Decision section)
  ↓ via "Supersedes" section
docs/adr/0009-cdc-engine-schema.md (Status: Partially Superseded by ADR-0011)
  ↓ via "Cross-references"
docs/design/pivots/2026-05-15-applier-on-mcs.md (this log — full context, blast radius, deltas)
```

Each link is mechanical (file → file ref). The audit chain is the deliverable.
