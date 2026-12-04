#!/usr/bin/env python3
"""fig_j205_6x6_windows.py -- 6x6 J1-J2, J2/J1 = 0.5 (user 2026-11-30): PP-NQS lowest line at t <= 0.30 (production pool) and t <= 0.35
(same tasks re-pooled, pool_j1j2_05_6_t035.py) against exact Lanczos and VMC on the same lattice (Ferrari & Becca 2018 Suppl. Fig. 5,
digitize_j205_literature.py). Writes figures/J1J2/fig_j205_6x6_windows.{pdf,png} and prints the table."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis"))
import paper_style as ps, protocol_bands as pb
import matplotlib.pyplot as plt
from fig_j205_literature import xpos, ticks_lab, GREEN, MAG
PI = np.pi
lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv")
lit = lit[lit.source.str.startswith("Ferrari") & lit.omega.notna()].copy(); lit["x"] = [xpos(a, b) for a, b in zip(lit.kx, lit.ky)]
D = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_t035_lines.csv")); D = D[D.method == "psd2"].copy(); D["x"] = [xpos(a, b) for a, b in zip(D.kx, D.ky)]
fig, a = plt.subplots(figsize=(ps.WIDTH_1COL * 1.25, 2.6))
a.plot(lit[lit.method == "Lanczos"].x, lit[lit.method == "Lanczos"].omega, "D", ms=5.5, mfc="none", mec="black", mew=1.1, zorder=4, label="exact Lanczos")
a.plot(lit[lit.method == "VMC"].x, lit[lit.method == "VMC"].omega, "s", ms=5, mfc="none", mec=GREEN, mew=1.1, zorder=4, label="VMC [Ferrari & Becca 2018]")
for tm, col, dx, lab in ((0.30, ps.ON_OURS, -0.035, r"PP-NQS $t\leq0.30$"), (0.35, MAG, 0.035, r"PP-NQS $t\leq0.35$")):
    d = D[np.isclose(D.tmax, tm)]
    a.errorbar(d.x + dx, d.omega, d.sd, fmt="o", color=col, ms=4.2, lw=0, elinewidth=0.9, mec="white", mew=0.5, zorder=5, label=lab)
ticks_lab(a, 2.0); a.set_ylabel(r"lowest line, $\omega/J_1$"); a.set_title(r"$6\times6$, $J_2/J_1=0.5$ (same lattice)", fontsize=7.5, loc="left")
a.legend(fontsize=5.8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False); a.tick_params(labelsize=6.8)
od = os.path.join(ps.FIGROOT, "J1J2"); fig.savefig(os.path.join(od, "fig_j205_6x6_windows.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, "fig_j205_6x6_windows.png"), dpi=200, bbox_inches="tight")
t = D.pivot_table(index=["kx", "ky"], columns="tmax", values=["omega", "sd"]); ref = D.groupby(["kx", "ky"])[["lanczos", "vmc"]].first()
for (kx, ky), r in t.iterrows():
    print(f"({kx/PI:.2f},{ky/PI:.2f})π  t<=0.30 {r[('omega',0.30)]:.2f}({r[('sd',0.30)]*100:.0f})  t<=0.35 {r[('omega',0.35)]:.2f}({r[('sd',0.35)]*100:.0f})  exact {ref.loc[(kx,ky),'lanczos']:.2f}  VMC {ref.loc[(kx,ky),'vmc']:.2f}")
