#!/usr/bin/env python3
"""pool_j1j2_05_6_t030_dec01.py -- 6x6 J1-J2, J2/J1 = 0.5 (c8l4_pp, 1e-6 + w10): interim pool of the extra-sample tasks (user 2026-12-01).
Every task that reaches TMAX (default 0.30) enters, sample-weighted (a task's weight = its total samples at t = 0); C_iso = (2 C_xx + C_zz)/3,
task bootstrap (NB replicas + central). Rank-2 PSD-Prony (out/psd_rank2_boot.jl) at t <= 0.25 and TMAX; lowest line (>= WMIN weight, soft rule
at M as in the production pool) compared with the production pool (out/j1j2_05_6_lines.csv, 24 xx / 18 zz tasks) and exact Lanczos (Ferrari & Becca 2018).
  NX=70 NZ=70 (optional: keep the lowest task ids) J205_6_RES=<results dir> GEO_DIR=<dir with geometry_xtx_*.csv> TAG=j1j2_05_6_dec01 TMAX=0.30 python3 pool_j1j2_05_6_t030_dec01.py
Writes out/<TAG>_signals.csv, out/poles/<TAG>_t0.XX_boot_r2.csv, out/<TAG>_lines.csv."""
import os, sys, glob, re, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import protocol_bands as pb
PI = np.pi; L = 6; NB = int(os.environ.get("NB", "200")); O = pb.OUT
R = os.environ.get("J205_6_RES", "/Users/arnab/arnab/workspace/NQS-PP-study/paper/Dec01-results/j1j2-projected/6x6_J20.5/c8l4_pp/dyn_cut1e-6_w10/results")
GEO = os.environ.get("GEO_DIR", "/Users/arnab/arnab/workspace/NQS-PP-study/paper/Nov26-result/j1j2-projected/6x6_J20.5/c8l4_pp/dyn_cut1e-6_w10/results")
TAG = os.environ.get("TAG", "j1j2_05_6_dec01"); TMAX = float(os.environ.get("TMAX", "0.30"))
ts = np.round(np.arange(0, TMAX + 1e-9, 0.05), 4)
geo = pd.read_csv(glob.glob(os.path.join(GEO, "geometry_xtx_*.csv"))[0]).set_index("site"); N = len(geo)
X0, Y0 = geo.loc[range(1, N + 1), "x"].values, geo.loc[range(1, N + 1), "y"].values

def load(ch):
    T, W, ids = [], [], []
    for f in sorted(glob.glob(os.path.join(R, f"nqs_corr_{ch}_*_t1_s*.csv"))):
        q = pd.read_csv(f)
        for c in ("time", "site", "Re", "Im", "n_samples"): q[c] = pd.to_numeric(q[c], errors="coerce")
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
        q["wRe"], q["wIm"] = q.Re * q.n_samples, q.Im * q.n_samples           # sample-weighted mean over chunks
        g = q.groupby(["time", "site"])[["wRe", "wIm", "n_samples"]].sum()
        g["Re"], g["Im"] = g.wRe / g.n_samples, g.wIm / g.n_samples; g = g.reset_index()
        p = (g.pivot(index="time", columns="site", values="Re") + 1j * g.pivot(index="time", columns="site", values="Im")).reindex(index=ts, columns=range(1, N + 1))
        if p.isna().values.any(): continue
        T.append(p.values); W.append(g[g.time == 0].n_samples.mean()); ids.append(int(re.search(r"_s(\d+)\.csv", f).group(1)))
    W = np.array(W, float); T = np.array(T); ids = np.array(ids)
    nmax = int(os.environ.get("NX" if ch == "xtx" else "NZ", "0"))   # user 2026-12-01: 70 xx / 70 zz = the lowest task ids reaching TMAX
    if nmax and len(ids) > nmax:
        keep = np.sort(np.argsort(ids)[:nmax]); T, W, ids = T[keep], W[keep], ids[keep]
    print(f"{ch} task ids used: {ids.min()}-{ids.max()} ({len(ids)})", flush=True)
    print(f"{ch}: {len(T)} tasks reach t = {TMAX:.2f}, {W.sum():.0f} samples", flush=True); return T, W

def wmean(A, w): return np.tensordot(w / w.sum(), A, axes=1)

def main():
    (Xs, wx), (Zs, wz) = load("xtx"), load("ztz"); rng = np.random.default_rng(3)
    reps = [(2 * wmean(Xs, wx) + wmean(Zs, wz)) / 3]
    for _ in range(NB):
        i, j = rng.integers(0, len(Xs), len(Xs)), rng.integers(0, len(Zs), len(Zs))
        reps.append((2 * wmean(Xs[i], wx[i]) + wmean(Zs[j], wz[j])) / 3)
    pts = pb.path_points(L, pb.FBN)[0]; ks = sorted({((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) for m, n in pts})
    rows = [(L, kx, ky, b, t, v.real, v.imag) for b, Cb in enumerate(reps) for kx, ky in ks for t, v in zip(ts, Cb @ np.exp(1j * (kx * (X0 - X0[0]) + ky * (Y0 - Y0[0]))))]
    S = pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]); S.to_csv(os.path.join(O, f"{TAG}_signals.csv"), index=False)
    lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv")
    lit = lit[lit.source.str.startswith("Ferrari") & (lit.method == "Lanczos")]
    prod = pd.read_csv(os.path.join(O, "j1j2_05_6_lines.csv"))
    def look(D, kx, ky, col):
        for a, b in ((kx, ky), (ky, kx), ((-kx) % (2 * PI), ky), (kx, (-ky) % (2 * PI)), ((-ky) % (2 * PI), kx), (ky, (-kx) % (2 * PI))):
            q = D[np.isclose(D.kx % (2 * PI), a, atol=1e-3) & np.isclose(D.ky % (2 * PI), b, atol=1e-3)]
            if len(q): return q[col].iloc[0]
        return np.nan
    out = []
    for tm in sorted({0.25, TMAX}):
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(O, "psd_rank2_boot.jl")], check=True, cwd=O, stdout=subprocess.DEVNULL,
                       env=dict(os.environ, SIG=f"{TAG}_signals.csv", OTAG=f"{TAG}_t{tm:.2f}", TMAX=str(tm)))
        P = pd.read_csv(os.path.join(O, "poles", f"{TAG}_t{tm:.2f}_boot_r2.csv"))
        for kx, ky in ks:
            g = P[np.isclose(P.kx, kx, atol=1e-5) & np.isclose(P.ky, ky, atol=1e-5)]
            if g.empty or (np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            fn = pb.lowest_soft if (np.isclose(kx, PI) and np.isclose(ky, PI)) else pb.lowest
            v = np.array([fn(h) for _, h in g[g.real > 0].groupby("real")])
            pc = "w1.2" if np.isclose(tm, 0.30) else "w1.0"
            out.append(dict(tmax=tm, kx=kx, ky=ky, omega=fn(g[g.real == 0]), sd=np.nanstd(v),
                            prod=look(prod, kx, ky, pc), prod_sd=look(prod, kx, ky, pc.replace("w", "sd")), lanczos=look(lit, kx, ky, "omega")))
    D = pd.DataFrame(out); D.to_csv(os.path.join(O, f"{TAG}_lines.csv"), index=False)
    D["k"] = [f"({a/PI:.2f},{b/PI:.2f})pi" for a, b in zip(D.kx, D.ky)]
    print(D.round(3).to_string(index=False))

if __name__ == "__main__":
    main()
