#!/usr/bin/env python3
"""accuracy_tfim4.py -- 4x4 TFIM at g_c = 3.044: PP-NQS (alpha = 4 RBM, 80 000 samples, one task) against the exact dynamics of
the exact ground state, both C^zz(r,t), same rank-2 spectral fit on t <= 0.30 as accuracy_4x4.py (user 2026-11-23: TFIM momenta
in fig:accuracy). Data: local_4x4_checks/data/tfim/{exact_4x4_g3.044.csv, nqs_corr_tfim4_t1_s1.csv}. Sites in the snake order of square(4) (pp_nqs_lib).
Errors: parametric bootstrap (NB replicas) from the per-site standard errors of the PP-NQS file.
    python3 accuracy_tfim4.py   -> acc_tfim4/{sig_*.csv, poles_*.csv, acc_lines.csv, acc_summary.txt}
"""
import os, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "acc_tfim4"); os.makedirs(O, exist_ok=True)
D = os.path.join(H, "..", "..", "local_4x4_checks", "data", "tfim")
PKG = os.path.expanduser("~/arnab/workspace/NQS-PP"); FIT = os.path.join(PKG, "scripts/analysis/psd_fit.jl")
TMAX = 0.30; NB = 100; PI = np.pi; rng = np.random.default_rng(5); SITES = np.arange(1, 17)
Y = (SITES - 1) // 4; X = np.where(Y % 2 == 0, (SITES - 1) % 4, 3 - (SITES - 1) % 4)   # snake order of square(4) in pp_nqs_lib (rows alternate direction)
K = {"Γ": (0, 0), "(π/2,0)": (PI / 2, 0), "X": (PI, 0), "(π/2,π/2)": (PI / 2, PI / 2), "(π,π/2)": (PI, PI / 2), "M": (PI, PI)}
OMEGA_DIV = os.environ.get("OMEGA_DIV", "1")

def grid(d, re, im, err=None):
    d = d.copy(); d["tt"] = d.time.round(3); d = d[d.tt <= TMAX + 1e-9]
    p = lambda c: d.pivot_table(index="tt", columns="site", values=c).sort_index().loc[:, SITES]
    C = p(re).values + 1j * p(im).values
    E = None if err is None else p(err[0]).values + 1j * p(err[1]).values
    return p(re).index.values, C, E

def ft(C):   # source at site 1 (origin); C4v star average
    out = {}
    for k, (kx, ky) in K.items():
        star = {(kx, ky), (ky, kx), (-kx, ky), (kx, -ky), (-ky, kx), (ky, -kx), (-kx, -ky), (-ky, -kx)}
        out[k] = np.mean([C @ np.exp(1j * (qx * X + qy * Y)) for qx, qy in star], axis=0)
    return out

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= 0.2) & (g.omega > 0.05)].omega.sort_values(); return c.iloc[0] if len(c) else np.nan

ts, Ce, _ = grid(pd.read_csv(os.path.join(D, "exact_4x4_g3.044.csv")), "Re", "Im")
nq = pd.read_csv(os.path.join(D, "nqs_corr_tfim4_t1_s1.csv")); nq = nq[nq.source_site == 1]
_, Cn, En = grid(nq, "Re", "Im", ("err_Re", "err_Im"))
rows = []; out = open(os.path.join(O, "acc_summary.txt"), "w")
for name, C, E in (("exact", Ce, None), ("PP-NQS", Cn, En)):
    reps = [C] + ([] if E is None else [C + E.real * rng.standard_normal(C.shape) + 1j * E.imag * rng.standard_normal(C.shape) for _ in range(NB)])
    sig = []
    for b, Cb in enumerate(reps):
        for k, s in ft(Cb).items(): sig += [(4, K[k][0], K[k][1], b, t, v.real, v.imag) for t, v in zip(ts, s)]
    sf = os.path.join(O, f"sig_{name}.csv"); pf = os.path.join(O, f"poles_{name}.csv")
    pd.DataFrame(sig, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(sf, index=False)
    subprocess.run(["julia", f"--project={PKG}", "-t", "8", FIT], env=dict(os.environ, SIG=sf, OUT=pf, TMAX=str(TMAX), RANKS="2", OMEGA_DIV=OMEGA_DIV),
                   check=True, stdout=subprocess.DEVNULL)
    P = pd.read_csv(pf)
    for k, q in K.items():
        g = P[np.isclose(P.kx, q[0], atol=1e-6) & np.isclose(P.ky, q[1], atol=1e-6)]
        reps_w = [lowest(h) for _, h in g[g.real > 0].groupby("real")]
        S0 = ft(C)[k][0].real
        rows.append(dict(route=name, k=k, kx=q[0], ky=q[1], omega=lowest(g[g.real == 0]), sd=np.nanstd(reps_w) if reps_w else np.nan, S=S0))
Dl = pd.DataFrame(rows); Dl.to_csv(os.path.join(O, "acc_lines.csv"), index=False)
for k in K:
    e = Dl[(Dl.route == "exact") & (Dl.k == k)].iloc[0]; n = Dl[(Dl.route == "PP-NQS") & (Dl.k == k)].iloc[0]
    s = f"  {k:10s} S {e.S:.3f}  exact {e.omega:.3f}  PP-NQS {n.omega:.3f}({n.sd:.3f})"; print(s); out.write(s + "\n")
