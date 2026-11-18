#!/usr/bin/env python3
"""fig_marshall.py -- sign structure of J1-J2 states relative to the Marshall sign M = (-1)^{N_up^A}, at J2 = 0.5 and 0.2.
(a) J2 = 0.5, (b) J2 = 0.2: |psi|^2-weighted distribution of phi = arg psi - arg M (global phase removed); 4x4 states evaluated
    exactly on the full basis, the 6x6 state of the bands sampled from |psi|^2 (40 000 samples).
(c) Marshall-violating weight W(|phi| > pi/2) for every state; bars: standard error over 20 sample blocks (sampled states).
Inputs: local_4x4_checks/data/j1j2_J2_0.5/exactdyn/phases/ and j1j2_J2_0.2/marshall/phases/ (s2_eval.jl with PHASEDIR,
marshall_sampled.jl with OUT). Output: figures/appendix/fig_marshall.{pdf,png}"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import paper_style as ps
D = os.path.expanduser("~/arnab/workspace/NQS-PP-study/local_4x4_checks/data")
P5, P2 = f"{D}/j1j2_J2_0.5/exactdyn/phases", f"{D}/j1j2_J2_0.2/marshall/phases"
# (label, file, colour, line style, exact?, short label for the bars)
S5 = [("4$\\times$4 exact ground state", f"{P5}/phase_exact4.csv", ps.INK, "-", True, "exact 4$\\times$4"),
      ("4$\\times$4 $\\alpha=8$ $\\times$ pair product", f"{P5}/phase_rbm_j1j2_4x4_J2_0.5_pp_a8.csv", ps.OURS, "-", True, "$\\alpha=8\\times$PP 4$\\times$4"),
      ("4$\\times$4 $\\alpha=4$ RBM", f"{P5}/phase_rbm_j1j2_4x4_J2_0.5_proj_a4_s2.csv", ps.ALT, "-", True, "$\\alpha=4$ 4$\\times$4"),
      ("6$\\times$6 $\\alpha=8$ $\\times$ pair product (sampled)", f"{P5}/phase_6x6_pp_a8_sampled.csv", ps.OURS, "--", False, "$\\alpha=8\\times$PP 6$\\times$6")]
S2 = [("4$\\times$4 exact ground state", f"{P2}/phase_exact4.csv", ps.INK, "-", True, "exact 4$\\times$4"),
      ("4$\\times$4 $\\alpha=8$, Marshall prior", f"{P2}/phase_rbm_j1j2_4x4_J2_0.2_c8l4.csv", ps.REF, "-", True, "$\\alpha=8$ 4$\\times$4"),
      ("4$\\times$4 $\\alpha=8$ $\\times$ pair product, no prior", f"{P2}/phase_rbm_j1j2_4x4_J2_0.2_pp_a8.csv", ps.OURS, "-", True, "$\\alpha=8\\times$PP 4$\\times$4"),
      ("6$\\times$6 $\\alpha=8$, Marshall prior (sampled)", f"{P2}/phase_6x6_c8l4_sampled.csv", ps.REF, "--", False, "$\\alpha=8$ 6$\\times$6")]
bins = np.linspace(0, np.pi, 25)
fig = plt.figure(figsize=(ps.WIDTH_1COL, 5.6)); gs = fig.add_gridspec(3, 1, hspace=0.62, height_ratios=[1.15, 1.15, 1.35])
a5, a2, b = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
rows = []
for ax, S, j2 in ((a5, S5, 0.5), (a2, S2, 0.2)):
    for lab, f, col, ls, exact, short in S:
        if not os.path.isfile(f): print("missing", f); continue
        d = pd.read_csv(f); x = np.abs(d.phi.values); w = d.w.values if exact else np.full(len(x), 1 / len(x))
        h, _ = np.histogram(x, bins=bins, weights=w)
        ax.stairs(np.maximum(h, 1e-7), bins, color=col, ls=ls, lw=1.6 if col == ps.INK else 1.1, label=lab, zorder=4 if col == ps.INK else 3)
        e = 0.0 if exact else np.std([q.mean() for q in np.array_split(x > np.pi / 2, 20)]) / np.sqrt(20)
        rows.append((j2, short, 100 * w[x > np.pi / 2].sum(), 100 * e, col, not exact))
    ax.set_yscale("log"); ax.set_ylim(1e-5, 2); ax.set_xlim(0, np.pi)
    ax.set_xticks([0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi]); ax.set_xticklabels(["0", r"$\pi/4$", r"$\pi/2$", r"$3\pi/4$", r"$\pi$"])
    ax.set_xlabel(r"$|\arg\psi(\sigma)-\arg M(\sigma)|$"); ax.set_ylabel(r"weight ($|\psi|^2$)")
    ax.legend(fontsize=5.3, loc="upper center", handlelength=1.8, borderaxespad=0.3, title=rf"$J_2={j2:g}$", title_fontsize=6.2)
R = pd.DataFrame(rows, columns=["J2", "lab", "W", "e", "col", "sampled"]); y = np.arange(len(R))[::-1] + np.where(R.J2 == 0.5, 0.6, 0)[::-1][::-1]
for yi, r in zip(y, R.itertuples()):
    b.barh(yi, r.W, xerr=r.e if r.e > 0 else None, color="white" if r.sampled else r.col, edgecolor=r.col, hatch="////" if r.sampled else "",
           lw=0.8, height=0.6, error_kw=dict(lw=0.8, capsize=2, ecolor=ps.INK))
    b.text(r.W + r.e + 0.05, yi, f"{r.W:.2f} %" + (f" $\\pm$ {r.e:.2f}" if r.e > 0 else ""), va="center", fontsize=6.0, color=ps.INK)
b.set_yticks(y); b.set_yticklabels([f"{r.lab}, $J_2={r.J2:g}$" for r in R.itertuples()], fontsize=6.0)
b.set_xlim(0, 1.75); b.set_xlabel(r"Marshall-violating weight $W(|\phi|>\pi/2)$ (%)")
for ax_, l_ in ((a5, "a"), (a2, "b"), (b, "c")):
    ax_.text(0.0, 1.03, rf"$\bf{{({l_})}}$", transform=ax_.transAxes, ha="left", va="bottom", fontsize=7.3); ax_.tick_params(labelsize=6.6)
OUT = os.path.expanduser("~/arnab/workspace/NQS-PP-study/manuscript/figures/appendix")
fig.savefig(os.path.join(OUT, "fig_marshall.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, "fig_marshall.png"), dpi=220, bbox_inches="tight")
print(R[["J2", "lab", "W", "e"]].round(3).to_string(index=False))
