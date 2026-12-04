#!/usr/bin/env python3
"""preview_weight_strip_6x6.py -- layout preview (user 2026-12-01): main band panel with the heat map of the LOWEST pole only, plus a strip
underneath on the same k axis: violet bar = weight of the lowest pole, black tick = total S(k) (sum of the rank-2 weights), log scale.
Data: 6x6 J2 = 0.5, interim 70 xx / 70 zz pool, t <= 0.30. Writes figures/J1J2/preview_j205_6x6_weightstrip.{pdf,png}."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps, protocol_bands as pb, paper_figures as pf
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D
PI = np.pi; L = 6; ps.apply()
P = pd.read_csv(os.path.join(pb.OUT, "poles", "j1j2_05_6_dec01_x70z70_t0.30_boot_r2.csv")); P0 = P[(P.real == 0) & (P.weight > 0)]
lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv"); lit = lit[lit.source.str.startswith("Ferrari")]
pts, xs, ticks = pb.path_points(L, pb.FBN)
ks = [((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) for m, n in pts]; isg = np.array([(m % L, n % L) == (0, 0) for m, n in pts])
def grp(kx, ky):
    for a, b in ((kx, ky), (ky, kx)):
        g = P0[np.isclose(P0.kx % (2 * PI), a, atol=1e-4) & np.isclose(P0.ky % (2 * PI), b, atol=1e-4)]
        if len(g): return g.drop_duplicates(["omega", "weight"])
    return P0.iloc[:0]
def look(T, kx, ky):
    for a, b in ((kx, ky), (ky, kx), ((-kx) % (2 * PI), ky), (kx, (-ky) % (2 * PI)), ((-ky) % (2 * PI), kx), (ky, (-kx) % (2 * PI))):
        q = T[np.isclose(T.kx % (2 * PI), a, atol=1e-3) & np.isclose(T.ky % (2 * PI), b, atol=1e-3)]
        if len(q): return q.omega.iloc[0]
    return np.nan
low, wlow, Stot = (np.full(len(pts), np.nan) for _ in range(3))
for i, ((kx, ky), g0) in enumerate(zip(ks, isg)):
    if g0: continue
    g = grp(kx, ky); fn = pb.lowest_soft if (np.isclose(kx, PI) and np.isclose(ky, PI)) else pb.lowest
    low[i] = fn(g); Stot[i] = g.weight.sum(); wlow[i] = g.weight[np.isclose(g.omega, low[i])].sum()
lan = np.array([np.nan if g else look(lit[lit.method == "Lanczos"], *k) for k, g in zip(ks, isg)])

fig = plt.figure(figsize=(ps.WIDTH_1COL - 0.22, 3.2)); gs = fig.add_gridspec(2, 2, height_ratios=[3, 1], width_ratios=[1, 0.045], hspace=0.08, wspace=0.05)
a = fig.add_subplot(gs[0, 0]); b = fig.add_subplot(gs[1, 0], sharex=a); cax = fig.add_subplot(gs[0, 1])
OMe = np.linspace(0, 3.2, 241); OM = 0.5 * (OMe[1:] + OMe[:-1]); Z = np.zeros((len(OM), len(pts)))
for i in range(len(pts)):
    if np.isfinite(low[i]): Z[:, i] = wlow[i] * np.exp(-0.5 * ((OM - low[i]) / 0.1) ** 2) / (0.1 * np.sqrt(2 * PI))   # lowest pole only
e = np.r_[xs[0], 0.5 * (xs[1:] + xs[:-1]), xs[-1]]; vmax = Z.max()
im = a.pcolormesh(e, OMe, np.maximum(Z, vmax * 1e-3), cmap=ps.SEQ, norm=LogNorm(vmin=vmax * 1e-3, vmax=vmax), shading="flat", rasterized=True)
a.plot(xs, np.where(isg, 0.0, lan), "-", color=ps.ON_REF, lw=1.0, zorder=3)
a.plot(xs, lan, ps.MK["ref"], ms=5.2, mfc="none", mec=ps.ON_REF, mew=1.1, zorder=7, clip_on=False)
pf.connect(a, xs, np.where(isg, 0.0, low))
a.plot(xs[~isg], low[~isg], ps.MK["ours"], color=ps.ON_OURS, ms=4.2, mec="white", mew=0.5, zorder=5, clip_on=False)
a.plot(xs[isg], 0 * xs[isg], ps.MK["ours"], ms=4.4, mfc="white", mec=ps.ON_OURS, mew=1.0, zorder=6, clip_on=False)
a.set_ylim(0, 2.2); a.set_ylabel(r"$\omega\,/\,J_1$"); a.tick_params(labelsize=6.8, labelbottom=False); a.grid(False)
a.set_title(r"$6\times6$, $J_2/J_1=0.5$ (preview: lowest pole + weight strip)", loc="left", fontsize=7.2)
cb = fig.colorbar(im, cax=cax); cb.set_label(r"lowest-pole weight (arb.)", fontsize=6.5); cb.ax.tick_params(labelsize=6)
wbar = 0.55 * np.min(np.diff(xs))
b.bar(xs[~isg], wlow[~isg], width=wbar, color=ps.ON_OURS, alpha=0.85, zorder=3)
b.plot(xs[~isg], Stot[~isg], "_", ms=9, mew=1.4, color=ps.ON_REF, zorder=4)
b.set_yscale("log"); b.set_ylim(0.05, 10); b.set_ylabel(r"weight", fontsize=7); b.tick_params(labelsize=6.5); b.grid(False)
lab = {"(π/2,π/2)": "Σ", "(0,π)": "X′"}; ps.kpath(b, ticks, [lab.get(l, l) for l in pb.FBL])
hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
      Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4.6, mfc="none", label="exact Lanczos"),
      Line2D([], [], color=ps.ON_OURS, lw=5, alpha=0.85, label="weight of the lowest line"),
      Line2D([], [], color=ps.ON_REF, ls="none", marker="_", ms=8, mew=1.4, label=r"total $S(\mathbf{k})$")]
b.legend(handles=hl, fontsize=6.2, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=2, frameon=False)
od = os.path.join(ps.FIGROOT, "J1J2")
for ext in ("pdf", "png"): fig.savefig(os.path.join(od, f"preview_j205_6x6_weightstrip.{ext}"), dpi=300, bbox_inches="tight")
print(pd.DataFrame(dict(x=np.round(xs, 2), low=np.round(low, 2), w_low=np.round(wlow, 3), S=np.round(Stot, 3))).to_string(index=False))
