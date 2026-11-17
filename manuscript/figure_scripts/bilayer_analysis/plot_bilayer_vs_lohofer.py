#!/usr/bin/env python3
"""plot_bilayer_vs_lohofer.py -- bilayer J⊥ = J: PP-NQS (C4v α = 8 state, L×L×2, t ≤ 1.2/J by default; TJ, POLES, OSUF env) vs the QMC of Lohöfer et al.,
PRB 92, 245137 (2015), Fig. 3 (2×20×20, digitized from the vector figure: NQS-PP/paper/2_square_bilayer/digitized/).
Their path Γ–X–M–Γ with equal-length segments (10 QMC steps each); our momenta placed at the same fractions (C4v images
of the Ferrari–Becca-path momenta). Top: lowest line (rank 2, ≥ 20 % weight) with bootstrap σ, connected; QMC open
circles; bare linear spin waves dashed. Bottom: integrated weight S(k) = C(k, t = 0), normalised as in the paper:
k_z = 0 by S(π,π,0), k_z = π by S(0,0,π); ours with bootstrap σ.  C+ = k_z = 0 ("symmetric"), C− = k_z = π.
    python3 plot_bilayer_vs_lohofer.py [L=6]
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
L = int(sys.argv[1]) if len(sys.argv) > 1 else 6; PI = np.pi
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, f"c8l4_{L}x{L}"); P = os.path.join(D, os.environ.get("POLES", "poles"))
TJ = os.environ.get("TJ", "1.2"); OS = os.environ.get("OSUF", "")       # fit window t·J (label only) and output suffix
DE = {6: "+0.063 %", 8: "+0.110 %"}.get(L, "")                            # E/N vs our SSE QMC (check.txt)
Q = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv")
def pos(kx, ky):                                      # Γ–X–M–Γ in units of 10 steps per segment; None if off the path
    a, b = sorted([abs(kx), abs(ky)], reverse=True)   # C4v representative 0 ≤ b ≤ a ≤ π
    if np.isclose(b, 0): return 10 * a / PI
    if np.isclose(a, PI): return 10 + 10 * b / PI
    if np.isclose(a, b): return 20 + 10 * (1 - a / PI)
    return None
def sw(kx, ky, ch):
    g = (np.cos(kx) + np.cos(ky)) / 2; s = -1 if ch == "Cminus" else 1
    return 0.5 * np.sqrt(max(25 - (4 * g + s) ** 2, 0))
def k_at(i):
    return (i * PI / 10, 0) if i <= 10 else ((PI, (i - 10) * PI / 10) if i <= 20 else ((30 - i) * PI / 10,) * 2)
def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= 0.20).values & (g.omega > 0.05).values]
    return c.omega.min() if len(c) else np.nan
CH = {"Cplus": (0.0, "C+  (k_z = 0)", "#D55E00", (PI, PI)), "Cminus": (PI, "C−  (k_z = π)", "#0072B2", (0.0, 0.0))}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(2, 2, figsize=(12, 7.6), sharex=True, gridspec_kw={"height_ratios": [1.5, 1], "hspace": 0.08, "wspace": 0.18})
ii = np.linspace(0, 30, 600)
for c_, (ch, (kz, lab, col, kref)) in enumerate(CH.items()):
    a, w = axs[0, c_], axs[1, c_]
    a.plot(ii, [sw(*k_at(i), ch) for i in ii], color="#8d8b84", lw=1.2, ls=(0, (4, 3)), label="linear spin waves (bare)")
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    a.plot(q.i, q.value, "o-", color="#1d1c1a", mfc="white", ms=4.5, lw=0.8, label="QMC 2×20×20 (Lohöfer et al. 2015, digitized)")
    s = Q[(Q.quantity == "S_rel") & np.isclose(Q.kz, kz)].sort_values("i")
    si, sv_ = s.i.values.astype(float), s.value.values.astype(float)   # break the curve where the paper has no points
    gap = np.where(np.diff(si) > 1)[0]
    si = np.insert(si, gap + 1, np.nan); sv_ = np.insert(sv_, gap + 1, np.nan)
    w.plot(si, sv_, "D-", color="#1d1c1a", mfc="white", ms=4, lw=0.8, label="QMC 2×20×20 (Lohöfer et al. 2015)")
    BT = pd.read_csv(os.path.join(P, f"bilayer_{L}_{ch}_boot_r2.csv")); SG = pd.read_csv(os.path.join(D, f"bilayer_{L}_{ch}_signals.csv"))
    S0 = SG[np.isclose(SG.t, 0)]
    def s0(kx, ky):
        g = S0[np.isclose(S0.kx, kx, atol=1e-5) & np.isclose(S0.ky, ky, atol=1e-5)].sort_values("real"); return g.Re.values
    ref = s0(*kref)
    rows = {}
    for (kx, ky) in set(zip(BT.kx.round(6), BT.ky.round(6))):
        x = pos(kx, ky)
        if x is None or x in rows or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
        g = BT[np.isclose(BT.kx, kx, atol=1e-5) & np.isclose(BT.ky, ky, atol=1e-5)]
        y0 = lowest(g[g.real == 0]); reps = [lowest(h) for _, h in g[g.real > 0].groupby("real")]
        sv = s0(kx, ky); rel = sv / ref
        rows[x] = (y0, np.nanstd(reps), rel[0], np.std(rel[1:]))
    if ch == "Cminus":                                 # Γ of the k_z = π channel is a real momentum: (0,0,π)
        g = BT[np.isclose(BT.kx, 0, atol=1e-5) & np.isclose(BT.ky, 0, atol=1e-5)]
        rows[0.0] = (lowest(g[g.real == 0]), np.nanstd([lowest(h) for _, h in g[g.real > 0].groupby("real")]), 1.0, 0.0)
        rows[30.0] = rows[0.0]
    if ch == "Cplus": rows[0.0] = (np.nan, np.nan, 0.0, 0.0); rows[30.0] = rows[0.0]
    X = np.array(sorted(rows)); Y = np.array([rows[x] for x in X])
    m = ~np.isnan(Y[:, 0])
    a.plot(X[m], Y[m, 0], "-", color=col, lw=1.4, zorder=3)
    a.errorbar(X[m], Y[m, 0], yerr=Y[m, 1], fmt="o", ms=6.5, color=col, mec="white", mew=0.7, elinewidth=1.2, capsize=2.5, zorder=4,
               label=f"PP-NQS {L}×{L}×2 (t·J ≤ {TJ}, bootstrap σ)")
    ytop = 1.15 if ch == "Cplus" else 9.5
    ws = np.where(Y[:, 2] <= ytop, Y[:, 2], np.nan)                  # off-scale points (S(π,π,π)) dropped, line broken there
    w.plot(X, ws, "-", color=col, lw=1.4, zorder=3)
    w.errorbar(X, ws, yerr=Y[:, 3], fmt="o", ms=6, color=col, mec="white", mew=0.7, elinewidth=1.2, capsize=2.5, zorder=4, label=f"PP-NQS {L}×{L}×2")
    for ax_ in (a, w):
        for t in (10, 20): ax_.axvline(t, color="#e7e5df", lw=0.8, zorder=0)
    a.set_title(lab, loc="left", fontweight="bold"); a.set_ylim(-0.1, 3.4); a.legend(fontsize=7.2, frameon=False, loc="lower center" if ch == "Cplus" else "lower left")
    w.set_xticks([0, 10, 20, 30]); w.set_xticklabels(["Γ", "X", "M", "Γ"]); w.set_xlim(-0.5, 30.5)
    w.set_ylim(0, ytop); w.legend(fontsize=7.2, frameon=False, loc="upper left")
axs[0, 0].set_ylabel("ω / J"); axs[1, 0].set_ylabel("S(k) / S(π,π,0)"); axs[1, 1].set_ylabel("S(k) / S(0,0,π)")
fig.suptitle("Square bilayer J⊥ = J: PP-NQS vs QMC (Lohöfer et al. 2015, Fig. 3, g = 1)", x=0.08, ha="left", fontweight="bold", fontsize=10.5, y=0.95)
fig.savefig(os.path.join(H, f"fig_bilayer_c8l4_{L}_vs_lohofer{OS}.png"), dpi=170, bbox_inches="tight")
print("wrote", f"fig_bilayer_c8l4_{L}_vs_lohofer{OS}.png")
