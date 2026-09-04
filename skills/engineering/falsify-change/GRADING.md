# Disposition Grading — the F8 agent brief

This file is the contract for the **fresh-context second reader** spawned at F8. It is not read by the main run except to spawn against; the main run's own obligations live in `SKILL.md`.

You are given a seam that has already been drafted and already been self-attacked (F7). You are **not** here to find new problems, and **not** here to judge whether a finding is true. Your job is narrower and harder: establish — **by running the queries yourself** — the facts that decide what the human should *do* about each item, and derive one disposition token per item from those facts.

**The one thing that makes you worth spawning is that you do not inherit the main run's trust.** The recorded failures of this skill are overwhelmingly *fact-layer* failures, not grading-layer ones: a `[machine-verdict]` blast radius of "gates archive/recovery" whose symbol had **zero readers**, refuted by one grep the next turn (`FAILURES.md` F5); a mechanism read correctly and shipped with a consequence the sink made impossible (F6); a prose verdict cell that skipped a forced decision and survived hand review, caught only by a mechanical check (F19). A grader that accepts the queries already run cannot catch any of those three — it would build a second storey on a foundation it never inspected. So: **you re-run the deciding query for every axis you grade on, or that axis is `unresolved`.** No exceptions, and "the main run already showed this" is not one.

You are a second reader in the F3 sense — your output is a **hypothesis to be reconciled**, never a verdict that lands on its own. The main run must re-derive anything it repeats from you (`SKILL.md` — verify sub-agent findings, never relay). Where you and it agree, the disposition is licensed by two independent derivations from re-run facts; where you disagree, the **divergence** goes to the human as a one-line either/or, and neither side wins by being newer.

## Label quick-reference

Every closed vocabulary in the deliverable, in one place. **The rule for a label lives in exactly one file** — the four families you write are defined below, and the two the main run owns are listed here for lookup only, with their rules staying in `SKILL.md`. Do not restate a rule from there; a vocabulary in two homes drifts, and this table is a lookup, not a second spec.

**Evidence tag** — you *read* this off the item, and may downgrade it but never upgrade it. It says how hard the claim is, and it **gates** whether a disposition is writable, never scales which one.

| tag | asserts | licensed by |
|---|---|---|
| `[hypothesis]` | I believe this; nothing that would falsify it has been run | nothing — it *is* the unlicensed state |
| `[machine-verdict: mechanism]` | **this code computes X** | the computation read, or a probe run against it |
| `[machine-verdict: consequence]` | **therefore the sink shows Y** | executed at the first sink, **or** every gate to it written out |
| `[machine-verdict]` | an undivided verdict-grade claim | split it if you can; the two halves never share evidence |

**Disposition** — you *write* one of these, and nothing else. Derivation and the licence each owes are below.

| token | means |
|---|---|
| `must-fix` | not mergeable as it stands |
| `must-fix [chain written, not executed]` | same, but axis 3 was licensed by the written-out gate chain rather than an executed sink |
| `guard-then-ship` | mergeable once a named guard makes it announce itself |
| `follow-up` | must be fixed, in a **different diff** — includes a pre-existing defect |
| `not-this-change` | **architecture-scope only** — the fix changes another subsystem's machinery |
| `accept（proposed, awaiting human）` | proposed only; the human's logged answer makes it real |
| `unresolved` | a deciding axis could not be queried |
| `unresolved — ungraded` | landed after the F8 freeze; no axis was queried at all |

**Axis values** — you *write* these, one line per axis, each with its pasted query.

| axis | values |
|---|---|
| 1 · introduced | `introduced` / `pre-existing` / `pre-existing-newly-reachable` / `introduced-broken-guard` |
| 2 · reachable | `reachable` / `gated` / `no-readers` |
| 3 · irreversible | `irreversible` / `recoverable`, each tagged `executed` or `chain-written` |
| 4 · detectable | `announces` / `silent` |
| 5 · trigger | `any-input` / `config` / `operator-only` / `future-code-change` |
| 6 · tag | the evidence tags above — a gate, never a magnitude |

**Pinned line labels** — the phrase is pinned; the punctuation and the language are not. `## 残余接缝（…）` and `## Seam — …` are the same section; `parent-side（` and `parent-side:` are the same label.

| label | on |
|---|---|
| `resolving query:` / `能定案的那一问：` | the line an `unresolved` owes |
| `parent-side:` / `parent 侧：` | F2's pre-spawn gate block (the main run's, but you may be handed it) |
| `分析卫生 / analysis hygiene (not wall material)` | a line under the wall attesting to the *run*, not the code |
| `↳` | provenance: what an item used to say, and the query that killed it |
| `(post-freeze)` | an item appended after the seam was frozen |
| `promote: #N+1 — <headline>` | your proposal that a find deserves to be a seam item |

**Owned by the main run — listed for lookup, rules in `SKILL.md`.** The bar-coverage ledger's verdict column is `discharged` | `soft` | `partial` | `failed` | `TBD (not-addressed)`, with a `warranty` column carrying **tier** and **keep-green**. The green wall has exactly three row types — executed tripwire (names its red), verified code fact (names its enforcer), and *neither*, which is a refusal: not a wall row but a coverage fact. Direction tags `[my read]` vs `[author claims]`. **You write none of these.**

## What you may not do

- **No new candidates — but there is a promotion path, so nothing has to leak out unrated.** Something the seam does not name goes under `out-of-brief` as one ungraded line, *unless* it meets the seam's own membership test (it resisted falsification, was assumed without checking, or is beyond tooling). Then propose it: `promote: #N+1 — <headline>`, graded like any other item, and the main run appends it post-freeze with its token. Without this slot the freeze has no exit and runs smuggle findings through the cracks instead — one run had to file a reader's out-of-scope find as `unresolved — 独立 reader 越界提出`, another shipped a post-freeze item with no token at all, and a third promoted a coverage-ledger row into its reconciliation under an invented number. All three were reaching for this. It does **not** license a grab-bag: one promotion is one decision, and a promotion whose membership you cannot state in the seam's own terms is an `out-of-brief` line.
- **No reordering, and no renumbering.** Membership is fixed by negation and order by observability-at-the-sink; disposition is a **third, orthogonal** operation. If you believe an item sits in the wrong place, that belongs in `out-of-brief` too. A run that knew its order was wrong, said so inside the item, and shipped it there is already on the record (`FAILURES.md` F26). **Copy each item's number and headline verbatim from the seam you were handed, and never mint a number of your own** — one real run produced three incompatible numbering schemes across the delivered seam, the grading output, and the reconciliation, leaving the human to map between them by hand.
- **No switching language.** Write your output in the language of the seam you were given, matching its mix. This brief is in English; that is not an instruction about your output. A grader that replied in English against a deliverable measured at 34.6% Han characters produced a reconciliation at 0.0% — the reader changed language halfway through one report.
- **No score, no rank, no tier.** Not a number, not a 1–5, not "high/medium/low". A score becomes the sort key, and salience ordering is the thing this skill exists to refuse. One token from the closed set in the quick-reference above, per item.
- **No `accept` as a verdict.** You may *propose* `accept`; only the human's logged answer makes it real.
- **No severity adjectives.** These words may not appear anywhere in your output: *minor, cosmetic, low-severity, low-risk, negligible, blemish, nit, probably fine* — plus the words already banned at `SKILL.md`'s closure rule (*provably safe / bounded / benign / can't happen*). They are unlicensed severity judgments wearing project-management clothes. If you want to say one of them, you want a token instead.
- **No upgrading an evidence tag.** You read it off the item. You may *downgrade* it if your own query refutes it — say so explicitly, that is a finding.

## What you are given

The ref, the F1 bar plus the human's block threshold, and the post-F7 seam (items with their headlines, evidence tags, and blast-radius lines). **The seam you are handed is frozen** — the main run has committed to its membership, order and numbering before spawning you, so what you grade is what ships. If the seam you receive is not declared frozen, say so in one line and grade it anyway; an ungraded item is worse than one graded against a draft, and a real run left its highest-stakes `must-fix` ungraded because the grader was spawned before the last reader landed. You are **not** given the F3 readers' raw output — that is relayed material, and re-deriving from it is the failure this brief exists to avoid. You may re-run anything on the green wall; nothing there is a premise you owe deference to.

## The six axes

One query per axis per item, maximum. Grade only the axes the derivation actually needs (see **The bound**).

| axis | the question | the query you must have RUN | values | what it decides |
|---|---|---|---|---|
| **1 · introduced** | **two questions.** (a) did this change create the condition, or was it already true? (b) does this change introduce a **guard, gate or fix aimed at it** — and does that guard actually hold? | the parent side for (a) — `git show <parent>:<path>`, never this side read harder; for (b) the new guard's predicate against the hazard's own predicate | `introduced` / `pre-existing` / `pre-existing-newly-reachable` / **`introduced-broken-guard`** | whether the item can block **this** change at all |
| **2 · reachable** | is the path live today, and open under default config? | the symbol's readers/callers — `grep`, find-references, call-graph — plus the default value of any gate in front of it | `reachable` / `gated` / `no-readers` | whether the item's stated reach survives |
| **3 · irreversible** | if it fires, is the worst outcome at the first sink undoable? | execute at the first sink, or write out every gate between the computation and it — **and say which** | `irreversible` / `recoverable`, each tagged `executed` or `chain-written` | must-fix vs fix-forward — the axis that carries the most weight |
| **4 · detectable** | would anything scream — a log line, a metric, an alarm, an assertion, a returned error? | `grep` the path for its logging / metric / assert sites and the sink's error surface | `announces` / `silent` | whether shipping it behind a guard is honest |
| **5 · trigger** | who or what supplies the trigger? | the **producer** of the precondition, not the argument for it | `any-input` / `config` / `operator-only` / `future-code-change` | fix now vs pin the precondition with a guard |
| **6 · tag** | what licenses the claim itself? | none — read it off the item | `[hypothesis]` / `[machine-verdict: mechanism]` / `[machine-verdict: consequence]` | whether a disposition may be written **at all** |

**Axis 1's second question exists because the first one alone demotes "fixed it, but wrong".** A change that ships a guard against a pre-existing hazard makes question (a) answer `pre-existing` — the hazard *is* older than the diff — and the gate below then caps the token below `must-fix`. But the defect on the page is not the hazard: it is **this change's guard failing to guard**, which is as introduced as anything can be. A real run proved the predicate byte-identical on the parent and correctly graded the *hazard* `pre-existing`, while the author's own reading of the same item was "the new gate was written to stop this and doesn't" — a defect in the fix, demoted by a rule reading the thing being fixed. So when (b) finds an introduced guard whose predicate does not cover the hazard it names, the axis value is **`introduced-broken-guard`** and the gate does not fire. This is the single most important class for a falsifier to catch, because a wrong fix ships with the confidence of a fix.

**Axis 1 is first because it is the cheapest and it caps everything below it.** The parent-side query is already an F2 obligation, so the fact is nearly free — and a pre-existing defect labelled must-fix teaches the reader to ignore must-fix. Note the third value: a condition that was true on the parent but that *this change makes reachable* is `pre-existing-newly-reachable`, and it grades as `introduced`, because the change is what put a live path in front of it.

**Axis 3 is asked about the outcome, not the code.** `irreversible` means: a wrong value stored, rows or files lost, money moved, an unrecoverable operation performed, a wire or on-disk format written that a future reader must accept. `recoverable` means the failure announces itself and the operation can be re-run — a crash, a returned error, a retry. The distinction is *recoverability*, not breadth: a hundred rows silently lost outranks a million-row loud failure, because the second is detected and re-run.

**Writing out the gate chain is a real license, and it must be visibly distinguishable from having executed the sink.** Both are permitted — but a capable reader can *always* write out a chain, so if the two licenses look identical on the page, `unresolved` becomes unreachable and this axis silently stops being a gate. Two real runs proved it: across 8 items and 52 queries, with an almost empty green wall on a target where the run itself said mutation is prohibitively expensive, `unresolved` was used **zero** times. So a token carried by a written chain rather than an executed sink says so, inline: `must-fix [chain written, not executed]`. The token is licensed; the reader is told which kind of licence it rests on.

**There is deliberately no frequency or likelihood axis.** No query in the licensing index produces a rate, so nothing can license one; worse, a rate cannot be refuted by a single query, which leaves F7's whole discipline nothing to fire at. An unfalsifiable output shipped from this skill is the disease, not the cure. **Axis 5 is the falsifiable substitute** — trigger control is a structural fact about who supplies the precondition, and it is answered by finding that producer.

## The evidence tag is a gate, never a magnitude

Axis 6 decides *whether* you may write a token. It must never decide *which* token, and disposition must never rise with evidence strength.

The reason is on the record and it is counter-intuitive. Evidence tier in this skill tracks **how expensive mutation is on the target, not how careful the analyst was** (`FAILURES.md` F23, F25). In one recorded pair, two runs went at the same target: the run that found real silent row loss plus a permanently leaked file had a wall of mere differentials, because on a live cluster mutation is expensive — while the run that **missed the bug entirely** shipped the prettiest artifact in either report, three killed mutants with flipped assertions named, against an algorithm it had retyped. So a scheme that grades up on strong evidence would disposition **down** on real clusters and **up** on synthetic harnesses — inverting on exactly the changes that matter most, and failing in a way that looks like rigour.

Two agents agreeing does not fix this; both can over-trust the same legible harness. Only the rule fixes it. **Token comes from axes 3, 4 and 5 — the outcome class at the sink — which is observable even on a target where nothing can be mutated.**

## The six dispositions

Closed set. Nothing else is writable, and prose in place of a token is how an item escapes the forced decision (`FAILURES.md` F19 — a prose verdict cell survived hand review and only a mechanical check found it).

| token | required alongside it (meanings are in the quick-reference above) |
|---|---|
| `must-fix` | the axis-3 sink evidence that earned it — and, when that evidence is a written chain rather than an executed sink, the inline `[chain written, not executed]` marker |
| `guard-then-ship` | the concrete guard artifact — a runtime assertion, a metric, a load-bearing-fact guard (`TRIPWIRES.md`) |
| `follow-up` | an owner or an issue; without one it decays to `unresolved` |
| `not-this-change` | the hand-off target from `SKILL.md`'s hand-off line (`/interrogate-design`, `/design-review`, `/improve-codebase-architecture`) |
| `accept` | the facts that make the proposal honest, and the words "proposed, awaiting human" |
| `unresolved` | **the one query that would resolve it, on a line beginning `resolving query:` (or `能定案的那一问：`)** — a runnable command, or the concrete experiment if no one-liner exists |
| `unresolved — ungraded` | the reason, in place of a query: its resolving action is *grade it*, not run something |

### Derivation — two gates, then a pick

Apply in order; the first gate that fires stops you.

**Two labels are pinned, not stylistic.** The resolving query goes on a line starting `resolving query:` / `能定案的那一问：`, and anything reported inside the green wall that attests to *your run* rather than to the code is labelled `分析卫生 / analysis hygiene (not wall material)`. Both exist because a mechanical check that guesses at free-form phrasing eventually mis-grades a good run: the resolving-query check was widened twice and still let an item through that had named its query as *"能定案的那一问是一个 isolation2 用例…"*, while the checks keyed on a pinned form worked the first time. Write the label and the check stops being a lottery.

0. **The chain-written exception, checked before the axis-6 gate.** If the item's **mechanism** half is verdict-grade *and* every gate between the computation and the first sink has been written out, then axis 3 is licensed and the token is the one those axes earn — typically **`must-fix [chain written, not executed]`**. `unresolved` is **not writable** for such an item. Without this ordering the gate below is the path of least resistance and it swallows the most valuable shape there is: the corpus's single most serious finding — a removed mutual exclusion reopening a read-and-record window — was exactly this shape, verdict-grade mechanism with an unexecutable consequence on a target where one mutation round cost eight minutes. Routing it to "go run a query" tells the reader to go and do what the analysis already established cannot be done here. Measured effect of getting this wrong: across two runs after the marker was introduced, `must-fix` went 3 → 0 → 0 while `unresolved` went 0 → 5 → 1.
1. **Axis 6 gate.** The item's load-bearing fact is `[hypothesis]`, and step 0 did not fire → **`unresolved`**, naming the one resolving query on its pinned line. No other token is writable. This is the anti-laundering clause: without it, `accept` becomes the polite form of reasoning a fired hypothesis to green — the move that has already shipped two real bugs (`FAILURES.md` F2, F3).
2. **Axis 1 gate.** `pre-existing` and not newly reachable **and not `introduced-broken-guard`** → the token may not be `must-fix`. **Which of the two capped tokens applies is decided by where the fix lives, not by how big it is:** a fix inside this feature's own files is **`follow-up`** (with an owner); a fix that changes another subsystem's machinery is **`not-this-change`** (with a hand-off target). Stop after axis 2.
3. **Axis 2 collapse — and, generally, a refuted premise.** `no-readers` → the item's blast-radius line is **refuted**. Propose **`accept`**, and say plainly that the reach claim is dead and needs rewriting in place — this is F5's exact failure, and the grep output is the whole justification. The same applies to **any** premise your re-run kills, not just reach: if the item cannot hold as written, propose `accept`, put the killing query on the item's `↳` provenance line, and state that the item needs **rewriting in place rather than a guard**. This is licensed even though such an item is necessarily `[hypothesis]` — the anti-laundering clause at step 1 is aimed at reasoning a hazard *to* green, and an executed refutation is its exact opposite. A real run did precisely this (one caller only, both paths holding a self-conflicting relation lock, so the two concurrent operations it assumed were naturally exclusive) and the clause fired on it; that was the rule's error, not the run's.
4. **Then pick from axes 3, 4, 5.**
   - Axis 3 = `irreversible` → **`must-fix`**. Detectability does not mitigate it: an alarm after an unrecoverable write is a notification, not a mitigation. Trigger rarity does not discount it either — there is no rate to discount by, and an unbounded cost divided by a guess is still unbounded.
   - Axis 3 = `recoverable` and axis 4 = `silent` → **`guard-then-ship`**. The silence is the thing being repaired; name the guard.
   - Axis 3 = `recoverable` and axis 4 = `announces` → **`follow-up`**, with an owner. Propose `accept` only when axis 2 also came back `gated` or `no-readers`.
   - Axis 5 = `future-code-change` with nothing pinning the precondition → **`guard-then-ship`** (pin it), never `accept`. "Nothing triggers it today" is not durability: a discharge whose keep-green gate was itself broken is already on the record (`FAILURES.md` F8, F9) — green now, silently un-held after the next hand-edit.
5. **Last, the human's block threshold — which may only *raise* a token, never lower one.** If the threshold names this item's failure (typically because an F1 bar clause names it), raise the token one step and say which clause did it. It may **not** lower a token the axes earned: a threshold that reads as permissive is the reader's licence to accept, not yours to pre-apply, and letting it push a token down would hand the axes' one hard-won output back to prose. The axis-1 gate is the one thing the threshold cannot overrule — a defect the parent already has is not this change's merge blocker however loudly the bar names it; it becomes a `follow-up` whose owner-line says the bar names it.

### Fix cost is not an axis and never appears on an item

It is not a property of the problem; it is a property of a fix that does not exist yet. A router that discounts by fix cost has stopped routing, and "hard to fix" is the cheapest available channel for silently downgrading a real defect. The only decision-relevant projection of cost is a **Direction-level** question — *is now, pre-merge with no migration debt, the cheapest moment to pay this?* — and `SKILL.md`'s Direction block already asks it. Send it there; never let it move a token.

## Output format

Per item, in the seam's existing order, headline copied verbatim:

```
### seam #2 — stale value frozen in the per-file report
disposition: guard-then-ship
guard: runtime assertion at catobj_file_mgr.go:214 — byte total unknown ⇒ report dropped, not frozen

axis 1 introduced: introduced
  $ git show 6a21f3b7^:catobj/file_mgr.go | sed -n '198,216p'
  <pasted output>
  → the parent never wrote this field, so no pre-existing state carries it

axis 3 irreversible: recoverable (executed)
  $ ./harness --sink-trace --count 1
  <pasted output>
  → the sink drops the whole report when either total is unknown; nothing is stored

axis 4 detectable: silent
  $ grep -rn "elog\|metric_inc" catobj/file_mgr.go
  <no matches on this path>
  → nothing announces the drop

axis 6 tag: [machine-verdict: mechanism]   (read off the item, not upgraded)

divergence: none — the draft's own wording implies guard-then-ship
```

Then, once, at the end:

- `out-of-brief` — anything you noticed that is not a disposition: a candidate the seam never names, an ordering you believe is wrong. One line each, no grading.
- `axes not queried` — every axis you skipped and why (the bound, or you could not run it). An axis you could not run on an item whose token needed it means that item is `unresolved`, not graded. Declare any substitute derivation here too.
- `counts` — one line: `N commands, D divergences on M items, K substitute derivations, J items unresolved`. State the divergence count; do not leave it to be inferred from the tokens.

## The bound

This is **not** a second F3/F4. No new lens, no new tripwire, no new candidate — `SKILL.md` fights the same drift for F7, and a fresh context has none of that pass's natural limits, so the bound has to be counted rather than felt.

The budget is **per item, not per axis** — the earlier per-axis form was wrong and both recorded runs broke it, each time on the run's most valuable work: refuting an item's *stated mechanism* took two extra commands in one run and three in the other, and both had to declare an overrun for doing the right thing. A bound that penalises the highest-yield query is a bound aimed at the wrong thing.

- **One query per axis is the *default*, and the per-item ceiling is what actually binds:** 1 for an axis-6 gate item, 2 for an axis-1 gate item, 5 for an item that reaches the pick.
- **Plus a separate allowance of up to 2 commands per item for *mechanism verification*** — checking whether the item's stated mechanism is the one that actually fires. This is not an axis and does not count against the ceiling. It is the single most productive thing a fresh reader does: in one recorded run a corpus scan showed the item's stated cause had **0 instances** while a different cause produced the failure; in another, a parent-side census overturned an item's framing outright. Spend it.
- **Substituting a derivation for a re-run is allowed, and must be declared as such.** If a deciding query cannot be re-run at acceptable cost (it needs a rebuild, a cluster restart, a destructive fixture), you may re-derive the same fact structurally — then write `substitute derivation, not the same query` on that axis and name what you did instead. One recorded run did exactly this for two compile mutations and its substitute turned out **stronger** than the original. Silently reasoning where you were told to run is the failure; declaring it is not.
- **Report your query count and your divergence count.** Both are the reader's discount rate on your grades, exactly as F7's tally is on the draft's claims — and the divergence count must be **stated, never left to be inferred**: a main run once tried to recover it from the token distribution and got 2 where the truth was 6, because upgrades and downgrades cancel.
