# pipeline-shared

Shared reference files for the design→implementation→build pipeline skills (`decompose-design`, `to-implementation`, `to-build`). **Not a skill itself** — has no `SKILL.md` and is not registered in `plugin.json`.

These files encode cross-cutting concepts that multiple skills consume:

- **[ANCHOR.md](./ANCHOR.md)** — unified `file:line @ symbol` format for any code citation in any pipeline doc. Drift handling and severity matrix.
- **[ADR-TRIGGERS.md](./ADR-TRIGGERS.md)** — the 5 default-ADR-worthy decision categories. Consumed by `to-implementation` Convergence Check #8 and (planned) `decompose-design` Open Items review.
- **[SPEC-VERSION.md](./SPEC-VERSION.md)** — frontmatter versioning protocol for produced docs (`design.md`, `implementation.md`, `IMPLEMENTATION-DAG.md`, etc.). Mechanical drift detection across spec evolutions.
- **[RECOMMENDED-HOOKS.md](./RECOMMENDED-HOOKS.md)** — optional `.claude/settings.json` hooks that shift mechanical convergence checks left (write-time / commit-time / session-end) instead of waiting for next-skill detection. Menu, not mandate — pick by drift history.

## Why it exists

Each pipeline skill iterated independently (v1 → v4 for `to-implementation`) and accumulated overlapping concepts written in slightly different ways across `SKILL.md` and reference files. Pulling those concepts here lets one update propagate to all consumers and gives downstream LLMs a single canonical format to parse.
