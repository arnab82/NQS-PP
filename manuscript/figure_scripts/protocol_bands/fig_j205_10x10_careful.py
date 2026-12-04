#!/usr/bin/env python3
"""fig_j205_10x10_careful.py -- 10x10 J1-J2, J2/J1 = 0.5 (user 2026-11-30): PP-NQS against the two closest published spectra only,
VMC on 12x12 (Yu et al. 2018, Fig. 3b) and iPEPS on the infinite lattice at D = 3, 4 (Tu et al. 2024, Fig. 5), plus the S = 1 gap
at M on the same 10x10 lattice (Chen & Heyl 2024). 22x22 VMC left out (user). Momentum grids differ (pi/5, pi/6, pi/8, pi/4), so only
X and M coincide; elsewhere each reference is interpolated linearly along the straight path segment to our momenta (no extrapolation).
Writes figures/J1J2/fig_j205_10x10_careful.{pdf,png} and prints the table."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis"))
import paper_style as ps, protocol_bands as pb
import matplotlib.pyplot as plt
from fig_j205_literature import xpos, ticks_lab, ours10, GREEN, MAG
from fb_path import NODES
PI = np.pi; LIT = "/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5"
lit = pd.read_csv(os.path.join(LIT, "digitized", "lit_j205_peaks.csv")); lit["x"] = [xpos(a, b) for a, b in zip(lit.kx, lit.ky)]
yu = lit[lit.source.str.startswith("Yu") & lit.omega.notna()].sort_values("x")
tu = lit[lit.source.str.startswith("Tu")]                                   # Gamma included (iPEPS lowest excited state at k = 0)
t3, t4 = tu[tu.D == 3].sort_values("x"), tu[tu.D == 4].sort_values("x")
d10 = ours10().sort_values("x")
CH = pd.read_csv(os.path.join(LIT, "literature", "chen_heyl_2024_gap_M_J2_0.5.csv"), comment="#"); gM = CH[CH.L == 10].Delta.iloc[0]
tk = [0.0]
for p, q in zip(NODES[:-1], NODES[1:]): tk.append(tk[-1] + np.hypot(q[0] - p[0], q[1] - p[1]))
def interp(ref, x):
    """linear interpolation inside one path segment only, between two reference points that bracket x (no extrapolation)"""
    seg = np.searchsorted(tk, x, side="right") - 1; lo, hi = tk[max(seg, 0)] - 1e-9, tk[min(seg + 1, len(tk) - 1)] + 1e-9
    r = ref[(ref.x >= lo) & (ref.x <= hi)]
    ex = r[np.isclose(r.x, x, atol=1e-6)]
    if len(ex): return ex.omega.iloc[0], "same k"
    left, right = r[r.x < x], r[r.x > x]
    if left.empty or right.empty: return np.nan, ""
    a, b = left.iloc[-1], right.iloc[0]
    return a.omega + (b.omega - a.omega) * (x - a.x) / (b.x - a.x), "interp"
fig, a = plt.subplots(figsize=(ps.WIDTH_1COL * 1.45, 2.9))
def dotted(ref, col, gap):
    """dotted line through the reference points, broken where neighbours are farther apart than one grid step (missing points, Gamma)"""
    x, y = ref.x.values, ref.omega.values; brk = np.where(np.diff(x) > gap)[0] + 1
    for xs_, ys_ in zip(np.split(x, brk), np.split(y, brk)):
        if len(xs_) > 1: a.plot(xs_, ys_, ":", color=col, lw=1.2, zorder=6)
dotted(t3, MAG, 0.6); dotted(yu, "black", 0.8)
a.plot(t3.x, t3.omega, "^", ms=4.6, mfc="none", mec=MAG, mew=1.0, zorder=3, label=r"iPEPS, infinite lattice, $D=3$ ($16\times16$ patch) [Tu et al. 2024]")
a.plot(t4.x, t4.omega, "^", ms=5.0, color=MAG, zorder=3, label=r"iPEPS, infinite lattice, $D=4$ ($8\times8$ patch; only $\Gamma$, X, M)")
a.plot(yu.x, yu.omega, "s", ms=5.4, mfc="white", mec="black", mew=1.1, zorder=7, label=r"VMC ($Z_2$ RVB), $12\times12$ [Yu et al. 2018]")
a.plot([xpos(PI, PI)], [gM], "*", ms=9, mfc="white", mec="black", mew=1.1, zorder=6, clip_on=False, label=r"NQS, $S{=}1$ gap at M, $10\times10$ [Chen & Heyl 2024]")
import paper_figures as pf
P10 = pd.read_csv(os.path.join(pb.OUT, f"{os.environ.get('J10POOL', 'pool_thu')}_T040", "j1j2_05_10c_iso_t0.40_boot_r2.csv"))
c0 = P10[(P10.real == 0) & (P10.weight > 0)]; keep = []                    # lowest line only: one pole per momentum
for (kx_, ky_), g in c0.groupby([c0.kx.round(6), c0.ky.round(6)]):
    isM = np.isclose(kx_ % (2 * PI), PI, atol=1e-4) and np.isclose(ky_ % (2 * PI), PI, atol=1e-4)
    w0 = (pb.lowest_soft if isM else pb.lowest)(g)
    if np.isfinite(w0): keep.append(g[np.isclose(g.omega, w0)].head(1))
P10 = pd.concat(keep)
im, _, _, _ = pf.heat_poles(a, P10, 10, pb.FBN, 2.0)
a.plot([xpos(0, 0)], [0.0], "o", ms=5.0, mfc="white", mec=ps.ON_OURS, mew=1.2, zorder=8, clip_on=False, label=r"$\Gamma$ (no weight)")
ln = pd.concat([d10[["x", "w"]], pd.DataFrame({"x": [xpos(0, 0)], "w": [0.0]})]).sort_values("x")   # through Gamma at 0, as the paper band figures
a.plot(ln.x, ln.w, "-", color=ps.ON_OURS, lw=1.3, zorder=8)
a.plot(d10.x, d10.w, "o", color=ps.ON_OURS, ms=5.0, mec="white", mew=0.7, zorder=9, label=r"PP-NQS, $10\times10$, lowest line ($t\leq0.40$)")
cb = fig.colorbar(im, ax=a, fraction=0.035, pad=0.02); cb.set_label(r"PP-NQS lowest line, $10\times10$", fontsize=6.3); cb.ax.tick_params(labelsize=5.8)
a.plot([], [], " ", label=r"(iPEPS at $\Gamma$ and M $\to 0$ as $D\to\infty$)")
ticks_lab(a, 2.0); a.grid(False); a.set_ylabel(r"$\omega/J_1$"); a.set_title(r"$J_2/J_1=0.5$: $10\times10$ against $12\times12$ and $\infty$", fontsize=7.5, loc="left")
a.legend(fontsize=5.8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False); a.tick_params(labelsize=6.8)
od = os.path.join(ps.FIGROOT, "J1J2"); fig.savefig(os.path.join(od, "fig_j205_10x10_careful.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, "fig_j205_10x10_careful.png"), dpi=200, bbox_inches="tight")
print(f"{'k':14s} {'PP-NQS 10x10':>13s} {'VMC 12x12':>14s} {'iPEPS D=3':>14s} {'iPEPS D=4':>14s}")
for _, r in d10.iterrows():
    y, yk = interp(yu, r.x); p3, k3 = interp(t3, r.x); p4, k4 = interp(t4, r.x); p4 = p4 if k4 == "same k" else np.nan   # D = 4 has three points: same k only
    f = lambda v, k: f"{v:.2f} ({k})" if np.isfinite(v) else "-"
    print(f"({r.kx/PI:.1f},{r.ky/PI:.1f})π    {r.w:.2f}({r.sd*100:.0f})   {f(y,yk):>14s} {f(p3,k3):>14s} {f(p4,k4):>14s}")
print(f"M: S=1 gap on 10x10 (Chen & Heyl) {gM:.3f}")
