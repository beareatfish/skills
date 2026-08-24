Quickstart:

```bash
npx skills add mattpocock/skills --skill=falsify-change
```

```bash
npx skills update falsify-change
```

[Source](https://github.com/mattpocock/skills/tree/main/skills/engineering/falsify-change)

## What it does

`falsify-change` answers "is this commit / diff / PR safe to merge, and where should I look?" without asking you to read the diff. It spends machine effort to buy your attention back: everything checkable gets reduced to a machine-backed **green wall** you are explicitly told *not* to read, and what's left — the part that resisted the machines — is delivered as a short **seam**. The seam is defined by **negation** — what resisted falsification, what was assumed without checking, what is structurally beyond tooling — never by the LLM's guess at what looks important; salience is not criticality, so every pointer it produces is tagged `[hypothesis]` vs `[machine-verdict]`, severity is only ever an *executed* blast-radius fact, and a verdict about what the code *computes* never doubles as a verdict about what you'd *see*.

## When to reach for it

Type `/falsify-change`, or the agent reaches for it automatically when you want to trust a change without reading all of it — "is this correct / safe to merge / where do I look", "do the tests actually test anything", "is the green real".

Reach for it when there is a diff and a machine that can run against it, and you want your scarce attention routed rather than spent linearly on volume. Its sibling [code-review](https://aihero.dev/skills-code-review) answers a different question — *does the diff follow this repo's standards and its spec?* — by reading and judging the code; `falsify-change` deliberately refuses to review for correctness by reading, and instead re-derives confidence from execution. Use `code-review` when you want the code judged; use `falsify-change` when you want to know whether the green can be trusted and where the un-machine-checkable residue is.

## Prerequisites

It needs a **reachable runtime** to actually falsify against — a host build, a pure-logic harness for the changed logic, or a sanctioned isolated environment (a devel/test container, a scratch cluster with test tenants). Given one, it runs tripwires and grows a real green wall; given none, it degrades honestly to delivering runnable artifacts plus exact commands and keeps those items in the seam marked *un-run*. It never reports a green it did not see, and never declares "un-runnable" from priors without citing the observed failure.

## Three outputs, and a seam defined by negation

The deliverable is not a report to read top-to-bottom. It is three things at once:

- **Direction** (top bookend — *is this the right change?*) — the change restated in the skill's own words from reading the contract surface and cross-reads, tagged `[my read]` vs `[author claims]`, plus any approach-level question only a human can rule on.
- **The seam** (bottom bookend — *is the green real?*) — the negation set: what resisted a tripwire, what was assumed, and unresolved cross-read divergences. The ground-truth **bar** is not in here: when it was inferred rather than given, it heads the report with a confirm-ask, because the seam is ranked by observability at the sink and an inferred bar has no sink — filed as an item it competes on a scale it cannot be measured on, and loses. One item is one decision: stages of a single failure path collapse together, but unrelated findings never share a number, and a bar clause the analysis judged *failed* never gets filed under "things I did not verify" — those are a verdict and an absence of one, and they cannot share a heading. The list's length is an output, not a target.
- **The green wall**, marked *verified — do not read* — a two-column artifact, never a flat pass list: every row is a green beside **the red that licensed it** (a repro seen red on the parent, a killed mutant and the assertions that flipped). A row whose red cell is empty cannot be written, so an uncalibrated green is unrepresentable rather than merely discouraged.

The leading words are **seam**, **green wall**, and **falsify**. A candidate any lens fires on lands in the seam *by default* and leaves for the green wall only when an executed falsifier closes it — an argument that something is "provably safe / benign / can't happen" never promotes it. That single rule is the skill's spine; reasoning a fired hypothesis to green is the exact failure it exists to prevent.

## One rule, nine claim types

Most of the skill is a single rule wearing nine hats: **a claim reaches you only with the executed query that licenses it.** Correctness is licensed by a falsifier seen to go red, calibration by the red a green was seen to fail on, a consequence by execution at the sink, severity by a reachability query, a claim about *pre-existing* state by reading the parent revision, coverage by the bar ledger, durability by probing the keep-green gate, a relayed finding by re-deriving its load-bearing fact — and the routing itself by a final pass over the draft. The skill carries that as an index you look up rather than nine rules you memorise: find the claim you are about to write, run the query in its row, put it where the row says. Unlicensed claims are not softened or hedged — they **change register**, and the last column of every row says where.

The reasons those rows exist — one entry per run where a rule was missing and something got through — live in `FAILURES.md`, deliberately out of the reading path. It is the skill's own green wall: read one entry when a rule looks arbitrary or when you catch yourself arguing around it, never end to end.

## Mechanism, consequence, and the sink

Every pointer makes two claims at once: *this code computes X* — the **mechanism** — and *therefore you'd see Y* — the **consequence**. They are not the same claim and they do not share evidence. Reading the arithmetic can settle the mechanism outright and settles nothing about the consequence, because any gate between the computation and the **sink** — the first place a value becomes observable, a stored row, an RPC or SQL answer, a number a human reads — can void it on the very same input. So a consequence is earned only by running the falsifier at the sink or by writing out the guard chain to it; failing that, the mechanism keeps its verdict and the consequence drops to `[hypothesis]`.

A claim about rank is not a rank. If an item's text says it "outranks" another, the ordering is already wrong and that sentence is exactly the distance between where the item sits and where it belongs — a real run wrote precisely that inside its item #3 and shipped it there, below a hollow-test finding. Move the item; do not narrate it.

That distinction also decides the seam's *order*. Resistance to falsification decides what belongs in the seam; observability at the sink decides what you read first. Two candidates that are two stages of one failure path collapse into one item — the one naming what actually surfaces — even when the masked stage carries the harder evidence. Without this, the top of the list can be a verdict-grade mechanism whose consequence a downstream gate makes impossible, while the outcome you'd really hit sits lower down as a bare hypothesis.

## The bar-coverage ledger — real vs complete, now vs durable

A full green wall proves each tripwire is non-hollow (the green is *real*); it does not prove the tripwires together cover what "correct" means (the green is *complete*). The **bar-coverage ledger** bridges that gap: the ground-truth bar is decomposed into concrete clauses, and each clause is tracked to `discharged by <tripwire / verified fact>`, a seam item, or `not-addressed` — a residual `TBD` is a not-addressed clause *by construction*, impossible to reverse-engineer away.

Each discharged clause now also carries a **`warranty`** — *what backs the discharge, and whether that backing self-sustains*, along two axes. **Tier**: a mutant-killed unit / property test outranks integration or cluster-regress green, which outranks a verified existing-code fact, which outranks a point-in-time regeneration or manual check. **Keep-green**: was the mechanism that holds the clause true *going forward* — a CI or generator gate, a guard, an assertion — itself executed-probed, or only assumed alive? A clause can be genuinely discharged *at this commit* yet **soft**: its evidence tier is coarser than its blast radius demands, or its keep-green gate was never probed (or is quietly broken). A soft row is not a bare `TBD`, but it still emits a **named residual** into the seam — because the green is real now but not *durable*, and durability is exactly the failure a green-only reading hides.

## The parent side answers what this side cannot

A claim about **pre-existing state** — what the old writer put on disk, whether the code behind a gate was reachable at all — has its answer on the parent revision, and reading the new one harder will never produce it. So `git show <parent>:<file>` is part of reading the contract surface, not an afterthought: fire it whenever the change touches compatibility, upgrade, or a stored/wire format, and whenever it moves a gate, a registration, or a hook. It is cheap, and it is the earliest moment it can be done. In two real runs the question got asked late both times, and both times it produced the sharpest single correction of the run: once refuting the top seam item's blast radius outright — "every existing relation in the cluster" collapsed to a much narrower and much more serious set once the parent's serializer turned out never to have written those keys — and once *being* the top finding, when a hook's only registration turned out to sit behind a gate that made an entire subtree dead code the change then brought to life.

## A red is an observed failure, not a contrast

The two are easy to conflate, because both are "edit a constant and re-run". **Fault injection** makes a correct implementation wrong and demands that an assertion go red — that is calibration, and it is what buys a place on the wall. **Reachability-forcing** makes an unexercised path execute: turning a page size from 1000 down to 1 to drive a client paging loop proves the loop *runs today* and says nothing about whether anything would complain if someone broke it tomorrow. The second is a coverage fact. It belongs in the ledger at its lowest tier with keep-green zero, and it carries a named residual into the seam — not onto the wall beside a mutant it has nothing in common with.

A red also has to say **where** it was seen. Lifting the changed logic into a standalone harness and mutating that is a fair tripwire, but the killed mutant licenses a claim about the harness, not about the shipped code, so the row says so and it never outranks a weaker signal taken against the real system. Without that clause the rule inverts, because wall admission would reward mutability — and mutability is highest exactly where the code is synthetic. One recorded pair makes the point: the run that reproduced a silent data-loss bug had a wall full of differentials, because on a live cluster mutation is expensive, while the run that missed that bug carried the most impressive row in either report — three killed mutants, flipped assertions named — against an algorithm it had retyped, backing the least load-bearing clause in its own ledger.

The same goes for a **differential or negative control**, which is the commoner substitution and the harder one to notice, because it genuinely feels like an experiment: the same probe returns zero on the other arm, the parent revision raises no such error, adding the missing credential makes the rejected statement succeed. Every one of those shows the observation is *specific*. None shows that anything would complain if someone broke the code next month. Across three analyses of one target, both arms of an A/B filled almost every red cell this way — while on a target where mutation was cheap the same skill produced five killed mutants out of five. The substitution tracks how expensive mutation is on the target, not how careful the analyst is, so on an expensive target expect an almost empty wall and expect the report to say so.

## The routing is a claim too

Everything above falsifies the *change*. But the thing handed to you — the Direction read, the seam and its order, the ledger's verdicts — is itself a pile of claims that never went through any of it. So the last step turns the skill on its own output: **draft the report, then attack the draft**. Some defects exist only once the prose exists — a seam headline announcing "zero end-to-end coverage" while the ledger row beneath it reads "covered by scenario X" is invisible until both are written down.

The `[hypothesis]` tag is not what saves you here. Tagging a claim unverified does not license shipping one whose *scope* or *precondition* was never queried, because scope and precondition are what rank the seam — and the ranking is the product. So each claim gets one query chosen by its shape: a universal ("every X does Y") is answered by enumerating X's producers; a blast radius is answered by querying the **other** side — the parent revision's format, the consumer graph — never by re-reading this one; an unreachability argument is answered by querying the producer of its precondition; a severity is answered at the sink plus a check that the mitigator really is absent. It is bounded — one query per claim, no new lenses, no new tripwires — and a pass that merely confirms is a success, not waste.

The corrections then land **in place**, not in an errata. F7 emits no document of its own: an overturned seam item is rewritten in its corrected words and its corrected position, a claim promoted from paraphrase to verified just changes its tag, a row graded too high just changes its value. What each item carries is one skippable line of provenance — what it used to say, and the query that killed it — and what the report carries on its **first** line is a single scalar: *N claims queried, X overturned, Y promoted, Z still unverified*. That ratio is your discount rate on everything that *survived*, so it has to reach you before the claims do; a ratio costs a line rather than a section. The pass also **reconciles the two in front of you** — counting its own provenance lines against its own overturn count — because in-place correction fails by absorbing a fix without a trace, and a run that printed "four overturned" above exactly three marked items is how that looks. The alternative is what a real run actually shipped — the seam three times over, original then errata then re-ordered, with the first pass spent on claims already known to be wrong. In that run the pass cost four minutes against a thirty-nine-minute analysis and rewrote the scope of the number-one seam item; every correction landed in the inference layer with the execution layer untouched, which is both what this method predicts and evidence that the green wall held.

## It's working if

- The bar-coverage ledger skeleton appears *before* any cross-read runs, with every clause at `TBD` — not assembled at the end.
- The report opens with metadata rather than claims: the tally line, and — when nobody handed over a definition of "correct" — the inferred bar with an explicit ask to confirm it.
- The green wall pairs each green with the red that licensed it, and takes no exceptions and no "uncalibrated" annex — a never-seen-red check is a *coverage fact*, not wall material, and shows up as a soft ledger row with a named residual in the seam. Expect a smaller wall than a flat pass list would give you.
- No seam item argues for a rank it does not hold, and no green-wall row cites a mutant killed against retyped code without saying so.
- Every ledger verdict is one of a fixed handful — `discharged` / `soft` / `partial` / `failed` / `TBD` — never a sentence, because a clause described in prose is a clause that quietly skips the forced decision at the end.
- Severity claims come with an executed reachability query behind them ("gates X" earned by a run consumer-graph probe), not read off the diff.
- The top seam item names an outcome you could actually observe, and any "this lands as a wrong number" claim traces to the sink that would store or return it — rather than stopping at the line that computed it.
- Discharged clauses whose keep-green gate was never probed, or that rest only on coarse-grained green, show up as soft in the ledger and surface a residual — rather than passing silently.
- Corrections from the final pass appear *at* the items they change, under a first-line tally of how many claims were overturned, promoted, or left unverified — not as a separate errata, and not as a second copy of the seam in a new order — and the tally is reconciled against those marks in front of you, not left for you to count.

## Where it fits

`falsify-change` is a **gate**, not a chain step: it sits at the `/to-build` → `/verification-overview` boundary, where `/to-build` produces an Execution Log (self-report) and `/verification-overview` consumes it — this re-derives confidence from execution in between and routes what's left. Its nearest reviewing neighbour is [code-review](https://aihero.dev/skills-code-review) (judges the code by reading; this judges the green by running); it hands tripwires off to [tdd](https://aihero.dev/skills-tdd), routes hard failures into [diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs), and sends architecture-scope direction concerns to [improve-codebase-architecture](https://aihero.dev/skills-improve-codebase-architecture). When you're unsure which skill or flow fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you.
