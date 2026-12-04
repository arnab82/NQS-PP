#!/usr/bin/env python3
"""pool_j1j2_05_6_t035.py -- 6x6 J1-J2, J2/J1 = 0.5 (RBM x pair product, 1e-6 + w10): is the X-M offset from exact Lanczos window-limited?
(user 2026-11-30). All 24 xx and 18 zz tasks reach t = 0.35 but the production signals stop at 0.30. This pools C_iso = (2 C_xx + C_zz)/3
to t = 0.35 (task bootstrap, 200 replicas + central), Fourier-sums over the 36 sites for the 11 Ferrari-Becca path momenta, and fits
  - rank-2 PSD-Prony (out/psd_rank2_boot.jl) at t <= 0.25, 0.30, 0.35
  - ranks 1-3 (superres/psd_ranks_damp.jl) and the symmetric matrix pencil (smp) at t <= 0.35
and compares the lowest line (>= 20 % weight) with exact Lanczos and VMC on the same lattice (lit_j205_peaks.csv, Ferrari & Becca 2018).
Also a synthetic test: the exact Lanczos poles at X ((pi,0): 0.74 and 1.325 J, peak-height ratio 1 : 0.58, plus 2.125 / 2.335 at 0.13),
sampled at dt = 0.05 and fitted with the same rank-2 code, noise-free and with the measured noise.
Writes out/j1j2_05_6_t035_signals.csv, out/poles/j1j2_05_6_t035_t0.XX_boot_r2.csv, out/j1j2_05_6_t035_lines.csv (rewritten per step).
    python3 pool_j1j2_05_6_t035.py"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis"))
import protocol_bands as pb
from j1j2_05_methods import smp
PI = np.pi; L = 6; NB = 200; R = pb.SYS["j1j2_05_6"]["res"]; O = pb.OUT; TAG = os.environ.get("TAG", "j1j2_05_6_t035")
ts = np.round(np.arange(0, 0.35 + 1e-9, 0.05), 4)
geo = pd.read_csv(glob.glob(os.path.join(R, "geometry_xtx_*.csv"))[0]).set_index("site"); N = len(geo)
X0, Y0 = geo.loc[range(1, N + 1), "x"].values, geo.loc[range(1, N + 1), "y"].values

def load(ch):
    T = []
    for f in sorted(glob.glob(os.path.join(R, f"nqs_corr_{ch}_*_t1_s*.csv"))):
        q = pd.read_csv(f)
        for c in ("time", "site", "Re", "Im", "n_samples"): q[c] = pd.to_numeric(q[c], errors="coerce")
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
        q["wRe"], q["wIm"] = q.Re * q.n_samples, q.Im * q.n_samples           # sample-weighted mean over chunks
        g = q.groupby(["time", "site"])[["wRe", "wIm", "n_samples"]].sum()
        g["Re"], g["Im"] = g.wRe / g.n_samples, g.wIm / g.n_samples; g = g.reset_index()
        p = (g.pivot(index="time", columns="site", values="Re") + 1j * g.pivot(index="time", columns="site", values="Im")).reindex(index=ts, columns=range(1, N + 1))
        if p.isna().values.any(): continue
        T.append(p.values)
    print(len(T), ch, "tasks reach t = 0.35", flush=True); return np.array(T)

def lowest(om, w):
    om, w = np.asarray(om, float), np.abs(np.asarray(w, float)); f = w / max(w.sum(), 1e-300)
    c = sorted(o for o, ff in zip(om, f) if ff >= pb.WMIN and o > 0.05); return c[0] if c else np.nan

def main():
    Xs, Zs = load("xtx"), load("ztz"); rng = np.random.default_rng(3)
    reps = [(2 * Xs.mean(0) + Zs.mean(0)) / 3] + [(2 * Xs[rng.integers(0, len(Xs), len(Xs))].mean(0) + Zs[rng.integers(0, len(Zs), len(Zs))].mean(0)) / 3 for _ in range(NB)]
    pts = pb.path_points(L, pb.FBN)[0]; ks = sorted({((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) for m, n in pts})
    rows = [(L, kx, ky, b, t, v.real, v.imag) for b, Cb in enumerate(reps) for kx, ky in ks for t, v in zip(ts, Cb @ np.exp(1j * (kx * (X0 - X0[0]) + ky * (Y0 - Y0[0]))))]
    S = pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]); S.to_csv(os.path.join(O, f"{TAG}_signals.csv"), index=False)
    old = pd.read_csv(os.path.join(O, "j1j2_05_6_signals.csv")); old = old[(old.real == 0) & np.isclose(old.t, 0)]
    new0 = S[(S.real == 0) & np.isclose(S.t, 0)]
    print("S(k) check, new vs production pool:", [(round(a, 3), round(old[np.isclose(old.kx, k1) & np.isclose(old.ky, k2)].Re.iloc[0], 3)) for k1, k2, a in zip(new0.kx, new0.ky, new0.Re) if len(old[np.isclose(old.kx, k1) & np.isclose(old.ky, k2)])][:4])
    lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv"); lit = lit[lit.source.str.startswith("Ferrari")]
    def ref(meth, kx, ky):
        for a, b in ((kx, ky), (ky, kx), ((-kx) % (2 * PI), ky), (kx, (-ky) % (2 * PI)), ((-ky) % (2 * PI), kx), (ky, (-kx) % (2 * PI))):
            q = lit[(lit.method == meth) & np.isclose(lit.kx % (2 * PI), a, atol=1e-3) & np.isclose(lit.ky % (2 * PI), b, atol=1e-3)]
            if len(q): return q.omega.iloc[0]
        return np.nan
    out = []
    for tm in (0.25, 0.30, 0.35):
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(O, "psd_rank2_boot.jl")], check=True, cwd=O, stdout=subprocess.DEVNULL,
                       env=dict(os.environ, SIG=f"{TAG}_signals.csv", OTAG=f"{TAG}_t{tm:.2f}", TMAX=str(tm)))
        P = pd.read_csv(os.path.join(O, "poles", f"{TAG}_t{tm:.2f}_boot_r2.csv"))
        for kx, ky in ks:
            g = P[np.isclose(P.kx, kx, atol=1e-5) & np.isclose(P.ky, ky, atol=1e-5)]
            if g.empty or (np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            fn = pb.lowest_soft if (np.isclose(kx, PI) and np.isclose(ky, PI)) else pb.lowest
            v = np.array([fn(h) for _, h in g[g.real > 0].groupby("real")])
            out.append(dict(method="psd2", tmax=tm, kx=kx, ky=ky, omega=fn(g[g.real == 0]), sd=np.nanstd(v), lanczos=ref("Lanczos", kx, ky), vmc=ref("VMC", kx, ky)))
        pd.DataFrame(out).to_csv(os.path.join(O, f"{TAG}_lines.csv"), index=False); print(f"rank 2, t <= {tm:.2f} done", flush=True)
    # ranks 1-3 and matrix pencil at t <= 0.35
    pf_ = os.path.join(O, f"{TAG}_ranks_T0.35.csv")
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(H, "superres", "psd_ranks_damp.jl")], check=True, stdout=subprocess.DEVNULL,
                   env=dict(os.environ, SIG=os.path.join(O, f"{TAG}_signals.csv"), OUT=pf_, TMAX="0.35", RANKS="1 2 3", ETAS="0"))
    PS = pd.read_csv(pf_)
    for kx, ky in ks:
        if np.isclose(kx, 0) and np.isclose(ky, 0): continue
        g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]; g = g.assign(t=g.t.round(4))
        pv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
        q = PS[np.isclose(PS.kx, kx, atol=1e-5) & np.isclose(PS.ky, ky, atol=1e-5)]
        for r in (1, 3):
            v = [lowest(h.omega, h.weight) for b, h in q[q["rank"] == r].groupby("real")]
            c = q[(q["rank"] == r) & (q.real == 0)]
            out.append(dict(method=f"psd{r}", tmax=0.35, kx=kx, ky=ky, omega=lowest(c.omega, c.weight), sd=np.nanstd(v[1:]), lanczos=ref("Lanczos", kx, ky), vmc=ref("VMC", kx, ky)))
        v = []
        for b in pv.index:
            try: v.append(lowest(*smp(pv.loc[b].values)))
            except Exception: v.append(np.nan)
        out.append(dict(method="smp", tmax=0.35, kx=kx, ky=ky, omega=v[0], sd=np.nanstd(v[1:]), lanczos=ref("Lanczos", kx, ky), vmc=ref("VMC", kx, ky)))
    D = pd.DataFrame(out); D.to_csv(os.path.join(O, f"{TAG}_lines.csv"), index=False)
    # synthetic test at X with the exact Lanczos poles
    tt = np.round(np.arange(0, 0.35 + 1e-9, 0.05), 4); poles = [(0.74, 1.0), (1.325, 0.58), (2.125, 0.13), (2.335, 0.13)]
    sig = sum(w * np.exp(-1j * 4 * o * tt) for o, w in poles); sig = sig / sig[0]
    sdX = D[(D.method == "psd2") & np.isclose(D.kx, PI) & np.isclose(D.ky, 0)]
    noise = np.real(pv.loc[1:].values - pv.loc[0].values).std(axis=0) / abs(pv.loc[0, 0.0]) if False else None
    Sx = S[np.isclose(S.kx, PI) & np.isclose(S.ky, 0)].assign(t=lambda d: d.t.round(4))
    px = Sx.pivot(index="real", columns="t", values="Re") + 1j * Sx.pivot(index="real", columns="t", values="Im"); px = px.div(px[0.0], axis=0)
    nre = np.real(px.loc[1:].values).std(axis=0); nim = np.imag(px.loc[1:].values).std(axis=0)
    rr = np.random.default_rng(5); syn = [sig] + [sig + rr.normal(0, nre) + 1j * rr.normal(0, nim) for _ in range(100)]
    pd.DataFrame([(L, PI, 0.0, b, t, v.real, v.imag) for b, s_ in enumerate(syn) for t, v in zip(tt, s_)], columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(O, f"{TAG}_synX_signals.csv"), index=False)
    for tm in (0.25, 0.30, 0.35):
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(O, "psd_rank2_boot.jl")], check=True, cwd=O, stdout=subprocess.DEVNULL,
                       env=dict(os.environ, SIG=f"{TAG}_synX_signals.csv", OTAG=f"{TAG}_synX_t{tm:.2f}", TMAX=str(tm)))
        P = pd.read_csv(os.path.join(O, "poles", f"{TAG}_synX_t{tm:.2f}_boot_r2.csv"))
        v = np.array([pb.lowest(h) for _, h in P[P.real > 0].groupby("real")])
        print(f"synthetic X (exact poles 0.74 + 1.325 + ...), t <= {tm:.2f}: noise-free {pb.lowest(P[P.real == 0]):.3f}; with measured noise {np.nanmedian(v):.3f} +- {np.nanstd(v):.3f}")
    print(D.assign(k=[f"({a/PI:.2f},{b/PI:.2f})" for a, b in zip(D.kx, D.ky)]).pivot_table(index="k", columns=["method", "tmax"], values="omega").round(2).to_string())
    print(D[D.method == "psd2"].assign(k=[f"({a/PI:.2f},{b/PI:.2f})" for a, b in zip(D[D.method == "psd2"].kx, D[D.method == "psd2"].ky)]).pivot_table(index="k", columns="tmax", values="sd").round(2).to_string())
    print(D.groupby("k" if "k" in D else ["kx", "ky"])[["lanczos", "vmc"]].first().round(2).to_string())

if __name__ == "__main__":
    main()
