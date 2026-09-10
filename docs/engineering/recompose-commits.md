Quickstart:

```bash
npx skills add mattpocock/skills --skill=recompose-commits
```

```bash
npx skills update recompose-commits
```

[Source](https://github.com/mattpocock/skills/tree/main/skills/engineering/recompose-commits)

## What it does

Takes the pile of commits one task produced — the wip, the typo fix, the third attempt at the same function — and turns it into a handful of commits a reviewer can read in order. It does not reorder or squash the old commits. It throws the history away and re-cuts the **net diff** from scratch, so a commit that only existed to fix an earlier commit stops existing rather than being tidied up.

That is only safe because of one gate it never skips: after carving, the resulting tree must be byte-identical to the original branch tip. Content is conserved; only the cut changed — and that gate, not a test run, is the verification. A byte-identical tree has byte-identical test results, so the suite has nothing to add and landing never waits on it. Anything you deliberately drop has to be signed off item by item, and shown to you again as a diff before it lands.

## When to reach for it

- **Invocation mode.** You invoke this by typing `/recompose-commits` — the agent won't reach for it on its own. Rewriting history is yours to trigger.
- **Trigger boundary.** Reach for it when a branch is finished and the history is a record of how you got there rather than what you arrived at — before you open the PR, or before you ask anyone to read it. For judging whether the change is *correct* rather than whether it's *readable*, use [falsify-change](https://aihero.dev/skills-falsify-change); for reviewing it against standards and spec, [code-review](https://aihero.dev/skills-code-review).

## Prerequisites

A clean worktree and a branch that has not been published — if another branch or remote contains the tip, the skill refuses to rewrite and tells you to merge instead. It tags `pre-recompose-<stamp>` before touching anything and never force-pushes without asking in that turn.

## Chapters, not atoms

The work you hand it is normally **atomic** — one task, which means the commits it produces aren't independently shippable either. So it doesn't pretend to make atoms. It makes **chapters**: one change, cut into a reading order.

That reframe pays for itself three ways. Bisect value inside the set is near zero, so the expensive "every commit passes the full suite" bar drops to compile-green per chapter by default. The "why" belongs to the whole change, so it's written once in a cover note and each chapter title only says what its chapter does. And the split test becomes *can this be read alone* rather than *can this ship alone* — a weaker bar, which licenses pulling a rename out of a behaviour change even though the intermediate state is a half-finished thought.

## Extractability is executed, not asserted (and opt-in)

Work that claims to be atomic usually isn't quite. A pure refactor, a drive-by fix, a lint pass — one of them can often stand alone.

This is an opt-in extra claim rather than part of the verification, because it asks about a tree that never existed on your branch. When you do ask, the skill doesn't guess. It applies the candidate group to the base on a throwaway branch and runs the build and the suite. Pass means the group was never part of the atom: lift it into its own PR, merged first, and your reviewer's queue shrinks by a whole group that needs no judgement about the main change. Fail means it's a chapter, and the failure output is free documentation of what it depends on. A group nobody ran stays marked `untested` — the model is not allowed to write `yes` without the run behind it.

## It's working if

- `git range-diff` at the end shows old fixup commits as dropped lines (`2: a77f528 < -: -------`) — visibly ceasing to exist, not asserted to be gone.
- The churn ledger gives you a number: lines the old history made a reviewer read, versus lines that actually changed.
- Exactly one chapter is flagged as the one to actually read.
- No commit is named `misc`. A leftover after carving is attributed to the chapter it belongs to, never absorbed into a catch-all.

## Where it fits

A **reach-for-it-anytime standalone** that lives at the close-out of the main flow: after [implement](https://aihero.dev/skills-implement) has built the work and before anyone reviews it. Its neighbours are the two review skills, because it makes their job cheaper by handing them a series instead of a pile — [falsify-change](https://aihero.dev/skills-falsify-change), which you then point at the single `behavior` chapter, and [code-review](https://aihero.dev/skills-code-review), which reviews the diff since a fixed point. For the map over the whole set, see [ask-matt](https://aihero.dev/skills-ask-matt).
