"""8x8 J1-J2 J2 = 0.5 bands, pooled 2026-11-21: c8l4_pp_sp1112 (unfiltered, 12 Nov state; from the 18 Nov pool, ids 1000·) +
c8l4_pp_sp1112gf (bad chains discarded; same state and W(t); 21 Nov copy of the whole folder, ids 2000·, incl. Quartz/Big Red
stage-2 and tier tasks). Tasks carry 100-500 samples, so C_j(t) is the SAMPLE-WEIGHTED mean over the tasks that reach t (as for
10x10); task bootstrap (xx and zz independently). WEIGHTED=0 reproduces the old equal-weight protocol (pb.signals).
    python3 run_j1j2_05_8_pooled_nov21.py   -> out/j1j2_05_8q_signals.csv, poles, lines, figure"""
import os, sys, glob, numpy as np, pandas as pd, protocol_bands as pb
NAME = "j1j2_05_8q"
c = dict(pb.SYS["j1j2_05_8"]); c["res"] = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV21-results/j1j2_8x8_J20.5_pooled_20261121")
c["title"] = c["title"].replace("w10", "w10, pooled 21 Nov, sample-weighted"); pb.SYS[NAME] = c

TFULL = float(os.environ.get("TFULL", "0.30"))      # use only tasks that reach this t (one consistent task set for the whole fit)

def files(res, ch):
    """sp1112 (ids 1000·x) and sp1112gf (2000·x) share seeds: the same x gives the same samples unless a chain was discarded,
    so for an id present in both only the filtered (2000·x) copy is kept"""
    F = sorted(glob.glob(os.path.join(res, f"nqs_corr_{ch}_*_t1_s*.csv"))); tid = lambda f: f.rsplit("_s", 1)[1][:-4]
    gf = {tid(f)[4:] for f in F if tid(f).startswith("2000")}
    keep = [f for f in F if not (tid(f).startswith("1000") and tid(f)[4:] in gf)]
    print(f"  {ch}: {len(F)} files, {len(F) - len(keep)} unfiltered duplicates of filtered ids dropped")
    return keep

def tasks(res, ch, N, ts):
    out = []
    for f in files(res, ch):
        q = pd.read_csv(f)
        for k in ("time", "site", "Re", "Im", "n_samples"): q[k] = pd.to_numeric(q[k], errors="coerce")
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
        q = q[q.time <= ts[-1] + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.empty or q.time.max() < TFULL - 1e-9: continue
        p = (q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")).reindex(index=ts, columns=range(1, N + 1))
        p.loc[p.isna().any(axis=1)] = np.nan
        out.append((float(q.n_samples.iloc[-1]), p.values))
    return out

def pooled(T, ix):
    num = np.zeros(T[0][1].shape, complex); den = np.zeros(T[0][1].shape)
    for i in ix:
        n, a = T[i]; m = ~np.isnan(a); num[m] += n * a[m]; den[m] += n
    with np.errstate(invalid="ignore"): return num / den, den[:, 0]

def signals_weighted(name):
    c = pb.SYS[name]; W = pd.read_csv(os.path.join(pb.H, c["w"])); N = W.site.max(); L = c["L"]
    ts = np.round(np.arange(0, pb.TMAX + 1e-9, 0.05), 4)
    X, Z = tasks(c["res"], "xtx", N, ts), tasks(c["res"], "ztz", N, ts)
    _, nx = pooled(X, range(len(X))); _, nz = pooled(Z, range(len(Z)))
    print(f"{name}: {len(X)} xtx / {len(Z)} ztz tasks; samples per t: " + ", ".join(f"{t:.2f}: {a:.0f}/{b:.0f}" for t, a, b in zip(ts, nx, nz)))
    pts, xs, ticks = pb.path_points(L, c["nodes"]); rng = np.random.default_rng(5)
    Wm = {(m, n): g.sort_values("site") for (m, n), g in W.groupby(["m", "n"])}
    wv = {mn: (Wm[mn].wre + 1j * Wm[mn].wim).values for mn in set(pts)}
    rows = []
    for b in range(pb.NB + 1):
        ix = range(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = range(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        Cb = (2 * pooled(X, ix)[0] + pooled(Z, iz)[0]) / 3
        for mn in sorted(set(pts)):
            kx, ky = Wm[mn].kx.iloc[0], Wm[mn].ky.iloc[0]; s = Cb @ wv[mn]
            rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, s) if np.isfinite(v)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, f"{name}_signals.csv"), index=False)

(signals_weighted if os.environ.get("WEIGHTED", "1") == "1" else pb.signals)(NAME); pb.fits(NAME); pb.plot(NAME)
