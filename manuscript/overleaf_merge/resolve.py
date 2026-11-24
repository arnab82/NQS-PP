import re, sys
p_in, p_out = sys.argv[1], sys.argv[2]; s = open(p_in).read()
def fix3(local):   # Fig. 1 caption: ours, with the user's "stochastic analytic continuation"
    return local.replace("QMC followed by maximum-entropy continuation", "QMC followed by stochastic analytic continuation")
def fix1(local):
    return local.replace("For the dynamics this means that", "For the dynamics, this means that")
def fix2(over, local):
    o = over.split("\n"); l = local.split("\n"); return "\n".join(o[:2] + [l[2]])
O_, L_ = (lambda o, l: o), (lambda o, l: l)
RULE = {1: lambda o, l: fix1(l), 2: fix2, 3: lambda o, l: fix3(l), 4: L_, 5: O_, 6: O_, 7: O_, 8: L_, 9: L_, 10: L_}
pat = re.compile(r"%<<<<<<< CONFLICT (\d+) OVERLEAF\n(.*?)\n?%======= CONFLICT \1 LOCAL\n(.*?)\n?%>>>>>>> CONFLICT \1", re.S)
s, n = pat.subn(lambda m: RULE[int(m.group(1))](m.group(2), m.group(3)), s)
assert "CONFLICT" not in s
# our deletions: intro TDVP placeholder (item 22), fig:square-heat (item 27)
lines = s.split("\n"); lines = [l for l in lines if not l.startswith("Benchmarks against TDVP on the same lattices quantify this crossover \\tov[")]; s = "\n".join(lines)
i = s.find("\\includegraphics[width=\\linewidth]{Heisenberg/fig_square_heatmaps.pdf}")
if i > 0:
    a = s.rfind("\\begin{figure*}", 0, i); b = s.index("\\end{figure*}", i) + len("\\end{figure*}\n"); assert "fig:square-heat" in s[a:b]; s = s[:a] + s[b:]
# typos in the Overleaf text
for a, b in (("$t=0.30$, and and the dominant", "$t=0.30$, and the dominant"),
             ("$|\\omega|\\lesssim0.2\\,J$;weight and lies within $|\\omega|\\lesssim0.2\\,J$;", "$|\\omega|\\lesssim0.2\\,J$;"),
             ("the flatness of the curve is main feature here", "the flatness of the curve is the main feature here")):
    k = s.count(a); s = s.replace(a, b); print(f"typo fix x{k}: {b[:50]}")
open(p_out, "w").write(s); print(n, "conflicts resolved")
