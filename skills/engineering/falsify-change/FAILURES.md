# Failure ledger

One entry per observed failure that shaped a rule in [SKILL.md](SKILL.md).
**Append-only** — entries are never edited or renumbered, because the rules cite
them by number. Each records what
happened, what it cost, and the law row or register it justifies.

This file is out of the reading path on purpose — it is this skill's own green
wall. Read a single entry when a rule looks arbitrary, or when you catch
yourself about to argue around one. Reading it end to end is the thing the wall
exists to spare you.

Entries F1–F12 and F22 are **settled**: their rule has held across several runs,
so SKILL.md keeps only a one-clause reason and points here. F13 onward are still
hot and stay narrated inline, because a rule nobody has yet seen hold is a rule
people argue around.

---

**F1 — the survivorship trap.** An early version demanded the bar's *enumerable
clauses* at R1, before any diff had been read. Impossible to satisfy honestly,
so the model deferred it to the end and reverse-engineered the bar from whichever
tests happened to fire — a bar shaped by its own survivors. Fix: R1 fixes intent
only; the clause skeleton is emitted at R2, where the contract surface has just
made the clauses concrete and before any reader can bias them. *Justifies:* the bar-coverage ledger,
R1, R2's gate.

**F2 — a paging hazard reasoned to green.** A lens fired on a path that acted on
a partial batch and then cleared the rest. The write-up argued it "provably
covers the range" and shipped it green. It was a real leak. *Justifies:* F4 + the closure hard rule —
nothing but an executed falsifier closes a fired hypothesis.

**F3 — a consolidation hazard reasoned to green.** Same shape: previously
independent operations folded into one builder, so one sub-step's error dropped
the rest. Argued benign because the happy path was unchanged. *Justifies:* F4 + the closure hard rule.

**F4 — relayed reader findings.** Across dry-runs, sub-agent findings that were
repeated unverified over-graded real risks and would have falsely condemned
correct fixes. *Justifies:* the verify-sub-agent-findings hard rule — and, at F8, why a fresh reader's
disposition tokens are *reconciled* rather than relayed: the errors ran in **both**
directions, so a grader's overturn is no safer to repeat unverified than its agreement.

**F5 — a blast radius with no readers.** Shipped `[machine-verdict]`: the symbol
"gates archive/recovery". A one-line consumer grep the next turn found the symbol
had **zero** readers. *Justifies:* the blast-radius hard rule — severity is an executed reachability
result, not a coupling read off the diff — and F8's requirement that the grading
reader **re-run** each deciding query instead of inheriting this run's: the defect was
in the fact layer, exactly where a grader told to trust the queries is blind.

**F6 — a mechanism laundering its consequence.** `FILE_COUNT_IS_VALID(0)` was
read correctly (mechanism, verdict-grade) and shipped as "lands as a
plausible-looking known value" (consequence). But the same entry had already
forced the byte total to unknown two branches earlier, and the sink drops the
whole report when *either* total is unknown — so that consequence could never
occur. What actually surfaced was a frozen stale value, ranked lower and
untagged. *Justifies:* the mechanism-vs-consequence hard rule.

**F7 — the order inverted.** That same run put the verdict-grade masked mechanism
at #3 and the outcome it actually produces at #4, so the first thing the human
read was the thing that cannot happen. *Justifies:* F5 — order by
observability at the sink, not by evidence tier or salience.

**F8 — a discharge whose gate was broken.** A single-source clause was discharged
by "regeneration produces zero diff". The `make` target that enforces
regeneration was itself broken: green now, silently un-held on the next
hand-edit. *Justifies:* the ledger's `warranty` column, the `warranty` keep-green axis.

**F9 — a discharge two granularities too coarse.** A derive/scan clause over
~3,900 lines was discharged by cluster-regress green with **zero** unit tests.
Real, but a unit-granularity regression stays invisible until integration
breaks. *Justifies:* the ledger's `warranty` column, the `warranty` tier axis.

**F10 — an uncalibrated guard waved onto the wall.** A tripwire only ever seen
green was placed on the wall beside its calibrated siblings — a green that proves
nothing, presented as though it did. *Justifies:* F6's green-wall admission, F6's green wall.

**F11 — an invariant that only enumerates.** A confirmed bug's core invariant
("never drop a live X") resisted reduction to any single property tripwire; it
could only be enumerated scenario by scenario, because correctness rested on
every write path remembering to maintain a side ledger. The un-enumerated case
was the one that bit: a carry-forward tuple's still-live toast reference
reclaimed, with 8/8 tests green. *Justifies:* F3's derivable-invariant lens, and
the patch-vs-redesign call it routes to Direction.

**F12 — a lens that abstained.** A scale/paging hazard in a path touched by a
"refactor" was missed because the lens declined to fire — "the commit isn't about
resources". *Justifies:* gate lenses on what the code does, not what the message
says.

**F13 — a blast radius that never asked the parent.** Top seam item claimed the
unknown-value state would apply to "every existing relation in the cluster". The
parent revision's serializer had never written those keys at all, so the true set
was only already-split relations and external-toast metas — far narrower, and far
more severe, since what remained was precisely the largest tables. One
`git show <parent>:<file>` refuted it. *Justifies:* F2's parent-side read.

**F14 — the seam shipped three times.** Original list, then an errata section,
then a "revised seam ordering" as a second list. The reader passed over the same
items three times and the *first* pass was over claims already known to be wrong.
*Justifies:* F7 — corrections land in place; the pre-R6 draft is scaffolding, not
a deliverable.

**F15 — reachability-forcing mistaken for calibration.** A client paging loop was
driven by turning `PAGE 1000 → 1`, and the resulting green went on the wall. But
fault injection makes a correct implementation *wrong* and demands an assertion
flip; reachability-forcing only makes an unexercised path *execute*. The loop was
shown to run today; nothing in the repo would go red if someone broke it
tomorrow. Both are "edit a constant and re-run", which is why they get conflated.
*Justifies:* F6's green-wall admission — a coverage fact is not wall material.

**F16 — a correction silently absorbed.** The tally printed "4 overturned" above
exactly **three** provenance lines. The fourth — a "single funnel" claim the run's
own query had shown has a second producer bypassing the hook — had been folded
into Direction with no trace. This is the decay mode in-place correction
introduces, and it was caught only by counting after the fact. *Justifies:* F7's
printed reconciliation.

**F17 — the discount rate arrived last.** The same run put its tally on the final
line of the report, after every claim it was supposed to discount.
*Justifies:* F6's deliverable head.

**F18 — a verdict filed as an absence.** A bar clause the run had itself judged
"does not strictly hold" — the supposedly-unchanged backend had in fact changed
its batching and its empty-path handling — was filed inside an item titled
"things I did not reproduce (author's claims)": the one finding in the whole seam
about the backend nobody was meant to be touching. Another item in the same run
stacked three unrelated read-only observations under a single number.
*Justifies:* F5 — one item is one decision.

**F19 — a prose verdict cell.** A regression-suite clause was described in a
sentence instead of a verdict token, so it was neither `discharged` nor `TBD` and
skipped the forced not-addressed decision entirely. A second row in the same
ledger did the same thing and went unnoticed by hand review; a mechanical check
found it. *Justifies:* the ledger's closed vocabulary.

**F20 — the parent side asked too late, twice.** Both recorded runs left it to
the end, and both times it produced the run's sharpest single correction: once
refuting the top item outright (F13), once *being* the top finding — a hook whose
only registration sat behind `!IsCatalogFDB()`, so an entire subtree was dead
code the change brought to life. Reading the new revision harder produces
neither. *Justifies:* F2's parent-side read as an R2 obligation rather than an R6 accident.

**F21 — the bar's confirm-ask lost its slot.** Filed as a seam item, it ranked
**last** (#7 of 7) in one run and was **dropped entirely** in the next, which
still stated the bar correctly at R1. The seam is ordered by observability at the
sink and an inferred bar has no sink, so it competes on a scale it cannot be
measured on. *Justifies:* F6's deliverable head.

**F22 — un-runnable declared from priors.** "Can't run here" was written without
trying the host build, without lifting the changed pure logic into a harness, and
without looking for the devel container that was running the whole time. A
missing header is a native-dependency signal, not a verdict. *Justifies:* F4's
capability probe.

**F23 — the red column filled with contrasts.** Three separate analyses of one
target, across both arms of an A/B, filled 3 of 4, 3 of 4 and 1 of 2 red cells
with differentials and negative controls: "the same probe returns 0 on the
rollback arm", "db-wide VACUUM FULL still leaves -1", "base raises no such
ERROR", "adding the mapping makes CREATE succeed". Each establishes that an
observation is **specific**; none establishes that anything goes red when the
code breaks. A fourth row was a parent-source read that said so itself ("read,
not executed"). On a different target, where mutation was cheap, the same skill
produced 5 of 5 killed mutants — so the substitution tracks how expensive
mutation is on the target, not how careful the analyst is. F15 generalised.
*Justifies:* F6's green-wall admission — only an observed failure licenses a wall row.

**F24 — the reconciliation rule was too strict, and a run corrected it.**
"X overturned ⇒ exactly X items carry a provenance line" is wrong for an
overturn that killed a claim *before* it reached the draft: there is nothing in
the draft to mark, so the rule would force either a hidden discrepancy or an
invented marker. A run reported "14 queried, 6 overturned" above three `↳`
marks and stated the split explicitly — handling it better than the rule did.
*Justifies:* F7 — reconcile against overturns that reached the draft, and state
the split.

**F25 — the lens fired and the next step decided everything.** Two runs of this
skill on one target both fired the derivable-invariant lens, both correctly: one
counted seven accounting sites and said the invariant was enumerable only; the
other even named the sibling that derives the same property from primary data.
Then they diverged. The first converted the lens into an **executed anomaly
scenario** — `BEGIN; INSERT; SAVEPOINT s; TRUNCATE; ROLLBACK TO s; COMMIT` with
three control arms — and found silent row loss plus a permanently leaked file,
with COMMIT reporting success and not one log line. The second converted it into
a 200,000-iteration property harness over an algorithm it had **retyped**, and
missed the bug entirely. Worse, the second run's wall looked far stronger: three
killed mutants with the flipped assertions named — against the transcription,
backing the least load-bearing clause in its own ledger — while the run that
found the data loss had a wall of differentials, because on a real cluster
mutation is expensive. Wall admission rewards mutability, and mutability is
highest exactly where the code is synthetic.
*Justifies:* F6's green-wall admission (a red names its artifact; a transcription red is not a red on
the change) and F3's derivable-invariant lens and its executed-scenario obligation — and F8's
gate rule: an evidence tag may gate *whether* a disposition is writable, never scale *which*
one, or grading inverts on precisely the targets where mutation is expensive and real.

**F26 — a rank claim instead of a rank.** A run wrote, inside seam item #3,
"cloud is the mainline table type and iceberg is fdb-only, so this outranks the
half that got fixed" — and left it at #3, below a hollow-test finding and a
release-process finding. It knew the order was wrong, said so, and shipped it.
The sentence is exactly the distance between where the item was and where it
belonged. *Justifies:* F5 — ordering is the product; move the
item, do not narrate it.
