---
name: falsify-change
description: Route a reviewer's scarce attention to the one place machines can't verify in a change — the "residual seam" — instead of asking them to read the diff. Shrinks everything checkable to a machine-backed "green wall" (repro-on-parent, property/fuzz, mutation, runtime assertions) explicitly marked do-not-read, and surfaces a seam list defined by NEGATION (what resisted falsification, was assumed unchecked, or is beyond tooling: concurrency, non-local coupling, severity, the ground-truth bar). Every LLM pointer is tagged hypothesis vs machine-verdict. Use when the user wants to trust or verify a commit / diff / PR without reading all the code, asks "is this change correct / safe to merge / where should I look", wants to know whether the tests actually test anything (hollow-test / mutation check), mentions "falsify", "residual seam", "is the green real", "where do I look", or as the post-`/to-build` "is the green real" gate before `/verification-overview`.
---

# Falsify Change

Reading a diff tells you where it *claims* to be correct and costs attention proportional to its size. This skill does the opposite: it **spends machine effort to buy your attention back** — reducing everything checkable to a machine-backed **green wall** you are told NOT to read, and delivering you to the one place that resisted the machines: the **residual seam**.

**The inversion — route attention by divergence, never by volume.** The deliverable is not a report to read; it is three outputs: a **Direction** read (top bookend — *is this the right change?*), a **seam** (bottom bookend — *is the green real?*), and a **green wall** (machine-backed, do-not-read). The seam is defined by *negation* — what resisted falsification, what was assumed without checking, what is structurally beyond tooling — **NOT by the LLM's guess at what's "important."** Salience is not criticality; the LLM is a hypothesis generator, not a judge. Every pointer it produces is tagged *hypothesis* vs *machine-verdict*.

Sits at the `/to-build` → `/verification-overview` boundary: those consume the Execution Log (self-report); this re-derives confidence from execution and routes what's left. Default target: a commit / diff / PR ref (`<ref>`).

## The three roles

- **Machine falsifies** — repro-on-parent, property/fuzz, mutation, coverage-on-diff, TSan, runtime assertions. Everything it closes joins the **green wall**.
- **LLM** bounds the surface, runs diverse independent cross-reads, generates candidates — but its *primary job is the negative signal*: what it could not verify, could not reduce to a tripwire, or assumed without checking.
- **Human** sits at two bookends — at the **top**, supplies the **ground-truth bar** (what "correct" means) and judges **Direction** (is this the right change / approach?); at the **bottom**, rules on the **seam** (is the green real?). Spends **zero** attention on the green wall.

**Summon the human when — and only when:**
1. a claim can't be made falsifiable (a fix won't go red on the parent; no tripwire fits);
2. two independent signals disagree and investigation can't resolve it;
3. a decision has no fact behind it — the ground-truth bar, a severity call, an unstated assumption.

## Classify every signal first

- **Unforgeable** — real execution the author can't fake. → green wall.
- **Self-report** — message, "I tested it", checklist, `Status`, *and a test you've only read*. → hypothesis; convert (F4) or it becomes a seam item.
- **Residual seam** — conceptual, beyond tooling. → route to the human (F6); never silently pass.

## Flow

**F1 — Fix the ground-truth bar** (first — a seam is only definable against it). The human states what real-world condition = "correct / fixed". **If AFK: infer it and make it seam item #1 — "I assumed the bar is X; confirm."** Everything downstream is measured against this bar.

**F2 — Bound + read the contract surface (NOT the implementation).** Commit message (direction claim); diffstat (blast radius; is there a test at all; files changed but unnamed in the message = red flag); tests-as-spec (what's asserted, what's *silent*); changed signatures (the contract); owning ADR. You MAY read bodies to *write a tripwire* — never to review for correctness.

**F3 — Diverse multiplicity cross-read.** Spawn ≥2 independent readers given **only the diff**, each a different lens (correctness / concurrency / security / blast-radius / **resource-scaling**). The **divergence between them** — and against the message — is the signal, not any one reader's self-assessment. Never silently accept a divergence; resolve by targeted investigation or route it. A divergence investigation finds *already handled* is a success.
  - **Resource-scaling lens (apply from first principles, NOT from the diff).** Fire it when the change touches a resource that grows with input (memory/RSS, transaction/batch size, lock- or xmin-hold, fds, …) **and** operates over an unbounded-growing set ("scan *all* tables", "loop over *every* X"). Ask: does this **bound the resource as a function of N**, or only **reduce a constant / shorten a duration**? What is the peak at the largest realistic input? Is a standard bounded pattern (paging / batching / chunk-under-a-limit) being skipped? This is the lens that catches "the leak/pin is fixed but the O(N) peak is not." Route the answer to Direction (F6).

**F4 — Falsify → grow the green wall.** For each checkable candidate, the matching tripwire, **generated and RUN** — tooling, templates, worked examples in [TRIPWIRES.md](TRIPWIRES.md): repro-on-parent (headline for bug fixes; **N/A for feature-adds** → the absent contract test is the headline); property/fuzz; mutation (a surviving mutant is investigated — *equivalent* vs *hollow*, decide which); load-bearing-fact guard + runtime assertion. Everything confirmed → green wall. Can't build/run (native deps, no headers)? **Say so**, deliver runnable artifacts + exact commands, never report a green you didn't see.

**F5 — Harvest the negative signal → the seam.** The seam = {resisted falsification} ∪ {assumed-without-checking} ∪ {beyond tooling: concurrency interleavings, non-local coupling, unstated load-bearing assumptions, severity} ∪ {unresolved F3 divergences} ∪ {the F1 bar, if AFK-inferred}. **This list — not an importance ranking — is what routes the human.**

**F6 — Route (the deliverable is an attention router serving both bookends, not a report).**
- **Lead with Direction (top bookend — is this the right change?).** In your OWN words from F2 + F3, ≤ 3 sentences: *what* the change does, *by what method/approach*, *what problem* it targets. Tag `[my read]` vs `[author claims]` and say whether they match. Then list any **approach-level directional question** the human must rule on — "a backstop vs fixing the root ordering?", "does this belong in this module?", "simplest way?", and — whenever the F3 resource-scaling lens fired — **"does this bound the resource as a function of input size, or only reduce a constant / shorten a duration? what's the peak at scale, and is paging / batching under a limit the real fix?"** — the top-bookend judgments the seam alone never surfaces. **This block must be *earned*** — derived from reading + cross-read, never a paraphrase of the commit message; if your "read" merely restates the message, you have not earned it and must dig until you can state it independently (or flag that you couldn't).
- **Then the Seam (bottom bookend — is the green real?).** Tag each item *[hypothesis]* vs *[machine-verdict]*; state severity as a **blast-radius fact** (touches a delete path / money / irreversible op / a distant module), never an LLM severity guess.
- **The green wall, marked "verified — do not read"** — its pasted execution proof available but out of the reading path.
- **Calibrate**: each tripwire was seen to fail once (red on parent, mutant killed). A green never seen fail is suspect → stays a seam item.
- **Hand off**: tripwires land via `/to-build` + `/tdd`; runtime assertions as a diff; **architecture-scope** direction concerns (beyond this change) to `/interrogate-design` / `/design-review`; other architectural smells to `/improve-codebase-architecture`.

## Hard rules

- **Verify sub-agent findings — never relay.** A cross-read's claim (especially a RISK or a severity grade) is a hypothesis: before repeating it, check the one load-bearing fact it rests on against the actual code. Across dry-runs, unverified sub-agent findings over-graded real risks and would have falsely condemned correct fixes. A confirmation — or an overturn — is a valid result.
- **Route by divergence, never by volume.** Attention goes to the seam; the green wall gets none.
- **The seam is defined by negation, not importance.** Point at what resisted the machine, not at what looks scary.
- **The routing is itself a hypothesis.** The seam list and its ordering are LLM self-report — tag them, don't over-trust them.
- **Severity is a blast-radius fact, not an LLM judgment.**
- **Trust nothing self-reported; no green without its pasted output; a surviving mutant is investigated, not ignored.**
- **Reading locates claims; only execution confers confidence.**
