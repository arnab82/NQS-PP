"""fig_bilayer_10_zz035.py -- 2x10x10 bilayer, 21 Nov state, zz channel only (C_xx = C_zz for a singlet; the only channel that reaches
t = 0.35): t <= 0.30 and t <= 0.35, with 2x8x8 (paper fit, t <= 0.35) and QMC 2x20x20 (Lohofer et al. 2015).
Inputs: bilayer_10_zz035.csv (bilayer_10_zz035.py), bilayer_8_vs_10_states.csv (bilayer_8_vs_10_states.py).
    python3 fig_bilayer_10_zz035.py -> fig_bilayer_10_zz035.png"""
import os, sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "protocol_bands")); import paper_style as ps
PI = np.pi
Q = pd.read_csv(os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
Z = pd.read_csv(os.path.join(H, "bilayer_10_zz035.csv")); E = pd.read_csv(os.path.join(H, "bilayer_8_vs_10_states.csv")); E8 = E[E.set == "8x8"]
ps.apply(); fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.7), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, (ch, kz, lab) in zip(ax, (("Cplus", 0.0, r"$k_z=0$"), ("Cminus", PI, r"$k_z=\pi$"))):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    a.plot(q.i, q.value, "D-", color=ps.INK, mfc="white", ms=3.5, lw=0.9, label=r"QMC $2\times20\times20$ (Lohöfer et al. 2015)")
    r = E8[E8.ch == ch].sort_values("x")
    a.errorbar(r.x - 0.25, r.omega, r.sd.fillna(0), fmt="^-", color=ps.INK2, ms=3.6, mec="white", mew=0.3, lw=0.8, elinewidth=0.8, capsize=1.5,
               label=r"PP-NQS $2\times8\times8$, $t\leq0.35$ (paper), 6500 samples")
    for tm, col, mk, off, ls in ((0.30, ps.ALT, "s", 0.0, "--"), (0.35, ps.OURS, "o", 0.25, "-")):
        z = Z[(Z.ch == ch) & np.isclose(Z.tmax, tm)].sort_values("x")
        a.errorbar(z.x + off, z.omega, z.sd.fillna(0), fmt=mk, ls=ls, color=col, ms=3.8, mec="white", mew=0.3, lw=0.9, elinewidth=0.8, capsize=1.5,
                   label=rf"PP-NQS $2\times10\times10$, zz only, $t\leq{tm:.2f}$ (21 Nov state, 8000 samples)")
    a.set_xticks([0, 10, 20, 30]); a.set_xticklabels(["Γ", "X", "M", "Γ"]); a.set_xlim(-0.7, 30.7); a.set_ylim(0, 3.8)
    a.set_title(lab, fontsize=8.5); [a.axvline(v, color=ps.GRID, lw=0.6, zorder=0) for v in (10, 20)]
ax[0].set_ylabel(r"lowest line $\omega/J$")
ax[0].text(0.02, 0.03, "rank-2 PSD-Prony, task bootstrap", transform=ax[0].transAxes, fontsize=6.3, color=ps.INK2)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, fontsize=6.2, bbox_to_anchor=(0.5, 0.0), frameon=False)
fig.savefig(os.path.join(H, "fig_bilayer_10_zz035.png"), dpi=220, bbox_inches="tight"); print("wrote fig_bilayer_10_zz035.png")
