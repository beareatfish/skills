---
name: recompose-commits
description: Rewrite one task's messy commit history into a few review-ordered chapters — squash the intermediate history, re-cut the net diff, and prove the resulting tree is byte-identical.
disable-model-invocation: true
---

# Recompose Commits

A branch's commit history is a record of **how you got there**. A reviewer needs a record of **what you arrived at**. These are different documents, and the first one actively damages the second: a commit that fixes an earlier commit's bug forces the reviewer to hold a wrong version in their head, then patch it — twice the context for none of the information.

So this skill does not reorder, squash or drop the old commits. **It throws the history away and re-cuts the net diff from scratch.** The old commits survive only as *clues* about grouping, and as a backup tag you never delete.

Two consequences worth naming up front:

- Intermediate mistakes disappear **by construction**, not by being spotted. There is no "did we get all the debug logging out" question, because the material is the final tree, not the journey to it.
- Nothing is being *fixed up*, so there are no rebase conflicts. A later commit that rewrote the same three lines contributes exactly one version of those lines: the last one.

The environment cannot run `git rebase -i` (interactive flags are blocked), and this skill never needs it. Every step is a replayable non-interactive command — see [CARVING.md](./CARVING.md).

Invoked as `/recompose-commits [<base>..<tip>]`. With no argument the range is `git merge-base main HEAD`..`HEAD`. With one, the given endpoints win — and when `<tip>` is behind the branch tip, the commits above it are replayed at R6 rather than silently dropped.

## Chapters, not atoms

The input is normally **one task's worth of work — an atomic whole**. That means the chapters this skill produces are *not* independently shippable units, and three things follow:

- **Bisect value is near zero within the set.** You will never revert chapter 3 alone. So "every commit must pass the full suite" buys much less than it costs; the default bar is compile-green per chapter, full suite at the tip. (Landing mode can raise it — see below.)
- **A chapter title cannot carry the "why".** The why belongs to the whole change, so it is written **once** in a cover note, and each chapter title says only what that chapter does inside the whole.
- **The split criterion is "can this be read alone", not "can this ship alone".** That is a weaker requirement, and it licenses splits an atomic-commit rule would forbid — pulling a rename out of a behaviour change even though the intermediate state is a half-finished thought.

The atomicity is usually only *approximate*, though, and the exception is worth money: see G2.

## The gate that verifies the result — and the claims it does not cover

**G1 — tree identity — is the whole verification of the recomposition.** After the last chapter, `git diff --exit-code <orig-tip> HEAD` must be empty. This is what makes a history rewrite an auditable mechanical operation instead of an act of courage: content is conserved, only the cut changed.

When the user has approved dropping something, G1 loosens to: the diff must be **exactly the approved discard patch, and nothing else**. Compare it mechanically *and* show the human the actual dropped diff again at R6 — a discard approved from a description at R3 is not the same thing as a discard approved from the diff.

Running the test suite adds **nothing** to this. A byte-identical tree has byte-identical test results, so a green suite at the tip re-establishes a fact G1 already proved and a red one indicts the original branch, not the carve. **Never present a test run as verification of the recomposition, and never make landing wait on one.** With no discards and a plan-matched carve, the skill completes without a single project build or test command.

What G1 does **not** cover, because neither is a claim about the final tree:

- **Whether the cut is any good** — a hunk filed under the wrong chapter is invisible to G1. The mechanical half is the per-chapter `git diff --cached --name-status` match against the plan; the rest is the human's judgement at R3, which is what the plan checkpoint exists for.
- **Whether a chapter boundary is even legal** — G3 below covers the mechanical half of that, and unlike the extractability claim it is not optional.
- **Whether a group could have shipped alone** — an *optional extra claim*, not a verification step; if the user does not ask, it does not run.

**G3 — no chapter may claim a split the language forbids.** A chapter that does not build is not a bisect-hygiene problem to defer until landing mode says so; it is a **wrong cut** — the boundary asserts two things are separable when the compiler says they are not. This gate therefore runs regardless of landing mode.

Its build-free form catches the common case in one grep and is mandatory: **a declaration whose signature changes in chapter *i* must have every one of its call sites in chapter *i*.** Observed on a real carve — a chapter changed `pg_iceberg_update_metadata` from two parameters to three in the header while its only call site, in a file assigned to the *next* chapter, still passed two. `git grep -n '<symbol>(' <chapter-sha>` against each chapter settles it with no compiler. The same shape applies to a renamed symbol, a removed macro, a moved `static`, and to any language where a call site and its declaration must agree.

Compiling each chapter is the strictly stronger form, and is worth its cost whenever chapters land on `main` — there, future `git bisect` walks them too.

**Extra claim — extractability, opt-in, falsified by execution and never asserted.** For a group that *might* stand alone, apply only that group to the base, then build and run the suite.

- It passes → the group is **not** part of the atom. Lift it into its own PR, merged first. This is the single cheapest win available: the reviewer's queue shrinks by a whole group *and* that group needs no judgement about the main change.
- It fails → it is a chapter. The failure output is also free documentation of what it depends on; put that in the cover note.

On a large compiled codebase a full build plus suite can be hours, and the honest outcome is then `untested` — **not** `yes` inferred from a static argument. Cheaper tiers, in descending strength: compile only the affected translation units; run only the test file the group adds; failing both, record the static evidence (the group touches no product code; it references no symbol the range introduces; its expected output was authored before any product change and never revised) and leave the label `untested`, saying which run would settle it. The LLM may never write `extractable: yes` without the run behind it. Unrun groups stay `untested`. Only run this on the plausible candidates (`refactor-pure`, `infra-additive`, `test-infra`) — running it on all M groups reintroduces the cost the chapter framing just removed.

## Classification

Every path (and, where a path genuinely mixes categories, every hunk) in the net diff gets exactly one label. Prefer mechanical tells; where the tell is absent and the label is a judgement, mark it `(assumption)` and show it in the plan rather than quietly deciding.

| label | mechanical tell | reviewer's instruction |
|---|---|---|
| `format-generated` | lockfiles, codegen output, a formatter run — diff is whitespace or wholly regenerated | skip entirely |
| `refactor-pure` | `--find-renames` matches; identical bodies at a new path; call-site edits that only track a rename | skim; tooling verified the shape |
| `test-infra` | only harness, fixtures, helpers — no assertion about the new behaviour | skim |
| `infra-additive` | new symbols with no caller anywhere in the final tree | read the interface, not the body |
| `behavior` | anything that changes what the program does, plus the tests asserting it | **this is the chapter to actually read** |
| `wiring` | call sites, migrations, config or flag flips that activate the behaviour | check the flip is complete, not the logic |
| `docs` | prose only | skip |
| `discard` | debug leftovers, an implementation the branch later abandoned, stray logging | never lands; needs sign-off |

Chapters come out in that order, with one override: **dependency order dominates the ladder; the ladder only breaks ties.** If the `behavior` chapter's tests need the new fixtures, `test-infra` moves ahead of it regardless of where the table puts it.

Tests for new behaviour ship **inside** the `behavior` chapter, not as a trailing test chapter — the test is the spec the reviewer reads the implementation against, and separating them throws away the strongest signal on the page while also making one of the two chapters red. A separate test chapter is right only for `test-infra`, test-only refactors, and pre-existing test debt paid off in passing. If the user asks for all tests split out anyway, do it, but say once which of the two costs above they are choosing to pay.

## Flow

**R0 — safety net and landing mode.** A dirty worktree is only disqualifying if the dirty paths intersect the net diff — check, don't assume. Everything else carves in a **linked worktree** (`git worktree add --detach`), so a shared checkout with a live build tree and unrelated local edits is never touched. Establish `BASE` and `ORIG` from the argument, or default to `git merge-base main HEAD` and the current tip. Tag `ORIG` as `pre-recompose-<stamp>` and tell the user the tag name — that tag is the undo button and is never deleted by this skill. Check whether the branch is pushed and whether anything downstream is built on it; if another branch contains `ORIG`, stop and recommend a merge instead of a rewrite.

Then ask the one question that sets the bar for everything after it:

| | squash-merge landing | chapters land on `main` (default) |
|---|---|---|
| where the chapters live | only on the PR, for reading | permanently in `main`'s history |
| green bar per chapter | tip only | compile-green each, suite-green on `behavior` and the tip |
| a red test-first chapter | harmless — it never lands | forbidden; it poisons future `git bisect` |
| chapter titles | disposable | permanent, so they carry their weight |

**R1 — build the material.** Compute the net diff's `--name-status --find-renames` (so deletions and renames are handled, not just modifications) and its diffstat. Then produce the **churn ledger**: lines touched anywhere in `BASE..ORIG` versus lines present in the net diff. The gap is the noise the old history was making the reviewer read. Report it as a number — it is the evidence for squashing, not a preference. Also harvest the grouping clues: paths touched by ≥ 2 commits, and commit subjects matching `fix|wip|oops|typo|revert|tmp|debug|address`.

**R2 — classify.** Label every path per the table. Split by hunk only where a single file genuinely mixes labels. Each candidate group carries `extractable: untested` until G2 runs.

**R3 — plan, then stop.** Write the plan where the user can read it: one entry per chapter (title, paths/hunks, why it is its own chapter, how it will be verified), the cover-note draft, the G2 results for candidate groups, and the discard list. **Do not touch git history until the user approves.** The discard list is signed off item by item, not as a block.

**R4 — carve.** Add a **linked worktree** at `BASE` and create `recompose/<slug>` inside it, then commit the chapters in order. Never switch branches in the user's checkout: on a real lane that thrashes an incremental build tree (thousands of `.o` files) and blocks on unrelated local edits, for no benefit. Refuse to create an empty chapter. For a file touched by several chapters, carve the earlier chapters as patches and let the **last** chapter that touches it restore the final version wholesale — that guarantees convergence without patch-offset fiddling.

**R5 — gates.** G1 plus the per-chapter name-status match — that pair is the verification, and it needs no build. Then G3's grep, always. Then, *only if* chapters land on `main`, compile each chapter. If G1 fails, the remainder is a **carving miss**: attribute it to the chapter it belongs to. Never open a `misc` chapter to absorb it — that chapter is exactly the thing this skill exists to delete.

**R6 — deliver.** Show `git range-diff BASE..ORIG BASE..HEAD` so the old→new mapping is visible rather than asserted, the churn number, the per-chapter one-line rationale, the re-shown discard diff for final sign-off, and the routing line: *which single chapter needs real reading*. Moving the original branch ref is the user's call; `--force-with-lease` never runs without explicit approval in that turn. If commits sit **above** the range (a local WIP tip), replay them onto the last chapter first and **re-run G1 against the old branch tip, not against ORIG** — and back up that tip as its own tag, or the move strands it in the reflog. Move the ref with `reset --mixed` in whichever checkout holds the branch: `branch -f` refuses, and `reset --hard` would destroy unrelated local edits.

## Refuse

- `ORIG` is reachable from `main`, or another branch contains it → the history is published; recommend a follow-up commit or a merge, not a rewrite.
- Dirty worktree → commit or stash first; carving needs a clean slate to be verifiable.
- The user wants both "all tests in their own chapter" and "every chapter suite-green" while landing chapters on `main` → these cannot both hold; make them pick.

## Failure modes

- **One function both refactored and behaviourally changed.** Hunks can't split it either. Do not force it: put it in `behavior`, and say in the message that the rename rode along.
- **Large formatter run tangled through real changes.** `format-generated` must be its own chapter even if that means carving hunks in many files; otherwise it drowns the `behavior` diff.
- **A back-and-forth revert.** The churn ledger shows net-zero, but "tried A, backed out, ended up at A" carries real information. Surface it before squashing rather than after.
- **Every group comes back `extractable: no`.** Then the work really is atomic, and chapters bought reading order only — no independent delivery. Say so plainly instead of presenting "split into 5 commits" as the win.
- **A fix that a later commit relocated.** Observed on a real branch: the guard was added to one file, then the next commit moved that whole region into another file, so at the final tree the fix exists only inside the moved code. No cut separates the fix from the move — put them in one chapter and say so in the message, rather than hunk-carving a fix that no longer exists where it was written.
- **An expand/consume pair split across two chapters.** Observed: one chapter widened a function's signature and returned a new failure signal, the next chapter updated the call site to act on it — and the first chapter's own message said so ("the next chapter is what acting on it looks like"). That is the tell. In C the split is simply illegal, and even where a language tolerates it, the first chapter exhibits a failure mode the second removes — the intermediate error this skill exists to delete. Merge the pair.
- **Approved discards drift.** A discard list approved at R3 and re-derived at R5 can differ. G1's loosened form compares mechanically; R6 shows the human the diff anyway.
