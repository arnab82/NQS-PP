#!/usr/bin/env python3
"""fig_static_spread_all.py -- one appendix figure, every main-text system side by side (user 2026-11-24: "in a single figure for
all the systems, so that we can see if any difference is there"). Shows only what the other figures do not:
  row 1  static structure factor S(k) on the full Brillouin zone (shared log colour scale; bilayer: k_z = pi)
  row 2  |C(r, t) - C(r, 0)| at t = 0.30 in a 7x7 window around the source site (shared colour scale; bilayer: source layer)
  row 3  the same quantity against the distance |r| from the source, all systems on one plot (log scale)
C = C_iso = (2 C^xx + C^zz)/3 for the Heisenberg models, C^zz for the TFIM; tasks reaching t = 0.30, sample-weighted.
    python3 fig_static_spread_all.py -> figures/appendix/fig_static_spread.{pdf,png}
"""
import os, sys, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
PI, TM, W = np.pi, 0.30, 3                      # window: +-W sites around the source
S = os.path.expanduser("~/arnab/workspace/NQS-PP-study"); PD = os.path.expanduser("~/arnab/workspace/PP-Dynamics")

def pooled(files, N):
    num, den = None, 0.0
    for f in files:
        q = pd.read_csv(f, usecols=["time", "site", "Re", "Im", "n_samples"] + (["source_site"] if "tfim" in f else []))
        if "source_site" in q: q = q[q.source_site == 1]
        for col in ("time", "site", "Re", "Im", "n_samples"): q[col] = pd.to_numeric(q[col], errors="coerce")   # skip repeated header rows
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["site"] = q.site.astype(int)
        q["time"] = q.time.round(4); q = q[q.time <= TM + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.empty or q.time.max() < TM - 1e-9: continue
        t0 = q[q.time == 0.0].set_index("site"); tt = q[np.isclose(q.time, TM)].set_index("site")
        v = np.stack([(t0.Re + 1j * t0.Im).reindex(range(1, N + 1)).values, (tt.Re + 1j * tt.Im).reindex(range(1, N + 1)).values])
        n = float(q.n_samples.iloc[-1]); num = n * v if num is None else num + n * v; den += n
    return num / den                              # [t = 0, t = TM] x site

def system(tag, dirs, label, geo, L, iso=True, bil=False):
    pat = (lambda ch: f"nqs_corr_{ch}_*_t1_s*.csv") if iso else (lambda ch: "nqs_corr_*_t1_s*.csv")   # TFIM files carry no channel tag
    files = lambda ch: sorted({os.path.basename(f): f for d in dirs for f in glob.glob(os.path.join(d, pat(ch)))}.values())
    N = len(geo)
    C = (2 * pooled(files("xtx"), N) + pooled(files("ztz"), N)) / 3 if iso else pooled(files("ztz"), N)
    return dict(tag=tag, label=label, C=C, xy=geo, L=L, bil=bil)

def geom_file(path):
    g = pd.read_csv(path).sort_values("site"); out = g[["x", "y"]].values.astype(float)
    return np.c_[out, (g.basis.values - 1) if "basis" in g and g.basis.max() > 1 else np.zeros(len(g))]
def geom_w(path):
    g = pd.read_csv(path).drop_duplicates("site").sort_values("site"); return np.c_[g[["x", "y"]].values, np.zeros(len(g))]
def geom_snake(L):
    s = np.arange(L * L); y = s // L; x = np.where(y % 2 == 0, s % L, L - 1 - s % L); return np.c_[x, y, np.zeros(L * L)].astype(float)

P = os.path.join(H, "w")
SYS = [
    system("TFIM", [f"{PD}/NQS-PP-results/tfim_30x30_g3.044/results"], "TFIM\n" + r"$30\times30$", geom_snake(30), 30, iso=False),
    system("sq", [f"{S}/paper/Nov19-results/square_10x10_c8l4_cut2e-6_w8/results", f"{S}/paper/Nov19-results/square_10x10_c8l4_cut2e-6_w8/results_100k"],
           "2D Heisenberg\n" + r"$10\times10$", geom_file(f"{S}/paper/Nov19-results/square_10x10_c8l4_cut2e-6_w8/results/geometry_xtx_square_10x10_cut2e-6_w8_a8.csv"), 10),
    system("bil", [f"{S}/paper/FINAL-wed/pooled/bilayer_10x10/results"], "Heisenberg bilayer\n" + r"$2\times10\times10$, $k_z=\pi$",
           geom_file(f"{S}/paper/FINAL-wed/pooled/bilayer_10x10/results/geometry_xtx_bilayer_10x10_Jp1_cut1e-6_w8_a8.csv"), 10, bil=True),
    system("j02", [f"{S}/paper/FINAL-wed2/pooled/j1j2_8x8_J20.2/results"], r"$J_1$–$J_2$, $J_2/J_1=0.2$" + "\n" + r"$8\times8$", geom_w(f"{P}/j1j2_8.csv"), 8),
    system("j03", [f"{S}/paper/FINAL-wed2/pooled/j1j2_8x8_J20.3/results"], r"$J_1$–$J_2$, $J_2/J_1=0.3$" + "\n" + r"$8\times8$", geom_w(f"{P}/j1j2_8.csv"), 8),
    system("j05", [f"{S}/paper/NOV24-results/own/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results",
                   f"{S}/paper/NOV24-results/x/c8l4_pp1118/dyn_cut2e-6_w10/results",
                   f"{S}/paper/Nov25-result/Co-worker/c8l4_pp1118/dyn_cut2e-6_w10/results", f"{S}/paper/Nov25-result/quartz-bigred/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results"], r"$J_1$–$J_2$, $J_2/J_1=0.5$" + "\n" + r"$10\times10$", geom_w(f"{P}/j1j2_10.csv"), 10),   # j05 sources: newest last (25 Nov final)
]
ps.apply()
n = len(SYS); fig = plt.figure(figsize=(ps.WIDTH_2COL, 3.4))   # panel (c) removed (user 2026-11-26)
gs = fig.add_gridspec(2, n + 1, width_ratios=[1] * n + [0.06], hspace=0.45, wspace=0.12)
Sks, spreads, radial = [], [], []
for s in SYS:
    L = s["L"]; r = s["xy"][:, :2] - s["xy"][0, :2]; lay = s["xy"][:, 2]
    ks = 2 * PI * np.arange(L) / L - PI + 2 * PI / L
    sign = np.where(lay > 0, -1.0, 1.0) if s["bil"] else 1.0                                 # bilayer: k_z = pi
    Sk = np.array([[(s["C"][0] * sign * np.exp(1j * (kx * r[:, 0] + ky * r[:, 1]))).sum().real for kx in ks] for ky in ks])
    d = np.abs(s["C"][1] - s["C"][0]); keep = lay == 0
    rr = (r[:, :2] + L / 2) % L - L / 2                                                      # minimum image
    g = np.full((2 * W + 1, 2 * W + 1), np.nan)
    for (x, y), v in zip(rr[keep], d[keep]):
        if abs(x) <= W and abs(y) <= W: g[int(round(y)) + W, int(round(x)) + W] = v
    dist = np.hypot(rr[keep, 0], rr[keep, 1]); Sks.append((Sk, ks)); spreads.append(g); radial.append((dist, d[keep]))
vS = max(Sk.max() for Sk, _ in Sks); vD = max(np.nanmax(g) for g in spreads)
for i, s in enumerate(SYS):
    Sk, ks = Sks[i]; L = s["L"]
    a = fig.add_subplot(gs[0, i])
    imS = a.imshow(np.clip(Sk / Sk.max(), 3e-3, None), origin="lower", extent=[ks[0] - PI / L, ks[-1] + PI / L] * 2, cmap="Greens",
                   aspect="equal", norm=LogNorm(vmin=3e-3, vmax=1)); a.grid(False)
    a.set_xticks([0, PI]); a.set_yticks([0, PI]); a.set_xticklabels(["0", r"$\pi$"]); a.set_yticklabels(["0", r"$\pi$"] if i == 0 else [])
    a.set_title(s["label"], fontsize=6.4)
    if i == 0: a.set_ylabel(r"$k_y$"); a.text(-0.55, 1.18, r"$\bf(a)$ $S(\mathbf{k})/S_{\max}$", transform=a.transAxes, fontsize=7.2)
    a.set_xlabel(r"$k_x$", fontsize=6.6, labelpad=1)
    b = fig.add_subplot(gs[1, i])
    imD = b.imshow(np.clip(spreads[i], 3e-3, None), origin="lower", cmap="Purples", norm=LogNorm(vmin=3e-3, vmax=vD),
                   extent=[-W - 0.5, W + 0.5] * 2); b.grid(False)
    b.set_xticks([-W, 0, W]); b.set_yticks([-W, 0, W]); b.set_yticklabels([str(-W), "0", str(W)] if i == 0 else [])
    if i == 0: b.set_ylabel(r"$y$"); b.text(-0.55, 1.08, rf"$\bf(b)$ $|C(\mathbf{{r}},t)-C(\mathbf{{r}},0)|$, $t={TM:.2f}$", transform=b.transAxes, fontsize=7.2)
    b.set_xlabel(r"$x$", fontsize=6.6, labelpad=1)
cbS = fig.colorbar(imS, cax=fig.add_subplot(gs[0, n])); cbS.ax.tick_params(labelsize=6)
cbD = fig.colorbar(imD, cax=fig.add_subplot(gs[1, n])); cbD.ax.tick_params(labelsize=6)
for ax in fig.axes: ax.tick_params(labelsize=6.2)
out = os.path.join(ps.FIGROOT, "appendix", "fig_static_spread")
for e in ("pdf", "png"): fig.savefig(f"{out}.{e}", dpi=220, bbox_inches="tight")
print("wrote", out + ".pdf")
for s, (dist, v) in zip(SYS, radial):
    print(f"{s['tag']:4s} |dC| at |r| = 0, 1, 2: " + ", ".join(f"{np.mean(v[np.isclose(dist, u)]):.3g}" for u in (0, 1, 2)))
