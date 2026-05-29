---
name: grill-with-docs
description: Grilling session that challenges your plan against the existing domain model, sharpens terminology, and updates documentation (CONTEXT.md, ADRs) inline as decisions crystallise. Use when user wants to stress-test a plan against their project's language and documented decisions.
spec-version: 3
spec-history:
  v1: 'initial spec-versioned release; introduces ## Session convergence checklist + visual markers (🔴 GLOSSARY CONFLICT / 🛑 ADR GATE FAILED / ✅ TERM RESOLVED / ✅ ADR GATE PASSED) at key transition points; ADR 3-gate decision now scored + announced before acting (no silent skips)'
  v2: 'dedicated ## Anti-patterns section consolidating 5 ❌ don'ts (顺手 secretary / 顺着用户改 glossary / grep 偷懒 / 滥发 ADR / 一轮问多个); Cross-reference with code now mandates grep when user claims current-code behavior (符合 to-implementation 的 ≥ 3 grep 风格)'
  v3: 'Pre-ADR-write change-path triage (per ADR-FORMAT.md "ADR ≡ current decision only"): when user proposes amending an existing ADR, route via 3-path question (in-place small fix / new ADR + Supersedes / /pivot-design) before drafting amendment block. Phase context check (PHASE.md scope-aware grill): warn when proposed decision maps to deferred-phase scope; new ADRs require `phase:` frontmatter (legacy ADRs not retrofitted). 6th anti-pattern: ❌ Amendment block to existing ADR.'
---

<what-to-do>

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer.

Ask the questions one at a time, waiting for feedback on each question before continuing.

If a question can be answered by exploring the codebase, explore the codebase instead.

</what-to-do>

<supporting-info>

## Domain awareness

During codebase exploration, also look for existing documentation:

### File structure

Most repos have a single context:

```
/
├── CONTEXT.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `CONTEXT-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── CONTEXT-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── CONTEXT.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── CONTEXT.md
│       └── docs/adr/
```

Create files lazily — only when you have something to write. If no `CONTEXT.md` exists, create one when the first term is resolved. If no `docs/adr/` exists, create it when the first ADR is needed.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `CONTEXT.md`, call it out immediately with a 🔴 **GLOSSARY CONFLICT** marker:

> 🔴 **GLOSSARY CONFLICT** — Your `CONTEXT.md` defines `cancellation` as "订单创建后、发货前用户主动撤回", but the case you just described ("已发货也要撤回") fits a different concept (likely `Return`). Same thing or two? Pick one.

The marker makes the moment scannable in the transcript — for the LLM when re-reading prior decisions in a long session, and for you when reviewing what was challenged vs accepted.

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account' — do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user claims how the system **currently behaves** (existing flows, data shapes, module boundaries), **grep before accepting** — minimum 1 grep + 1 file read for the named term. Hallucinated agreement is worse than honest "I didn't check".

If code contradicts the claim, surface as 🔴 **CODE CONFLICT**:

> 🔴 **CODE CONFLICT** — You said `OrderService.cancel()` supports partial cancellation, but `src/ordering/OrderService.kt:88 @ cancel()` only handles whole-order (single `Order.status` write, no per-`LineItem` branch). Which is right?

If grep finds zero hits for the named term, flag it too — that's information, not a no-op.

### Update CONTEXT.md inline

When a term resolves, mark the moment with ✅ **TERM RESOLVED** and update `CONTEXT.md` right there. Don't batch these up — capture them as they happen. Use the format in [CONTEXT-FORMAT.md](./CONTEXT-FORMAT.md).

> ✅ **TERM RESOLVED** — `Refund` (新增): synchronous reversal of a previously captured payment via the gateway. Always tied to a `Cancellation` in this context. Writing to `CONTEXT.md` now.

Don't couple `CONTEXT.md` to implementation details. Only include terms that are meaningful to domain experts.

### Change-path triage before writing (v3)

Per [ADR-FORMAT.md](./ADR-FORMAT.md) "ADR ≡ current active decision". When the user proposes changing or extending a decision recorded in an existing ADR, ask the 3-path question **before** drafting any amendment text:

> "Is this change:
> (1) **A small fix** — typo, clarification, no Decision change → I edit ADR in-place, commit log records;
> (2) **A substantive decision change** — different choice, single ADR can express → I draft a **new ADR** with `## Supersedes <old> partial | full`; old ADR's `## Status` gets ≤ 2-line cross-ref pointing at the new one;
> (3) **A cross-ADR reversal** — change touches ≥ 1 other ADR + you want blast-radius scan + retrofit coordination → exit grill, run `/pivot-design`.
>
> Which?"

**Do NOT** append a `## Amendment YYYY-MM-DD` block to the existing ADR. That's the anti-pattern (see below).

Phase context check: read `docs/design/PHASE.md` if present. If user's proposed decision text suggests it targets a phase ≠ current (e.g., "long-term phase-2 升级路径", "future steady-state"), warn:

> "This decision looks like phase <N+1> scope (current PHASE.md target = <N>). Continue as: (a) write as **independent ADR** with `phase: <N+1>` `Status: Proposed` — legitimate deferred-decision record; (b) abort and revisit phase scope first; (c) confirm this IS phase <N> work."

Do not refuse `Proposed` cross-phase ADRs — they are legitimate. Refuse only `Accepted` cross-phase ADRs without explicit confirmation.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse** — the cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off** — there were genuine alternatives and you picked one for specific reasons

Score the decision against each criterion explicitly and **announce the result with a marker** before acting — no silent skips, no hand-waved "well, kinda" 2-of-3 ADRs:

> 🛑 **ADR GATE FAILED** — "We pick PostgreSQL over MySQL" — hard-to-reverse ✓, surprising depends on team default (unclear ✗), real-trade-off you haven't given me ("I prefer PG" isn't one) (✗). 1/3. Declining ADR. Tell me the actual trade-offs (JSON support? transaction isolation? team familiarity? benchmarks?) and we can revisit.

> ✅ **ADR GATE PASSED** — "Cancellation completes before Refund settles" — hard-to-reverse ✓ (UX flip + worker rework), surprising ✓ (reader will wonder why `Order.status=CANCELLED` coexists with `Refund.status=pending`), real-trade-off ✓ (atomic-with-refund vs async-retry vs CANCELLING-intermediate-state). 3/3. Drafting ADR now.

If any of the three is missing, decline with a 🛑 marker + a one-sentence reason — never paper over with hand-waving. Use the format in [ADR-FORMAT.md](./ADR-FORMAT.md).

**New ADRs require `phase:` frontmatter** (v3, per ADR-FORMAT.md). The phase = current `PHASE.md target-phase` unless the change-path triage above identified the ADR as `Proposed` cross-phase (then `phase: N+1`). Legacy ADRs without `phase:` frontmatter are NOT retrofitted — only newly written ADRs carry the field.

## Anti-patterns

The 5 things to **never do** during a grill session — each one is a real failure mode that turns a useful grill into a stenography session or a hand-waved ADR:

| ❌ Anti-pattern | Why it's bad | Do instead |
|---|---|---|
| **当顺手 secretary** — user says X, you write X to CONTEXT.md / ADR without challenging | The whole point is to stress-test their language against existing reality. No challenge = no value. | Every term gets the glossary / code / ADR triple-check before it lands in any doc. |
| **顺着用户改 glossary** — user wants to redefine an existing CONTEXT.md term to fit new feature scope, you just edit it | Silently overloading a load-bearing term creates ambiguity for every existing consumer of that term. Most "extended" definitions are actually new concepts in disguise. | Surface as 🔴 **GLOSSARY CONFLICT** first. Discuss: extend existing term *or* introduce a new sibling term? Only edit after explicit user decision. |
| **代码 grep 偷懒** — you claim "the code agrees with you" without actually running grep / reading the file | Hallucinated code-agreement is worse than honest "I didn't check" — user trusts a false signal. | Per Cross-reference with code: ≥ 1 grep + 1 read per claim about current-code behavior. If you can't verify, mark as Open Item. |
| **滥发 ADR** — write the ADR even though the 3-gate is only 2/3 satisfied, with hand-waved "well, it's still useful to record" | Cheap ADRs dilute the ADR surface — future readers stop trusting that ADRs are load-bearing decisions. Once trust is lost, can't be rebuilt. | 🛑 **ADR GATE FAILED** + decline with reason. Tell user what would have to be true for it to pass (e.g., "give me the actual trade-off and we revisit"). |
| **一轮问多个** — bundle 3 questions in one turn to "save round-trips" | Multi-question turns dilute the user's attention; they answer the easiest and skip the hard ones, and the skipped ones never come back. | Strict one-question-at-a-time per `<what-to-do>`. Park follow-ups in your head; ask after the current Q resolves. |
| **写 amendment 块塞旧 ADR** — user wants to extend existing ADR, you append `## Amendment YYYY-MM-DD` block instead of triaging change-path | Amendment blocks let ADRs grow into compound documents (cdc ADR-0017 hit 521 lines via this pattern). ADR ≡ current decision only — amendments compound makes it hard to tell what's current. | Run the 3-path triage above before drafting. Small fix → in-place edit + commit. Decision change → new ADR with `## Supersedes` (≤ 2-line cross-ref on old). Cross-ADR → `/pivot-design`. |

These anti-patterns are checked at the convergence step below: before declaring done, walk this table and verify none happened (or if any happened, name them and remediate).

## Session convergence

The grill is done when **all four boxes tick**. Before declaring complete, walk this checklist explicitly:

- [ ] **Every term touched today is inline in `CONTEXT.md`** — no "I'll update the glossary later". Every ✅ **TERM RESOLVED** moment must have a matching `CONTEXT.md` edit.
- [ ] **Every domain noun in the user's original plan has been objected against** — re-read the user's first message; for each domain noun (Order, Cancellation, Refund, User, ...), confirm you either challenged it (🔴) or explicitly accepted it as-is. The classic miss: a term that *seems* obvious slips through unchallenged and turns out to mean something else in the user's head.
- [ ] **Every decision that hit the ADR 3-gate has been offered, written, or explicitly declined** — no floating "we should ADR this". Either 🛑 declined with reason, or ✅ written to `docs/adr/`.
- [ ] **Remaining unresolved items captured as `## Open Items`** — anything the user couldn't answer this session goes into a flagged list at the end of the transcript, not into your head.

If any box is unticked, name what's unresolved and ask one more round. **Don't drift into a 15th round on the same term** — if a concept genuinely won't resolve after 3 rounds of grilling on it, surface it as an Open Item and move on. Grilling-to-death is worse than honest "still ambiguous".

</supporting-info>
