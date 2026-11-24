import re, difflib, sys
O = open(sys.argv[1]).read()
norm = lambda t: re.sub(r"\s+", " ", t).strip()
def sents(t): return [s.strip() for s in re.split(r"(?<=[.;])\s+(?=[A-Z\\$(])", norm(t)) if len(s.strip()) > 30]
OS = sents(O); OSset = set(OS)
def best(s):
    if s in OSset: return 1.0
    b = 0.0
    for o in OS:
        if abs(len(o) - len(s)) > 0.5 * len(s): continue
        m = difflib.SequenceMatcher(None, s, o, autojunk=False)
        if m.real_quick_ratio() <= b or m.quick_ratio() <= b: continue
        b = max(b, m.ratio())
    return b
def score(t):
    S = sents(t)
    if not S: return float("nan")
    r = [best(s) for s in S]; return sum(x > 0.9 for x in r) / len(S), sum(r) / len(r)
md = open("OVERLEAF_CHANGES.md").read()
parts = re.split(r"\n(?=### Item |## 1 · DONE)", md)
for p in parts:
    m = re.match(r"(?:### Item (\d+)|## (1) · DONE)(.*)", p)
    if not m: continue
    n = m.group(1) or m.group(2); head = m.group(3).strip()[:80]
    p = p.split("\n## ")[0]
    toks = re.split(r"```latex\n(.*?)\n```", p, flags=re.S); codes = toks[1::2]; between = toks[2::2]; out = []; i = 0
    while i < len(codes):
        if i + 1 < len(codes) and re.search(r"\bwith\b", between[i]) and len(between[i].strip()) < 40:
            so, sn = score(codes[i]), score(codes[i + 1]); i += 2
            out.append(f"old {so[0]:.0%}/{so[1]:.2f} new {sn[0]:.0%}/{sn[1]:.2f}")
        else:
            sn = score(codes[i]); i += 1
            out.append(f"add {sn[0]:.0%}/{sn[1]:.2f}" if sn == sn else "add n/a")
    print(f"item {n:>2}: {' ; '.join(out):70s} | {head}", flush=True)
