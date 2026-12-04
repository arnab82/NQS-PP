#!/usr/bin/env python3
"""fig_j205_6x6_bands_x70z70.py (1 Dec, later: + windowed Lanczos = exact spectrum fitted the same way, filled diamonds; all exact peaks, open diamonds) -- 6x6 J1-J2, J2/J1 = 0.5 band figure in the paper's style (user 2026-12-01), from the interim 70 xx / 70 zz pool:
S(k, omega) heat map of the pooled rank-2 poles (t <= 0.30), PP-NQS lowest line with bootstrap bars, and the same-lattice references of
Ferrari & Becca 2018 Suppl. Fig. 5 drawn as lines: exact Lanczos lowest peak (solid, open diamonds) and VMC (dotted, open squares).
Inputs: out/poles/j1j2_05_6_dec01_x70z70_t0.30_boot_r2.csv, out/j1j2_05_6_dec01_x70z70_lines.csv (pool_j1j2_05_6_t030_dec01.py, NX=70 NZ=70).
Writes figures/J1J2/fig_j205_6x6_bands_x70z70.{pdf,png}."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps, protocol_bands as pb, paper_figures as pf
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
PI = np.pi; L = 6; TAG = os.environ.get("TAG", "j1j2_05_6_dec01_x70z70"); TM = float(os.environ.get("TMAX", "0.30"))
ps.apply()
P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{TAG}_t{TM:.2f}_boot_r2.csv"))
D = pd.read_csv(os.path.join(pb.OUT, f"{TAG}_lines.csv")); D = D[np.isclose(D.tmax, TM)]
lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv")
lit = lit[lit.source.str.startswith("Ferrari")]

def look(T, kx, ky, col):   # value at k or at a symmetry-equivalent momentum (C4v)
    for a, b in ((kx, ky), (ky, kx), ((-kx) % (2 * PI), ky), (kx, (-ky) % (2 * PI)), ((-ky) % (2 * PI), kx), (ky, (-kx) % (2 * PI))):
        q = T[np.isclose(T.kx % (2 * PI), a, atol=1e-3) & np.isclose(T.ky % (2 * PI), b, atol=1e-3)]
        if len(q): return q[col].iloc[0]
    return np.nan

MAIN = os.environ.get("MAIN", "1") == "1"   # user 2026-12-01: main-text version (one column, magenta windowed Lanczos, no pool details in the title)
fig, a = plt.subplots(figsize=(ps.WIDTH_1COL - 0.22, 2.5) if MAIN else (ps.WIDTH_1COL * 1.35, 2.75))
im, xs, ticks, _ = pf.heat_poles(a, P, L, pb.FBN, 3.2)
pts = pb.path_points(L, pb.FBN)[0]
ks = [((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) for m, n in pts]
isg = np.array([(m % L, n % L) == (0, 0) for m, n in pts])
low = np.array([np.nan if g else look(D, kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
err = np.array([np.nan if g else look(D, kx, ky, "sd") for (kx, ky), g in zip(ks, isg)])
lan = np.array([np.nan if g else look(lit[lit.method == "Lanczos"], kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
vmc = np.array([np.nan if g else look(lit[lit.method == "VMC"], kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
# windowed Lanczos (user 2026-12-01): exact C(k,t) rebuilt from the digitized Lanczos intensity profile, fitted with the same window and rank-2 code;
# bars = 16-84 % over replicas with the 70/70 pool's noise (poles/synfull70_t0.30_boot_r2.csv; synfull ids 0..8 = SYN below)
SYN = [(2*PI/3, PI/3), (PI, 0), (PI, PI/3), (PI, 2*PI/3), (PI, PI), (2*PI/3, 2*PI/3), (PI/3, PI/3), (0, PI/3), (0, 2*PI/3)]
Q = pd.read_csv(os.path.join(pb.OUT, "poles", f"{os.environ.get('SYNTAG', 'synfull70')}_t{TM:.2f}_boot_r2.csv")); wrows = []
for i, (kx, ky) in enumerate(SYN):
    g = Q[np.isclose(Q.kx, i)]; fn = pb.lowest_soft if (kx, ky) == (PI, PI) else pb.lowest
    v = np.array([fn(h) for _, h in g[g.real > 0].groupby("real")])
    wrows.append(dict(kx=kx, ky=ky, c=fn(g[g.real == 0]), lo=np.nanpercentile(v, 16), hi=np.nanpercentile(v, 84)))
W = pd.DataFrame(wrows)
win = np.array([[np.nan] * 3 if g else [look(W, kx, ky, c) for c in ("c", "lo", "hi")] for (kx, ky), g in zip(ks, isg)])
LZ = {(PI, 0): [0.78, 1.33], (2 * PI / 3, PI / 3): [1.45, 2.1]}   # higher exact peaks (pb.LANCZOS6), drawn as extra open diamonds
hi_x, hi_y = [], []
for x_, (kx, ky), g in zip(xs, ks, isg):
    if g: continue
    for (a_, b_), vals in LZ.items():
        if any(np.isclose([kx, ky], p, atol=1e-6).all() for p in ((a_, b_), (b_, a_), (0.0, a_) if b_ == 0 else (a_, b_))):
            hi_x += [x_] * (len(vals) - 1); hi_y += vals[1:]
DX = 0.0   # user 2026-12-01: all markers on the momentum itself; open (unfilled) exact-Lanczos and VMC markers on top so nothing is hidden
a.plot(xs, np.where(isg, 0.0, lan), "-", color="#b5410f", lw=1.2, zorder=3)   # exact Lanczos dark orange (user 2026-12-02)   # through Γ at 0, as the PP-NQS line (user 2026-12-01)
pass   # exact Lanczos as a line only (user 2026-12-01)
if os.environ.get("HIGHER", "0") == "1": a.plot(hi_x, hi_y, ps.MK["ref"], ms=4.6, mfc="white", mec=ps.ON_REF, mew=1.1, zorder=4, clip_on=False)   # higher exact levels: off by default (user 2026-12-01)
a.plot(xs[~isg] - DX, win[~isg, 0], ps.MK["ref"], color=ps.ALT, mec=ps.INK, mew=0.6, ms=4.4, zorder=5, clip_on=False)   # magenta = same data, another analysis; no bars
a.plot(xs, np.where(isg, 0.0, vmc), ":", color=ps.ON_REF, lw=1.2, zorder=3)   # through Γ at 0; VMC black (user 2026-12-02)
a.plot(xs, vmc, ps.MK["ref2"], ms=4.4, mfc="none", mec=ps.ON_REF, mew=1.0, zorder=6, clip_on=False)
pf.connect(a, np.where(isg, xs, xs + DX), np.where(isg, 0.0, low))   # the line follows the shifted dots
a.plot(xs[~isg] + DX, low[~isg], ps.MK["ours"], color=ps.ON_OURS, ms=4.2, mec="white", mew=0.5, zorder=5, clip_on=False)   # no error bars (user 2026-12-01)
a.plot(xs[isg], 0 * xs[isg], ps.MK["ours"], ms=4.4, mfc="white", mec=ps.ON_OURS, mew=1.0, zorder=6, clip_on=False)
lab = {"(π/2,π/2)": "Σ", "(0,π)": "X′"}
ps.kpath(a, ticks, [lab.get(l, l) for l in pb.FBL]); a.grid(False); a.set_ylim(0, 3.2)
a.set_ylabel(r"$\omega\,/\,J_1$"); a.tick_params(labelsize=6.8)
a.set_title(r"$6\times6$, $J_2/J_1=0.5$" if MAIN else rf"$6\times6$, $J_2/J_1=0.5$, $t\leq{TM:.2f}$ ({os.environ.get('NTASK', '70')} xx / {os.environ.get('NTASK', '70')} zz tasks)", loc="left", fontsize=7.5)
hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
      Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.4, mfc="white", mec=ps.ON_OURS, label=r"$\Gamma$ (no weight)"),
      Line2D([], [], color="#b5410f", ls="-", lw=1.2, label="exact Lanczos" if MAIN else "exact Lanczos (line: lowest level)"),
      Line2D([], [], color=ps.ALT, ls="none", marker=ps.MK["ref"], ms=4.4, mec=ps.INK, mew=0.6, label=rf"exact, fitted as PP-NQS ($t\leq{TM:.2f}$)"),
      Line2D([], [], color=ps.ON_REF, ls=":", lw=1.2, marker=ps.MK["ref2"], ms=4.0, mfc="none", label="VMC")]
hl = [hl[0], hl[2], hl[1], hl[3], hl[4]] if MAIN else hl   # MAIN, column-major in 2 columns: (PP-NQS, Lanczos, Γ) | (windowed, VMC)
a.legend(handles=hl, fontsize=6.5 if MAIN else 5.9, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False,
         handlelength=2.2, columnspacing=1.0, handletextpad=0.5)
cb = fig.colorbar(im, ax=a, pad=0.02, fraction=0.05); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=7); cb.ax.tick_params(labelsize=6)
od = os.path.join(ps.FIGROOT, "J1J2"); os.makedirs(od, exist_ok=True)
nm = ("fig_j205_6x6_bands_main" if MAIN else "fig_j205_6x6_bands_x70z70") + os.environ.get("NAME_SFX", "")
for e in ("pdf", "png"): fig.savefig(os.path.join(od, f"{nm}.{e}"), dpi=300 if MAIN else 220, bbox_inches="tight")
print("wrote", os.path.join(od, f"{nm}.pdf"))
print(pd.DataFrame(dict(x=np.round(xs, 2), ours=np.round(low, 2), sd=np.round(err, 2), windowed=np.round(win[:, 0], 2), lanczos=np.round(lan, 2), vmc=np.round(vmc, 2))).to_string(index=False))
