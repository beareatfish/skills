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

- [`/to-prd`](./skills/engineering/to-prd/SKILL.md) quizzes you about which modules you're touching before creating a PRD

And crucially, [`/improve-codebase-architecture`](./skills/engineering/improve-codebase-architecture/SKILL.md) helps you rescue a codebase that has become a ball of mud. I recommend running it on your codebase once every few days.

### Summary

Software engineering fundamentals matter more than ever. These skills are my best effort at condensing these fundamentals into repeatable practices, to help you ship the best apps of your career. Enjoy.

## Reference

### Engineering

Skills I use daily for code work.

**User-invoked**

- **[ask-matt](./skills/engineering/ask-matt/SKILL.md)** — Ask which skill or flow fits your situation. A router over the user-invoked skills in this repo.
- **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)** — Grilling session that challenges your plan against the existing domain model, sharpens terminology, and updates `CONTEXT.md` and ADRs inline.
- **[triage](./skills/engineering/triage/SKILL.md)** — Triage issues through a state machine of triage roles.
- **[improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md)** — Find deepening opportunities in a codebase, informed by the domain language in `CONTEXT.md` and the decisions in `docs/adr/`.
- **[setup-matt-pocock-skills](./skills/engineering/setup-matt-pocock-skills/SKILL.md)** — Scaffold the per-repo config (issue tracker, triage label vocabulary, domain doc layout) that the other engineering skills consume. Run once per repo before using the other engineering skills.
- **[to-issues](./skills/engineering/to-issues/SKILL.md)** — Break any plan, spec, or PRD into independently-grabbable GitHub issues using vertical slices.
- **[to-prd](./skills/engineering/to-prd/SKILL.md)** — Turn the current conversation context into a PRD and submit it as a GitHub issue. No interview — just synthesizes what you've already discussed.
- **[prototype](./skills/engineering/prototype/SKILL.md)** — Build a throwaway prototype to flush out a design — either a runnable terminal app for state/business-logic questions, or several radically different UI variations toggleable from one route.

**Model-invoked**

- **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)** — Disciplined diagnosis loop for hard bugs and performance regressions: reproduce → minimise → hypothesise → instrument → fix → regression-test.
- **[tdd](./skills/engineering/tdd/SKILL.md)** — Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)** — Actively build and sharpen a project's domain model — challenge terms against the glossary, stress-test with edge-case scenarios, and update `CONTEXT.md` and ADRs inline.
- **[codebase-design](./skills/engineering/codebase-design/SKILL.md)** — Shared discipline and vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface.
- **[decompose-design](./skills/engineering/decompose-design/SKILL.md)** — Recursively decompose a feature into a hierarchical, ready-for-work design-doc tree under `docs/design/`, with a self-grill loop and per-level user checkpoints. Feeds `/to-implementation`.
- **[phase](./skills/engineering/phase/SKILL.md)** — User-driven phase scoping for a decomposed design tree. Reads the tree's Q11/Q11a-d stress-test outputs (anomalies, lifecycle phases, observability surface, concurrency scenarios), proposes default in-scope vs deferred classification per item, then user makes the call at checkpoint. Outputs `docs/design/PHASE.md`. Sits between `/decompose-design` (full tree) and `/grill-with-docs` (in-scope ADRs only). Re-run between phases — previous PHASE.md auto-archived.
- **[to-implementation](./skills/engineering/to-implementation/SKILL.md)** — Take a `decompose-design` output (or any leaf `design.md`) and produce a code-grounded `implementation.md` per leaf — file anchors, prior art, tagged build/test/run commands, atomic acceptance criteria — ready for AFK Claude Code.
- **[design-review](./skills/engineering/design-review/SKILL.md)** — Mandatory pre-build gate after `/to-implementation`. Read-only — compresses the full design tree + implementation docs into a single ≤ 200-line `REVIEW.md` (module map, key decisions, mechanically-graded drift signals: boundary leaks, unapplied ADRs, unresolved foundational decisions, DAG mismatches, spec skew) so a human can decide in under a minute whether AFK build is safe to launch.
- **[design-overview](./skills/engineering/design-overview/SKILL.md)** — Stage-agnostic narrative architecture description: produces a single ≤ 300-line `OVERVIEW.md` with purpose paragraph + module-collaboration mermaid + 3-5 key design choices (with alternatives and consequences) + non-goals + open questions. For a human to judge the design's reasonableness in one sitting. Read-only; companion to `/design-review` (mechanical drift) — same inputs, different audience.
- **[to-build](./skills/engineering/to-build/SKILL.md)** — AFK-execute one `implementation.md` leaf: dep gate, `@ symbol` fingerprint check, delegate red-green-refactor to `/tdd`, polish via `/simplify`, route failures through `/diagnosing-bugs`, walk acceptance criteria as binary checklist, escalate on grounding drift, write back Execution Log + DAG status.
- **[to-e2e](./skills/engineering/to-e2e/SKILL.md)** — Design e2e tests for a pipeline-produced design tree in two interleaved phases. **Phase A** (after leaves' impl docs `ready`, before wire) scans test infrastructure + surfaces `[ADR candidate (foundational)]` for the e2e environment (framework / topology / fixture / fault-injection / cadence / auth), drafts them into an `E2E-DESIGN.md` stub, and hands off to `/grill-with-docs`. **Phase B** (after ≥1 e2e ADR Accepted + wire landed) triangulates journeys from 6 sources, writes Given/When/Then + anchors, a Cross-leaf coverage map (leaf `[ ]` AC ↔ journey), an Uncovered-e2e-only-AC list, and routes testability-hook gaps back to `/to-implementation`. Does NOT write test code (that's `/to-build` + `/tdd`).
- **[verification-overview](./skills/engineering/verification-overview/SKILL.md)** — Render a single ≤ 400-line `VERIFICATION.md` answering "what's been built / tested and what hasn't": a traffic-light macro status tree (🟢 done / 🟡 effective-done / 🟠 partial / 🔴 blocked / ⚪ deferred / ◻️ planned / ❔ no-coverage), a NOT-done block grouped by remediation owner, and tiered per-leaf cards. Reads cumulative AC state from each leaf's `## Acceptance walk — current state` section, cross-links unverified `[ ]` ACs to `/to-e2e` journeys, and flags PHASE.md outcome staleness. Read-only; the third reader-question companion to `/design-overview` (reasonableness) and `/design-review` (drift).
- **[pivot-design](./skills/engineering/pivot-design/SKILL.md)** — Coordinate a late-stage architectural reversal when a foundational decision already baked into `design.md` / `implementation.md` / ADRs / DAG turns out wrong. Mechanical coordinator — does blast radius scan, ADR-first gate (refuses without an Accepted new ADR), supersession bookkeeping on old ADRs, retrofit-marker enforcement, and writes an audit log under `docs/design/pivots/<date>-<slug>.md`. Content work is delegated to `/grill-with-docs` (ADR) + `/to-implementation` (re-grounding). Refuses `done` leaves.
- **[distill-design](./skills/engineering/distill-design/SKILL.md)** — Clean-restart the design pipeline after multiple iterations have accumulated cruft (repeated retrofit passes, persistent drift, multi-grill cycles). Distills purpose / sticky ADRs / lessons-from-previous-iteration into a single `docs/design/CHARTER.md` (≤ 400 lines), archives the old tree to `docs/archive/design/<root>-<YYYY-MM-DD>-iter<N>/` (a sibling of `docs/design/`, NOT a subfolder — guarantees pipeline skills won't pick up archived files in their resume scans), then hands off to a fresh `/decompose-design` iteration. ADRs are NOT archived — they persist as cross-iteration institutional memory. User judgment triggers (no automatic threshold).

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
