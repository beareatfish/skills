<p>
  <a href="https://www.aihero.dev/s/skills-newsletter">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://res.cloudinary.com/total-typescript/image/upload/v1777382277/skills-repo-dark_2x.png">
      <source media="(prefers-color-scheme: light)" srcset="https://res.cloudinary.com/total-typescript/image/upload/v1777382277/skill-repo-light_2x.png">
      <img alt="Skills" src="https://res.cloudinary.com/total-typescript/image/upload/v1777382277/skill-repo-light_2x.png" width="369">
    </picture>
  </a>
</p>

# Skills For Real Engineers

[![skills.sh](https://skills.sh/b/mattpocock/skills)](https://skills.sh/mattpocock/skills)

My agent skills that I use every day to do real engineering - not vibe coding.

Developing real applications is hard. Approaches like GSD, BMAD, and Spec-Kit try to help by owning the process. But while doing so, they take away your control and make bugs in the process hard to resolve.

These skills are designed to be small, easy to adapt, and composable. They work with any model. They're based on decades of engineering experience. Hack around with them. Make them your own. Enjoy.

If you want to keep up with changes to these skills, and any new ones I create, you can join ~60,000 other devs on my newsletter:

[Sign Up To The Newsletter](https://www.aihero.dev/s/skills-newsletter)

## Quickstart (30-second setup)

1. Run the skills.sh installer:

```bash
npx skills@latest add mattpocock/skills
```

2. Pick the skills you want, and which coding agents you want to install them on. **Make sure you select `/setup-matt-pocock-skills`**.

3. Run `/setup-matt-pocock-skills` in your agent. It will:
   - Ask you which issue tracker you want to use (GitHub, Linear, or local files)
   - Ask you what labels you apply to ticks when you triage them (`/triage` uses labels)
   - Ask you where you want to save any docs we create

4. Bam - you're ready to go.

## Why These Skills Exist

I built these skills as a way to fix common failure modes I see with Claude Code, Codex, and other coding agents.

### #1: The Agent Didn't Do What I Want

> "No-one knows exactly what they want"
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**. The most common failure mode in software development is misalignment. You think the dev knows what you want. Then you see what they've built - and you realize it didn't understand you at all.

This is just the same in the AI age. There is a communication gap between you and the agent. The fix for this is a **grilling session** - getting the agent to ask you detailed questions about what you're building.

**The Fix** is to use:

- [`/grill-me`](./skills/productivity/grill-me/SKILL.md) - for non-code uses
- [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md) - same as [`/grill-me`](./skills/productivity/grill-me/SKILL.md), but adds more goodies (see below)

These are my most popular skills. They help you align with the agent before you get started, and think deeply about the change you're making. Use them _every_ time you want to make a change.

### #2: The Agent Is Way Too Verbose

> With a ubiquitous language, conversations among developers and expressions of the code are all derived from the same domain model.
>
> Eric Evans, [Domain-Driven-Design](https://www.amazon.co.uk/Domain-Driven-Design-Tackling-Complexity-Software/dp/0321125215)

**The Problem**: At the start of a project, devs and the people they're building the software for (the domain experts) are usually speaking different languages.

I felt the same tension with my agents. Agents are usually dropped into a project and asked to figure out the jargon as they go. So they use 20 words where 1 will do.

**The Fix** for this is a shared language. It's a document that helps agents decode the jargon used in the project.

<details>
<summary>
Example
</summary>

Here's an example [`CONTEXT.md`](https://github.com/mattpocock/course-video-manager/blob/076a5a7a182db0fe1e62971dd7a68bcadf010f1c/CONTEXT.md), from my `course-video-manager` repo. Which one is easier to read?

- **BEFORE**: "There's a problem when a lesson inside a section of a course is made 'real' (i.e. given a spot in the file system)"
- **AFTER**: "There's a problem with the materialization cascade"

This concision pays off session after session.

</details>

This is built into [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md). It's a grilling session, but that helps you build a shared language with the AI, and document hard-to-explain decisions in ADR's.

It's hard to explain how powerful this is. It might be the single coolest technique in this repo. Try it, and see.

> [!TIP]
> A shared language has many other benefits than reducing verbosity:
>
> - **Variables, functions and files are named consistently**, using the shared language
> - As a result, the **codebase is easier to navigate** for the agent
> - The agent also **spends fewer tokens on thinking**, because it has access to a more concise language

### #3: The Code Doesn't Work

> "Always take small, deliberate steps. The rate of feedback is your speed limit. Never take on a task that’s too big."
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**: Let's say that you and the agent are aligned on what to build. What happens when the agent _still_ produces crap?

It's time to look at your feedback loops. Without feedback on how the code it produces actually runs, the agent will be flying blind.

**The Fix**: You need the usual tranche of feedback loops: static types, browser access, and automated tests.

For automated tests, a red-green-refactor loop is critical. This is where the agent writes a failing test first, then fixes the test. This helps give the agent a consistent level of feedback that results in far better code.

I've built a **[`/tdd`](./skills/engineering/tdd/SKILL.md) skill** you can slot into any project. It encourages red-green-refactor and gives the agent plenty of guidance on what makes good and bad tests.

For debugging, I've also built a **[`/diagnosing-bugs`](./skills/engineering/diagnosing-bugs/SKILL.md)** skill that wraps best debugging practices into a simple loop.

### #4: We Built A Ball Of Mud

> "Invest in the design of the system _every day_."
>
> Kent Beck, [Extreme Programming Explained](https://www.amazon.co.uk/Extreme-Programming-Explained-Embrace-Change/dp/0321278658)

> "The best modules are deep. They allow a lot of functionality to be accessed through a simple interface."
>
> John Ousterhout, [A Philosophy Of Software Design](https://www.amazon.co.uk/Philosophy-Software-Design-2nd/dp/173210221X)

**The Problem**: Most apps built with agents are complex and hard to change. Because agents can radically speed up coding, they also accelerate software entropy. Codebases get more complex at an unprecedented rate.

**The Fix** for this is a radical new approach to AI-powered development: caring about the design of the code.

This is built in to every layer of these skills:

- [`/to-spec`](./skills/engineering/to-spec/SKILL.md) quizzes you about which modules you're touching before creating a spec

And crucially, [`/improve-codebase-architecture`](./skills/engineering/improve-codebase-architecture/SKILL.md) helps you rescue a codebase that has become a ball of mud. I recommend running it on your codebase once every few days.

### Summary

Software engineering fundamentals matter more than ever. These skills are my best effort at condensing these fundamentals into repeatable practices, to help you ship the best apps of your career. Enjoy.

## Reference

### Engineering

Skills I use daily for code work.

**User-invoked**

- **[ask-matt](./skills/engineering/ask-matt/SKILL.md)** — Ask which skill or flow fits your situation. A router over the user-invoked skills in this repo.
- **[triage](./skills/engineering/triage/SKILL.md)** — Triage issues through a state machine of triage roles.
- **[improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md)** — Find deepening opportunities in a codebase, informed by the domain language in `CONTEXT.md` and the decisions in `docs/adr/`.
- **[setup-matt-pocock-skills](./skills/engineering/setup-matt-pocock-skills/SKILL.md)** — Scaffold the per-repo config (issue tracker, triage label vocabulary, domain doc layout) that the other engineering skills consume. Run once per repo before using the other engineering skills.
- **[to-spec](./skills/engineering/to-spec/SKILL.md)** — Turn the current conversation into a spec and publish it to the issue tracker. No interview — just synthesizes what you've already discussed.
- **[to-tickets](./skills/engineering/to-tickets/SKILL.md)** — Break any plan, spec, or conversation into a set of tracer-bullet tickets, each declaring its blocking edges — text in a local file, or native blocking links on a real tracker.
- **[wayfinder](./skills/engineering/wayfinder/SKILL.md)** — Plan a huge chunk of work, more than one agent session can hold, as a shared map of investigation tickets on the issue tracker — resolve them one at a time until the way to the destination is clear.
- **[implement](./skills/engineering/implement/SKILL.md)** — Build the work described by a spec or set of tickets, driving `/tdd` at pre-agreed seams and closing out with `/code-review` before committing.
- **[prototype](./skills/engineering/prototype/SKILL.md)** — Build a throwaway prototype to flush out a design — either a runnable terminal app for state/business-logic questions, or several radically different UI variations toggleable from one route.
- **[recompose-commits](./skills/engineering/recompose-commits/SKILL.md)** — Rewrite one task's messy commit history into a few review-ordered chapters: squash the intermediate history, re-cut the **net diff** by label (`format-generated` / `refactor-pure` / `test-infra` / `infra-additive` / `behavior` / `wiring` / `docs` / `discard`), and prove content was conserved with a tree-identity gate (`git diff --exit-code <orig-tip> HEAD`). Fixup and WIP commits disappear by construction rather than by being spotted. Falsifies "this group could ship alone" by **executing** the group against the base — one that passes leaves for its own PR. Never uses `git rebase -i`; tags `pre-recompose-<stamp>` as the undo button and never force-pushes unprompted. Hands the reviewer one chapter to actually read, then `/falsify-change` or `/code-review` on it.

**Model-invoked**

- **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)** — Disciplined diagnosis loop for hard bugs and performance regressions: reproduce → minimise → hypothesise → instrument → fix → regression-test.
- **[research](./skills/engineering/research/SKILL.md)** — Investigate a question against high-trust primary sources and capture the findings as a cited Markdown file in the repo, run as a background agent.
- **[tdd](./skills/engineering/tdd/SKILL.md)** — Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)** — Actively build and sharpen a project's domain model — challenge terms against the glossary, stress-test with edge-case scenarios, and update `CONTEXT.md` and ADRs inline.
- **[codebase-design](./skills/engineering/codebase-design/SKILL.md)** — Shared discipline and vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface.
- **[code-review](./skills/engineering/code-review/SKILL.md)** — Two-axis review of the diff since a fixed point: **Standards** (does it follow the repo's coding standards, plus a Fowler smell baseline?) and **Spec** (does it faithfully implement the originating issue/PRD?), run as parallel sub-agents so neither pollutes the other.
- **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)** — Grilling session that challenges your plan against the existing domain model, sharpens terminology, and updates `CONTEXT.md` and ADRs inline.
- **[decompose-design](./skills/engineering/decompose-design/SKILL.md)** — Recursively decompose a feature into a hierarchical, ready-for-work design-doc tree under `docs/design/`, with a self-grill loop and per-level user checkpoints. Feeds `/to-implementation`.
- **[phase](./skills/engineering/phase/SKILL.md)** — User-driven phase scoping for a decomposed design tree. Reads the tree's Q11/Q11a-d stress-test outputs (anomalies, lifecycle phases, observability surface, concurrency scenarios), proposes default in-scope vs deferred classification per item, then user makes the call at checkpoint. Outputs `docs/design/PHASE.md`. Sits between `/decompose-design` (full tree) and `/grill-with-docs` (in-scope ADRs only). Re-run between phases — previous PHASE.md auto-archived.
- **[to-implementation](./skills/engineering/to-implementation/SKILL.md)** — Take a `decompose-design` output (or any leaf `design.md`) and produce a code-grounded `implementation.md` per leaf — file anchors, prior art, tagged build/test/run commands, atomic acceptance criteria — ready for AFK Claude Code.
- **[design-review](./skills/engineering/design-review/SKILL.md)** — Mandatory pre-build gate after `/to-implementation`. Read-only — compresses the full design tree + implementation docs into a single ≤ 200-line `REVIEW.md` (module map, key decisions, mechanically-graded drift signals: boundary leaks, unapplied ADRs, unresolved foundational decisions, DAG mismatches, spec skew) so a human can decide in under a minute whether AFK build is safe to launch.
- **[design-overview](./skills/engineering/design-overview/SKILL.md)** — Stage-agnostic narrative architecture description: produces a single ≤ 300-line `OVERVIEW.md` with purpose paragraph + module-collaboration mermaid + 3-5 key design choices (with alternatives and consequences) + non-goals + open questions. For a human to judge the design's reasonableness in one sitting. Read-only; companion to `/design-review` (mechanical drift) — same inputs, different audience.
- **[to-build](./skills/engineering/to-build/SKILL.md)** — AFK-execute one `implementation.md` leaf: dep gate, `@ symbol` fingerprint check, delegate red-green-refactor to `/tdd`, polish via `/simplify`, route failures through `/diagnosing-bugs`, walk acceptance criteria as binary checklist, escalate on grounding drift, write back Execution Log + DAG status.
- **[to-e2e](./skills/engineering/to-e2e/SKILL.md)** — Design e2e tests for a pipeline-produced design tree in two interleaved phases. **Phase A** (after leaves' impl docs `ready`, before wire) scans test infrastructure + surfaces `[ADR candidate (foundational)]` for the e2e environment (framework / topology / fixture / fault-injection / cadence / auth), drafts them into an `E2E-DESIGN.md` stub, and hands off to `/grill-with-docs`. **Phase B** (after ≥1 e2e ADR Accepted + wire landed) triangulates journeys from 6 sources, writes Given/When/Then + anchors, a Cross-leaf coverage map (leaf `[ ]` AC ↔ journey), an Uncovered-e2e-only-AC list, and routes testability-hook gaps back to `/to-implementation`. Does NOT write test code (that's `/to-build` + `/tdd`).
- **[verification-overview](./skills/engineering/verification-overview/SKILL.md)** — Render a single ≤ 400-line `VERIFICATION.md` answering "what's been built / tested and what hasn't": a traffic-light macro status tree (🟢 done / 🟡 effective-done / 🟠 partial / 🔴 blocked / ⚪ deferred / ◻️ planned / ❔ no-coverage), a NOT-done block grouped by remediation owner, and tiered per-leaf cards. Reads cumulative AC state from each leaf's `## Acceptance walk — current state` section, cross-links unverified `[ ]` ACs to `/to-e2e` journeys, and flags PHASE.md outcome staleness. Read-only; the third reader-question companion to `/design-overview` (reasonableness) and `/design-review` (drift).
- **[falsify-change](./skills/engineering/falsify-change/SKILL.md)** — Verify a change (commit/diff/PR) WITHOUT line-by-line review by **routing your scarce attention**, not reading the diff. Reads only the contract surface, blind-cross-reads for direction divergence, and RUNS unforgeable tripwires (repro-on-parent, property/fuzz, mutation, load-bearing-fact guards) that shrink everything checkable to a machine-backed **green wall** (do-not-read). The deliverable is an attention router serving two bookends: a **Direction** read (top — *is this the right change?*, incl. a resource-scaling challenge — does it bound the resource in N, or only reduce a constant?) and a **residual seam** (bottom — *is the green real, and complete against the bar?*, defined by negation — what resisted the machines, plus a bar-coverage ledger that forces a decision on every "correct"-clause no tripwire discharges). Trusts no self-report; **verifies sub-agent findings rather than relaying them**. Every green-wall row is a green **beside the red that licensed it** — a never-seen-red check is demoted, not displayed; and the routing itself (Direction, seam order, ledger verdicts) is **falsified before delivery**, with corrections landing in place under a first-line tally. Each seam item then carries a derived **disposition** — `must-fix` / `guard-then-ship` / `follow-up` / `not-this-change` / proposed-`accept` / `unresolved` — graded by an **independent fresh-context reader that re-runs each deciding query** (reach, recoverability at the sink, detectability, trigger control, parent-side scope) instead of trusting this run's, so you are told which items block a merge and not merely where to look; the evidence tag *gates* whether a token is writable and never scales which one, and `accept` is only ever proposed — the human's logged answer is what makes it real. The "is the green real, and what do I do about the part that isn't?" gate at the `/to-build` → `/verification-overview` boundary.
- **[interrogate-design](./skills/engineering/interrogate-design/SKILL.md)** — User-driven reverse grill over a design corpus — the mirror of the grill family (the user interrogates the design, instead of the LLM grilling the user). Ingests `design.md` / ADRs / DAG / CONTEXT.md, then proposes a categorised, signal-grounded question menu (sourced from contradictions, doc silence, blast radius, lost rationale — never trivia), and answers the chosen / free-asked question with cited anchors, tagging each claim `[docs say]` vs `[my inference — docs silent]` (the inference tag marks a documentation gap). Strictly read-only and pure-docs — never opens source code, writes no file; durable findings delegated to `/grill-with-docs` (ADRs), `/design-overview` (narrative), `/pivot-design` (wrong decision), `/decompose-design` (boundary). Fourth reader-question companion to `/design-review`, `/design-overview`, `/verification-overview`; stage-agnostic.
- **[design-sketch](./skills/engineering/design-sketch/SKILL.md)** — Fifth reader-question companion: a single `docs/design/SKETCH.md` that lets a *from-zero* reader build a complete mental model of a system's **form** — measurement dimensions / roles & operational surfaces / modules / flows (autonomous loops + operator workflows) / cross-cutting concerns (经线) each tagged to a measurement dimension / operational & local decisions. Generated by **three independent lenses** (form / measurement / actor-interface) over multiple sources (`design.md`, ADRs, **and the actual code + tests**) — not by document extraction — so "too-obvious-to-document" constraints (platform-substrate limits, object-store semantics, resource bounds) get surfaced via a measurement-dimension completeness gate. Read-only; writes only `SKETCH.md`. Distinct from `/design-overview` (≤ 300-line prose for *judging* reasonableness): SKETCH is a structured *teaching* artifact for understanding from zero, and reads code, not just docs. Stage-agnostic.
- **[pivot-design](./skills/engineering/pivot-design/SKILL.md)** — Coordinate a late-stage architectural reversal when a foundational decision already baked into `design.md` / `implementation.md` / ADRs / DAG turns out wrong. Mechanical coordinator — does blast radius scan, ADR-first gate (refuses without an Accepted new ADR), supersession bookkeeping on old ADRs, retrofit-marker enforcement, and writes an audit log under `docs/design/pivots/<date>-<slug>.md`. Content work is delegated to `/grill-with-docs` (ADR) + `/to-implementation` (re-grounding). Step 0.5 triages the done-layer (design-locked / unit-done / integration-done / shipped).
- **[distill-design](./skills/engineering/distill-design/SKILL.md)** — Clean-restart the design pipeline after wire-up / e2e churn has overwritten upstream artifacts past patching. Layers ADRs by gauntlet evidence (Proven / Probable / Suspect / Discarded with strict e2e criteria) into a `docs/design/CHARTER.md` (≤ 400 lines); archives the old tree AND old `docs/adr/` together to `docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/` (sibling location); rewrites the ADR set from `0001` as clean Drafts stripped of supersession noise (per-cluster mode: **redraft** for noisy archives + N:1 merges; **pointer** for 1:1 clean archives); then hands off to `/grill-with-docs` to promote Drafts → Accepted before `/decompose-design` starts iteration N+1. User judgment triggers (no automatic threshold). Opt-in Step 3.5 hook chains into `/condense-adr` for sub-decision-level regrouping.
- **[condense-adr](./skills/engineering/condense-adr/SKILL.md)** — Sub-decision-level topic regrouping for an existing ADR set. Decomposes each ADR's `## Decision` into sub-decisions (3-pass: explicit `### D[N]` markers / structural sub-headers / monolithic), tags each with topics seeded from `CONTEXT.md` domain terms + ADR-TRIGGERS axis categories, builds a topic-overlap graph (default min-overlap 2 shared tags), and emits one new Draft ADR per weakly-connected component with a `## Provenance` table mapping every paragraph back to its source sub-decision. Companion to `/distill-design` — that skill clusters at file granularity, this skill regroups below the file boundary so a topic scattered as `0014/D1` / `0014/D2` / `0015/D3` / `0007/M` can converge into one new ADR. Audit trail at `docs/design/CONDENSE-LOG.md`. Runs standalone or as `/distill-design` Step 3.5 opt-in hook; hand-off to `/grill-with-docs` to promote Drafts → Accepted.

### Productivity

General workflow tools, not code-specific.

**User-invoked**

- **[grill-me](./skills/productivity/grill-me/SKILL.md)** — Get relentlessly interviewed about a plan or design until every branch of the decision tree is resolved.
- **[handoff](./skills/productivity/handoff/SKILL.md)** — Compact the current conversation into a handoff document so another agent can continue the work.
- **[teach](./skills/productivity/teach/SKILL.md)** — Teach the user a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace.
- **[writing-great-skills](./skills/productivity/writing-great-skills/SKILL.md)** — Reference for writing and editing skills well: the vocabulary and principles that make a skill predictable.

**Model-invoked**

- **[grilling](./skills/productivity/grilling/SKILL.md)** — Interview the user relentlessly about a plan or design until every branch of the decision tree is resolved.

### Misc

Tools I keep around but rarely use.

- **[git-guardrails-claude-code](./skills/misc/git-guardrails-claude-code/SKILL.md)** — Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, etc.) before they execute.
- **[migrate-to-shoehorn](./skills/misc/migrate-to-shoehorn/SKILL.md)** — Migrate test files from `as` type assertions to @total-typescript/shoehorn.
- **[scaffold-exercises](./skills/misc/scaffold-exercises/SKILL.md)** — Create exercise directory structures with sections, problems, solutions, and explainers.
- **[setup-pre-commit](./skills/misc/setup-pre-commit/SKILL.md)** — Set up Husky pre-commit hooks with lint-staged, Prettier, type checking, and tests.
