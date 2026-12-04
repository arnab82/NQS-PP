#!/usr/bin/env python3
"""fig_marshall.py -- sign structure of J1-J2 states relative to the Marshall sign M = (-1)^{N_up^A}, at J2 = 0.2, 0.3 and 0.5.
(a-c) |psi|^2-weighted distribution of phi = arg psi - arg M (global phase removed), one panel per J2; 4x4 states evaluated exactly on
      the full basis, the larger band states sampled from |psi|^2 (40 000 samples).
(d)   Marshall-violating weight W(|phi| > pi/2) for every state; bars: standard error over 20 sample blocks (sampled states).
Inputs (s2_eval.jl with PHASEDIR, marshall_sampled.jl with OUT):
  local_4x4_checks/data/j1j2_J2_0.2/marshall/phases/, j1j2_J2_0.3/marshall/phases/, j1j2_J2_0.5/exactdyn/phases/
Output: figures/appendix/fig_marshall.{pdf,png} (two-column width)."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import paper_style as ps
NOSP = os.environ.get("NOSP", "0") == "1"   # 2 Dec: no spin-parity curve (spin parity removed from the paper) -> fig_marshall_v2
D = os.path.expanduser("~/arnab/workspace/NQS-PP-study/local_4x4_checks/data")
P2, P3, P5 = f"{D}/j1j2_J2_0.2/marshall/phases", f"{D}/j1j2_J2_0.3/marshall/phases", f"{D}/j1j2_J2_0.5/exactdyn/phases"
EX = dict(color=ps.INK, ls="-", lw=1.7)
# (label, file, colour, line style, exact?, bar label, bar fill alpha)
STATES = {
 0.2: [("4$\\times$4 exact ground state", f"{P2}/phase_exact4.csv", ps.INK, "-", True, "exact 4$\\times$4", 1.0),
       ("4$\\times$4 $\\alpha=8$, Marshall prior", f"{P2}/phase_rbm_j1j2_4x4_J2_0.2_c8l4.csv", ps.REF, "-", True, "$\\alpha=8$ 4$\\times$4", 1.0),
       ("4$\\times$4 $\\alpha=8$ $\\times$ PP, no prior", f"{P2}/phase_rbm_j1j2_4x4_J2_0.2_pp_a8.csv", ps.OURS, "-", True, "$\\alpha=8\\times$PP 4$\\times$4", 1.0),
       ("6$\\times$6 $\\alpha=8$, Marshall prior (sampled)", f"{P2}/phase_6x6_c8l4_sampled.csv", ps.REF, "--", False, "$\\alpha=8$ 6$\\times$6", 1.0),
       ("8$\\times$8 $\\alpha=8$, Marshall prior (sampled)", f"{P2}/phase_8x8_c8l4_sampled_seed23.csv", ps.REF, (0, (5, 1.5, 1, 1.5)), False,
        "$\\alpha=8$ 8$\\times$8", 1.0)],
 0.3: [("4$\\times$4 exact ground state", f"{P3}/phase_exact4.csv", ps.INK, "-", True, "exact 4$\\times$4", 1.0),
       ("4$\\times$4 $\\alpha=8$, Marshall prior", f"{P3}/phase_rbm_j1j2_4x4_J2_0.3_c8l4.csv", ps.REF, "-", True, "$\\alpha=8$ 4$\\times$4", 1.0),
       ("4$\\times$4 $\\alpha=8$ $\\times$ PP, no prior", f"{P3}/phase_rbm_j1j2_4x4_J2_0.3_pp_a8.csv", ps.OURS, "-", True, "$\\alpha=8\\times$PP 4$\\times$4", 1.0),
       ("8$\\times$8 $\\alpha=8$, Marshall prior (sampled)", f"{P3}/phase_8x8_c8l4_sampled_seed23.csv", ps.REF, (0, (5, 1.5, 1, 1.5)), False, "$\\alpha=8$ 8$\\times$8", 1.0)],
 0.5: [("4$\\times$4 exact ground state", f"{P5}/phase_exact4.csv", ps.INK, "-", True, "exact 4$\\times$4", 1.0),
       ("4$\\times$4 $\\alpha=4$ RBM", f"{P5}/phase_rbm_j1j2_4x4_J2_0.5_proj_a4_s2.csv", ps.ALT, "-", True, "$\\alpha=4$ 4$\\times$4", 1.0),
       *([] if NOSP else [("4$\\times$4 $\\alpha=4$ $\\times$ PP (spin parity)", f"{P5}/phase_pp_sp1_a4.csv", ps.OURS, ":", True, "$\\alpha=4\\times$PP 4$\\times$4", 0.4)]),
       ("4$\\times$4 $\\alpha=8$ $\\times$ PP", f"{P5}/phase_rbm_j1j2_4x4_J2_0.5_pp_a8.csv", ps.OURS, "-", True, "$\\alpha=8\\times$PP 4$\\times$4", 1.0),
       ("6$\\times$6 $\\alpha=8$ $\\times$ PP (sampled)", f"{P5}/phase_6x6_pp_a8_sampled.csv", ps.OURS, "--", False, "$\\alpha=8\\times$PP 6$\\times$6", 1.0),
       ("10$\\times$10 $\\alpha=8$ $\\times$ PP (sampled)", f"{P5}/phase_10x10_pp_a8_sampled.csv", ps.OURS, (0, (5, 1.5, 1, 1.5)), False,
        "$\\alpha=8\\times$PP 10$\\times$10", 1.0)],
}
bins = np.linspace(0, np.pi, 25)
ps.apply()
fig = plt.figure(figsize=(ps.WIDTH_2COL, 4.9))
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.25], hspace=0.48, wspace=0.10)
hax = [fig.add_subplot(gs[0, i]) for i in range(3)]; b = fig.add_subplot(gs[1, :])
rows = []
for k, (ax, j2) in enumerate(zip(hax, (0.2, 0.3, 0.5))):
    for lab, f, col, ls, exact, short, fa in STATES[j2]:
        if not os.path.isfile(f): print("missing", f); continue
        d = pd.read_csv(f); x = np.abs(d.phi.values); w = d.w.values if exact else np.full(len(x), 1 / len(x))
        h, _ = np.histogram(x, bins=bins, weights=w)
        ax.stairs(np.maximum(h, 1e-7), bins, color=col, ls=ls, lw=1.6 if col == ps.INK else 1.1, label=lab, zorder=4 if col == ps.INK else 3)
        e = 0.0 if exact else np.std([q.mean() for q in np.array_split(x > np.pi / 2, 20)]) / np.sqrt(20)
        rows.append((j2, short, 100 * w[x > np.pi / 2].sum(), 100 * e, col, not exact, fa))
    ax.set_yscale("log"); ax.set_ylim(1e-5, 2); ax.set_xlim(0, np.pi); ax.axvline(np.pi / 2, color=ps.GRID, lw=0.8, zorder=0)
    ax.set_xticks([0, np.pi / 2, np.pi]); ax.set_xticklabels(["0", r"$\pi/2$", r"$\pi$"])
    if k == 0: ax.set_ylabel(r"weight ($|\psi|^2$)", fontsize=7)
    else: ax.set_yticklabels([])
    ax.legend(fontsize=4.9, loc="upper center", handlelength=1.7, borderaxespad=0.3, title=rf"$J_2={j2:g}$", title_fontsize=6.4, labelspacing=0.25)
    ax.text(0.0, 1.03, rf"$\bf{{({'abc'[k]})}}$", transform=ax.transAxes, ha="left", va="bottom", fontsize=7.3); ax.tick_params(labelsize=6.4)
p0, p2 = hax[0].get_position(), hax[2].get_position()
fig.text((p0.x0 + p2.x1) / 2, p0.y0 - 0.075, r"phase of $\psi(\sigma)$ relative to the Marshall sign, $|\phi(\sigma)|$"
         r"   ($0$: same sign, $\pi$: opposite sign)", ha="center", va="top", fontsize=7)
R = pd.DataFrame(rows, columns=["J2", "lab", "W", "e", "col", "sampled", "fa"])
y, yy = [], 0.0
for i, r in enumerate(R.itertuples()):
    if i and r.J2 != R.J2.iloc[i - 1]: yy += 0.7
    y.append(yy); yy += 1
y = -np.array(y)
for yi, r in zip(y, R.itertuples()):
    fc = "white" if r.sampled else matplotlib.colors.to_rgba(r.col, r.fa)
    b.barh(yi, r.W, xerr=r.e if r.e > 0 else None, color=fc, edgecolor=r.col, hatch="////" if r.sampled else "",
           lw=0.8, height=0.62, error_kw=dict(lw=0.8, capsize=2, ecolor=ps.INK))
    b.text(r.W + r.e + 0.03, yi, f"{r.W:.2f} %" + (f" $\\pm$ {r.e:.2f}" if r.e > 0 else ""), va="center", fontsize=5.8, color=ps.INK)
b.set_yticks(y); b.set_yticklabels([f"{r.lab}, $J_2={r.J2:g}$" for r in R.itertuples()], fontsize=5.8)
b.set_xlim(0, 2.3); b.set_xlabel(r"Marshall-violating weight $W(|\phi|>\pi/2)$ (%)", fontsize=7); b.grid(axis="y", visible=False)
b.text(0.0, 1.02, r"$\bf(d)$", transform=b.transAxes, ha="left", va="bottom", fontsize=7.3); b.tick_params(labelsize=6.4)
OUT = os.path.expanduser("~/arnab/workspace/NQS-PP-study/manuscript/figures/appendix")
NAME = "fig_marshall_v2" if NOSP else "fig_marshall"
fig.savefig(os.path.join(OUT, NAME + ".pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, NAME + ".png"), dpi=220, bbox_inches="tight")
print(R[["J2", "lab", "W", "e"]].round(4).to_string(index=False))
