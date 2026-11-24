#!/usr/bin/env python3
"""pending_changes.py BASE OURS LIVE OUT.md -- which of our edits (BASE -> OURS) are not yet in the live Overleaf file (LIVE).
Hunks of the line diff BASE -> OURS are classified against LIVE (comment lines stripped, whitespace collapsed, sentence level):
  APPLIED   every new sentence is in LIVE and no removed sentence is left
  PENDING   the old text is still in LIVE and the new text is not          -> paste block (find old / replace with new)
  YOURS     neither: you changed this passage differently                  -> both versions shown for a manual decision
Writes OUT.md in document order with the section path of every hunk."""
import re, sys, difflib
BASE, OURS, LIVE, OUT = sys.argv[1:5]
rd = lambda p: open(p).read().split("\n")
b, o = rd(BASE), rd(OURS)
live_lines = [l for l in rd(LIVE) if not l.lstrip().startswith("%")]
norm = lambda t: re.sub(r"\s+", " ", t).strip()
LIVE_N = norm(" ".join(live_lines))
def sents(lines):
    t = norm(" ".join(l for l in lines if not l.lstrip().startswith("%")))
    return [s.strip() for s in re.split(r"(?<=[.;:}])\s+(?=[A-Z\\$(])", t) if len(s.strip()) >= 25]
def frac_in(ss): return (sum(s in LIVE_N for s in ss) / len(ss)) if ss else None
HEAD = re.compile(r"\\(section|subsection|subsubsection|paragraph)\*?\{(.+?)\}")
def path_at(i):
    sec = sub = par = ""
    for l in o[:i + 1]:
        m = HEAD.search(l)
        if not m or l.lstrip().startswith("%"): continue
        k, v = m.group(1), m.group(2)[:70]
        if k == "section": sec, sub, par = v, "", ""
        elif k in ("subsection", "subsubsection"): sub, par = v, ""
        else: par = v
    return " › ".join(x for x in (sec, sub, par) if x)
rows = []
for op, b1, b2, o1, o2 in difflib.SequenceMatcher(None, [norm(x) for x in b], [norm(x) for x in o], autojunk=False).get_opcodes():
    if op == "equal": continue
    old, new = b[b1:b2], o[o1:o2]
    if not any(norm(x) for x in old + new): continue
    so, sn = sents(old), sents(new)
    only_old = [s for s in so if s not in sn]; only_new = [s for s in sn if s not in so]
    fo, fn = frac_in(only_old), frac_in(only_new)
    if (fn is None or fn >= 0.8) and (fo is None or fo <= 0.2): st = "APPLIED"
    elif (fo is not None and fo >= 0.8) or (fo is None and fn is not None and fn <= 0.2): st = "PENDING"
    else: st = "YOURS"
    if not only_old and not only_new: st = "APPLIED"            # formatting-only hunk
    anchor = next((norm(x) for x in reversed(o[max(0, o1 - 3):o1]) if norm(x) and not x.lstrip().startswith("%")), "")
    rows.append((o1 + 1, path_at(o1), st, old, new, anchor))
with open(OUT, "w") as f:
    cnt = {k: sum(r[2] == k for r in rows) for k in ("PENDING", "YOURS", "APPLIED")}
    f.write(f"# Changes still to make in Overleaf (live file {LIVE.split('/')[-1]})\n\n{cnt['PENDING']} pending, {cnt['YOURS']} where you edited the same passage, {cnt['APPLIED']} already in Overleaf.\n\n")
    for ln, path, st, old, new, anchor in rows:
        if st == "APPLIED": continue
        f.write(f"## [{st}] {path}  (merged file line {ln})\n\n")
        if any(norm(x) for x in old):
            f.write("Find (old text):\n\n```latex\n" + "\n".join(old).strip() + "\n```\n\n")
            f.write(("Replace with:\n\n```latex\n" + "\n".join(new).strip() + "\n```\n\n") if any(norm(x) for x in new) else "Delete it.\n\n")
        else:
            f.write(f"Insert after the line\n\n> {anchor[:200]}\n\n```latex\n" + "\n".join(new).strip() + "\n```\n\n")
    f.write("## Overview (all hunks)\n\n| merged line | section | status |\n|---|---|---|\n")
    for ln, path, st, *_ in rows: f.write(f"| {ln} | {path} | {st} |\n")
print({k: sum(r[2] == k for r in rows) for k in ("PENDING", "YOURS", "APPLIED")})
for ln, path, st, *_ in rows:
    if st != "APPLIED": print(f"{st:8s} {ln:5d}  {path}")
