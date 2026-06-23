---
name: domain-modeling
description: Build and sharpen a project's domain model. Use when the user wants to pin down domain terminology or a ubiquitous language, record an architectural decision, or when another skill needs to maintain the domain model.
---

# Domain Modeling

Actively build and sharpen the project's domain model as you design. This is the *active* discipline — challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the moment they crystallise. (Merely *reading* `CONTEXT.md` for vocabulary is not this skill — that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

## File structure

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

> 🔴 **GLOSSARY CONFLICT** — Your `CONTEXT.md` defines `cancellation` as "user withdraws an order after creation, before shipping", but the case you just described ("withdraw even after shipping") fits a different concept (likely `Return`). Same thing, or two?

The marker makes the moment scannable in a long transcript — both for you when re-reading prior decisions, and for the user reviewing what was challenged vs accepted. A term the user wants to *redefine* to fit new scope is the same situation: surface the conflict and decide "extend the existing term or introduce a new sibling?" before editing — most "extended" definitions are new concepts in disguise.

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account' — do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user claims how the system **currently behaves** (existing flows, data shapes, module boundaries), **grep before accepting** — minimum one grep plus one file read for the named term. Hallucinated agreement is worse than an honest "I didn't check": the user trusts a false signal.

If the code contradicts the claim, surface it with a 🔴 **CODE CONFLICT** marker that cites the anchor:

> 🔴 **CODE CONFLICT** — You said `OrderService.cancel()` supports partial cancellation, but `src/ordering/OrderService.ts:88` only handles whole-order (a single `Order.status` write, no per-`LineItem` branch). Which is right?

If grep finds zero hits for the named term, flag that too — it's information, not a no-op. If you genuinely can't verify, say so and capture it as an open item rather than nodding along.

### Update CONTEXT.md inline

When a term is resolved, mark the moment with ✅ **TERM RESOLVED** and update `CONTEXT.md` right there. Don't batch these up — capture them as they happen. Use the format in [CONTEXT-FORMAT.md](./CONTEXT-FORMAT.md).

> ✅ **TERM RESOLVED** — `Refund` (new): a synchronous reversal of a previously captured payment via the gateway. Always tied to a `Cancellation` in this context. Writing to `CONTEXT.md` now.

`CONTEXT.md` should be totally devoid of implementation details. Do not treat `CONTEXT.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse** — the cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off** — there were genuine alternatives and you picked one for specific reasons

Score the decision against each criterion explicitly and **announce the result with a marker before acting** — no silent skips, no hand-waved "well, kinda" 2-of-3 ADRs. Cheap ADRs dilute the surface: once readers stop trusting that an ADR marks a load-bearing decision, that trust can't be rebuilt.

> 🛑 **ADR GATE FAILED** — "Pick PostgreSQL over MySQL" — hard-to-reverse ✓, surprising ✗ (depends on team default), real-trade-off ✗ ("I prefer PG" isn't one). 1/3, declining. Tell me the actual trade-offs (JSON support? isolation? benchmarks?) and we can revisit.

> ✅ **ADR GATE PASSED** — "Cancellation completes before Refund settles" — hard-to-reverse ✓ (UX flip + worker rework), surprising ✓ (reader will wonder why `Order.status=CANCELLED` coexists with `Refund.status=pending`), real-trade-off ✓ (atomic-with-refund vs async-retry vs intermediate state). 3/3, drafting now.

If any criterion is missing, decline with a 🛑 marker and a one-sentence reason — never paper over it. Use the format in [ADR-FORMAT.md](./ADR-FORMAT.md).

An ADR records the **current** decision, not its history. When the user wants to change a decision already recorded in an ADR, don't append an `## Amendment` block — that grows ADRs into compound documents where it's hard to tell what's still current. Instead: a typo/clarification is an in-place edit (the commit log is the history); a genuine decision change is a **new ADR** that supersedes the old one, with a short cross-reference pointer left on the old ADR's status.

## Anti-patterns

Each of these turns active domain modeling back into passive stenography — the failure mode this skill exists to prevent:

| ❌ Anti-pattern | Why it's bad | Do instead |
|---|---|---|
| **Acting as a secretary** — user says X, you write X to `CONTEXT.md` / an ADR without challenging it | The whole point is to stress-test their language against existing reality. No challenge = no value. | Every term gets the glossary / code / ADR check before it lands in any doc. |
| **Overloading a glossary term** — user wants to redefine an existing term to fit new scope, you just edit it | Silently overloading a load-bearing term creates ambiguity for every existing consumer. | Surface 🔴 **GLOSSARY CONFLICT** first; decide extend-vs-new-sibling, then edit. |
| **Skipping the grep** — claiming "the code agrees" without actually reading it | Hallucinated code-agreement is a false signal the user trusts. | ≥ 1 grep + 1 read per claim about current behavior; if you can't verify, say so. |
| **Cheap ADRs** — writing the ADR at 2/3 of the gate with a hand-waved "still useful to record" | Cheap ADRs dilute the surface until readers stop trusting ADRs are load-bearing. | 🛑 **ADR GATE FAILED** + decline with the reason; name what would make it pass. |
| **Amendment blocks** — appending `## Amendment` to an existing ADR instead of superseding | ADRs grow into compound documents where current vs historical is unclear. | In-place edit for a fix; a new superseding ADR for a real decision change. |

## Session convergence

The modeling work is done when all four boxes tick. Before declaring it complete, walk the checklist explicitly:

- [ ] **Every term touched today is inline in `CONTEXT.md`** — no "I'll update the glossary later". Each ✅ **TERM RESOLVED** has a matching edit.
- [ ] **Every domain noun in the user's original framing has been challenged or explicitly accepted** — the classic miss is a term that *seems* obvious slipping through, then turning out to mean something else in the user's head.
- [ ] **Every decision that hit the ADR gate has been written or explicitly declined** — no floating "we should ADR this".
- [ ] **Anything still unresolved is captured as an open item** — in a flagged list, not in your head.

If a concept genuinely won't resolve after a few rounds, record it as an open item and move on. Grilling it to death is worse than an honest "still ambiguous".
