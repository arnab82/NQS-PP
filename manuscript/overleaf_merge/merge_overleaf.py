"""merge_overleaf.py OVERLEAF.tex OUT.tex -- Overleaf single-file main (theirs) + current local intro/theory/results (ours).
Per segment, line diff theirs vs ours; each differing hunk is classified by
  U = theirs side has lines found in NO local version (user/PI edit in Overleaf)
  C = ours side has lines not in the git base (<= 9731b56, 18 Nov 17:21) = our change since
  -> not U: take ours;  U and not C: take theirs;  U and C: CONFLICT (both kept, marked, listed).
"""
import re, sys, glob, difflib, subprocess, json
OV, OUT = sys.argv[1], sys.argv[2]
rd = lambda p: open(p).read()
gs = lambda c, f: subprocess.run(["git", "show", f"{c}:manuscript/{f}"], capture_output=True, text=True).stdout
FILES = ("introduction.tex", "theory_main.tex", "results-combined.tex", "theory-combined.tex", "results_appendix.tex", "results_discussion.tex", "results.tex", "theory.tex")
BASE = set()
for c in ("9731b56", "60a0b1a", "294a56b", "c303f4f", "1f55aab"):
    for f in FILES: BASE |= set(l.strip() for l in gs(c, f).splitlines())
# lines our logged items introduced (new/add blocks of OVERLEAF_CHANGES.md) -- always "ours changed"
md = rd("OVERLEAF_CHANGES.md"); ITEMNEW = set()
for blk in re.split(r"\n(?=### Item |## 1 · DONE)", md)[1:]:
    blk = blk.split("\n## ")[0]; toks = re.split(r"```latex\n(.*?)\n```", blk, flags=re.S); codes, betw = toks[1::2], toks[2::2]; i = 0
    while i < len(codes):
        if i + 1 < len(codes) and re.search(r"\bwith\b", betw[i]) and len(betw[i].strip()) < 40: ITEMNEW |= set(l.strip() for l in codes[i + 1].splitlines()); i += 2
        else: ITEMNEW |= set(l.strip() for l in codes[i].splitlines()); i += 1
ITEMNEW.discard("")
# state before our items (approx. the 18 Nov 18:30 upload): git base + earliest 19 Nov backups, minus item lines
ITEMS_SENT = set()
for l in ITEMNEW:
    for x in re.split(r"(?<=[.;:])\s+", l):
        if len(x.strip()) > 40: ITEMS_SENT.add(x.strip())
OVL = set(l.strip() for l in rd(OV).splitlines())
PRE = set(BASE) | OVL
for f in ("results-combined.tex.bak_20261119b", "theory-combined.tex.bak_20261119b", "introduction.tex.bak_20261120"): PRE |= set(l.strip() for l in rd(f).splitlines())
PRE -= ITEMNEW
def ours_changed(l):
    l = l.strip()
    return bool(l) and (l in ITEMNEW or l not in PRE or any(x in l for x in ITEMS_SENT))
ANY = set(BASE)
for f in glob.glob("*.tex") + glob.glob("*.bak*") + glob.glob("overleaf_upload/*.tex"):
    if "overleaf_main" not in f: ANY |= set(l.strip() for l in rd(f).splitlines())
O = rd(OV); I, T, R = rd("introduction.tex"), rd("theory_main.tex"), rd("results-combined.tex")
OURSLINES = set(l.strip() for l in (I + T + R).splitlines())
def cut(t, a, b): i = t.index(a); j = t.index(b, i); return i, j
SEP = "%==============================================================================\n% "
segs = [  # name, overleaf (start, end markers), ours (text, start, end markers)
  ("intro",   ("\\section{Introduction}", SEP + "Theory"),            (I, "\\section{Introduction}", "\\nocite")),
  ("theory",  ("\\section{Theory}", SEP + "Results"),                 (T, "\\section{Theory}", "\\nocite")),
  ("results", ("\\section{Results}", "\\nocite"),                     (R, "\\section{Results}", "\\nocite")),
  ("thapp",   ("\\section{Neural-network ground state: construction}", SEP + "Appendices: results"), (T, "\\section{Neural-network ground state: construction}", "\\end{document}")),
  ("resapp",  ("\\section{Extraction diagnostics}", "\\end{document}"), (R, "\\section{Extraction diagnostics}", "\\end{document}")),
]
out, pos, conflicts, stats = [], 0, [], {}
for name, (oa, ob), (txt, ua, ub) in segs:
    i, j = cut(O, oa, ob); ui, uj = cut(txt, ua, ub)
    out.append(O[pos:i]); pos = j
    th = O[i:j].rstrip("\n").split("\n"); us = txt[ui:uj].rstrip("\n").split("\n")
    sm = difflib.SequenceMatcher(None, [l.strip() for l in th], [l.strip() for l in us], autojunk=False)
    merged = []; st = dict(ours=0, theirs=0, conflict=0)
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal": merged += us[b1:b2]; continue
        tside, uside = th[a1:a2], us[b1:b2]
        U = any(l.strip() and l.strip() not in ANY for l in tside)
        C = any(ours_changed(l) for l in uside)
        if re.sub(r"\s+", " ", " ".join(tside)).strip() == re.sub(r"\s+", " ", " ".join(uside)).strip(): merged += tside; st["theirs"] += 1; continue
        if not C and not uside and any(l.strip() for l in tside) and all((not l.strip()) or (l.strip() in PRE and l.strip() not in OURSLINES) for l in tside):
            print(f"  [{name}] we deleted {sum(1 for l in tside if l.strip())} line(s): {' '.join(tside)[:110]!r}")
        if not C: merged += tside; st["theirs"] += 1            # we did not touch it: Overleaf wins (edits, deletions)
        elif not U: merged += uside; st["ours"] += 1            # only we changed it
        else:
            k = len(conflicts) + 1; st["conflict"] += 1
            conflicts.append(dict(k=k, seg=name, theirs="\n".join(tside), ours="\n".join(uside)))
            merged += [f"%<<<<<<< CONFLICT {k} OVERLEAF"] + tside + [f"%======= CONFLICT {k} LOCAL"] + uside + [f"%>>>>>>> CONFLICT {k}"]
    stats[name] = st; out.append("\n".join(merged) + "\n\n")
out.append(O[pos:])
open(OUT, "w").write("".join(out))
json.dump(conflicts, open(OUT + ".conflicts.json", "w"), indent=1)
print(stats); print(len(conflicts), "conflicts")
