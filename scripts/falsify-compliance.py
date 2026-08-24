#!/usr/bin/env python3
"""Mechanical compliance checker for /falsify-change transcripts.

Dev-only. Reads a Claude Code session .jsonl and grades the run against the
subset of falsify-change's rules that are decidable from the transcript alone.

FROZEN SPEC (two post-hoc corrections, 2026-08-24, disclosed in the A/B report:
match a renamed `Wall` register, and count provenance LINES rather than the ↳
character — a tally saying "each is marked ↳" was counting as a mark. Both are
vocabulary/counting corrections, not behavioural bars, and the calibration set
still reproduces every hand-established verdict.) This checker was written from the arm-A skill's rules, before any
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
    """The deliverable is every big text block from the first one onward — a run
    that shipped a report plus an errata still made the human read both."""
    big = [(i, t) for i, t in texts(ev) if len(t) > 2000]
    if not big:
        return None, ""
    return big[0][0], "\n\n".join(t for _, t in big)

def f2_deadline(ev):
    """Anything F2 owes must land before the readers run — or, when no reader was
    spawned, before the first big text block starts being written."""
    a = agent_calls(ev)
    b = [i for i, t in texts(ev) if len(t) > 2000]
    cands = ([a[0][0]] if a else []) + ([b[0]] if b else [])
    return min(cands) if cands else None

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

def section_matching(report, pat):
    for lvl, title, body in sections(report):
        if re.search(pat, title, re.I):
            return title, body
    return None, None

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
EVIDENCE = re.compile(r"\bM\d+\b|FAILED|ERROR|panic|变异|mutant|red on parent|见红|翻红|exit code", re.I)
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
    title, wall = section_matching(report, r"\bwall\b|绿墙")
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
        # --- C8  hygiene (restores, cluster cycles) reported outside the wall
        hy = [l for l in wall if re.search(r"RESTORED|还原|复原|restore|cycled", l, re.I)]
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
        split = prov < X and any(
            re.search(r"draft|草稿", l) and re.search(rf"\b{prov}\b", l) for l in rlines)
        res.add("C5", "tally reconciles with provenance marks",
                "PASS" if (prov == X or split) else "FAIL",
                f"tally says {X} overturned, {prov} '↳' line(s)" +
                ("" if prov == X else
                 f" — split stated: {prov} reached the draft" if split else
                 " — no stated split, so a correction went unmarked"))

    # --- C6  ledger verdict column uses the closed vocabulary
    ltitle, led = section_matching(report, r"bar-coverage|coverage ledger|账本|ledger")
    if led is None:
        res.add("C6", "ledger verdicts use closed vocabulary", "FAIL", "no ledger section")
    else:
        rows = table_rows(led)
        allow = [w for ws in VERDICT_TOKENS.values() for w in ws]
        bad = [r for r in rows if len(r) < 3 or
               not any(w.lower() in r[2].lower() for w in allow)]
        res.add("C6", "ledger verdicts use closed vocabulary",
                "PASS" if rows and not bad else "FAIL",
                f"{len(rows)-len(bad)}/{len(rows)} rows" +
                (f"; prose cell: {bad[0][2][:44]!r}" if bad else ""))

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
        res.add("C7", "parent-side query run (and by F2)",
                "PASS" if early else "FAIL",
                f"{len(pq)} query(s), first at ev{first}" +
                ("" if early else f" — past the F2 deadline (ev{dl}), so it landed late"))

    # --- C10 a rank claim inside a non-leading seam item is a confession
    RANK = re.compile(r"outranks?|应排在|更该排在|belongs (?:higher|above)|ranks? (?:above|higher)", re.I)
    ITEM = re.compile(r"^\s{0,3}(?:#{3,4}\s*|\*\*)\d+[.、)]")
    # Items are often `###` headings, which the section splitter has already
    # consumed — so slice the RAW lines between the seam heading and the next
    # heading at its own level or above. A parse that finds zero items is a
    # vacuous pass, so it reports FAIL-to-parse rather than PASS.
    sh = next((i for i, l in enumerate(rlines)
               if HEAD.match(l) and re.search(r"seam", HEAD.match(l).group(2), re.I)), None)
    if sh is None:
        res.add("C10", "no rank claim inside a trailing seam item", "N/A", "no seam heading")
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
      "C8": "FAIL", "C9": "N/A"}),
    ("ed46934a-b95c-40bd-aba0-d5a654306176", "unrecoverable-resumed-20260821",
     {"C1": "PASS", "C2": "PASS", "C3": "PASS", "C4": "FAIL", "C5": "FAIL",
      "C6": "FAIL", "C7": "FAIL", "C8": "PASS", "C9": "FAIL"}),
]

def sha(p):
    import hashlib
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]

def calibrate():
    bad = 0
    for sid, want_sha, exp in CAL:
        p = f"{PROJ}/{sid}.jsonl"
        got_sha = sha(p)
        print(f"\n== {sid[:8]} ==")
        if got_sha != want_sha:
            print(f"  SUBSTRATE MOVED — established against {want_sha}, file is now {got_sha}")
            print(f"  the session was resumed; these expectations describe content that no longer exists")
            bad += 1
            continue
        got = grade(p).verdicts()
        for cid, want in exp.items():
            g = got.get(cid, "MISSING")
            ok = g == want
            bad += not ok
            print(f"  {'ok  ' if ok else 'MISS'} {cid} expected {want:<4} got {g}")
    print(f"\ncalibration: {'RED — checker does not reproduce known verdicts' if bad else 'green (checker fires on every known violation)'}")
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
