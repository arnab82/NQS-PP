#!/usr/bin/env python3
"""accuracy_tbilayer16.py -- 16-site Heisenberg bilayer (two tilted sqrt8 x sqrt8 layers, J_perp = J; run16_tbilayer.sh): PP-NQS
against the exact dynamics of the exact ground state, same rank-2 spectral fit on t <= 0.30 as accuracy_4x4.py (user 2026-11-23:
bilayer points in fig:accuracy). C_iso = (2 C^xx + C^zz)/3, source site 1 (layer 1, sublattice A).
C(k, k_z, t) = sum_j exp(i k.r_j) s_j C_j(t), s_j = +1 (layer 1) or +1 / -1 (layer 2) for k_z = 0 / pi; averaged over the C4v star of k.
Momenta of the tilted cluster: Gamma, X ~ X', M, Sigma = (pi/2, pi/2) (4 images); Gamma at k_z = 0 is the total spin (no weight).
Errors: mean and standard error over the 8 tasks, parametric bootstrap (NB replicas). Frequencies: OMEGA_DIV = 4 (Pauli units -> J).
    python3 accuracy_tbilayer16.py   -> acc_tbilayer16/{sig_*.csv, poles_*.csv, acc_lines.csv, acc_summary.txt}
"""
import os, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, os.environ.get("ACCOUT", "acc_tbilayer16")); os.makedirs(O, exist_ok=True)
D = os.environ.get("CMPDIR", os.path.join(H, "cmp16_tbilayer")); SYS = "tbilayer16"   # CMPDIR: results folder of another run (e.g. Big Red w10)
PKG = os.path.expanduser("~/arnab/workspace/NQS-PP"); FIT = os.path.join(PKG, "scripts/analysis/psd_fit.jl")
TMAX = float(os.environ.get("TMAX", "0.30")); NB = 100; PI = np.pi; rng = np.random.default_rng(5); SITES = np.arange(1, 17)
# positions and layers of tbilayer16 (NQS-PP src/lattices.jl; basis 1, 2 = layer 1, basis 3, 4 = layer 2)
POS = [(0, 0), (1, 0), (0, 0), (1, 0), (1, 1), (2, 1), (1, 1), (2, 1), (1, -1), (2, -1), (1, -1), (2, -1), (2, 0), (3, 0), (2, 0), (3, 0)]
LAYER2 = np.array([((q - 1) % 4) >= 2 for q in SITES])
X = np.array([p[0] for p in POS], float); Y = np.array([p[1] for p in POS], float)
K = {"(0,0,π)": (0, 0, 1), "X, k_z=0": (PI, 0, 0), "X, k_z=π": (PI, 0, 1), "M, k_z=0": (PI, PI, 0), "M, k_z=π": (PI, PI, 1),
     "(π/2,π/2,0)": (PI / 2, PI / 2, 0), "(π/2,π/2,π)": (PI / 2, PI / 2, 1)}

def grid(d, tcol, re, im, err=None):
    d = d.copy(); d["tt"] = d[tcol].round(3); d = d[d.tt <= TMAX + 1e-9]
    p = lambda c: d.pivot_table(index="tt", columns="site", values=c).sort_index().loc[:, SITES]
    C = p(re).values + 1j * p(im).values
    E = None if err is None else p(err[0]).values + 1j * p(err[1]).values
    return p(re).index.values, C, E

def ft(C):
    out = {}
    for k, (kx, ky, kz) in K.items():
        s = np.where(LAYER2 & (kz == 1), -1.0, 1.0)
        star = {(kx, ky), (ky, kx), (-kx, ky), (kx, -ky), (-ky, kx), (ky, -kx), (-kx, -ky), (-ky, -kx)}
        out[k] = np.mean([C @ (s * np.exp(1j * (qx * X + qy * Y))) for qx, qy in star], axis=0)
    return out

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= 0.2) & (g.omega > 0.05)].omega.sort_values(); return c.iloc[0] if len(c) else np.nan

def nqs(ch):
    fs = sorted(glob.glob(os.path.join(D, f"nqs_corr_{ch}_{SYS}_t1_s*.csv")))
    fs = [f for f in fs if pd.read_csv(f, usecols=["time"]).time.max() > TMAX - 1e-3]   # complete tasks only (a running task writes as it goes)
    G = [grid(pd.read_csv(f), "time", "Re", "Im", ("err_Re", "err_Im")) for f in fs]
    C = np.array([g[1] for g in G]); sem = (C.real.std(0, ddof=1) + 1j * C.imag.std(0, ddof=1)) / np.sqrt(len(G))
    return G[0][0], C.mean(0), sem, len(fs)

L0 = os.path.join(H, "cmp16_tbilayer")   # exact and PP×exact references always from the local run
ex = pd.read_csv(os.path.join(L0, f"exact_{SYS}.csv")); pe = pd.read_csv(os.path.join(L0, os.environ.get("PPEXACT", f"ppexact_{SYS}.csv")))
R = {}
for name, d in (("exact", ex), ("PPxexact", pe)):
    ts, cx, _ = grid(d, "time", "xx_re", "xx_im"); _, cz, _ = grid(d, "time", "zz_re", "zz_im"); R[name] = (ts, (2 * cx + cz) / 3, None)
ts, cx, exx, nx = nqs("xtx"); _, cz, ezz, nz = nqs("ztz"); R["PP-NQS"] = (ts, (2 * cx + cz) / 3, (2 * exx + ezz) / 3)
rows = []; out = open(os.path.join(O, "acc_summary.txt"), "w")
def say(s): print(s); out.write(s + "\n")
say(f"tbilayer16: PP-NQS {nx} xx / {nz} zz tasks; |C - exact| median {np.median(np.abs(R['PP-NQS'][1] - R['exact'][1])[1:]):.4f}")
for name, (ts, C, E) in R.items():
    reps = [C] + ([] if E is None else [C + E.real * rng.standard_normal(C.shape) + 1j * E.imag * rng.standard_normal(C.shape) for _ in range(NB)])
    sig = []
    for b, Cb in enumerate(reps):
        F = ft(Cb)
        for i, k in enumerate(K): sig += [(4, float(i), float(K[k][2]), b, t, v.real, v.imag) for t, v in zip(ts, F[k])]   # kx = index, ky = k_z (labels only)
    sf = os.path.join(O, f"sig_{name}.csv"); pf = os.path.join(O, f"poles_{name}.csv")
    pd.DataFrame(sig, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(sf, index=False)
    subprocess.run(["julia", f"--project={PKG}", "-t", "8", FIT], env=dict(os.environ, SIG=sf, OUT=pf, TMAX=str(TMAX), RANKS="2", OMEGA_DIV="4"),
                   check=True, stdout=subprocess.DEVNULL)
    P = pd.read_csv(pf); F0 = ft(C)
    for i, k in enumerate(K):
        g = P[np.isclose(P.kx, i, atol=1e-6)]
        reps_w = [lowest(h) for _, h in g[g.real > 0].groupby("real")]
        rows.append(dict(route=name, k=k, omega=lowest(g[g.real == 0]), sd=np.nanstd(reps_w) if reps_w else np.nan, S=F0[k][0].real))
Dl = pd.DataFrame(rows); Dl.to_csv(os.path.join(O, "acc_lines.csv"), index=False)
say("lowest line (J), rank-2 spectral fit, t <= 0.30:")
for k in K:
    e = Dl[(Dl.route == "exact") & (Dl.k == k)].iloc[0]; p = Dl[(Dl.route == "PPxexact") & (Dl.k == k)].iloc[0]; n = Dl[(Dl.route == "PP-NQS") & (Dl.k == k)].iloc[0]
    say(f"  {k:12s} S {e.S:.3f}  exact {e.omega:.3f}  PPxexact {p.omega:.3f}  PP-NQS {n.omega:.3f}({n.sd:.3f})")
