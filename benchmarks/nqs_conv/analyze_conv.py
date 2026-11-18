#!/usr/bin/env python3
"""analyze_conv.py -- bands vs NQS quality (item B3): same stored W(t), contracted with NQS of increasing alpha.

States: 4x4 J1-J2 J2 = 0.5 (alpha 2, 4, 8; W 1e-6 + w10) and 6x6 square (alpha 2, 4, 8, 16; W 1e-6 + w8); zz channel, t <= 0.30,
4 tasks per state. Reference: 4x4 = exact time evolution of the exact ground state (mps_pp/cmp4/exact_j1j2.csv, same model,
same times); 6x6 = the alpha = 16 state.
C(k,t) = sum_r exp(i k.(r - r_1)) C(r,t); replicas: parametric bootstrap with the standard error over the 4 tasks per site and time
(NB replicas). Rank-2 PSD-Prony (scripts/analysis/psd_fit.jl, t <= 0.30, omega in J); lowest line = lowest pole with >= 20 % of
the weight at omega > 0.05 J; a >= 20 % pole at -0.5 < omega <= 0.05 J is a soft mode (0).
    python3 analyze_conv.py            -> out_conv/signals_*.csv, poles_*.csv, conv_lines.csv, conv_summary.txt
"""
import os, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out_conv"); os.makedirs(O, exist_ok=True)
PKG = os.path.expanduser("~/arnab/workspace/NQS-PP"); FIT = os.path.join(PKG, "scripts/analysis/psd_fit.jl")
NB = 100; TMAX = 0.30; rng = np.random.default_rng(7); PI = np.pi
STATES = [("j1j24", 4, a) for a in (2, 4, 8)] + [("square6", 6, a) for a in (2, 4, 8, 16)]

def momenta(L):
    return [(2 * PI * m / L, 2 * PI * n / L) for m in range(L) for n in range(L) if (m, n) != (0, 0)]

def ft(C, x, y, L):  # C: (nt, N) -> rows (kx, ky, t-index, value)
    return {k: C @ np.exp(1j * (k[0] * (x - x[0]) + k[1] * (y - y[0]))) for k in momenta(L)}

def write_signals(tag, L, ts, reps, x, y):
    rows = []
    for b, C in enumerate(reps):
        for k, s in ft(C, x, y, L).items():
            rows += [(L, k[0], k[1], b, t, v.real, v.imag) for t, v in zip(ts, s)]
    f = os.path.join(O, f"signals_{tag}.csv")
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(f, index=False); return f

def load_state(lat, L, a):
    fs = sorted(glob.glob(os.path.join(H, "out", f"nqs_corr_ztz_{lat}_a{a}_t1_s*.csv")))
    geo = pd.read_csv(os.path.join(H, "out", f"geometry_ztz_{lat}_a{a}.csv")).set_index("site")
    T = []
    for f in fs:
        d = pd.read_csv(f); d["time"] = d.time.round(4); d = d[d.time <= TMAX + 1e-9]
        p = lambda c: d.pivot_table(index="time", columns="site", values=c).sort_index()
        T.append(p("Re").values + 1j * p("Im").values); ts = p("Re").index.values; sites = p("Re").columns.values
    T = np.array(T); x = geo.loc[sites, "x"].values; y = geo.loc[sites, "y"].values
    return ts, T, x, y

def fit(tag):
    sig = os.path.join(O, f"signals_{tag}.csv"); out = os.path.join(O, f"poles_{tag}.csv")
    env = dict(os.environ, SIG=sig, OUT=out, TMAX=str(TMAX), RANKS="2", OMEGA_DIV="4")
    subprocess.run(["julia", f"--project={PKG}", "-t", "8", FIT], env=env, check=True, stdout=subprocess.DEVNULL)
    return pd.read_csv(out)

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum()
    if ((f >= 0.2) & (g.omega <= 0.05) & (g.omega > -0.5)).any(): return 0.0
    c = g[(f >= 0.2) & (g.omega > 0.05)].omega.sort_values(); return c.iloc[0] if len(c) else np.nan

def lines(tag, P):
    rows = []
    for (kx, ky), g in P.groupby([P.kx.round(6), P.ky.round(6)]):
        reps = [lowest(h) for _, h in g[g.real > 0].groupby("real")]
        h0 = g[g.real == 0]; neg = h0[h0.omega < -0.05].weight.clip(lower=0).sum() / max(h0.weight.clip(lower=0).sum(), 1e-12)
        rows.append(dict(tag=tag, kx=kx, ky=ky, omega=lowest(h0), sd=np.nanstd(reps), neg=neg))
    return rows

if __name__ == "__main__":
    allrows, sig_err = [], {}
    # exact reference, 4x4 J1-J2 J2 = 0.5
    e = pd.read_csv(os.path.join(H, "..", "mps_pp", "cmp4", "exact_j1j2.csv")); e["time"] = e.time.round(4); e = e[e.time <= TMAX + 1e-9]
    g4 = pd.read_csv(os.path.join(H, "..", "mps_pp", "cmp4", "geometry_ztz_j1j2.csv")).set_index("site")
    pe = lambda c: e.pivot_table(index="time", columns="site", values=c).sort_index()
    Ce = pe("zz_re").values + 1j * pe("zz_im").values; te = pe("zz_re").index.values; se = pe("zz_re").columns.values
    xe, ye = g4.loc[se, "x"].values, g4.loc[se, "y"].values
    write_signals("j1j24_exact", 4, te, [Ce], xe, ye); allrows += lines("j1j24_exact", fit("j1j24_exact"))
    Fe = ft(Ce, xe, ye, 4)
    for lat, L, a in STATES:
        tag = f"{lat}_a{a}"; ts, T, x, y = load_state(lat, L, a)
        mean = T.mean(0); sem = T.std(0, ddof=1) / np.sqrt(len(T))
        reps = [mean] + [mean + sem.real * rng.standard_normal(mean.shape) + 1j * sem.imag * rng.standard_normal(mean.shape) for _ in range(NB)]
        write_signals(tag, L, ts, reps, x, y); allrows += lines(tag, fit(tag)); print("fitted", tag, len(T), "tasks")
        if lat == "j1j24":   # signal error vs the exact evolution, relative to C(k,0)
            F = ft(mean, x, y, L); sig_err[tag] = max(np.abs(F[k] - Fe[k]).max() / abs(Fe[k][0]) for k in Fe)
    D = pd.DataFrame(allrows); D.to_csv(os.path.join(O, "conv_lines.csv"), index=False)
    with open(os.path.join(O, "conv_summary.txt"), "w") as fh:
        for sysname, ref in (("j1j24", "j1j24_exact"), ("square6", "square6_a16")):
            R = D[D.tag == ref].set_index(["kx", "ky"]).omega
            for tag in sorted(D[D.tag.str.startswith(sysname) & (D.tag != ref)].tag.unique(), key=lambda s: int(s.split("_a")[-1]) if "_a" in s else 0):
                q = D[D.tag == tag].set_index(["kx", "ky"]); d = (q.omega - R).abs()
                line = (f"{tag:14s} vs {ref:13s}: max|Δω| {d.max():.3f} J, mean|Δω| {d.mean():.3f} J, median sd {q.sd.median():.3f} J,"
                        f" max neg-weight {q.neg.max():.2f}" + (f", max |ΔC(k,t)|/C(k,0) {sig_err[tag]:.3f}" if tag in sig_err else ""))
                print(line); fh.write(line + "\n")
