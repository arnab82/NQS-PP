#!/usr/bin/env python3
"""j1j2_03_4x4.py -- 4x4 J1-J2 at J2 = 0.3 (benchmarks/mps_pp/cmp4_j1j2_03, run4_j1j2_03.sh): lowest line of C_iso(k,t) =
(2 C_xx + C_zz)/3 from three signals, against the exact Lanczos lines of the same lattice (exact4/win_exact_lines.csv):
  exact    exact ground state, Strang dynamics (window only)
  ppexact  W(t) (1e-6 + w8) on the exact ground state (window + truncation)
  ppnqs    W(t) on the C4v-projected RBM, 2000 samples per task and channel (window + truncation + state + sampling)
PSD-Prony rank 2 (out/psd_rank2_boot.jl), lowest pole with >= 20 % of the weight at omega > 0.05 J.  Errors: task bootstrap
over the PP-NQS tasks (200 replicas); with a single task, a Gaussian bootstrap from the per-site sampling errors.
    python3 superres/j1j2_03_4x4.py [T ...]   (default T = 0.30 0.35 0.40)
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H_ = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H_); sys.path.insert(0, P)
import protocol_bands as pb
B = os.path.expanduser("~/arnab/workspace/NQS-PP-study/benchmarks/mps_pp/cmp4_j1j2_03")
L = 4; N = 16; PI = np.pi; NB = 200; TS = np.round(np.arange(0, 0.40 + 1e-9, 0.05), 4)
XY = np.array([((j - 1) % L, (j - 1) // L) for j in range(1, N + 1)])
KS = [(2 * PI * m / L, 2 * PI * n / L) for m in range(L) for n in range(L)]
def fold(v): v = np.mod(v, 2 * PI); return np.minimum(v, 2 * PI - v)
def wedge(kx, ky): a, b = fold(kx), fold(ky); return round(min(a, b), 3), round(max(a, b), 3)

def grid(q, re, im):
    q = q.copy(); q["time"] = q.time.round(4)
    p = q.pivot_table(index="time", columns="site", values=re) + 1j * q.pivot_table(index="time", columns="site", values=im)
    return p.reindex(index=TS, columns=range(1, N + 1)).values               # (t, site)

def ppnqs_tasks(ch):
    out = []
    for f in sorted(glob.glob(os.path.join(B, f"nqs_corr_{ch}_j1j2_t1_s*.csv"))):
        q = pd.read_csv(f)
        if q.time.max() < TS[-1] - 1e-9: continue
        out.append((grid(q, "Re", "Im"), grid(q, "err_Re", "err_Im")))
    return out

def to_k(C):                                                               # C (t, site) -> {k: C(k,t)}, source site 1 at the origin
    return {k: C @ np.exp(1j * (k[0] * XY[:, 0] + k[1] * XY[:, 1])) for k in KS}

def write(name, reps):
    rows = [(L, kx, ky, r, t, v.real, v.imag) for r, C in enumerate(reps) for (kx, ky), s in to_k(C).items() for t, v in zip(TS, s)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, f"{name}_signals.csv"), index=False)

def main(Tlist):
    ex = pd.read_csv(os.path.join(B, "exact_j1j2.csv")); pe = pd.read_csv(os.path.join(B, "ppexact_j1j2.csv"))
    iso = lambda q: (2 * grid(q, "xx_re", "xx_im") + grid(q, "zz_re", "zz_im")) / 3
    write("j1j2_03_4_exact", [iso(ex)]); write("j1j2_03_4_ppexact", [iso(pe)])
    X, Z = ppnqs_tasks("xtx"), ppnqs_tasks("ztz"); rng = np.random.default_rng(5); reps = []
    print(f"PP-NQS: {len(X)} xtx and {len(Z)} ztz tasks reach t = {TS[-1]:.2f} ({2000 * len(X)} / {2000 * len(Z)} samples)")
    for b in range(NB + 1):
        if min(len(X), len(Z)) > 1:
            ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
            reps.append((2 * np.mean([X[i][0] for i in ix], 0) + np.mean([Z[i][0] for i in iz], 0)) / 3)
        else:                                                              # one task: Gaussian noise of the sampling errors
            def draw(T):
                m, e = T[0]
                return m if b == 0 else m + e.real * rng.standard_normal(m.shape) + 1j * e.imag * rng.standard_normal(m.shape)
            reps.append((2 * draw(X) + draw(Z)) / 3)
    write("j1j2_03_4_ppnqs", reps)
    lines = pd.read_csv(os.path.join(H_, "exact4", "win_exact_lines.csv")); lines = lines[np.isclose(lines.J2, 0.3)]
    lines["key"] = [wedge(a, b) for a, b in zip(lines.kx, lines.ky)]; ref = dict(zip(lines.key, lines.omega_low))
    Sref = dict(zip(lines.key, lines.S))
    res = []
    for T in Tlist:
        for src in ("exact", "ppexact", "ppnqs"):
            tag = f"j1j2_03_4_{src}_T{T:.2f}"
            subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                           env=dict(os.environ, SIG=f"j1j2_03_4_{src}_signals.csv", OTAG=tag, TMAX=str(T)), stdout=subprocess.DEVNULL)
            Q = pd.read_csv(os.path.join(pb.OUT, "poles", tag + "_boot_r2.csv")); Q["key"] = [wedge(a, b) for a, b in zip(Q.kx, Q.ky)]
            for key, g in Q.groupby("key"):
                if key == (0.0, 0.0): continue
                per = g.groupby(["real", "kx", "ky"]).apply(pb.lowest).groupby("real").mean()
                res.append(dict(T=T, src=src, k=key, omega=per.get(0, np.nan), err=np.nanstd(per[per.index > 0]) if (per.index > 0).any() else np.nan))
    R = pd.DataFrame(res); R["exact_line"] = R.k.map(ref); R["S"] = R.k.map(Sref); R["dev"] = R.omega - R.exact_line
    R.to_csv(os.path.join(H_, "exact4", "j1j2_03_4x4_lines.csv"), index=False)
    for T in Tlist:
        print(f"\nt <= {T:.2f}: lowest line (J) vs the exact Lanczos line of the same 4x4 lattice")
        for k in sorted(set(R.k)):
            g = R[(R["T"] == T) & (R.k == k)].set_index("src")
            if g.empty: continue
            f = lambda s: (f"{g.omega[s]:.3f}" + (f"({g.err[s]:.3f})" if s == "ppnqs" else "")) if s in g.index else "--"
            print(f"  k=({k[0]:.2f},{k[1]:.2f})  S {Sref.get(k, np.nan):.2f}  exact {ref.get(k, np.nan):.3f}   exact-dyn {f('exact')}   PPxexact {f('ppexact')}   PP-NQS {f('ppnqs')}")

if __name__ == "__main__":
    main([float(x) for x in sys.argv[1:]] or [0.30, 0.35, 0.40])
