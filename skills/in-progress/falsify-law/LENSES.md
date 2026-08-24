# Lenses — where candidates come from

R3 spawns ≥ 2 independent readers, each given **only the diff** and one lens. The
signal is the **divergence** between them and against the commit message, never a
reader's own confidence. Adding a lens here can never change the law: a lens
*generates* a candidate, and [SKILL.md](SKILL.md)'s table decides what licenses
it. A candidate any lens fires on starts in the seam and leaves only when an
executed falsifier closes it.

**Fire on what the code does, not on what the commit says.** A "refactor" that
scans an unbounded set still trips scale; a "leak fix" that consolidates cleanup
still trips move-the-problem. Abstaining because "the commit isn't about that" is
how a real hazard was missed (FAILURES F12).

## Standing lenses

**Correctness** — what the changed logic computes, against the contract surface.

**Concurrency** — interleavings, lock order, what becomes visible between two
steps that used to be one.

**Security** — trust boundary, input provenance, privilege of the new surface.

**Blast radius** — who consumes the changed symbols. Note this lens *cannot*
conclude: it only proposes couplings, and L4 requires the executed query.

## Scale — apply from first principles

Fire when a touched path operates over an **unbounded-growing set**: scans
`[0,count)` where count grows, "loop over *every* X", allocate-per-N — regardless
of whether the commit is about resources. Ask two things.

- **(a) Bounded?** Does the resource — memory/RSS, transaction or batch bytes,
  lock- or xmin-hold, file descriptors — stay bounded as a function of N, or does
  the change merely **reduce a constant / shorten a duration**? (The "leak fixed
  but O(N) peak not" trap.)
- **(b) Complete?** Does the operation **page to completion**, or assume one pass
  or one batch covers the set? A cursor or list-batch boundary returns a
  *partial*; code that then acts on the partial and clears the rest loses rows
  silently.

Sharpest tell for either: **a sibling in the same file uses the bounded or paged
pattern and this path does not.** Route the answer to Direction.

## Move-the-problem — apply from first principles

Fire when the change alters a **lifecycle, ownership, or timing**: frees on
evict, resets per iteration, moves cleanup to an exit path, changes *when*
something is released, published, or invalidated. Ask whether it **relocates**
the failure or **escalates its severity** — stale-read → use-after-free, leak →
PANIC-on-exit, retry → double-apply. Or whether it changes the failure *unit*:
folding previously independent operations into one builder, transaction, or pass
trades partial progress and independent retry for **all-or-nothing** — a
fault-isolation regression, easy to miss because the happy path is unchanged.

Name the *old* failure mode and the *new* one, and whether an implicit invariant
just became load-bearing ("callers must release the pin before use" becoming
memory safety rather than mere correctness). **Prefer the escalation the change
does not guard** — an unhandled worse consequence for *existing* callers — over a
hazard the change introduces and already handles; the latter is often already
dead. Route to Direction.

## Derivable-invariant — Direction level, for bug fixes

Fire when the fix maintains correctness through an **auxiliary ledger, event
stream, cache, or mirror** of a property already **derivable from the primary
data** — a keep/dead list beside the data it describes, a counter shadowing a
length, an index hand-maintained at each mutation — or when correctness rests on
a **"remember to maintain this at every mutation site"** obligation.

The tell: ask **"who is responsible for remembering that X is still live?"** If
the answer is *every current write path, and every future one*, the obligation is
distributed and non-convergent, and the core invariant is **structurally
untestable — only enumerable, scenario by scenario**. That is exactly how such a
bug ships through a green suite (FAILURES F11).

**Machine grounding is defined by negation:** try to reduce the general invariant
to ONE property tripwire a mutant must violate. If it *resists* — per-scenario
repros exist but no single property does — that resistance **is** the signal.

The fix then has two forms, and naming both plus which one the change chose is
the directional judgment:

- a **patch** — extend the ledger, add the diff-and-dedup: pays the distributed
  obligation forward, invariant stays merely enumerable;
- a **first-principles redesign** — delete the ledger, derive the property from
  the primary data at one choke point, so the invariant collapses to a testable
  pure function (`refs(pack(t)) == pointers(t)`) and reclamation becomes a
  reachability query.

**When this lens fires it owes ONE EXECUTED anomaly scenario — not an argument, and not a harness.** The invariant is enumerable only, so
enumerate on the real system: `SAVEPOINT` + rollback-to, subtransaction abort,
transaction abort, DROP, TRUNCATE, and pairs of those. Two runs on one target
fired this lens identically and correctly; the one that executed the
savepoint/TRUNCATE scenario found silent row loss plus a permanent file leak
with COMMIT reporting success, and the one that built a 200,000-iteration
property harness over retyped code missed it (FAILURES F25). Same lens; the
next step was the whole difference.

Never let a locally-correct patch silently settle this. Pre-merge, with no
migration debt, is the cheapest moment to pay for the redesign — say so.
