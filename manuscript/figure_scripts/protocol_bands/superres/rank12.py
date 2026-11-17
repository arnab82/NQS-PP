#!/usr/bin/env python3
"""rank12.py -- PSD-Prony rank 1 vs rank 2 on the protocol-band data (fit window t ≤ 0.25, code time; no damping).
Rank 1 returns one line per momentum: the weight-averaged centroid. Rank 2 returns two lines; the protocol line is the
lower one with ≥ 20 % of the weight. Both rank-2 lines are drawn with marker area ∝ weight, so the rank-1 point can be
read as their weighted average. Bands: 16–84 % over the task-bootstrap replicas.
    python3 rank12.py            -> j1j2/fig_rank12_j1j2.png, shastry_sutherland/fig_rank12_ss.png, out/rank12.csv
Inputs: out/<name>_psd.csv (psd_ranks_damp.jl via superres.py), ../out/<name>_signals.csv path, ../w weights.
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb
PI = np.pi; TM = 0.25; WMIN = 0.20
GROUPS = {"j1j2": ["j1j2_05_6", "j1j2_02_6", "j1j2_02_8", "j1j2_045_8", "j1j2_05_8"],
          "shastry_sutherland": ["ss_6_0.63", "ss_6_0.72", "ss_6_0.80", "ss_8_0.63", "ss_8_0.72", "ss_8_0.80"]}

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= WMIN).values & (g.omega > 0.05).values].sort_values("omega")
    return c.omega.iloc[0] if len(c) else np.nan

rows = []
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
for grp, names in GROUPS.items():
    names = [n for n in names if os.path.isfile(os.path.join(H, "out", f"{n}_psd.csv"))]
    nc = 3; nr = int(np.ceil(len(names) / nc))
    fig, ax = plt.subplots(nr, nc, figsize=(4.3 * nc, 3.6 * nr), squeeze=False)
    for a, name in zip(ax.flat, names):
        c = pb.SYS[name]; pts, xs, ticks = pb.path_points(c["L"], c["nodes"])
        W = pd.read_csv(os.path.join(P, c["w"])); kof = {(m, n): (g.kx.iloc[0], g.ky.iloc[0]) for (m, n), g in W.groupby(["m", "n"])}
        ps = pd.read_csv(os.path.join(H, "out", f"{name}_psd.csv")); ps = ps[np.isclose(ps.tmax, TM) & np.isclose(ps.eta, 0)]
        S = pd.read_csv(os.path.join(P, "out", f"{name}_signals.csv")); S0 = S[(np.isclose(S.t, 0)) & (S.real == 0)]; smax = S0.Re.abs().max()
        X, r1, r1l, r1h, r2, r2l, r2h = [], [], [], [], [], [], []
        for mn, x in zip(pts, xs):
            if mn == (0, 0): continue
            kx, ky = kof[mn]; g = ps[np.isclose(ps.kx, kx) & np.isclose(ps.ky, ky)]
            s0 = S0[np.isclose(S0.kx, kx) & np.isclose(S0.ky, ky)].Re
            if g.empty or s0.empty or abs(s0.iloc[0]) < 0.01 * smax: continue
            g1, g2 = g[g["rank"] == 1], g[g["rank"] == 2]
            w1 = g1[g1.real == 0].omega; b1 = g1[g1.real > 0].omega.values
            w2 = lowest(g2[g2.real == 0]); b2 = np.array([lowest(q) for _, q in g2[g2.real > 0].groupby("real")]); b2 = b2[np.isfinite(b2)]
            X.append(x); r1.append(w1.iloc[0] if len(w1) else np.nan)
            r1l.append(np.percentile(b1, 16) if len(b1) > 10 else np.nan); r1h.append(np.percentile(b1, 84) if len(b1) > 10 else np.nan)
            r2.append(w2); r2l.append(np.percentile(b2, 16) if len(b2) > 10 else np.nan); r2h.append(np.percentile(b2, 84) if len(b2) > 10 else np.nan)
            q = g2[(g2.real == 0) & (g2.weight > 0)]; f = q.weight / q.weight.sum()
            a.scatter([x] * len(q), q.omega, s=120 * f, facecolors="none", edgecolors="#0072B2", lw=0.8, zorder=2)
            mean2 = float((q.omega * f).sum()) if len(q) else np.nan
            rows.append(dict(system=name, kx=kx, ky=ky, x=x, rank1=r1[-1], rank2_lowest=w2, rank2_weighted_mean=mean2,
                             rank2_lines=";".join(f"{o:.3f}:{ff:.2f}" for o, ff in zip(q.omega, f))))
        X = np.array(X); o = np.argsort(X)
        A = lambda v: np.array(v)[o]
        a.fill_between(X[o], A(r1l), A(r1h), color="#999", alpha=0.25, lw=0); a.plot(X[o], A(r1), "s-", color="#555", ms=4, lw=1.2, label="rank 1 (one line: centroid)")
        a.fill_between(X[o], A(r2l), A(r2h), color="#56B4E9", alpha=0.3, lw=0); a.plot(X[o], A(r2), "o-", color="#0072B2", ms=4, lw=1.5, label="rank 2, lowest line (protocol)")
        a.scatter([], [], s=60, facecolors="none", edgecolors="#0072B2", label="rank 2, both lines (area ∝ weight)")
        if c.get("ref") == "lanczos":
            for i, mn in enumerate(pts):
                for v in pb.ref_lines(c, *kof[mn]): a.plot(xs[i], v, "D", ms=6, mfc="none", mec="#C0392B", mew=1.2)
            a.plot([], [], "D", mfc="none", mec="#C0392B", label="exact Lanczos, 36 sites")
        a.set_xticks(ticks); a.set_xticklabels(c["labels"], fontsize=7.5); a.grid(alpha=0.25)
        a.set_title(c["title"].split(",")[0] + ", " + c["title"].split(",")[1], fontsize=8.5, loc="left")
        a.set_ylim(0, 4 if grp == "j1j2" else 3); a.set_ylabel("ω / J")
    for a in list(ax.flat)[len(names):]: a.axis("off")
    h, l = ax.flat[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(("J1–J2" if grp == "j1j2" else "Shastry–Sutherland") + ": PSD-Prony rank 1 vs rank 2, fit window t ≤ 0.25 (16–84 % task-bootstrap bands)",
                 y=1.0, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.9)); od = os.path.join(H, grp); os.makedirs(od, exist_ok=True)
    fig.savefig(os.path.join(od, f"fig_rank12_{grp if grp == 'j1j2' else 'ss'}.png"), dpi=150); plt.close(fig)
R = pd.DataFrame(rows); R.to_csv(os.path.join(H, "out", "rank12.csv"), index=False)
R["d"] = R.rank1 - R.rank2_lowest; R["dm"] = R.rank1 - R.rank2_weighted_mean
print(R.groupby("system").agg(rank1_minus_rank2_lowest_median=("d", "median"), rank1_minus_rank2_mean_median=("dm", "median")).round(3).to_string())
