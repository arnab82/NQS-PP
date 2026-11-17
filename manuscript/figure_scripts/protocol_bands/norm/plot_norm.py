#!/usr/bin/env python3
"""plot_norm.py -- retained Hilbert–Schmidt norm Σ|c|² of every saved W(t) (xtx channel; ztz agrees to 1e-5) against
code time t, from the norm sweep (w_norm.jl, TMAX = 0.30). Shaded: main window t ≤ 0.25 and check t ≤ 0.30; dashed: 98 %.
    python3 plot_norm.py  -> fig_norm_retention.png"""
import glob, os, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
D = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261114/wnorm")
LAB = [("bilayer_6x6", "bilayer 6×6"), ("bilayer_8x8", "bilayer 8×8"), ("6x6_J20.5_c8l4_pp_dyn_cut1e-6_w10", "J1–J2 0.5, 6×6 w10"),
       ("6x6_J20.5_c8l4_pp_dyn_cut1e-6_w8", "J1–J2 0.5, 6×6 w8"), ("8x8_J20.5_c8l4_pp_dyn_cut1e-6_w10", "J1–J2 0.5, 8×8 w10"),
       ("8x8_J20.45", "J1–J2 0.45, 8×8 w10"), ("8x8_J20.55", "J1–J2 0.55, 8×8 w10"), ("8x8_J20.2", "J1–J2 0.2, 8×8 w8"),
       ("6x6_J20.2", "J1–J2 0.2, 6×6 w8"), ("square_8x8", "square 8×8 w8"), ("ss_8x8_jp0.63", "SS 0.63, 8×8"),
       ("ss_8x8_jp0.72", "SS 0.72, 8×8"), ("ss_8x8_jp0.80", "SS 0.80, 8×8")]
COL = plt.cm.tab20(np.linspace(0, 1, len(LAB)))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
fig, a = plt.subplots(figsize=(8, 5.2))
a.axvspan(0, 0.25, color="#d9ece9", zorder=0, label="main window t ≤ 0.25"); a.axvspan(0.25, 0.30, color="#ece6f4", zorder=0, label="check t ≤ 0.30")
for (key, name), c in zip(LAB, COL):
    fs = [f for f in glob.glob(os.path.join(D, "*.csv")) if key in os.path.basename(f) and "wnorm_all" not in f]
    if not fs: continue
    d = pd.read_csv(fs[0]); d = d[d.label.str.startswith("xtx")].sort_values("t")
    if d.empty: continue
    a.plot(d.t, 100 * d.norm, "o-", ms=3.5, lw=1.4, color=c, label=name)
a.axhline(98, color="#C0392B", ls="--", lw=1.2, label="98 % rule")
a.set_xlim(0, 0.305); a.set_ylim(97.5, 100.1); a.set_xlabel("t (code time)"); a.set_ylabel("retained norm  Σ|c|²  (%)")
a.legend(fontsize=7.5, ncol=2, loc="lower left", frameon=False); a.grid(alpha=0.25)
a.set_title("Truncation diagnostic: retained norm of W(t) (xtx channel)", fontsize=11, loc="left")
fig.tight_layout(); fig.savefig("fig_norm_retention.png", dpi=200); print("ok")
