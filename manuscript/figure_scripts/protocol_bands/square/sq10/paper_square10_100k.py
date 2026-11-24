#!/usr/bin/env python3
"""paper_square10_100k.py -- paper-format figures for the square Heisenberg 10×10 run with 106k samples per channel
(square10_100k.py must have run: out/sq10k_signals.csv, out/poles/sq10k_t{0.25,0.30,0.35,0.40}_boot_r2.csv, sq10_100k_lines.csv).
    fig_square_10x10_heatmaps : S(k, ω) along Γ–X–M–Γ for two windows (WINS, default 0.30 and 0.40) + lowest line (violet)
    fig_square_10x10_window   : lowest line vs fit window at representative momenta (window sensitivity)
    fig_square_10x10_correlations : Re C(k,t)/C(k,0) with task-bootstrap errors
Output: manuscript/figures/Heisenberg/ (paper_style).   WINS="0.30,0.40" python3 paper_square10_100k.py
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", "..")); sys.path.insert(0, PB)
import paper_style as ps, protocol_bands as pb
from paper_figures import heat_poles, connect
import matplotlib.pyplot as plt
PI, L = np.pi, 10
WINS = os.environ.get("WINS", "0.30,0.40").split(",")
for n in ("fig_square_10x10_heatmaps", "fig_square_10x10_window", "fig_square_10x10_correlations"): ps.FOLDER[n] = "Heisenberg"
ps.apply()

# ---------------------------------------------------------------- heatmaps
fig, ax = plt.subplots(1, len(WINS), figsize=(ps.WIDTH_2COL, 2.8), sharey=True, gridspec_kw=dict(wspace=0.08))
for k, (a, w) in enumerate(zip(np.atleast_1d(ax), WINS)):
    P = pd.read_csv(os.path.join(pb.OUT, "poles", f"sq10k_t{w}_boot_r2.csv"))
    im, xs, ticks, low = heat_poles(a, P, L, pb.GXM, 3.2)
    isg = np.array([(m % L, n % L) == (0, 0) for m, n in pb.path_points(L, pb.GXM)[0]])
    connect(a, xs, np.where(isg, 0.0, low))
    a.plot(xs[~isg], low[~isg], "o", ms=4, color=ps.ON_OURS, mec="white", mew=0.5, label="PP-NQS, lowest line (rank 2)", zorder=3)
    a.plot(xs[isg], np.zeros(isg.sum()), "o", ms=4.5, mfc="white", mec=ps.ON_OURS, zorder=4, clip_on=False)
    a.axhline(2.385, color=ps.ON_REF, ls="--", lw=0.9, label=r"series, $L=\infty$: $\omega(\pi/2,\pi/2)$")
    a.axhline(2.18, color=ps.ON_REF, ls=":", lw=1.1, label=r"series, $L=\infty$: $\omega(\pi,0)$")
    ps.kpath(a, ticks, pb.GXML); a.grid(False); a.set_ylim(0, 3.2)
    a.set_title(rf"$10\times10$, $t\leq{w}$", loc="left", fontsize=8.5); ps.panel(a, "abcd"[k])
np.atleast_1d(ax)[0].set_ylabel(r"$\omega\,/\,J$"); h_, l_ = np.atleast_1d(ax)[0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", bbox_to_anchor=(0.45, 0.98), ncol=3, fontsize=6.8, labelcolor=ps.INK)
cb = fig.colorbar(im, ax=list(np.atleast_1d(ax)), pad=0.012, fraction=0.025); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=8)
ps.save(fig, "fig_square_10x10_heatmaps"); plt.close(fig)

# ---------------------------------------------------------------- window sensitivity
D = pd.read_csv(os.path.join(H, "sq10_100k_lines.csv")); tw = [0.25, 0.30, 0.35, 0.40]
KS = (((5, 0), "X", ps.OURS, "o"), ((3, 3), r"$(\frac{3\pi}{5},\frac{3\pi}{5})$", ps.REF, "D"),
      ((5, 4), r"$(\pi,\frac{4\pi}{5})$", ps.ALT, "^"), ((5, 5), "M", ps.INK2, "s"))
fig, a = plt.subplots(figsize=(ps.WIDTH_1COL, 2.6))
for (mn, lab, col, mk) in KS:
    r = D[(D.m == mn[0]) & (D.n == mn[1])].iloc[0]
    a.errorbar(tw, [r[f"w{t:.2f}"] for t in tw], [r[f"sd{t:.2f}"] for t in tw], fmt=mk + "-", color=col, ms=4, mec="white", mew=0.5, label=lab)
a.axhline(2.18, color=ps.LIT, ls=":", lw=1.0); a.axhline(2.385, color=ps.LIT, ls="--", lw=0.9)
a.set_xticks(tw); a.set_xlabel(r"fit window $t_{\max}$"); a.set_ylabel(r"lowest line, $\omega\,/\,J$"); a.set_ylim(0, 2.8)
a.legend(loc="center right", fontsize=6.8, ncol=2)
a.set_title(r"square $10\times10$: lines vs. window", loc="left", fontsize=8.5)
ps.save(fig, "fig_square_10x10_window"); plt.close(fig)

# ---------------------------------------------------------------- correlation functions
S = pd.read_csv(os.path.join(pb.OUT, "sq10k_signals.csv")); S["t"] = S.t.round(4)
KC = ((3, 2), (5, 0), (5, 2), (5, 4), (5, 5), (4, 4), (3, 3), (0, 3))
fig, axs = plt.subplots(2, 4, figsize=(ps.WIDTH_2COL, 3.3), sharex=True, sharey=True, gridspec_kw=dict(hspace=0.35, wspace=0.08))
for a, mn in zip(axs.flat, KC):
    kx, ky = 2 * PI * mn[0] / L, 2 * PI * mn[1] / L
    g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
    piv = g.pivot(index="real", columns="t", values="Re"); r0 = piv.loc[0]; nrm = piv.div(piv[0.0], axis=0)
    a.errorbar(nrm.columns, nrm.loc[0], nrm.loc[1:].std(), fmt="o-", color=ps.OURS, ms=3, mec="white", mew=0.4, lw=1)
    a.axhline(0, color=ps.LIT, lw=0.6)
    lab = {(5, 0): "X", (5, 5): "M"}.get(mn, rf"$({mn[0]/5:g}\pi,{mn[1]/5:g}\pi)$".replace("1\\pi", "\\pi").replace("0\\pi", "0"))
    a.set_title(rf"{lab},  $S={r0[0.0]:.2f}$", loc="left", fontsize=7.5)
for a in axs[-1]: a.set_xlabel(r"$t$")
for a in axs[:, 0]: a.set_ylabel(r"Re $C(\mathbf{k},t)/C(\mathbf{k},0)$")
ps.save(fig, "fig_square_10x10_correlations"); plt.close(fig)
print("wrote figures to", os.path.join(ps.FIGROOT, "Heisenberg"))
