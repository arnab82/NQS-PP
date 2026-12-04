#!/usr/bin/env python3
"""fig_bil10_window_corr.py -- bilayer 2x10x10, 21 xx / 21 zz pool (user 2026-11-30): C(k,t)/C(k,0) data (t <= 0.35, bootstrap errors) with the
rank-2 PSD-Prony models fitted on t <= 0.30 (dashed) and t <= 0.35 (solid), continued to t = 0.6, at the momenta whose lowest line depends on
the window. Re and Im shown. Writes figures/bilayer-heis/fig_bil10_window_corr.{pdf,png}."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps, protocol_bands as pb
import matplotlib.pyplot as plt
PI = np.pi; O = pb.OUT
SEL = [("Cplus", (PI/5, 0), r"$(\pi/5,0,0)$"), ("Cplus", (2*PI/5, 0), r"$(2\pi/5,0,0)$"), ("Cplus", (PI/5, PI/5), r"$(\pi/5,\pi/5,0)$"),
       ("Cminus", (4*PI/5, 4*PI/5), r"$(4\pi/5,4\pi/5,\pi)$"), ("Cminus", (0, 0), r"$(0,0,\pi)$"), ("Cminus", (PI, 4*PI/5), r"$(\pi,4\pi/5,\pi)$")]
fig, ax = plt.subplots(2, 3, figsize=(ps.WIDTH_2COL, 3.9), sharex=True, sharey=True, gridspec_kw=dict(hspace=0.35, wspace=0.08))
tf = np.linspace(0, 0.6, 300)
for a, (ch, (kx, ky), lab) in zip(ax.flat, SEL):
    S = pd.read_csv(os.path.join(O, f"bil10iso035_{ch}_signals.csv")); S["t"] = S.t.round(4)
    g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
    if g.empty: g = S[np.isclose(S.kx, ky) & np.isclose(S.ky, kx)]; kx, ky = ky, kx
    pv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im"); r = pv.div(pv[0.0], axis=0); t = np.array(r.columns)
    a.errorbar(t, np.real(r.loc[0]), np.real(r.loc[1:].values).std(0), fmt="o", color=ps.ON_OURS, ms=3.2, lw=0, elinewidth=0.8, zorder=4, label="data Re")
    a.errorbar(t, np.imag(r.loc[0]), np.imag(r.loc[1:].values).std(0), fmt="s", color="#c2378a", ms=3.0, lw=0, elinewidth=0.8, zorder=4, label="data Im")
    lows = []
    for tm, ls in ((0.30, "--"), (0.35, "-")):
        P = pd.read_csv(os.path.join(O, "poles", f"bil10iso035_{ch}_t{tm:.2f}_boot_r2.csv"))
        q = P[(P.real == 0) & np.isclose(P.kx, kx, atol=1e-5) & np.isclose(P.ky, ky, atol=1e-5)]
        c = sum(w * np.exp(-1j * 4 * o * tf) for o, w in zip(q.omega, q.weight)); c = c / c[0]
        a.plot(tf, c.real, ls, color=ps.ON_OURS, lw=0.9); a.plot(tf, c.imag, ls, color="#c2378a", lw=0.9)
        lows.append(f"$t\\leq{tm:.2f}$: " + ", ".join(f"{o:.2f} ({w/q.weight.sum()*100:.0f}%)" for o, w in sorted(zip(q.omega, q.weight)) if w > 0))
    S0 = np.real(pv.loc[0, 0.0])
    a.set_title(rf"{lab}, $S(\mathbf{{k}})={S0:.2f}$", fontsize=7, loc="left")
    a.text(0.02, 0.03, "\n".join(lows), transform=a.transAxes, fontsize=5.0, va="bottom")
    a.axvspan(0, 0.35, color="#eef6ec", zorder=0); a.axhline(0, color="0.85", lw=0.6); a.set_ylim(-2.2, 2.2); a.tick_params(labelsize=6.3)
for a in ax[1]: a.set_xlabel(r"$t$", fontsize=7)
ax[0, 0].set_ylabel(r"$k_z=0$: $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=7); ax[1, 0].set_ylabel(r"$k_z=\pi$: $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=7)
ax[0, 0].plot([], [], "k--", lw=0.9, label=r"rank 2, $t\leq0.30$"); ax[0, 0].plot([], [], "k-", lw=0.9, label=r"rank 2, $t\leq0.35$")
ax[0, 0].legend(fontsize=5.5, loc="upper right", frameon=False)
od = os.path.join(ps.FIGROOT, "bilayer-heis"); fig.savefig(os.path.join(od, "fig_bil10_window_corr.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, "fig_bil10_window_corr.png"), dpi=200, bbox_inches="tight")
print("wrote", os.path.join(od, "fig_bil10_window_corr"))
