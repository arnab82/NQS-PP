#!/usr/bin/env python3
"""accuracy_4x4.py -- PP-MPS vs PP-NQS accuracy on the 4x4 square Heisenberg model, same stored W(t) (1e-6 + w8), t <= 0.30.

Routes: exact Trotter dynamics (cmp4/exact_square.csv); PP x exact ground state (cmp4/ppexact_square.csv: truncation only);
PP-NQS (C4v-projected complex RBM alpha = 8, 2000 Metropolis samples per time, cmp4/nqs_corr_*); PP-MPS (DMRG D = 256, exact for
16 sites, perfect sampling, MPS=<file>_corr.csv, default out_sq4_acc_corr.csv, t = 0 from MPS0=out_sq4_acc0_corr.csv).
C_iso = (2 C^xx + C^zz)/3; C(k,t) = sum_r exp(i k.(r - r_1)) C(r,t); replicas: parametric bootstrap from the per-site standard errors
(NB); rank-2 PSD-Prony (PauliNQS scripts/analysis/psd_fit.jl), lowest line = lowest pole with >= 20 % of the weight at omega > 0.05 J.
    python3 accuracy_4x4.py      -> acc/acc_corr.txt, acc/acc_lines.csv, acc/acc_summary.txt
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); O = os.environ.get("ACCOUT", os.path.join(H, "acc")); os.makedirs(O, exist_ok=True)
PKG = os.path.expanduser("~/arnab/workspace/NQS-PP"); FIT = os.path.join(PKG, "scripts/analysis/psd_fit.jl")
SYS = os.environ.get("SYS", "square")      # square | j1j2 (cmp4/<route>_<SYS>.csv); MPS=none skips the PP-MPS route
STAR = os.environ.get("STAR", "0") == "1"   # 1: average C(k,t) over the C4v star of k before the fit
EXDIR = os.environ.get("EXDIR", os.path.join(H, "cmp4"))   # exact / PP x exact / geometry files (e.g. cmp4_j1j2_03 for J2 = 0.3)
MPS = os.environ.get("MPS", os.path.join(H, "out_sq4_acc_corr.csv")); NB = 100; TMAX = 0.30; PI = np.pi; rng = np.random.default_rng(5)
geo = pd.read_csv(os.path.join(EXDIR, f"geometry_ztz_{SYS}.csv")).set_index("site"); SITES = np.arange(1, 17)
X, Y = geo.loc[SITES, "x"].values, geo.loc[SITES, "y"].values
K = {"(π/2,0)": (PI / 2, 0), "X": (PI, 0), "(π/2,π/2)": (PI / 2, PI / 2), "(π,π/2)": (PI, PI / 2), "M": (PI, PI)}

def grid(d, tcol, re, im, err=None):
    d = d.copy(); d["tt"] = d[tcol].round(3); d = d[d.tt <= TMAX + 1e-9]
    p = lambda c: d.pivot_table(index="tt", columns="site", values=c).sort_index().loc[:, SITES]
    C = p(re).values + 1j * p(im).values
    E = None if err is None else p(err[0]).values + 1j * p(err[1]).values
    return p(re).index.values, C, E

def routes():
    R = {}
    ex = pd.read_csv(os.path.join(EXDIR, f"exact_{SYS}.csv")); pe = pd.read_csv(os.path.join(EXDIR, f"ppexact_{SYS}.csv"))
    for name, d in (("exact", ex), ("PP×exact", pe)):
        ts, cx, _ = grid(d, "time", "xx_re", "xx_im"); _, cz, _ = grid(d, "time", "zz_re", "zz_im"); R[name] = (ts, cx, cz, None, None)
    ND = os.environ.get("NQSDIR", os.path.join(H, "cmp4"))
    def nqs(ch):   # one task: per-file errors; several tasks: mean and standard error over tasks
        fs = sorted(glob.glob(os.path.join(ND, f"nqs_corr_{ch}_{SYS}_t1_s*.csv")))
        G = [grid(pd.read_csv(f), "time", "Re", "Im", ("err_Re", "err_Im")) for f in fs]
        if len(G) == 1: return G[0]
        C = np.array([g[1] for g in G]); sem = (C.real.std(0, ddof=1) + 1j * C.imag.std(0, ddof=1)) / np.sqrt(len(G))
        return G[0][0], C.mean(0), sem
    ts, cx, ex_ = nqs("xtx"); _, cz, ez = nqs("ztz")
    R["PP-NQS"] = (ts, cx, cz, ex_, ez)
    if MPS == "none": return R
    m = pd.read_csv(MPS); m["sd_im"] = m.sd   # MPS file stores the standard error of Re; same for Im
    mx = m[m.channel == "xx"]; mz = m[m.channel == "zz"]
    # t = 0 is sampled like every other time (MPS0 file, same sample count); never taken from the exact data
    m0 = pd.read_csv(os.environ.get("MPS0", os.path.join(H, "out_sq4_acc0_corr.csv"))); m0["sd_im"] = m0.sd
    m = pd.concat([m0, m]); mx = m[m.channel == "xx"]; mz = m[m.channel == "zz"]
    ts, cx, ex_ = grid(mx, "t", "re", "im", ("sd", "sd_im")); _, cz, ez = grid(mz, "t", "re", "im", ("sd", "sd_im"))
    R["PP-MPS"] = (ts, cx, cz, ex_, ez)
    return R

def star(q):
    a, b = q; S = {(sa * u, sb * v) for (u, v) in ((a, b), (b, a)) for sa in (1, -1) for sb in (1, -1)}
    return sorted({(round(u % (2 * PI), 9), round(v % (2 * PI), 9)) for u, v in S})

def ft(C):
    ph = lambda q: np.exp(1j * (q[0] * (X - X[0]) + q[1] * (Y - Y[0])))
    if not STAR: return {k: C @ ph(q) for k, q in K.items()}
    return {k: np.mean([C @ ph(p) for p in star(q)], axis=0) for k, q in K.items()}

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= 0.2) & (g.omega > 0.05)].omega.sort_values(); return c.iloc[0] if len(c) else np.nan

if __name__ == "__main__":
    R = routes(); rows = []; out = open(os.path.join(O, "acc_summary.txt"), "w")
    def say(s): print(s); out.write(s + "\n")
    ts_e, cxe, cze, _, _ = R["exact"]; Ce = (2 * cxe + cze) / 3; Fe = ft(Ce)
    _, cxp, czp, _, _ = R["PP×exact"]; Cp = (2 * cxp + czp) / 3
    say("correlations, C_iso(r,t), t = 0.05-0.30 (16 sites x 6 times):")
    for name in [n for n in ("PP×exact", "PP-NQS", "PP-MPS") if n in R]:
        ts, cx, cz, ex_, ez = R[name]; C = (2 * cx + cz) / 3; d = np.abs(C - Ce)[1:]
        line = f"  {name:9s} |C - exact| max {d.max():.4f} median {np.median(d):.4f}"
        if ex_ is not None:
            sig = np.abs((2 * ex_ + ez) / 3)[1:]; dp = np.abs(C - Cp)[1:]
            line += f" | |C - PP×exact| median {np.median(dp):.4f}, median σ {np.median(sig):.4f}, rms(Δ/σ) {np.sqrt(np.mean((dp / np.maximum(sig, 1e-12)) ** 2)):.2f}"
        say(line)
    for name, (ts, cx, cz, ex_, ez) in R.items():
        C = (2 * cx + cz) / 3; E = None if ex_ is None else (2 * ex_ + ez) / 3
        reps = [C] + ([] if E is None else [C + E.real * rng.standard_normal(C.shape) + 1j * E.imag * rng.standard_normal(C.shape) for _ in range(NB)])
        sig = []
        for b, Cb in enumerate(reps):
            for k, s in ft(Cb).items(): sig += [(4, K[k][0], K[k][1], b, t, v.real, v.imag) for t, v in zip(ts, s)]
        tag = name.replace("×", "x"); sf = os.path.join(O, f"sig_{tag}.csv"); pf = os.path.join(O, f"poles_{tag}.csv")
        pd.DataFrame(sig, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(sf, index=False)
        subprocess.run(["julia", f"--project={PKG}", "-t", "8", FIT], env=dict(os.environ, SIG=sf, OUT=pf, TMAX=str(TMAX), RANKS="2", OMEGA_DIV="4"),
                       check=True, stdout=subprocess.DEVNULL)
        P = pd.read_csv(pf)
        for k, q in K.items():
            g = P[np.isclose(P.kx, q[0], atol=1e-6) & np.isclose(P.ky, q[1], atol=1e-6)]
            reps_w = [lowest(h) for _, h in g[g.real > 0].groupby("real")]
            rows.append(dict(route=name, k=k, omega=lowest(g[g.real == 0]), sd=np.nanstd(reps_w) if reps_w else np.nan))
    D = pd.DataFrame(rows); D.to_csv(os.path.join(O, "acc_lines.csv"), index=False)
    RT = [r for r in ("exact", "PP×exact", "PP-NQS", "PP-MPS") if r in set(D.route)]
    W = D.pivot(index="k", columns="route", values="omega")[RT].loc[list(K)]
    S = D.pivot(index="k", columns="route", values="sd")[[r for r in ("PP-NQS", "PP-MPS") if r in RT]].loc[list(K)]
    say("\nlowest line (J), rank-2 PSD-Prony, t <= 0.30:")
    for k in K:
        say(f"  {k:10s} exact {W.loc[k,'exact']:.3f}  PP×exact {W.loc[k,'PP×exact']:.3f}  PP-NQS {W.loc[k,'PP-NQS']:.3f}({S.loc[k,'PP-NQS']:.3f})"
            + (f"  PP-MPS {W.loc[k,'PP-MPS']:.3f}({S.loc[k,'PP-MPS']:.3f})" if "PP-MPS" in RT else ""))
    for r in [x for x in ("PP-NQS", "PP-MPS") if x in RT]:
        say(f"  {r}: max |ω - exact| {np.nanmax(np.abs(W[r] - W['exact'])):.3f} J, max |ω - PP×exact| {np.nanmax(np.abs(W[r] - W['PP×exact'])):.3f} J")
