#!/usr/bin/env python3
"""ss_methods.py -- Shastry–Sutherland extraction test, same protocol as the J1–J2 / 8×8 Heisenberg one
(PP-Dynamics/NQS/j1j2_analysis/j1j2_05_methods.py, whose pencil, filter-diagonalization and line-picking functions are
imported unchanged): PSD-Prony rank 2, symmetric matrix pencil, windowed filter diagonalization on the same
(PSD-Prony rank 1 dropped: a single pole averages the one- and multi-triplon weight, 0.94 J on the exact dimer state
whose line is 0.62 J.)
S(q,t) and the same 200 bootstrap replicas, fit windows t_max = 0.30, 0.35, 0.40.
Inputs: analysis/methods/<run>_{signals,psd_poles}.csv from ss_methods_signals.jl.
Line = lowest pole with ≥ 10 % of the weight at ω > 0.05 J; neg = weight fraction at ω < −0.05 J.
Verdict per (run, q): "ok" if the three multi-pole methods (PSD rank 2, pencil, FDM) agree within 0.05 J at t_max = 0.40 AND each of them drifts < 0.05 J over
the three windows; "methods" / "window" name the failing test; "S≈0" if |S(q,0)| < 2 % of the path maximum.
Exact-dimer runs (J′ = 0.63, dimer_pp_exact.jl) have no sampling noise: σ = 0 there.
    python3 ss_methods.py   -> analysis/methods/ss_methods.csv, ss_methods_summary.txt, fig_ss_methods.png, fig_ss_window_drift.png
"""
import glob, os, sys, numpy as np, pandas as pd
sys.path.insert(0, "/Users/arnab/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis")
from j1j2_05_methods import smp, fdm, magnon            # noqa: E402  (DT = 0.05 there, same as here)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analysis", "methods")
TM = (0.30, 0.35, 0.40); METH = ("psd2", "smp", "fdm"); MULTI = ("psd2", "smp", "fdm")
NM = {"psd1": "PSD-Prony rank 1", "psd2": "PSD-Prony rank 2", "smp": "symmetric pencil", "fdm": "filter diag. (windowed)"}

def klab(L, m, n):
    h = L // 2
    m, n = int(m), int(n); return {(0, 0): "Γ", (h, 0): "X", (h, h): "M"}.get((m, n), f"({m},{n})")

rows = []
for fs in sorted(glob.glob(os.path.join(D, "ss*_signals.csv"))):
    run = os.path.basename(fs).replace("_signals.csv", ""); L = int(run[2:run.index("_")]); jp = run.split("_jp")[1].split("_")[0]
    src = run.rsplit("_", 1)[1]
    S = pd.read_csv(fs); S["t"] = S.t.round(4); P = pd.read_csv(fs.replace("_signals", "_psd_poles")); P["tmax"] = P.tmax.round(2)
    Pg = {k: g for k, g in P.groupby(["kidx", "real", "tmax", "rank"])}
    sig = {k: (g.sort_values("t").Re + 1j * g.sort_values("t").Im).values for k, g in S.groupby(["kidx", "real"])}
    tt = np.sort(S.t.unique()); NB = S.real.max(); ks = S[S.real == 0].drop_duplicates("kidx").sort_values("kidx")
    s0max = max(abs(sig[(ki, 0)][0]) for ki in ks.kidx)
    for _, kr in ks.iterrows():
        ki = kr.kidx; s0 = sig[(ki, 0)][0].real
        for tm in TM:
            msk = tt <= tm + 1e-9
            for meth in METH:
                vals = []
                for b in range(NB + 1):
                    try:
                        if meth.startswith("psd"):
                            g = Pg[(ki, b, tm, int(meth[-1]))]; om, w = g.omega.values / 4, g.weight.values
                        else:
                            om, w = (smp if meth == "smp" else fdm)(sig[(ki, b)][msk])
                        vals.append(magnon(om, w))
                    except Exception:
                        vals.append((np.nan,) * 3)
                v = np.array(vals)
                rows.append(dict(run=run, L=L, jp=jp, src=src, kidx=ki, m=kr.m, n=kr.n, k=klab(L, kr.m, kr.n), S0=s0,
                                 small=abs(s0) < 0.02 * s0max, tmax=tm, method=meth, omega=v[0, 0],
                                 err=np.nanstd(v[1:, 0]) if NB else 0.0, weight=v[0, 1], neg=v[0, 2]))
R = pd.DataFrame(rows)
# verdicts
V = []
for (run, ki), q in R.groupby(["run", "kidx"]):
    q3 = q[q.method.isin(MULTI)]                       # rank 1 is a one-pole average (0.94 J on the exact dimer state
    last = q3[np.isclose(q3.tmax, 0.40)].set_index("method").omega   # whose line is 0.62): reported, not voted
    drift = q3.groupby("method").omega.agg(lambda x: x.max() - x.min())
    spread = last.max() - last.min()
    verdict = ("S≈0" if q.small.iloc[0] else "ok" if (spread < 0.05 and (drift < 0.05).all())
               else "methods+window" if spread >= 0.05 and (drift >= 0.05).any() else "methods" if spread >= 0.05 else "window")
    V.append(dict(run=run, kidx=ki, spread=spread, maxdrift=drift.max(), verdict=verdict,
                  consensus=np.nanmedian(last.values), err_psd2=q[(q.method == "psd2") & np.isclose(q.tmax, 0.40)].err.iloc[0]))
V = pd.DataFrame(V); R = R.merge(V, on=["run", "kidx"]); R.to_csv(os.path.join(D, "ss_methods.csv"), index=False)
out = []
for run, q in R.groupby("run", sort=False):
    out.append(f"== {run}: line ω (J) at t_max 0.40 ± bootstrap σ, d = drift over t_max 0.30/0.35/0.40; neg = weight at ω<0 (PSD2)")
    out.append(f"  {'q':8s} {'S(q,0)':>8s}  " + "  ".join(f"{NM[m][:17]:>19s}" for m in METH) + "   spread  verdict")
    for ki, g in q.groupby("kidx"):
        cells = []
        for m in METH:
            r = g[(g.method == m) & np.isclose(g.tmax, 0.40)].iloc[0]; dr = g[g.method == m].omega
            cells.append(f"{r.omega:5.2f}±{r.err:.2f} d{dr.max() - dr.min():.2f}")
        r0 = g.iloc[0]; neg = g[(g.method == "psd2") & np.isclose(g.tmax, 0.40)].neg.iloc[0]
        out.append(f"  {r0.k:8s} {r0.S0:8.3f}  " + "  ".join(f"{c:>19s}" for c in cells) + f"   {r0.spread:5.2f}  {r0.verdict}  n{neg:.2f}")
    out.append("")
txt = "\n".join(out); open(os.path.join(D, "ss_methods_summary.txt"), "w").write(txt); print(txt)

# ---- figures
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
col = {"psd1": "#eb6834", "psd2": "#2a78d6", "smp": "#1baf7a", "fdm": "#e34948"}
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e4e3df"})
JPS = ("0.63", "0.72", "0.80"); LS = (6, 8, 10)
for fig_kind in ("methods", "window_drift"):
    fig, ax = plt.subplots(3, 3, figsize=(15, 10.5), gridspec_kw={"hspace": 0.5, "wspace": 0.18})
    for i, jp in enumerate(JPS):
        for j, L in enumerate(LS):
            a = ax[i, j]; q = R[(R.L == L) & (R.jp == jp) & (R.src == "nqs")]
            if q.empty: a.set_title(f"{L}×{L}, J′/J = {jp}: no data yet", fontsize=9); a.axis("off"); continue
            kk = q.drop_duplicates("kidx").sort_values("kidx"); x = kk.kidx.values
            for nm_, meth in enumerate(METH):
                g = q[(q.method == meth) & np.isclose(q.tmax, 0.40)].sort_values("kidx")
                if fig_kind == "methods":
                    a.errorbar(g.kidx + 0.12 * (nm_ - 1), g.omega, yerr=g.err, fmt="s" if meth == "psd1" else "o",
                               mfc="none" if meth == "psd1" else col[meth], color=col[meth], ms=4, capsize=2, label=NM[meth])
                else:
                    dr = q[q.method == meth].groupby("kidx").omega.agg(lambda x: x.max() - x.min())
                    a.bar(dr.index + 0.25 * (nm_ - 1), dr.values, width=0.25, color=col[meth], label=NM[meth])
            ex = R[(R.L == L) & (R.jp == jp) & (R.src == "exact")]
            if fig_kind == "methods" and not ex.empty:
                e = ex[(ex.method == "psd2") & np.isclose(ex.tmax, 0.40)].sort_values("kidx")
                a.plot(e.kidx, e.omega, "D-", color="k", mfc="#ffd84d", ms=5, lw=0.8, label="exact dimer state, PSD rank 2")
            for xi, v in zip(kk.kidx, kk.verdict):
                if v != "ok": a.annotate("S≈0" if v == "S≈0" else "✗", (xi, 0.02), xycoords=("data", "axes fraction"), ha="center",
                                         fontsize=7, color="#888" if v == "S≈0" else "#c00")
            a.set_xticks(x); a.set_xticklabels(kk.k, fontsize=7, rotation=45)
            if fig_kind == "methods": a.set_ylim(-0.6, 2.5); a.set_ylabel("line ω / J")
            else: a.axhline(0.05, color="k", lw=0.7, ls="--"); a.set_ylim(0, 1.0); a.set_ylabel("drift over t_max (J)")
            a.set_title(f"{L}×{L}, J′/J = {jp}  (✗ = methods disagree > 0.05 J or drift > 0.05 J)", fontsize=8.5)
    ax[0, 0].legend(fontsize=7)
    fig.suptitle("Shastry–Sutherland, sampled RBM contraction: " + ("lowest ≥10 % line at t_max = 0.40, three methods, ±200-replica bootstrap σ"
                 if fig_kind == "methods" else "window drift max−min over t_max = 0.30 / 0.35 / 0.40 per method (dashed: 0.05 J)"), fontsize=10)
    fig.savefig(os.path.join(D, f"fig_ss_{fig_kind}.png"), dpi=120, bbox_inches="tight"); plt.close(fig)
print("wrote", D)
