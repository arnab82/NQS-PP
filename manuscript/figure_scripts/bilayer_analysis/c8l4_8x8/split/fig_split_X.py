#!/usr/bin/env python3
"""fig_split_X.py -- bilayer 8x8x2, k_z = 0, X = (pi,0): one line split in two by rank 2, or two lines?
(a) C(X,t)/C(X,0) with the rank-1 and rank-2 fits (t <= 0.30) continued beyond the data; (b) the line from every method at
t <= 0.30 (filled) and 0.35 (open); (c) task-bootstrap distribution of the rank-2 lowest line and of rank 1."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/protocol_bands")); import paper_style as ps
import matplotlib.pyplot as plt
ps.apply(); H = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(H); PI = np.pi
S = pd.read_csv(os.path.join(D, "bilayer_8_Cplus_signals.csv")); S = S[np.isclose(S.kx, PI, atol=1e-4) & np.isclose(S.ky, 0, atol=1e-4)]
S["t"] = S.t.round(4); g0 = S[S.real == 0].sort_values("t"); c0 = g0.Re.iloc[0]
Bs = S[S.real > 0].pivot_table(index="real", columns="t", values="Re") / c0; Bi = S[S.real > 0].pivot_table(index="real", columns="t", values="Im") / c0
T = pd.read_csv(os.path.join(H, "split_summary.csv")); T = T[(T.channel == "Cplus") & np.isclose(T.kx, PI, atol=1e-3) & np.isclose(T.ky, 0, atol=1e-3)]
P = {tm: pd.read_csv(os.path.join(H, f"psd_Cplus_{tm:.2f}.csv")) for tm in (0.30, 0.35)}
for tm in P: P[tm] = P[tm][np.isclose(P[tm].kx, PI, atol=1e-4) & np.isclose(P[tm].ky, 0, atol=1e-4) & np.isclose(P[tm].eta, 0)]
def low(h):
    f = h.weight / h.weight.sum(); c = h[(f >= 0.2) & (h.omega > 0.05)].omega.sort_values(); return c.iloc[0] if len(c) else np.nan

fig = plt.figure(figsize=(ps.WIDTH_2COL, 3.0)); gs = fig.add_gridspec(1, 3, width_ratios=[1.1, 1.0, 1.0], wspace=1.05)
a, b, c = (fig.add_subplot(gs[i]) for i in range(3))
t = g0.t.values; tt = np.linspace(0, 1.0, 400)
a.errorbar(t, g0.Re / c0, Bs.std().values, fmt="o", ms=3.5, color=ps.OURS, mec="white", mew=0.4, elinewidth=0.8, label="Re, data", zorder=4)
a.errorbar(t, g0.Im / c0, Bi.std().values, fmt="s", ms=3, color=ps.LIT, mfc="white", elinewidth=0.8, label="Im, data", zorder=4)
for rank, ls, col in ((1, "--", ps.ALT), (2, "-", ps.OURS)):
    q = P[0.30][(P[0.30]["rank"] == rank) & (P[0.30].real == 0)]
    m = (q.weight.values[None, :] * np.exp(-1j * 4 * q.omega.values[None, :] * tt[:, None])).sum(1) / c0
    lab = rf"rank {rank}: " + ", ".join(f"{o:.2f}" for o in sorted(q.omega)) + " J"
    a.plot(tt, m.real, ls, color=col, lw=1.2, label=lab)
a.axvspan(0, 0.30, color=ps.REF, alpha=0.07, lw=0); a.set_xlim(0, 1.0); a.set_ylim(-1.15, 1.15); a.set_xlabel(r"$t$")
a.set_ylabel(r"$C(X,t)/C(X,0)$"); a.legend(fontsize=5.6, loc="lower center", bbox_to_anchor=(0.5, 1.08), ncol=2, handlelength=1.6); ps.panel(a, "a")

M = [("psd1", "PSD-Prony rank 1"), ("psd2", "PSD-Prony rank 2"), ("psd3", "PSD-Prony rank 3"), ("smp2", "sym. pencil, rank 2"),
     ("smp3", "sym. pencil, rank 3"), ("fdm_2.2_3.0", "FDM, window 2.2–3.0 J"), ("fdm_1.5_3.8", "FDM, window 1.5–3.8 J"),
     ("psd2_eta0.5", r"rank 2, damped $\eta=0.5\,J$"), ("psd2_eta1", r"rank 2, damped $\eta=1\,J$")]
for i, (k, lab) in enumerate(M):
    for tm, mfc, off in ((0.30, None, -0.15), (0.35, "white", 0.15)):
        r = T[np.isclose(T.tmax, tm)].iloc[0]; sd = r.get(k + "_sd", np.nan)
        b.errorbar([r[k]], [i + off], xerr=[sd] if np.isfinite(sd) else None, fmt="o", ms=4.5, color=ps.OURS, mfc=mfc or ps.OURS,
                   mec=ps.OURS if mfc else "white", elinewidth=0.9, label=(rf"$t\leq{tm:.2f}$" if i == 0 else None))
b.axvline(2.80, color=ps.REF, ls="--", lw=1.0, label="QMC + MaxEnt, $2\\times20\\times20$\n[Lohöfer et al. 2015]")
b.set_yticks(range(len(M))); b.set_yticklabels([m[1] for m in M], fontsize=6.4); b.invert_yaxis(); b.set_xlim(0.5, 4.0)
b.set_xlabel(r"line at X, $\omega/J$"); b.grid(axis="y", visible=False); b.legend(fontsize=5.6, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=1); ps.panel(b, "b")
bins = np.linspace(0.5, 4.0, 36)
for tm, rank, col, lab, st in ((0.30, 2, ps.OURS, r"rank 2, $t\leq0.30$", "stepfilled"), (0.35, 2, ps.ALT, r"rank 2, $t\leq0.35$", "step"),
                               (0.30, 1, ps.LIT, r"rank 1, $t\leq0.30$", "step")):
    q = P[tm][(P[tm]["rank"] == rank) & (P[tm].real > 0)]; v = [low(h) for _, h in q.groupby("real")]
    c.hist(v, bins=bins, histtype=st, color=col, alpha=0.45 if st == "stepfilled" else 1, lw=1.3, label=lab)
c.axvline(2.80, color=ps.REF, ls="--", lw=1.0); c.set_xlabel(r"lowest line, $\omega/J$"); c.set_ylabel("replicas (of 200)")
c.legend(fontsize=5.6, loc="lower center", bbox_to_anchor=(0.5, 1.02)); ps.panel(c, "c")
out = os.path.join(H, "fig_bilayer_split_X"); fig.savefig(out + ".png", dpi=200); fig.savefig(out + ".pdf"); print("wrote", out)
