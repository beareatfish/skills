---
name: falsify-law
disable-model-invocation: true
description: Experimental arm B of falsify-change — same rules, restructured as a licensing law over claim types plus a set of registers whose shape does the enforcing, with the incident narrative extracted to FAILURES.md and the candidate generators to LENSES.md. Invoke explicitly as `/falsify-law <ref>` when A/B-testing against `/falsify-change`; grade both with `scripts/falsify-compliance.py`. Not for ordinary use — `/falsify-change` is the shipped skill.
---

# Falsify — law form

Reading a diff tells you where it *claims* to be correct and costs attention proportional to its size. This spends machine effort to buy your attention back: everything checkable collapses into a **wall** you are told not to read, and you are delivered to what resisted the machines — the **seam**.

One axiom generates the whole thing:

> **Reading locates claims; only execution confers confidence.**

Everything below is that axiom made operational in two moves. **(1)** Every claim type has exactly one query that licenses it — the table. **(2)** A claim reaches the reader only through a **register**, and a register's *shape* refuses an unlicensed claim — the columns. Move 2 is not decoration: the same rule written as prose has been violated on the very next run, twice, while a mandatory column caught its own violations the first time it existed (→ [FAILURES.md](FAILURES.md) F10, F15, F16 vs F8, F19).

**Route attention by divergence, never by volume.** You are a hypothesis generator, not a judge; salience is not criticality. The deliverable is not a report to read top to bottom — it is a router.

## The licensing table

A claim with no license is not softened, hedged, or tagged into the report — it **changes register**. The last column is where it goes, and it is never "nowhere".

| # | claim type | the tell | license — must have RUN | register when licensed | when not |
|---|---|---|---|---|---|
| L1 | **correctness** | "this is right / safe / bounded / benign / can't happen" | a falsifier that *would go red if the claim were false*, run and seen green | wall | seam, `[hypothesis]` — reasoning never promotes it (→ F2, F3) |
| L2 | **calibration** | "this green means something" | the red it was **seen to fail on** — a test or assertion observed to fail (name which), or a repro seen red on the parent. A **differential, a negative control, or a parent-source read is not a red** (→ F23), and a red **names the artifact it was observed on** — one killed on a transcription licenses a claim about the transcription, says so in the row, and never outranks a weaker signal taken against the real system (→ F25) | wall, named in the red column | a *coverage fact* — ledger's lowest tier, keep-green zero, seam as *uncalibrated (never seen red)* (→ F10, F15) |
| L3 | **consequence** | "…therefore the sink shows Y" | executed **at the sink** (stored row, API answer, the number a human reads), or the whole guard chain to it written out | wall / seam as `[machine-verdict: consequence]` | keep the **mechanism** only, delete the consequence, merge the item into the one naming what actually surfaces (→ F6) |
| L4 | **severity** | "gates X / touches the delete path / takes the process down" | a reachability query over readers and callers, **plus** the mitigator's absence | the item's blast-radius line | `[hypothesis]`, and the coupling wording comes out (→ F5) |
| L5 | **scope over pre-existing state** | "every existing X", "after upgrade", "that gate was unreachable" | the **parent side**: `git show <ref>:<path>`, `merge-base --is-ancestor`. Naming the parent (`merge-base`, `diff base..HEAD`) is not reading it | ledger row / seam item | the quantifier comes out (→ F13, F20) |
| L6 | **coverage** | "the tests cover what correct means" | every bar clause mapped to a tripwire or a verified fact — the ledger, opened at R2, flipped by execution | ledger | `TBD` → forced human decision, never silent (→ F1, F19) |
| L7 | **durability** | "it will still be green next month" | the keep-green gate (CI target, generator, guard, assertion) itself probed **by execution** | ledger's `warranty` column | `soft` → a **named residual** in the seam: real now, not durable (→ F8, F9) |
| L8 | **relayed** | a reader's finding, the commit message, "I tested it", a `Status`, *a test you have only read* | re-derive the one load-bearing fact yourself | wherever it belongs once re-derived | seam, marked self-report. A confirmation is a valid result (→ F4) |
| L9 | **routing** | the seam's membership and order, Direction, every ledger verdict | R6 — one query per claim *shape*, on the drafted deliverable | corrected in place, with provenance | — the routing is the product; `[hypothesis]` is not a discharge (→ F14, F16, F18) |

Two independent halves live inside most pointers: *this code computes X* (**mechanism**, L1) and *therefore you would see Y* (**consequence**, L3). Reading the arithmetic settles the first and **nothing** about the second. Tag them apart; never let the first launder the second.

## The registers

Shape is the enforcement. Each register's mandatory columns are what make an unlicensed claim unrepresentable rather than merely discouraged.

- **Head** — before any claim. The R6 tally on the **first line**: *N claims queried, X overturned, Y promoted, Z still unverified*, and which layer they landed in. Then, if the bar was inferred rather than given, **the bar plus "I assumed correct = X; confirm this"**. Both are metadata, not claims: the tally is the reader's discount rate on everything that survived, so it has to arrive *before* what it discounts, and an inferred bar has no sink, so it cannot be ranked among seam items — filed there it loses (→ F17, F21).
- **Direction** — ≤ 3 sentences, your own words: *what* the change does, *by what method*, *what problem* it targets. Tag `[my read]` vs `[author claims]` and say whether they match. Then every approach-level call a lens raised. Earned by reading and cross-reading — if it restates the commit message you have not earned it, and must say so.
- **Seam** — *membership* is negation: what resisted a falsifier, what was assumed unchecked, what is beyond tooling, unresolved reader divergences, undischarged bar clauses. *Order* is observability-at-the-sink — a masked mechanism ranks **below** the item naming what surfaces, even when the masked one carries harder evidence (→ F7). **A rank claim inside an item is a confession — move the item instead** (→ F26): if the text says something "outranks" another item, the ordering is already wrong and the sentence is the diff. **One item is one decision**: merge only stages of a single failure path; never bundle unrelated findings under one number, and never file a `partial`/`failed` bar clause into a did-not-verify bucket — "unverified by me" and "verdict: does not hold" cannot share a heading (→ F18). Length is an output, not a target.
- **Ledger** — one row per bar clause. The verdict cell takes a **closed vocabulary — `discharged` | `soft` | `partial` | `failed` | `TBD` — and nothing else**; prose in that cell is how a clause escapes the forced decision (→ F19). `discharged` names its tripwire or verified fact. `partial` and `failed` name the seam item they route to, and per the rule above that item is their own. `warranty` carries two axes: **tier** (mutant-killed unit/property > integration or cluster-regress green > verified existing-code fact > point-in-time manual check) and **keep-green** (probed, or assumed alive). A green tripwire mapping to no clause is decoration — flag it, never count it.
- **Wall** — two columns, every row `green : the red that licensed it`. Exactly three row types, the third a refusal: **(a)** executed tripwire → names its red; **(b)** verified code fact (compile-enforced, static assert, exhaustive enumeration) → no red is possible, so it names its **enforcer**, and that enforcer is keep-green probed; **(c)** neither → **not a wall row** (L2's last column). No exceptions and no "uncalibrated" annex — an annex is the doorway every prior calibration failure used. **Analysis hygiene is not wall material**: restores, cluster cycles, re-confirming green attest to *your run*, not to the change — report them outside. Expect the wall to shrink.
- **do-not-read** applies to the wall, and only to the wall — and every row keeps its **pasted execution output** beside it, available and out of the reading path. No green without the output that shows it.

## The run

Produce claims, license them, place them. That is all the flow is.

- **R1 — fix the bar.** What real-world condition means "correct"? Intent level, a sentence or two; the enumerable clauses are not knowable yet. AFK → infer it and put it in the Head with a confirm-ask (→ F1).
- **R2 — read the contract surface, not the implementation.** Commit message (the direction claim); diffstat (blast radius; is there a test at all; files changed but unnamed in the message); tests-as-spec (what is asserted, what is **silent**); changed signatures; owning ADR. **And the parent side (L5)** — whenever the change touches compatibility, upgrade, or a stored/wire format (what did the *old* writer emit? which keys are absent, so which values are unknown after upgrade?), or moves a gate, registration, or hook (was the code behind it reachable at the parent, or dead?). Cheap, and this is the earliest it is possible; twice it has been left until the end and twice it produced the run's sharpest correction (→ F20). Bodies may be read to *write a tripwire*, never to review for correctness.
  - **Gate:** decompose the bar into concrete clauses and **emit the ledger skeleton as visible output — every verdict and warranty `TBD` — before spawning any reader.** Printing it here rather than assembling a table at the end is the forcing function: a `TBD` still standing at R4's end is not-addressed *by construction*, impossible to reverse-engineer away (→ F1).
- **R3 — diverse cross-read.** ≥ 2 independent readers, diff only, each a different lens ([LENSES.md](LENSES.md)). The **divergence** between them, and against the message, is the signal — never any one reader's self-assessment, and never relayed (L8). Resolve each divergence or route it.
- **R4 — falsify.** For every checkable candidate, the matching tripwire, generated and **run** ([TRIPWIRES.md](TRIPWIRES.md)). Flip the ledger clause each one discharges. Two floors: **capability probe first** — try the host build, then a pure-logic harness for the changed logic, then look for a sanctioned isolated runtime (devel container, scratch cluster with test tenants) and confirm it is non-destructive; report the *observed* failure, never "un-runnable" from priors (→ F22). And **mutation-on-diff** — mutate every changed line; a surviving mutant is a candidate reading cannot miss, and it mechanizes "discharged" into *a mutant died* rather than *a test ran green nearby*. It is diff-relative, so it is a floor, not L6.
- **R5 — place.** Everything licensed goes to its register; everything else takes the last column. Nothing is dropped and nothing is softened in place.
- **R6 — falsify the routing (L9).** Draft R5's output, then attack the draft — some defects exist only in the prose. One query per claim shape: *universal quantifier* → enumerate the producers; *scope* → the parent side; *unreachability* → the producer of its precondition; *severity* → the sink plus an absent mitigator; *discharge* → was it ever seen red; *internal consistency* → each seam headline against the ledger row it rests on. Corrections land **in place** — one skippable `↳` line naming what the item used to say and the query that killed it — never as an errata and never as a second copy of the seam in a new order (→ F14). **Then reconcile and print it: count the `↳` lines against the overturns that *reached the draft*, and state the split** — an overturn that killed a claim before it entered the draft has nothing to mark, so equality against the raw count would hide it or invent a marker (→ F24). If they still disagree, a correction was silently absorbed — go find it. Never leave that count to the reader (→ F16). Bounded: one query per claim, no new lenses, no new tripwires. A pass that only confirms is a success.
- **Hand off**: tripwires via `/to-build` + `/tdd`; runtime assertions as a diff; architecture-scope direction concerns to `/interrogate-design` / `/design-review`.

## Summoning the human

Only three reasons: a claim cannot be made falsifiable; two independent signals disagree and investigation cannot resolve it; a decision has no fact behind it — the bar, a severity call, an unstated assumption. The human rules on Direction at the top and the seam at the bottom, and spends **zero** attention on the wall.

## Why any of these rows exist

[FAILURES.md](FAILURES.md) — one entry per observed failure, append-only, keyed `F#n` from the rows above. **Do not read it** unless a row looks arbitrary or you are about to argue your way around one; then read exactly the entry it cites. It is this skill's own wall: the evidence is available and out of the reading path.
