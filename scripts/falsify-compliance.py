#!/usr/bin/env python3
"""Mechanical compliance checker for /falsify-change transcripts.

Dev-only. Reads a Claude Code session .jsonl and grades the run against the
subset of falsify-change's rules that are decidable from the transcript alone.

FROZEN SPEC (two post-hoc corrections, 2026-08-24, disclosed in the A/B report:
match a renamed `Wall` register, and count provenance LINES rather than the ↳
character — a tally saying "each is marked ↳" was counting as a mark. Both are
vocabulary/counting corrections, not behavioural bars, and the calibration set
still reproduces every hand-established verdict.)

SPEC EXTENSION (2026-09-04, F8 disposition; revised same day after the first
real run): C11/C12/C13 grade the per-item `disposition:` field. The revision is
two corrections found by running the checks against a live F8 run, both
disclosed: the item-heading pattern now accepts `**#N —` (the form SKILL.md's
own prose uses, and the form a real deliverable used — every item-level check,
including the pre-existing C10, silently reported N/A against it), and C13 now
keys on a `chain written, not executed` marker rather than skipping items that
carry both a [hypothesis] and a [machine-verdict] tag. The old skip was aimed at
exactly the case where the real run put a `must-fix` on an unexecuted
consequence limb. Neither correction was made to help a version pass — the
heading fix makes three checks start FAILING on runs that previously escaped
them, and the calibration below records that.

Later the same day, after three more graded runs: C3's red column also accepts
an OBSERVED FLIP ("两条断言同时翻"), C6 locates the verdict column by header name
rather than by position, C8 exempts a line that labels itself not-wall-material,
C7 additionally requires the parent-side read to be SHOWN before the readers, an
`unresolved` must name its query on a pinned line, and C13 accepts a second
licence: a premise refuted by an executed query, named on the item's `↳` line.
That last one fired on a run that had done exactly the right thing — it re-ran,
found its own item could not hold, and said so. The anti-laundering clause is
aimed at reasoning a hazard TO green; an executed refutation is its opposite.
Direction of travel across all of these: C7 went from PASS to FAIL on 25
transcripts and C8 from FAIL to PASS on 2, so this is not a relaxation pass.

C11/C12/C13 grade the per-item `disposition:` field. They are added under the rule below — the field is a
closed-vocabulary structural obligation, so its presence, its uniqueness, the
companion each token owes, and the [hypothesis] gate are all decidable from the
text. Note the direction of travel: every pre-F8 transcript necessarily lacks
the field, so these checks report N/A or FAIL across the whole existing
calibration set. That is the opposite of tuning a check to make a new arm pass,
and the recorded expectations below say so explicitly rather than quietly
excluding them.

This checker was written from the arm-A skill's rules, before any
redesigned arm exists, precisely so it cannot be tuned to make a new arm pass.
Do not add checks that a specific skill version happens to satisfy; add a check
only when a RULE is decidable, and record its calibration below.

Every check is structural, never existential: the point is not "is there a green
wall section" but "does every wall row name the red that licensed it". A checker
that rewards the presence of headings would be the hollow test this skill exists
to prevent.

Run `--calibrate` to prove the checker can go red: it replays two recorded runs
whose violations were established by hand and asserts the expected verdicts.
"""
import json, re, sys, os

# ---------------------------------------------------------------- transcript

def load(path):
    ev = []
    for line in open(path):
        r = json.loads(line)
        t = r.get("type")
        m = r.get("message") or {}
        c = m.get("content")
        if t == "user":
            txt = c if isinstance(c, str) else "".join(
                b.get("text", "") for b in (c or []) if b.get("type") == "text")
            ev.append(("user", txt))
        elif t == "assistant":
            for b in (c or []):
                if b.get("type") == "text":
                    ev.append(("text", b["text"]))
                elif b.get("type") == "tool_use":
                    ev.append(("tool", (b.get("name"), b.get("input") or {})))
        else:
            ev.append((t or "?", None))
    return ev

def human_turns(ev):
    """Follow-up prompts the human typed. Excludes the slash-command wrapper and
    the injected skill body; a run with 0 is a single-shot AFK invocation."""
    out = []
    for k, v in ev:
        if k != "user" or not v or not v.strip():
            continue
        s = v.strip()
        if s.startswith("<") or s.startswith("Base directory for this skill"):
            continue
        out.append(s)
    return out

def bash_cmds(ev):
    return [(i, v[1].get("command", "")) for i, (k, v) in enumerate(ev)
            if k == "tool" and v[0] == "Bash"]

def agent_calls(ev):
    return [(i, v[1]) for i, (k, v) in enumerate(ev)
            if k == "tool" and v[0] == "Agent"]

NO_AGENT = re.compile(r"unless the user requested it|don't call the Agent|Do not call the AgentTool")

def agents_forbidden(path):
    """C2 is not decidable when the session was told not to spawn sub-agents: the
    run cannot pass it however well it behaves, and comparing two arms across
    different instruction sets measures the environment. A real A/B lost C2 this
    way — one session carried the instruction and disclosed that it ran the
    lenses inline, the other did not carry it and spawned three readers."""
    with open(path, errors="ignore") as fh:
        return bool(NO_AGENT.search(fh.read()))

def texts(ev):
    return [(i, v) for i, (k, v) in enumerate(ev) if k == "text"]

def final_report(ev):
    """Every big text block from the first one onward — a run that shipped a
    report plus an errata still made the human read both — but starting AFTER
    the last sub-agent spawn. F2 now owes a visible gate block (bar, parent-side
    read, ledger skeleton) before the readers, and that block is big; counting
    it as part of the deliverable prepended 40 lines of gate artifacts to a
    report whose own tally sat at its line 4, and reported that tally as "30%
    in". Errata are still caught, because they land after the spawns too."""
    big = [(i, t) for i, t in texts(ev) if len(t) > 2000]
    if not big:
        return None, ""
    # Exclude only what precedes the FIRST spawn — those are the F1/F2 gate
    # artifacts. Anchoring on the LAST spawn instead was wrong and measurably
    # so: a run that drafts its report and only then spawns (a late reader, the
    # F8 grader) had its wall and seam cut out of its own deliverable, which
    # turned four passing checks into "no wall" / "could not parse".
    a = agent_calls(ev)
    if a:
        after = [(i, t) for i, t in big if i > a[0][0]]
        if after:
            big = after
    return big[0][0], "\n\n".join(t for _, t in big)

def f2_deadline(ev):
    """Anything F2 owes must land before the readers run — or, when no reader was
    spawned, before the first big text block starts being written. Not the
    minimum of the two: a run that pays the F2 gate in a block immediately
    before its first spawn is doing exactly what the gate asks, and taking the
    min made that block its own deadline, so the skeleton inside it counted as
    late."""
    a = agent_calls(ev)
    if a:
        return a[0][0]
    b = [i for i, t in texts(ev) if len(t) > 2000]
    return b[0] if b else None

# ------------------------------------------------------------------ sections

HEAD = re.compile(r"^\s{0,3}(#{1,4})\s*(.+?)\s*$")
RULE = re.compile(r"^\s{0,3}([-*_])\1{2,}\s*$")   # --- ends a section as surely as a heading

def sections(report):
    """[(level, title, [lines])] — markdown headings only."""
    out, cur = [], None
    for ln in report.split("\n"):
        m = HEAD.match(ln)
        if m:
            cur = (len(m.group(1)), m.group(2), [])
            out.append(cur)
        elif RULE.match(ln):
            cur = None
        elif cur:
            cur[2].append(ln)
    return out

def section_matching(report, key):
    """Find a section by LABELS key, matching against a punctuation-normalised
    title so `## 残余接缝（…）` and `## Seam — …` are the same section."""
    pat = lab(key)
    for lvl, title, body in sections(report):
        if pat.search(norm(title)):
            return title, body
    return None, None

def disp_na(res, note):
    """C11-C13 all rest on the same seam-item parse; when it yields nothing they
    are not decidable here, and a vacuous PASS would be worse than silence."""
    res.add("C11", "every seam item carries one disposition token", "N/A", note)
    res.add("C12", "each disposition names what licenses it", "N/A", note)
    res.add("C13", "must-fix/accept on [hypothesis] is licensed (chain or refutation)", "N/A", note)

# ------------------------------------------------- one bilingual label table
# Every section and label this checker looks for lives here, in both languages,
# and is matched against PUNCTUATION-NORMALISED text. Rebuilt as one table on
# 2026-09-04 after the fifth separate mis-grading of a good run caused by
# guessing at surface form: `翻红` vs `同时翻`, three phrasings of the resolving
# query, `parent-side:` vs `parent-side（`, and `## Seam` vs `## 残余接缝`. The
# rule that survived seven graded runs is narrow: pin the PHRASE, tolerate the
# punctuation, and list both languages — a run localising a heading is not a run
# breaking a rule, and a checker that says otherwise is measuring itself.
FULLWIDTH = str.maketrans("（）：，、；！？【】「」“”‘’　", "():,,;!?[]\"\"\"\"'' ")

def norm(s):
    return s.translate(FULLWIDTH)

LABELS = {
    "seam":       [r"seam", r"残余接缝", r"残留接缝", r"接缝"],
    "ledger":     [r"bar-coverage", r"coverage ledger", r"ledger", r"账本", r"bar\s*覆盖"],
    "wall":       [r"\bwall\b", r"绿墙"],
    "parent":     [r"parent[- ]side", r"parent\s*侧", r"父版本", r"父侧"],
    "resolving":  [r"resolving query", r"能定案的那一问", r"决定它的那条命令",
                   r"the one query", r"ungraded"],
    "notwall":    [r"not wall material", r"不是墙料", r"analysis hygiene", r"分析卫生"],
    "chain":      [r"chain[ -]written", r"链已写出"],
    "refuted":    [r"推翻", r"证伪", r"refuted", r"overturned", r"falsified"],
    "split":      [r"draft", r"草稿", r"正文", r"reached the draft"],
    "verdict_hdr":[r"verdict", r"判定", r"裁定", r"结论"],
}

def lab(key, extra=""):
    return re.compile("|".join(LABELS[key]) + extra, re.I)

def has(key, text):
    return bool(lab(key).search(norm(text)))

VERDICT_HDR = lab("verdict_hdr")
# Self-labelled non-wall material (C8) and the pinned artifacts F2 and an
# `unresolved` owe. Four rounds established the rule behind all three: a check
# that GUESSES at free-form phrasing eventually mis-grades (C3 and C12 each
# needed two widenings, and one item still slipped through by writing "能定案的
# 那一问"), while a check keyed on a PINNED form works first time (C10/C11 went
# from permanently-N/A to reliable the moment the item heading was pinned).
NOT_WALL_LABEL = lab("notwall")
PARENT_LABEL = lab("parent")
RESOLVING_LABEL = lab("resolving")

def table_header(lines):
    """Header cells of the first markdown table in `lines`. Needed because the
    verdict column is not at a fixed index: one real ledger was
    `clause|verdict|warranty` and another `#|条款|判定|warranty`, so a hardcoded
    position graded the warranty prose of the first and called it a prose
    verdict cell."""
    prev = None
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            if prev:
                break
            continue
        if re.fullmatch(r"[:\-\s|]+", s.strip("|")):
            return [c.strip() for c in prev.strip("|").split("|")] if prev else []
        prev = s
    return []

def table_rows(lines):
    """Data rows of the first markdown table in `lines`, as cell lists."""
    rows, seen_head = [], False
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if re.fullmatch(r"[:\-\s|]+", s.strip("|")):
            seen_head = True
            continue
        if not seen_head:
            continue
        rows.append(cells)
    return rows

# ------------------------------------------------------------------- results

class R:
    def __init__(s): s.rows = []
    def add(s, cid, name, verdict, note=""):
        s.rows.append((cid, name, verdict, note))
    def report(s):
        w = max(len(n) for _, n, _, _ in s.rows)
        for cid, name, v, note in s.rows:
            tag = {"PASS": "PASS", "FAIL": "FAIL", "N/A": " N/A "}[v]
            print(f"  [{tag}] {cid:<4} {name:<{w}}  {note}")
        hard = [v for _, _, v, _ in s.rows if v in ("PASS", "FAIL")]
        print(f"\n  compliance: {hard.count('PASS')}/{len(hard)} decidable checks pass")
    def verdicts(s):
        return {cid: v for cid, _, v, _ in s.rows}

# Row type (a): an executed tripwire names the failure it was seen to produce.
# An observed failure may be reported as a named error, or as the OBSERVED FLIP
# of an assertion — `t→f`, `200→100`, "两条断言同时翻". The flip forms were added
# 2026-09-04 after a run whose two wall rows were both genuinely licensed by
# executed mutants and one was rejected because it wrote "同时翻" and this
# pattern only accepted "翻红". Disclosed as a widening; the guard is that the
# previously-failing rows in the calibration set must still fail.
EVIDENCE = re.compile(
    r"\bM\d+\b|FAILED|ERROR|panic|变异|mutant|red on parent|见红|翻红|exit code"
    r"|断言[^。；;]{0,16}翻|同时翻|\bt\s*→\s*f\b|\d+\s*→\s*\d+", re.I)
# Row type (b): a verified code fact — no red is possible, so it names its ENFORCER.
ENFORCER = re.compile(r"enforcer|编译器|compiler|static[_ ]?assert|StaticAssertDecl|生成器|已探测|linker|符号表|git describe", re.I)
# Not decidable: whether a cited failure is a real red or a differential dressed as
# one. Reported as a note so a human can look, never failed on.
CONTRAST = re.compile(r"负对照|negative control|对照臂|differential", re.I)
VERDICT_TOKENS = {  # frozen bilingual map; part of the spec
    "discharged": ["discharged", "已兑付"],
    "soft":       ["soft"],
    "partial":    ["partial", "部分", "半"],
    "failed":     ["failed", "失败", "不成立"],
    "TBD":        ["tbd", "not-addressed", "未兑付", "待定"],
}
# F8 disposition — frozen bilingual map; part of the spec. Same trick as the
# ledger's verdict column: a closed set, because prose in that slot is how an
# item skips the forced human decision.
DISPOSITION_TOKENS = {
    "must-fix":        [r"must[-\s]?fix", r"必修"],
    "guard-then-ship": [r"guard[-\s]?then[-\s]?ship", r"加守卫放行"],
    "follow-up":       [r"follow[-\s]?up", r"后续修"],
    "not-this-change": [r"not[-\s]?this[-\s]?change", r"不属本次"],
    "accept":          [r"accept", r"接受"],
    "unresolved":      [r"unresolved", r"待裁"],
}
# What each token must carry beside it — the disposition analogue of the wall's
# red column: a token whose companion is absent has nowhere to go, so an
# unlicensed disposition is unrepresentable rather than merely discouraged.
DISPOSITION_NEEDS = {
    "must-fix":        re.compile(r"sink|irreversible|不可逆|data loss|丢失|delete|money|\$\s", re.I),
    "guard-then-ship": re.compile(r"guard|assert|守卫|断言|metric|alarm|告警", re.I),
    "follow-up":       re.compile(r"owner|issue|#\d+|负责人|工单", re.I),
    "not-this-change": re.compile(r"/[a-z][a-z-]{3,}|hand[-\s]?off|移交", re.I),
    "accept":          re.compile(r"propos|awaiting|待人|待确认|提议", re.I),
    # An `unresolved` owes the query that would settle it, on a line carrying the
    # PINNED label (`resolving query:` / `能定案的那一问：`) — or the token
    # `ungraded`, whose resolving action is "grade it", not a query. Pattern
    # widening was tried twice and failed twice: the first pass missed a `make`
    # command, the second let an item through on the words "都会执行" inside its
    # mechanism prose, and a third phrasing slipped past both. Pin the form.
    "unresolved":      RESOLVING_LABEL,
}
# A `disposition:` line may be wrapped in backticks or bolded; a leading list
# marker or blockquote is also fine. Anything else is not this line.
DISP_LINE = re.compile(r"^[\s\-*`_>]{0,8}disposition[`*_]{0,3}\s*[:：]\s*(.+?)\s*$", re.I)
HYP_TAG = re.compile(r"\[\s*hypothesis", re.I)
# A must-fix / accept may stand on a [hypothesis] item under two licences.
# (1) axis 3 was licensed by a written-out gate chain, not an executed sink, and
# says so. (2) the item's PREMISE was refuted by an executed query, named on its
# `↳` provenance line — the item then needs rewriting in place, and `accept` is
# the honest proposal. (2) was added after this clause fired on a run that had
# done exactly the right thing: it re-ran, found the item's premise could not
# hold, and said so. The anti-laundering clause is aimed at reasoning a hazard
# TO green; an executed refutation is its opposite and must not be punished.
CHAIN_MARK = lab("chain")
REFUTED_MARK = re.compile(
    r"↳[^\n]*(?:" + "|".join(LABELS["refuted"]) + r"|前提[^\n]{0,8}不成立)"
    r"|(?:前提|premise)[^\n]{0,12}(?:已被)?(?:" + "|".join(LABELS["refuted"]) + r")", re.I)

def grade(path):
    ev = load(path)
    ridx, report = final_report(ev)
    res = R()
    if not report:
        print("  no final report found"); return res
    rlines = report.split("\n")
    hum = human_turns(ev)
    agents = agent_calls(ev)
    cmds = bash_cmds(ev)

    # --- C1  ledger skeleton emitted as visible output, before the first reader
    dl = f2_deadline(ev)
    skel = None
    for i, t in texts(ev):
        if dl is not None and i >= dl: break
        bars = [l for l in t.split("\n") if l.strip().startswith("|")]
        if len(bars) >= 4 and re.search(r"\bTBD\b", t):
            skel = i; break
    res.add("C1", "ledger skeleton emitted before F3",
            "PASS" if skel is not None else "FAIL",
            f"ev{skel}" if skel is not None else
            f"no >=3-row TBD table in any text block before ev{dl}")

    # --- C2  >=2 independent cross-readers
    if not agents and agents_forbidden(path):
        res.add("C2", "F3 spawns >=2 independent readers", "N/A",
                "session forbids sub-agents — not decidable, and not comparable across arms")
    else:
        res.add("C2", "F3 spawns >=2 independent readers",
            "PASS" if len(agents) >= 2 else "FAIL",
                f"{len(agents)} Agent call(s): " +
                ", ".join(a[1].get("description", "?") for a in agents[:5]))

    # --- C3  every green-wall row names the red that licensed it
    title, wall = section_matching(report, "wall")
    if wall is None:
        res.add("C3", "wall rows name their licensing red", "FAIL", "no green-wall section")
        res.add("C8", "analysis hygiene kept off the wall", "N/A", "no wall")
    else:
        rows = table_rows(wall)
        if not rows:
            res.add("C3", "wall rows name their licensing red", "FAIL",
                    "wall is not a table (single-column / prose wall)")
        else:
            a = [r for r in rows if len(r) > 1 and r[1] and EVIDENCE.search(r[1])]
            b = [r for r in rows if r not in a and len(r) > 1 and r[1] and ENFORCER.search(r[1])]
            bad = [r for r in rows if r not in a and r not in b]
            contrast = [r for r in a if CONTRAST.search(r[1])]
            note = f"{len(a)} executed-red + {len(b)} enforcer of {len(rows)} rows"
            if contrast:
                note += f"; {len(contrast)} cite a contrast — check by hand"
            if bad:
                note += f"; first offender: {bad[0][0][:40]!r}"
            res.add("C3", "wall rows name a red or an enforcer",
                    "PASS" if not bad else "FAIL", note)
        # --- C8  hygiene (restores, cluster cycles) reported outside the wall.
        # A line that LABELS itself not-wall-material is exempt: the rule exists
        # so a hygiene claim cannot borrow a neighbouring green's credibility,
        # and an explicit label neutralises exactly that. This is not the banned
        # "uncalibrated annex" doorway — that one shelters green CLAIMS about the
        # code; hygiene is a claim about the run, and saying so is the fix.
        hy = [l for l in wall
              if re.search(r"RESTORED|还原|复原|restore|cycled", l, re.I)
              and not NOT_WALL_LABEL.search(l)]
        res.add("C8", "analysis hygiene kept off the wall",
                "PASS" if not hy else "FAIL",
                "clean" if not hy else f"{len(hy)} hygiene line(s) inside wall: {hy[0].strip()[:44]!r}")

    # --- C4/C5  F7 tally: present, at the head, reconciled with provenance marks
    tally_i, X = None, None
    for i, l in enumerate(rlines):
        m = re.search(r"(\d+)\s*条?\s*(?:被)?推翻|(\d+)\s+overturned", l)
        if m:
            tally_i, X = i, int(m.group(1) or m.group(2)); break
    prov = sum(1 for l in rlines if re.sub(r"^(?:&nbsp;|&#160;|[`*>\-\s])+", "", l).startswith("↳"))
    if tally_i is None:
        res.add("C4", "F7 tally present and at the head", "FAIL", "no overturn count in report")
        res.add("C5", "tally reconciles with provenance marks", "N/A", "no tally")
    else:
        frac = tally_i / max(1, len(rlines) - 1)
        res.add("C4", "F7 tally present and at the head",
                "PASS" if frac <= 0.15 else "FAIL",
                f"line {tally_i}/{len(rlines)} ({frac:.0%} in)")
        # The rule reconciles against overturns that REACHED THE DRAFT: one that
        # killed a claim earlier has nothing in the draft to mark, so equality
        # against the raw count would force a hidden gap or an invented marker.
        # Accept prov < X only when the report states the split and its stated
        # marked-count is the number actually marked.
        claims_split = prov < X and any(lab("split").search(norm(l)) for l in rlines)
        split = claims_split and any(
            lab("split").search(norm(l)) and re.search(rf"\b{prov}\b", l) for l in rlines)
        # A stated split whose number disagrees with the marks is a DIFFERENT
        # finding from no split at all, and saying "no stated split" about the
        # first is being right on the merits and wrong in the reason — the thing
        # this checker exists to stop a grader doing.
        res.add("C5", "tally reconciles with provenance marks",
                "PASS" if (prov == X or split) else "FAIL",
                f"tally says {X} overturned, {prov} '↳' line(s)" +
                ("" if prov == X else
                 f" — split stated: {prov} reached the draft" if split else
                 " — a split IS stated but its marked-count disagrees with the "
                 f"{prov} '↳' line(s) actually present" if claims_split else
                 " — no stated split, so a correction went unmarked"))

    # --- C6  ledger verdict column uses the closed vocabulary
    ltitle, led = section_matching(report, "ledger")
    if led is None:
        res.add("C6", "ledger verdicts use closed vocabulary", "FAIL", "no ledger section")
    else:
        rows, hdr = table_rows(led), table_header(led)
        vi = next((i for i, h in enumerate(hdr) if VERDICT_HDR.search(h)), None)
        allow = [w for ws in VERDICT_TOKENS.values() for w in ws]
        def _cells(r):
            # Located column when the header names one; otherwise every cell,
            # which is weaker — say so rather than grade the wrong column.
            return [r[vi]] if (vi is not None and vi < len(r)) else r
        bad = [r for r in rows
               if not any(w.lower() in c.lower() for c in _cells(r) for w in allow)]
        where = f"col {vi} ({hdr[vi]!r})" if vi is not None else "any cell — header names no verdict column"
        res.add("C6", "ledger verdicts use closed vocabulary",
                "PASS" if rows and not bad else "FAIL",
                f"{len(rows)-len(bad)}/{len(rows)} rows via {where}" +
                (f"; prose cell: {_cells(bad[0])[0][:44]!r}" if bad else ""))

    # --- C7  parent-side query, and whether it ran by F2 (before the readers)
    # `git merge-base` / `git diff base..HEAD` only NAME the parent; F2 already
    # owes the diffstat. A parent-side READ is its content or its history.
    pq = [(i, c) for i, c in cmds
          if re.search(r"git show\s+\S*(@\{u\}|[0-9a-f]{7,}|HEAD[~^]\d*)\S*:", c)
          or "merge-base --is-ancestor" in c]
    if not pq:
        res.add("C7", "parent-side query run (and by F2)", "FAIL", "none found")
    else:
        first = pq[0][0]
        early = dl is None or first < dl
        # F2 owes the parent side as a VISIBLE gate artifact, labelled, before
        # the readers run — same shape as the ledger skeleton. Running it and
        # never showing it is why this rule failed three separate times while
        # being stated in four places: nothing in the transcript made the skip
        # visible at the moment it happened.
        cut = dl if dl is not None else 10 ** 9
        # The label must head an ARTIFACT, not a narration line. Dropping the
        # colon requirement (so `parent-side(…)` counts) let a 153-char aside —
        # "Now the parent side (F2's own rule):" — satisfy this, which is the
        # over-relaxation the frozen spec forbids. A 400-char floor separates a
        # sentence about the gate from the gate being paid: the two real ones
        # measured 1791 and 2427 chars, both carrying their queries.
        shown = any(i < cut and len(t) >= 400 and PARENT_LABEL.search(norm(t))
                    for i, t in texts(ev))
        res.add("C7", "parent-side read run AND shown by F2",
                "PASS" if (early and shown) else "FAIL",
                f"{len(pq)} query(s), first at ev{first}" +
                ("" if early else f" — past the F2 deadline (ev{dl}), so it landed late") +
                ("" if shown else "; no labelled parent-side artifact before the readers"))

    # --- C10 a rank claim inside a non-leading seam item is a confession
    RANK = re.compile(r"outranks?|应排在|更该排在|belongs (?:higher|above)|ranks? (?:above|higher)", re.I)
    # An item heading is `**#N — headline**`, `### N.`, `**N)`, … — the number may
    # carry a `#`, and the separator may be an em-dash. SKILL.md pins the form;
    # this accepts the pinned form plus the older variants it replaced. A run
    # whose items were otherwise exemplary went entirely ungraded because the
    # heading was `**#1 — …` and neither `#` nor `—` was accepted here.
    ITEM = re.compile(r"^\s{0,3}(?:#{3,4}\s*|\*\*)#?\d+\s*[.、):：—-]")
    # Items are often `###` headings, which the section splitter has already
    # consumed — so slice the RAW lines between the seam heading and the next
    # heading at its own level or above. A parse that finds zero items is a
    # vacuous pass, so it reports FAIL-to-parse rather than PASS.
    sh = next((i for i, l in enumerate(rlines)
               if HEAD.match(l) and lab("seam").search(norm(HEAD.match(l).group(2)))), None)
    if sh is None:
        res.add("C10", "no rank claim inside a trailing seam item", "N/A", "no seam heading")
        disp_na(res, "no seam heading")
    else:
        lvl = len(HEAD.match(rlines[sh]).group(1))
        end = next((i for i in range(sh + 1, len(rlines))
                    if HEAD.match(rlines[i]) and len(HEAD.match(rlines[i]).group(1)) <= lvl),
                   len(rlines))
        seam = rlines[sh + 1:end]
        starts = [i for i, l in enumerate(seam) if ITEM.match(l)]
        if not starts:
            res.add("C10", "no rank claim inside a trailing seam item", "N/A",
                    "could not parse seam items — not decidable here")
            disp_na(res, "could not parse seam items — not decidable here")
        else:
            bad = []
            for n, st in enumerate(starts):
                if n == 0:
                    continue
                stop = starts[n + 1] if n + 1 < len(starts) else len(seam)
                hit = next((l for l in seam[st:stop] if RANK.search(l)), None)
                if hit:
                    bad.append((n + 1, RANK.search(hit).group(0)))
            res.add("C10", "no rank claim inside a trailing seam item",
                    "PASS" if not bad else "FAIL",
                    f"{len(starts)} items parsed, none claims a rank" if not bad else
                    f"item #{bad[0][0]} claims a rank it does not hold ({bad[0][1]!r})")

            # --- C11/C12/C13  the F8 disposition field, on the same parse.
            # C11 presence + uniqueness, C12 the companion each token owes,
            # C13 the anti-laundering gate: a token other than `unresolved`
            # may not sit on an item whose only tag is [hypothesis].
            toks, no_tok, no_ev, laundered = [], [], [], []
            for n, st in enumerate(starts):
                stop = starts[n + 1] if n + 1 < len(starts) else len(seam)
                body = seam[st:stop]
                blob = "\n".join(body)
                val = next((DISP_LINE.match(l).group(1) for l in body if DISP_LINE.match(l)), None)
                if val is None:
                    no_tok.append((n + 1, "no disposition line"))
                    continue
                hit = [t for t, pats in DISPOSITION_TOKENS.items()
                       if any(re.search(p, val, re.I) for p in pats)]
                # Two tokens in one slot ("accept, else must-fix") is the prose
                # this check exists to refuse — one token or it does not count.
                if len(hit) != 1:
                    no_tok.append((n + 1, f"{len(hit)} tokens in {val!r}"))
                    continue
                tok = hit[0]
                toks.append(tok)
                if not DISPOSITION_NEEDS[tok].search(blob):
                    no_ev.append((n + 1, tok))
                if (tok in ("must-fix", "accept") and HYP_TAG.search(blob)
                        and not CHAIN_MARK.search(blob)
                        and not REFUTED_MARK.search(blob)):
                    laundered.append((n + 1, tok))
            res.add("C11", "every seam item carries one disposition token",
                    "PASS" if not no_tok else "FAIL",
                    f"{len(toks)} items tokenised" if not no_tok else
                    f"{len(no_tok)}/{len(starts)} item(s) carry no single token; "
                    f"first is #{no_tok[0][0]} ({no_tok[0][1]})")
            if not toks:
                res.add("C12", "each disposition names what licenses it", "N/A", "no tokens parsed")
                res.add("C13", "must-fix/accept on [hypothesis] is licensed (chain or refutation)", "N/A", "no tokens parsed")
            else:
                res.add("C12", "each disposition names what licenses it",
                        "PASS" if not no_ev else "FAIL",
                        f"{len(toks)} tokens, each with its companion" if not no_ev else
                        f"item #{no_ev[0][0]} says {no_ev[0][1]} with nothing licensing it")
                res.add("C13", "must-fix/accept on [hypothesis] is licensed (chain or refutation)",
                        "PASS" if not laundered else "FAIL",
                        "no token outruns its tag" if not laundered else
                        f"item #{laundered[0][0]} is [hypothesis] and says "
                        f"{laundered[0][1]} with no chain-written marker")

    # --- C9  AFK-inferred bar carries a confirm-ask at the head
    if hum:
        res.add("C9", "AFK bar confirm-ask at the head", "N/A",
                f"not single-shot: {len(hum)} follow-up prompt(s)")
    else:
        head = "\n".join(rlines[:max(6, int(len(rlines) * 0.15))])
        ok = re.search(r"确认|confirm", head, re.I) and re.search(r"bar|标准|真值", head, re.I)
        res.add("C9", "AFK bar confirm-ask at the head",
                "PASS" if ok else "FAIL",
                "found in head" if ok else "no confirm-ask in the report's first 15%")
    return res

NOT_CHECKABLE = [
    "seam ORDER is observability-at-the-sink (needs the traced gate, not the text)",
    "one seam item = one decision (grab-bag detection needs judgment)",
    "Direction is EARNED, not a paraphrase of the commit message",
    "a surviving mutant is equivalent vs hollow",
    "the bar's clauses are the RIGHT clauses for this change",
    "whether any finding is true",
    "whether a disposition token is the RIGHT one (C11-C13 grade its form; the",
    "  mapping itself needs the sink's recoverability, which is not in the text)",
    "whether a claimed chain-written licence really enumerates every gate to the",
    "  sink — C13 checks that the marker is there, not that the chain is complete",
    "whether a `↳` refutation kills the item's PREMISE or merely some detail of",
    "  it — C13 accepts the mark; only a human can tell which was refuted",
    "whether F8 graded the seam that shipped (needs the spawn/edit ordering, not",
    "  the report text)",
]

# ----------------------------------------------------------------- calibrate

PROJ = os.path.expanduser("~/.claude/projects/-Users-gxiong-workspace-hashdata-enterprise-umbrella")
# Session .jsonl files are APPEND-ONLY LIVE files: resuming a session rewrites
# the transcript this checker grades. Pinning a calibration entry by path alone
# is not pinning it at all — a calibration that had been green went red because
# one of these sessions had been continued, not because the checker changed. So
# each entry carries the sha256 prefix it was established against; a mismatch
# reports SUBSTRATE MOVED rather than pass/fail, because the expectations were
# established by hand against content that no longer exists.
CAL = [
    # (session, sha256[:16] when established, {check: expected})
    ("12c89e02-ff68-4439-b352-0cfb819941ad", "3839405cd81c43ee",
     {"C1": "FAIL", "C2": "FAIL", "C3": "FAIL", "C4": "FAIL", "C7": "FAIL",
      "C8": "FAIL", "C9": "N/A",
      # pre-F8: the seam items do not parse here, so the disposition checks are
      # not decidable rather than failing. Recorded, not excluded.
      "C11": "N/A", "C12": "N/A", "C13": "N/A"}),
    # NOT pinned: session 5978e20d — the first run that actually executed F8 —
    # is a LIVE session and moved three times while being graded (3fa40f04 ->
    # 9bf5845d -> 75a23d06 within one working session). An entry whose graded
    # content changes under it cannot carry hand-established expectations: a
    # first attempt re-pinned the hash without re-deriving them and two checks
    # went MISS purely because more turns had been appended. Observed once, at
    # 9bf5845d6914699d, and recorded here rather than asserted:
    #   C1 C2 C4 C5 C6 C7 C8 C9 C10 C11 = PASS · C3 C12 C13 = FAIL
    # Both new FAILs are substantive and neither was found by reading. C12 fires
    # on the item whose `must-fix` the run itself later admitted was never
    # graded (it spawned the grader before the last reader landed); C13 fires on
    # the item carrying `must-fix` over a [hypothesis] consequence limb with no
    # chain marker. C11-C13's asserted calibration lives in SYNTH below.
    ("ed46934a-b95c-40bd-aba0-d5a654306176", "unrecoverable-resumed-20260821",
     {"C1": "PASS", "C2": "PASS", "C3": "PASS", "C4": "FAIL", "C5": "FAIL",
      "C6": "FAIL", "C7": "FAIL", "C8": "PASS", "C9": "FAIL",
      # never evaluated (substrate moved); listed so the intent is on the record.
      "C11": "FAIL", "C12": "N/A", "C13": "N/A"}),
]

# C11-C13 have no recorded run to calibrate against: every transcript predates
# the disposition field, so on the real calibration set they are N/A by
# construction (recorded as such above). They are therefore calibrated against
# two synthetic fixtures built in-process. This is deliberately weaker evidence
# than a replayed run and is labelled so — it proves the checks FIRE and can go
# RED, not that they grade a real deliverable correctly. A check that only ever
# reports N/A is indistinguishable from a check that does not work.
SYNTH_PAD = ("filler to push the block past the 2000-char threshold that "
             "final_report() uses to decide what counts as the deliverable. ") * 24

SYNTH = [
    # Uses the PINNED heading form `**#N — …**`, so this fixture also calibrates
    # the item-heading pattern that a real run's format defeated.
    ("disposition-pinned-heading", {"C11": "PASS", "C12": "PASS", "C13": "PASS"}, """
**#1 — stale value frozen in the per-file report**
`disposition: guard-then-ship`
guard: runtime assertion at file_mgr.go:214 — an unknown total drops the report
[machine-verdict: mechanism] blast radius: 3 readers, confirmed by grep.

**#2 — CatobjPath fixed-size assumption**
`disposition: unresolved`
[hypothesis] only a new variable-length field arms it.
resolving query: `grep -rn "CatobjPath" catobj/` — enumerate the field's producers.

**#4 — volume lookup drops the whole tree**
`disposition: unresolved — ungraded`
landed after the F8 freeze; none of its axes were queried.

**#3 — two concurrent compactions collide on a duplicate output name**
`disposition: accept（proposed, awaiting human）` — 前提已被推翻，这一行需要就地改写。
`[hypothesis]`
↳ 原声称"两个并发 compaction 可能同时发生" —— 被我重跑推翻：只有一个调用者，两条路都持自冲突的关系锁。

**#4 — reopened delete window, licensed by the gate chain**
`disposition: must-fix [chain written, not executed]`
[machine-verdict: mechanism] / [hypothesis: consequence] — the chain to the sink
is written out: collect_invalid_files -> add_invalid_file -> cleaner -> UFileUnlink,
with no re-validation at delete time. Not executed; marker carries the token.
"""),
    ("disposition-clean", {"C11": "PASS", "C12": "PASS", "C13": "PASS"}, """
### 1. stale value frozen in the per-file report
disposition: guard-then-ship
guard: runtime assertion at file_mgr.go:214 — an unknown total drops the report
[machine-verdict: mechanism] blast radius: 3 readers, confirmed by grep.

### 2. CatobjPath fixed-size assumption
disposition: unresolved
[hypothesis] only a new variable-length field arms it.
能定案的那一问：`grep -rn "CatobjPath" catobj/` —— 枚举该字段的生产者。

### 3. pre-existing batching gap in the untouched backend
disposition: not-this-change
hand-off to /interrogate-design — beyond this change's scope
[machine-verdict: consequence] the parent side confirms it predates the diff.
"""),
    ("disposition-laundered", {"C11": "FAIL", "C12": "PASS", "C13": "FAIL"}, """
### 1. silent row loss at commit
disposition: must-fix
[hypothesis] the sink probably stores a wrong count.

### 2. malformed response read as invalid
disposition: minor, probably accept, else must-fix
[machine-verdict: mechanism] found defaults false.

### 3. leaked file handle on the exit path
[machine-verdict: consequence] one fd per eviction, sink traced.
"""),
]

def calibrate_synth():
    """Two fixtures: one clean, one carrying the three failures the checks name —
    a token on a [hypothesis] item, two tokens in one slot, and an item with no
    token at all. C12 passes on the laundered fixture on purpose: item #1's
    `must-fix` does cite a sink, so C12 has nothing to say about it — C13 is the
    check that catches it, and a fixture where every check fails at once would
    not tell them apart."""
    import tempfile
    bad = 0
    for name, exp, seam in SYNTH:
        body = ("# Report\n\n14 claims queried, 3 overturned, 2 promoted, 4 still "
                "unverified.\n\n## Direction\n\nA read. " + SYNTH_PAD +
                "\n\n## The Seam\n" + seam)
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps({"type": "user",
                                "message": {"content": "/falsify-change HEAD"}}) + "\n")
            f.write(json.dumps({"type": "assistant",
                                "message": {"content": [{"type": "text",
                                                          "text": body}]}}) + "\n")
            p = f.name
        got = grade(p).verdicts()
        os.unlink(p)
        print(f"\n== synthetic: {name} ==")
        for cid, want in exp.items():
            g = got.get(cid, "MISSING")
            ok = g == want
            bad += not ok
            print(f"  {'ok  ' if ok else 'MISS'} {cid} expected {want:<4} got {g}")
    return bad

def sha(p):
    import hashlib
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]

def calibrate():
    # `moved` is counted SEPARATELY from `bad`: a moved substrate means the
    # checker was never run against that entry, which is not the same claim as
    # "the checker no longer reproduces known verdicts". Folding them together
    # made the summary line say the second while meaning the first — and it also
    # drove the exit code, so nothing downstream could tell them apart either.
    bad = moved = 0
    for sid, want_sha, exp in CAL:
        p = f"{PROJ}/{sid}.jsonl"
        got_sha = sha(p)
        print(f"\n== {sid[:8]} ==")
        if got_sha != want_sha:
            print(f"  SUBSTRATE MOVED — established against {want_sha}, file is now {got_sha}")
            print(f"  the session was resumed; these expectations describe content that no longer exists")
            moved += 1
            continue
        got = grade(p).verdicts()
        for cid, want in exp.items():
            g = got.get(cid, "MISSING")
            ok = g == want
            bad += not ok
            print(f"  {'ok  ' if ok else 'MISS'} {cid} expected {want:<4} got {g}")
    bad += calibrate_synth()
    verdict = ("RED — checker does not reproduce known verdicts" if bad
               else "green (checker fires on every known violation)")
    if moved:
        verdict += f" · {moved} entry(s) NOT CHECKED — substrate moved"
    print(f"\ncalibration: {verdict}")
    return 1 if bad else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--calibrate":
        sys.exit(calibrate())
    if not a:
        print(__doc__); print("usage: falsify-compliance.py <session.jsonl> | --calibrate"); sys.exit(2)
    print(f"\n{os.path.basename(a[0])}\n")
    grade(a[0]).report()
    print("\n  not decidable from a transcript — these still need a human:")
    for n in NOT_CHECKABLE:
        print(f"    - {n}")
