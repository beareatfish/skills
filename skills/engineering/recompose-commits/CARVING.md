# Carving mechanics

Every command here was executed in a scratch repo before being written down. `git rebase -i` never appears — interactive flags are blocked in this environment, and nothing below needs them.

Throughout: `BASE` = the fork point, `ORIG` = the original branch tip.

## R0 — safety net

```bash
git status --porcelain                      # MUST be empty; refuse otherwise
BASE=$(git merge-base main HEAD)
ORIG=$(git rev-parse HEAD)
STAMP=$(date +%Y%m%d-%H%M%S)
git tag "pre-recompose-$STAMP" "$ORIG"      # the undo button; never deleted here
# If the branch tip is BEYOND the range's ORIG, tag the tip too — otherwise those
# commits become reachable only from the reflog once the branch ref moves.
TIP=$(git rev-parse HEAD)
[ "$TIP" != "$ORIG" ] && git tag "pre-recompose-$STAMP-tip" "$TIP"
git branch -r --contains "$ORIG"            # non-empty → published; refuse the rewrite
git branch --contains "$ORIG" | grep -v "^\*"   # other local branches built on it
```

A dirty worktree only blocks if the dirty paths are inside the range:

```bash
comm -12 <(git status --porcelain | awk '{print $2}' | sort) \
         <(git diff --name-only "$BASE" "$ORIG" | sort)      # non-empty → stash or commit first
```

Undo, at any point: `git switch <branch> && git reset --hard pre-recompose-$STAMP`.

## R1 — material and clues

```bash
git diff --name-status --find-renames "$BASE" "$ORIG"   # A / M / D / R — not just M
git diff --stat "$BASE" "$ORIG"
```

Churn ledger — lines the old history made a reviewer read, versus lines that actually changed:

```bash
all=$(git log --numstat --format= --no-merges "$BASE..$ORIG" \
      | awk 'NF==3 && $1!="-" {a+=$1+$2} END{print a}')
net=$(git diff --numstat "$BASE" "$ORIG" \
      | awk 'NF==3 && $1!="-" {a+=$1+$2} END{print a}')
echo "$all line-changes to read across the branch; $net line-changes actually happened"
```

Count with `--numstat`, **not** by grepping `^[+-][^+-]` out of the patch: that pattern silently drops added
and removed *blank* lines and any line whose content itself begins with `+` or `-`. On a real branch it
reported `net=2329` where `--numstat` gives the true `2800` — a 17% undercount, in the direction that
flatters the result. `$1!="-"` skips binary files.

Grouping clues:

```bash
git log --format= --name-only "$BASE..$ORIG" | sort | uniq -c | sort -rn   # multi-touch paths
git log --oneline "$BASE..$ORIG" | grep -Ei 'fix|wip|oops|typo|revert|tmp|debug|address'
```

## G2 — falsify extractability

Per candidate group, on a throwaway branch:

```bash
git switch -q --detach "$BASE" && git switch -qc probe/<group>
git restore --source="$ORIG" --worktree --staged -- <group paths>
git commit -qm probe
<build cmd> && <test cmd>        # exit 0 → extractable; own PR. non-zero → it's a chapter.
git switch - && git branch -qD probe/<group>
```

## R4 — carve

Carve in a **linked worktree** so the user's checkout, its uncommitted edits and its incremental build
tree are never touched:

```bash
WT=/tmp/recompose-<slug>
git worktree add -q --detach "$WT" "$BASE"
cd "$WT" && git switch -qc "recompose/<slug>"
```

Clean up when done: `git worktree remove "$WT"` (the branch survives; the checkout does not).

Per chapter, whole-file paths:

```bash
git restore --source="$ORIG" --worktree --staged -- <paths for this chapter>
git rm -q -- <paths deleted by this chapter>
```

Per chapter, hunk-level (only for a file that genuinely mixes labels):

```bash
git diff "$BASE" "$ORIG" -- <file> > /tmp/full.patch
# carve /tmp/ch1.patch out of it by hand, keeping the diff/index/---/+++ header lines
git apply --index /tmp/ch1.patch
```

Then, before every commit:

```bash
git diff --cached --quiet && { echo "REFUSE: empty chapter"; exit 1; }
git diff --cached --name-status            # MUST match this chapter's planned path list
git commit -m "<chapter title>"
```

**The convergence trick.** A file touched by several chapters only needs carved patches for the *earlier* ones. The **last** chapter that touches it restores the final version wholesale — so patch offsets can never accumulate, and that file is guaranteed to reach its final state.

### Two gotchas, both observed

**`git restore --source` stages deletions silently.** Restoring a path that does not exist in `ORIG` prints nothing, exits 0, and stages the file's deletion. In a scratch run this pulled an unrelated `g.txt` deletion into chapter 1, and the later intended `git rm g.txt` then failed with `pathspec 'g.txt' did not match any files` — the first visible symptom appeared one chapter *after* the mistake. This is exactly what the `git diff --cached --name-status` check above catches; do not skip it.

**`$REF:path` mangles under zsh — always brace it.** `git show $ORIG:contrib/...` lost its `:c` and failed
with `unknown revision 'b2fcf6b6...ontrib/...'`, because zsh reads `:c` as a parameter-expansion modifier.
Write `git show "${ORIG}:contrib/..."`. It bites on paths starting with any modifier letter (`c`, `h`, `t`,
`r`, `e`, `l`, `u`, `q`, `a`, `s`, `g`, `p`) — so most of them.

**Hand-carved patches are fragile.** `git apply --index` on a carved subset of hunks works, but a patch missing its `diff`/`index`/`---`/`+++` header lines, or with stale line counts, fails or applies the wrong thing. Prefer whole-file chapters; reach for hunk carving only where the mixing is real.

## R5 — gates

G1, tree identity:

```bash
git diff --exit-code "$ORIG" HEAD && echo "G1 PASS"
```

Non-empty means a **carving miss**. Show it and attribute it to the chapter it belongs to:

```bash
git diff --stat "$ORIG" HEAD
```

With approved discards, G1 becomes: this diff must equal the approved discard patch and nothing more.

```bash
git diff "$ORIG" HEAD > /tmp/actual-drop.patch
diff /tmp/approved-drop.patch /tmp/actual-drop.patch && echo "discards match"
```

Green bar per chapter — `--exec` runs the command on every commit and does **not** open an editor (verified with `GIT_EDITOR=false`):

```bash
GIT_EDITOR=false git rebase "$BASE" --exec '<build cmd>'          # compile-green each
GIT_EDITOR=false git rebase "$BASE" --exec '<build> && <test>'    # suite-green each
```

## R6 — deliver

`range-diff` shows the old→new mapping rather than asserting it, and prints dropped commits as `2: a77f528 < -: -------` — a fixup commit visibly ceasing to exist:

```bash
git range-diff "$BASE..$ORIG" "$BASE..HEAD"
```

Landing, only after the user says go in that turn:

`git branch -f` **refuses** while the branch is checked out somewhere. Do not `reset --hard` in that
checkout — it would destroy unrelated local edits. Since the carved tree is byte-identical, `--mixed` moves
the ref, leaves every worktree file untouched, and keeps an incremental build tree valid (no file mtime
changes):

```bash
cd <the checkout that has the branch>
git reset --mixed <new-tip>
git push --force-with-lease            # never without explicit approval
```

Then prove nothing else moved: `git status --porcelain` unchanged, the dirty file's checksum unchanged, and
`git diff --exit-code <old-tip> HEAD` empty.

Commits that sat **above** the range (a local WIP tip) must be replayed if they are to survive the move:

```bash
git cherry-pick <tip-commit>           # onto the last chapter, before moving the ref
git diff --exit-code <old-tip> HEAD    # G1 now compares against the OLD TIP, not ORIG
```
