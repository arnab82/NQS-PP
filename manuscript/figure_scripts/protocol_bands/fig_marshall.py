#!/usr/bin/env python3
"""fig_marshall.py -- sign structure of the J1-J2 (J2 = 0.5) states relative to the Marshall sign M = (-1)^{N_up^A}.
(a) |psi|^2-weighted distribution of the phase phi = arg psi - arg M (global phase removed), 4x4 exact evaluation on the full
    basis (exact ground state; alpha = 8 x pair product; alpha = 4 RBM) and the 6x6 state of the bands sampled from |psi|^2.
(b) Marshall-violating weight W(|phi| > pi/2).
Inputs: NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/exactdyn/phases/ (s2_eval.jl PHASEDIR=..., marshall_sampled.jl OUT=...).
Output: figures/appendix/fig_marshall.{pdf,png}"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import paper_style as ps
P = os.path.expanduser("~/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5/exactdyn/phases")
S = [("4$\\times$4 exact ground state", "phase_exact4.csv", ps.INK, "-", True),
     ("4$\\times$4 $\\alpha=8$ $\\times$ pair product", "phase_rbm_j1j2_4x4_J2_0.5_pp_a8.csv", ps.OURS, "-", True),
     ("4$\\times$4 $\\alpha=4$ RBM", "phase_rbm_j1j2_4x4_J2_0.5_proj_a4_s2.csv", ps.ALT, "-", True),
     ("6$\\times$6 $\\alpha=8$ $\\times$ pair product (sampled)", "phase_6x6_pp_a8_sampled.csv", ps.OURS, "--", False)]
bins = np.linspace(0, np.pi, 25)
fig, (a, b) = plt.subplots(2, 1, figsize=(ps.WIDTH_1COL, 3.9), gridspec_kw=dict(hspace=0.55, height_ratios=[1.3, 1]))
W, E, labs, cols = [], [], [], []
for lab, f, col, ls, exact in S:
    d = pd.read_csv(os.path.join(P, f)); x = np.abs(d.phi.values); w = d.w.values if exact else np.full(len(x), 1 / len(x))
    h, _ = np.histogram(x, bins=bins, weights=w)
    a.stairs(np.maximum(h, 1e-7), bins, color=col, ls=ls, lw=1.6 if col == ps.INK else 1.1, label=lab, zorder=4 if col == ps.INK else 3)
    p = w[x > np.pi / 2].sum()
    if exact: e = 0.0
    else:   # error from 20 contiguous blocks
        blk = np.array_split(x > np.pi / 2, 20); e = np.std([q.mean() for q in blk]) / np.sqrt(20)
    W.append(100 * p); E.append(100 * e); labs.append(lab); cols.append(col)
a.set_yscale("log"); a.set_ylim(1e-5, 2); a.set_xlim(0, np.pi)
a.set_xticks([0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi]); a.set_xticklabels(["0", r"$\pi/4$", r"$\pi/2$", r"$3\pi/4$", r"$\pi$"])
a.set_xlabel(r"$|\arg\psi(\sigma)-\arg M(\sigma)|$"); a.set_ylabel(r"weight ($|\psi|^2$)")
a.legend(fontsize=5.6, loc="upper center", handlelength=1.8, borderaxespad=0.3)
y = np.arange(len(W))[::-1]
hat = ["", "", "", "////"]
for yi, v, e, c, h_ in zip(y, W, E, cols, hat):
    b.barh(yi, v, xerr=e if e > 0 else None, color=c if not h_ else "white", edgecolor=c, hatch=h_, lw=0.8, height=0.6,
           error_kw=dict(lw=0.8, capsize=2, ecolor=ps.INK))
    b.text(v + e + 0.05, yi, f"{v:.2f} %" + (f" $\\pm$ {e:.2f}" if e > 0 else ""), va="center", fontsize=6.2, color=ps.INK)
b.set_yticks(y); b.set_yticklabels(["exact 4$\\times$4", "$\\alpha=8\\times$PP 4$\\times$4", "$\\alpha=4$ 4$\\times$4", "$\\alpha=8\\times$PP 6$\\times$6"], fontsize=6.4)
b.set_xlim(0, 1.75); b.set_xlabel(r"Marshall-violating weight $W(|\phi|>\pi/2)$ (%)")
for ax_, l_ in ((a, "a"), (b, "b")):
    ax_.text(0.0, 1.03, rf"$\bf{{({l_})}}$", transform=ax_.transAxes, ha="left", va="bottom", fontsize=7.3); ax_.tick_params(labelsize=6.6)
OUT = os.path.expanduser("~/arnab/workspace/NQS-PP-study/manuscript/figures/appendix")
fig.savefig(os.path.join(OUT, "fig_marshall.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, "fig_marshall.png"), dpi=220, bbox_inches="tight")
print(dict(zip(labs, np.round(W, 3))), np.round(E, 3))
