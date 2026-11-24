#!/usr/bin/env python3
"""tdvp_dt_scan.py -- time-step sensitivity of TDVP-NQS on 4x4 (J2 = 0), exact sums (no sampling noise), one cached ground state
(tdvp_corr.py GS_CACHE, fidelity 0.99999), RK4 at dt = 0.0025 ... 0.05 (0.05 = the PP Trotter step), t <= 0.4.
(a) infidelity of the evolving state with the exact evolution, (b) relative drift of its energy (conserved exactly),
(c) infidelity at t = 0.30 against dt, with the number of RK4 steps to t = 0.30 (4 QGT solves each).
    python3 tdvp_dt_scan.py -> tdvp_dt_scan.csv, manuscript/figures/appendix/fig_tdvp_dt_4x4.{pdf,png}
"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H); STUDY = os.path.dirname(B)
sys.path.insert(0, os.path.join(STUDY, "manuscript", "figure_scripts", "protocol_bands")); import paper_style as ps
import matplotlib.pyplot as plt, matplotlib as mpl
ps.apply()
rows = []
for f in glob.glob(os.path.join(B, "tdvp", "out_L4_J20.0_dt*_ns0_tdvp_e1_steps.csv")):
    dt = float(os.path.basename(f).split("_dt")[1].split("_")[0]); s = pd.read_csv(f); s["dt"] = dt; rows.append(s)
S = pd.concat(rows); S["t"] = S.t.round(3); S.to_csv(os.path.join(H, "tdvp_dt_scan.csv"), index=False)
DTS = sorted(S.dt.unique()); cmap = mpl.colormaps["RdPu"]; col = {d: cmap(0.35 + 0.6 * k / max(1, len(DTS) - 1)) for k, d in enumerate(DTS)}
fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.5), gridspec_kw=dict(wspace=0.42))
for d in DTS:
    q = S[S.dt == d].sort_values("t"); E0 = q.E_per_site.iloc[0]; lab = rf"$\delta t={d:g}$" + (" (PP step)" if d == 0.05 else "")
    ax[0].semilogy(q.t, np.clip(1 - q.fidelity_vs_exact, 1e-6, None), "o-", ms=3, lw=1.2, color=col[d], label=lab)
    ax[1].semilogy(q.t[1:], np.clip(np.abs(q.E_per_site[1:] / E0 - 1), 1e-7, None), "o-", ms=3, lw=1.2, color=col[d])
ax[0].set_xlabel(r"$t$"); ax[0].set_ylabel(r"$1-F$ (TDVP state vs exact)"); ax[0].legend(fontsize=6, loc="lower right")
ax[0].set_title("infidelity", loc="left", fontsize=8.5); ps.panel(ax[0], "a")
ax[1].set_xlabel(r"$t$"); ax[1].set_ylabel(r"$|E(t)/E(0)-1|$"); ax[1].set_title("energy drift (exactly 0)", loc="left", fontsize=8.5); ps.panel(ax[1], "b")
c = ax[2]; F3 = S[np.isclose(S.t, 0.30)].set_index("dt").fidelity_vs_exact.reindex(DTS)
c.loglog(DTS, 1 - F3.values, "o-", color=ps.ALT, ms=4, lw=1.2); c.axvline(0.05, color=ps.LIT, ls=":", lw=0.9)
c.text(0.047, 0.035, "PP Trotter step ", fontsize=6, color=ps.INK2, ha="right", va="bottom", transform=c.get_xaxis_transform())
c.set_xlabel(r"RK4 step $\delta t$"); c.set_ylabel(r"$1-F$ at $t=0.30$"); ps.panel(c, "c")
top = c.secondary_xaxis("top", functions=(lambda x: 0.30 / np.maximum(x, 1e-9), lambda n: 0.30 / np.maximum(n, 1e-9)))
top.set_xlabel("RK4 steps to $t=0.30$", fontsize=7)
from matplotlib.ticker import NullLocator, NullFormatter
c.set_xticks(DTS); c.set_xticklabels([f"{d:g}" for d in DTS], fontsize=6, rotation=45); c.xaxis.set_minor_locator(NullLocator())
top.set_xticks([0.30 / d for d in DTS]); top.set_xticklabels([f"{round(0.30 / d)}" for d in DTS], fontsize=6, rotation=45); top.xaxis.set_minor_locator(NullLocator())
c.set_yticks([0.02, 0.05, 0.1, 0.2, 0.5, 1.0]); c.set_yticklabels(["0.02", "0.05", "0.1", "0.2", "0.5", "1"], fontsize=6.5); c.yaxis.set_minor_formatter(NullFormatter())
ps.save(fig, os.path.join(ps.FIGROOT, "appendix", "fig_tdvp_dt_4x4")); print(S.pivot_table(index="t", columns="dt", values="fidelity_vs_exact").round(4).to_string())
