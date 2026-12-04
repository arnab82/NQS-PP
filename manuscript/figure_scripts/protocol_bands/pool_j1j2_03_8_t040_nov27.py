"""8x8 J1-J2, J2 = 0.3: pool the 27 Nov t <= 0.40 tasks (601-650, 2000 samples) with the old tasks (500 samples) and refit.

For each window T in (0.30, 0.35, 0.40): tasks reaching T (both result dirs), sample-weighted mean C = (2 C_xx + C_zz)/3,
task bootstrap (NB replicas), rank-2 PSD-Prony (out/psd_rank2_boot.jl), lowest line + bootstrap sd per path momentum
with the same rules as protocol_bands.plot(). Writes out/pool_nov27_j1j2_03_8/*.

  OLD_ONLY=1 reproduces the old 20-task t <= 0.40 pool (check against out/poles/j1j2_03_8t40_t0.xx_boot_r2.csv).
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import protocol_bands as pb

P = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper")
OLD = f"{P}/Nov26-result/j1j2-projected/8x8_J20.3/c8l4/dyn_cut1e-6_w8/results"
NEW = os.environ.get("NEW_DIR", f"{P}/Nov26-result/new_8x8_J03_t040/j1j2-projected/8x8_J20.3/c8l4/dyn_cut1e-6_w8/results")
OLD_ONLY = os.environ.get("OLD_ONLY") == "1"
MATCH = os.environ.get("MATCH") == "1"      # keep only task ids present in both channels at T (equal xx/zz samples)
TAG = ("old" if OLD_ONLY else "pool") + ("_match" if MATCH else "")
OUTD = os.path.join(pb.OUT, os.environ.get("OUT_NAME", "pool_nov27_j1j2_03_8")); os.makedirs(os.path.join(OUTD, "poles"), exist_ok=True)
JENV = pb.JENV if hasattr(pb, "JENV") else None

def load(ch, N, T):
    X, w, ids = [], [], []
    for d in ([OLD] if OLD_ONLY else [OLD, NEW]):
        for f in sorted(glob.glob(os.path.join(d, f"nqs_corr_{ch}_*_t1_s*.csv"))):
            q = pd.read_csv(f)
            for c in ("time", "site", "Re", "Im", "n_samples"): q[c] = pd.to_numeric(q[c], errors="coerce")
            q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
            q = q[q.time <= T + 1e-9].drop_duplicates(["time", "site"], keep="last")
            if q.empty or q.time.max() < T - 1e-9: continue
            p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
            X.append(p.reindex(columns=range(1, N + 1)).values); w.append(q.n_samples.iloc[0]); ids.append(int(f.rsplit("_s", 1)[1][:-4]))
    return np.round(np.arange(0, T + 1e-9, 0.05), 4), np.array(X), np.array(w, float), np.array(ids)

c = pb.SYS["j1j2_03_8"]; W = pd.read_csv(os.path.join(H, c["w"])); N = W.site.max(); L = c["L"]
pts, xs, ticks = pb.path_points(L, c["nodes"])
Wm = {(m, n): g.sort_values("site") for (m, n), g in W.groupby(["m", "n"])}
wv = {mn: (Wm[mn].wre + 1j * Wm[mn].wim).values for mn in set(pts)}
kof = {mn: (Wm[mn].kx.iloc[0], Wm[mn].ky.iloc[0]) for mn in set(pts)}
out = []
for T in (0.30, 0.35, 0.40):
    ts, X, wx, idx_ = load("xtx", N, T); _, Z, wz, idz_ = load("ztz", N, T)
    if MATCH:
        both = np.intersect1d(idx_, idz_); kx_ = np.isin(idx_, both); kz_ = np.isin(idz_, both)
        X, wx, Z, wz = X[kx_], wx[kx_], Z[kz_], wz[kz_]
    print(f"T={T:.2f}: {len(X)} xx tasks ({wx.sum():.0f} samples), {len(Z)} zz tasks ({wz.sum():.0f} samples)", flush=True)
    rng = np.random.default_rng(5); rows = []
    for b in range(pb.NB + 1):
        ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        Cb = (2 * np.average(X[ix], axis=0, weights=wx[ix]) + np.average(Z[iz], axis=0, weights=wz[iz])) / 3
        for mn in sorted(set(pts)):
            s = Cb @ wv[mn]; rows += [(L, *kof[mn], b, t, v.real, v.imag) for t, v in zip(ts, s)]
    sig = f"{TAG}_T{T:.2f}_signals.csv"
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(OUTD, sig), index=False)
    import shutil; shutil.copy(os.path.join(pb.OUT, "psd_rank2_boot.jl"), os.path.join(OUTD, "psd_rank2_boot.jl"))
    otag = f"{TAG}_T{T:.2f}"
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(OUTD, "psd_rank2_boot.jl")], cwd=OUTD, check=True, stdout=subprocess.DEVNULL,
                   env=dict(os.environ, SIG=sig, OTAG=otag, TMAX=f"{T:.2f}"))
    S = pd.read_csv(os.path.join(OUTD, sig)); S["t"] = S.t.round(4); p = pd.read_csv(os.path.join(OUTD, "poles", f"{otag}_boot_r2.csv"))
    smax = np.abs(S[(S.t == 0) & (S.real == 0)].Re).max()
    for mn, x in zip(pts, xs):
        kx, ky = kof[mn]; s0 = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky) & (S.t == 0)]
        Sk = s0[s0.real == 0].Re.iloc[0]; Ssd = s0[s0.real > 0].Re.std(); g = p[np.isclose(p.kx, kx) & np.isclose(p.ky, ky)]
        if mn == (0, 0) or g.empty or not abs(Sk) > max(3 * Ssd, 0.01 * smax): w0 = sd = np.nan
        else:
            bb = np.array([pb.lowest(gb) for _, gb in g[g.real > 0].groupby("real")]); bb = bb[np.isfinite(bb)]
            w0 = pb.lowest(g[g.real == 0]); sd = bb.std() if len(bb) > 5 else np.nan
        out.append(dict(T=T, m=mn[0], n=mn[1], kx=kx, ky=ky, x=x, S=Sk, omega=w0, sd=sd, nx=len(X), nz=len(Z)))
    pd.DataFrame(out).to_csv(os.path.join(OUTD, f"{TAG}_lines.csv"), index=False)     # rewritten after every window
print("wrote", os.path.join(OUTD, f"{TAG}_lines.csv"))
