#!/usr/bin/env python3
"""j1j2_10_preview_cluster.py -- 10x10 J1-J2, J2 = 0.5 (state c8l4_pp1118, 2e-6 + w10) PREVIEW bands from every task on disk:
local Mac / second machine (results/ of the local run: xx and zz to t <= 0.30, 40-50 samples per task) plus the cluster xx tasks
copied 2026-11-19 (incoming_20261119: Quartz 201-240 and Big Red 9081143 at t <= 0.20, 250 samples each; 401-410 and 602 are
snapshots of longer tiers that were still running). Coverage is uneven in t, so the pooled C_j(t) at each (t, site) is the
sample-weighted mean over the tasks that reach that t, and the error bars come from a TASK bootstrap (whole tasks resampled,
xx and zz independently), never from the per-site standard errors.
Two combinations: protocol C_iso = (2 C_xx + C_zz)/3, and xx alone (C_xx = C_zz for a singlet; zz has ~1/30 the samples here).
Windows t <= 0.20, 0.25, 0.30 (the sample count drops sharply above 0.20, so this is the window-sensitivity check).
    python3 j1j2_10_preview_cluster.py -> out/j1j2_05_10c_{iso,xx}_signals.csv, out/poles/..., out/j1j2_05_10c_lines.csv
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb
LOCAL = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/j1j2-10x10-J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results")
CLUS = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261119/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results")
CL20 = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261120/j1j2_10x10/results")   # 2026-11-20 Quartz/Big Red (shared slate) snapshot: newer than CLUS for the same ids
NEW20 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/Nov20-results/j1j2_10x10_J20.5_pp1118_results_10k_20261120/results")   # 2026-11-20: tasks 20001-20100, 100 samples each, xx + zz to t <= 0.30
NOV21 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV21-results/j1j2_10x10_J20.5_pp1118_results/results")
NOV22 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV22-results/j1j2_10x10_J20.5_pp1118/results")   # 2026-11-22 Quartz/Big Red snapshot (newest)   # 2026-11-21 Quartz/Big Red (shared slate) snapshot: newest for every cluster id
NOV22B = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV22-results/c8l4_pp1118/dyn_cut2e-6_w10/results")   # 2026-11-22 20:40: other-machine tasks 701-805 (xx 250, zz 400 samples), no overlap
NOV23 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV23-results/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results")   # 2026-11-23 Quartz/Big Red snapshot: files changed since 22 Nov 10:00 (newest for those ids)
NOV23T = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV-23-TUSHAR/c8l4_pp1118/dyn_cut2e-6_w10/results")   # 2026-11-23 10:30: other-machine tasks 701-805 (newest for those ids; zz all to 0.40)
NAME, L, NB = "j1j2_05_10c", 10, 200
TFULL = float(os.environ.get("TFULL", "0"))                # 0: every task at every t it reaches (mixed sets); 0.35: only tasks that reach 0.35
TS = np.round(np.arange(0, max(0.40, TFULL) + 1e-9, 0.05), 4)      # retained norm 0.985 at t = 0.35 (>= 98 %); 0.965 at 0.40 (sensitivity only)
WINS = (0.30, 0.35, 0.40) + ((0.45,) if TFULL >= 0.45 - 1e-9 else ())   # 0.45: Quartz arrays 13024087/89 (2026-11-24, sensitivity only)

def tasks(ch, N):
    """one entry per task: (n_samples, array [t, site] with NaN where the task has not reached t)"""
    seen, out = set(), []
    SRC = [d for d in os.environ.get("SOURCES", "").split(":") if d] + [NOV23T, NOV23, NOV22B, NOV22, NOV21, CL20, NEW20, CLUS, LOCAL]   # SOURCES (finalize.py): newest snapshots first
    for d in SRC:                                     # first occurrence of a task id wins
        for f in sorted(glob.glob(os.path.join(d, f"nqs_corr_{ch}_*_t1_s*.csv"))):
            tid = int(f.rsplit("_s", 1)[1][:-4])
            if tid in seen: continue
            q = pd.read_csv(f); q["time"] = q.time.round(4)
            q = q[q.time <= TS[-1] + 1e-9].drop_duplicates(["time", "site"], keep="last")
            p = (q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im"))
            p = p.reindex(index=TS, columns=range(1, N + 1))
            p.loc[p.isna().any(axis=1)] = np.nan                     # a time counts only when all sites are there
            if np.isnan(p.values[np.searchsorted(TS, TFULL)]).any(): seen.add(tid); continue   # TFULL > 0: one consistent task set
            seen.add(tid); out.append((tid, float(q.n_samples.iloc[-1]), p.values))
    return out

def pooled(T, ix):
    num = np.zeros(T[0][2].shape, complex); den = np.zeros(T[0][2].shape)
    for i in ix:
        _, n, a = T[i]; m = ~np.isnan(a); num[m] += n * a[m]; den[m] += n
    with np.errstate(invalid="ignore"): return num / den, den[:, 0]

def main():
    W = pd.read_csv(os.path.join(P, "w/j1j2_10.csv")); N = W.site.max()
    X, Z = tasks("xtx", N), tasks("ztz", N)
    _, nx = pooled(X, range(len(X))); _, nz = pooled(Z, range(len(Z)))
    print(f"{len(X)} xx tasks, {len(Z)} zz tasks; samples per t:")
    for t, a, b in zip(TS, nx, nz): print(f"  t = {t:.2f}: xx {a:7.0f}   zz {b:5.0f}")
    GXMG = [(0, 0), (np.pi, 0), (np.pi, np.pi), (0, 0)]                     # both band paths: Ferrari–Becca and Γ–X–M–Γ
    pts = sorted(set(pb.path_points(L, pb.FBN)[0]) | set(pb.path_points(L, GXMG)[0])); rng = np.random.default_rng(5)
    Wm = {(m, n): g.sort_values("site") for (m, n), g in W.groupby(["m", "n"])}
    wv = {mn: (Wm[mn].wre + 1j * Wm[mn].wim).values for mn in set(pts)}
    rows = {"iso": [], "xx": [], "zz": []}
    for b in range(NB + 1):
        ix = range(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = range(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        Cx, _ = pooled(X, ix); Cz, _ = pooled(Z, iz)
        for kind, C in (("iso", (2 * Cx + Cz) / 3), ("xx", Cx), ("zz", Cz)):
            for mn in sorted(set(pts)):
                kx, ky = Wm[mn].kx.iloc[0], Wm[mn].ky.iloc[0]; s = C @ wv[mn]
                rows[kind] += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(TS, s) if np.isfinite(v)]
    res = []
    for kind in ("iso", "xx", "zz"):
        sig = f"{NAME}_{kind}_signals.csv"
        pd.DataFrame(rows[kind], columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, sig), index=False)
        for tm in WINS:
            tag = f"{NAME}_{kind}_t{tm:.2f}"
            subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                           env=dict(os.environ, SIG=sig, OTAG=tag, TMAX=str(tm)), stdout=subprocess.DEVNULL)
            p = pd.read_csv(os.path.join(pb.OUT, "poles", f"{tag}_boot_r2.csv"))
            for (kx, ky), g in p.groupby(["kx", "ky"]):
                lo = g.groupby("real").apply(pb.lowest, include_groups=False)
                c0 = lo.get(0, np.nan); bs = lo[lo.index > 0].dropna()
                res.append((kind, tm, kx, ky, c0, bs.std() if len(bs) > 2 else np.nan, len(bs) / NB))
    D = pd.DataFrame(res, columns=["comb", "tmax", "kx", "ky", "omega", "err", "frac_ok"])
    D.to_csv(os.path.join(pb.OUT, f"{NAME}_lines.csv"), index=False)
    name = {(np.pi, np.pi): "M", (np.pi, 0.0): "X", (0.0, np.pi): "X'", (np.pi / 2, np.pi / 2): "(π/2,π/2)"}
    for kind in ("iso", "xx", "zz"):
        print(f"\n{kind}: lowest line (J), task-bootstrap σ")
        for (kx, ky), g in D[D.comb == kind].groupby(["kx", "ky"]):
            lab = next((v for k, v in name.items() if np.isclose(k[0], kx) and np.isclose(k[1], ky)), f"({kx:.2f},{ky:.2f})")
            print(f"  {lab:>12}: " + "   ".join(f"t≤{r.tmax:.2f} {r.omega:.3f}({r.err:.3f})" for r in g.itertuples()))

if __name__ == "__main__":
    main()
