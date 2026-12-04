# copy of bilayer_10_iso030.py for the t <= 0.35 pool (user 2026-11-29); tasks must reach t = 0.35; writes bil10iso035_*
"""bilayer_10_iso030.py -- 2x10x10 bilayer, 21 Nov state (it1210): protocol combination C_iso = (2 C_xx + C_zz)/3 from the tasks that
reach t = 0.30 (22 Nov copy: xx 1-19, zz 1-27, 500 samples each); xx and zz tasks bootstrapped independently. Task bootstrap; rank 2 at t <= 0.30 and t <= 0.35; channels C_+ (k_z = 0) and C_- (k_z = pi).
    python3 bilayer_10_iso030.py -> bilayer_10_iso030.csv, out/poles/bil10iso_*"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis")); sys.path.insert(0, os.path.join(H, "..", "protocol_bands"))
from fb_path import fb_path
import protocol_bands as pb
R = os.environ.get("BIL10_RES", os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV22-results/bilayer-projected/bilayer_10x10_Jp1/c8l4_it1210/dyn_cut1e-6_w8/results"))   # 22 Nov copy: ztz 1-19 to 0.35
OUT = os.path.join(H, "c8l4_10x10_it1210_iso035"); os.makedirs(OUT, exist_ok=True); L = 10; NB = 200; PI = np.pi
geo = pd.read_csv(glob.glob(os.path.join(R, "geometry_ztz_*.csv"))[0]).set_index("site"); N = len(geo)
x, y, lay = (geo.loc[range(1, N + 1), c].values for c in ("x", "y", "basis"))
ts = np.round(np.arange(0, 0.35 + 1e-9, 0.05), 4)
def load(ch):
    T, I = [], []
    for f in sorted(glob.glob(os.path.join(R, f"nqs_corr_{ch}_*_t1_s*.csv"))):
        q = pd.read_csv(f)
        for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int); q = q.drop_duplicates(["time", "site"], keep="last")
        p = (q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")).reindex(index=ts, columns=range(1, N + 1))
        if p.isna().values.any(): continue                      # only tasks with every site at every t <= 0.30
        T.append(p.values); I.append(int(f.rsplit('_s', 1)[1][:-4]))
    print(len(T), ch, "tasks reach 0.35"); return np.array(T), np.array(I)
X, IX = load("xtx"); Z, IZ = load("ztz")
# user 2026-11-30: 30 xx / 30 zz. Central signal (real = 0): xx and zz tasks with matching ids. Bootstrap replicas: xx tasks resampled
# with replacement, NZZ zz tasks drawn with replacement from ALL zz tasks that reach 0.35 -> the error includes which zz tasks are pooled.
NZZ = int(os.environ.get("NZZ", len(X))); both = np.intersect1d(IX, IZ); Zall = Z
zsel = list(both) + [i for i in sorted(IZ) if i not in set(both)]; zsel = np.array(zsel[:NZZ]); Z = Z[np.isin(IZ, zsel)]
print(len(X), "xx and", len(Z), "zz tasks in the central pool;", len(Zall), "zz tasks drawn from in the bootstrap")
pts = list(dict.fromkeys(fb_path(L)[0])); rng = np.random.default_rng(1)
reps = [(2 * X.mean(0) + Z.mean(0)) / 3] + [(2 * X[rng.integers(0, len(X), len(X))].mean(0) + Zall[rng.integers(0, len(Zall), NZZ)].mean(0)) / 3 for _ in range(NB)]
sgn = {"Cminus": np.where(lay == 1, 1.0, -1.0), "Cplus": np.ones(N)}
for ch, s in sgn.items():
    rows = [(L, kx, ky, b, t, v.real, v.imag) for b, Cb in enumerate(reps) for kx, ky in pts for t, v in zip(ts, Cb @ (s * np.exp(1j * (kx * x + ky * y))))]
    sig = f"bil10iso035_{ch}_signals.csv"; pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, sig), index=False)
    for tm in (0.30, 0.35):
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                       env=dict(os.environ, SIG=sig, OTAG=f"bil10iso035_{ch}_t{tm:.2f}", TMAX=str(tm)), stdout=subprocess.DEVNULL)
Q = pd.read_csv(os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
def pos(kx, ky):
    a_, b_ = sorted([abs(kx if kx <= PI + 1e-9 else 2 * PI - kx), abs(ky if ky <= PI + 1e-9 else 2 * PI - ky)], reverse=True)
    if np.isclose(b_, 0): return 10 * a_ / PI
    if np.isclose(a_, PI): return 10 + 10 * b_ / PI
    if np.isclose(a_, b_): return 20 + 10 * (1 - a_ / PI)
    return None
out = []
for ch, kz in (("Cplus", 0.0), ("Cminus", PI)):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    for tm in (0.30, 0.35):
        P = pd.read_csv(os.path.join(pb.OUT, "poles", f"bil10iso035_{ch}_t{tm:.2f}_boot_r2.csv"))
        for (kx, ky), g in P.groupby([P.kx.round(6), P.ky.round(6)]):
            xp = pos(kx, ky)
            if xp is None or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            reps_ = np.array([pb.lowest(h) for _, h in g[g.real > 0].groupby("real")]); om = pb.lowest(g[g.real == 0])
            if ch == "Cminus" and np.isclose(kx, PI) and np.isclose(ky, PI):
                dom = lambda h: abs(h[h.weight > 0].sort_values("weight").omega.iloc[-1]); om = dom(g[g.real == 0]); reps_ = np.array([dom(h) for _, h in g[g.real > 0].groupby("real")])
            out.append(dict(ch=ch, tmax=tm, x=round(xp, 3), omega=om, sd=np.nanstd(reps_), qmc=np.interp(xp, q.i, q.value)))
D = pd.DataFrame(out).drop_duplicates(["ch", "tmax", "x"]); D.to_csv(os.path.join(H, "bilayer_10_iso035.csv"), index=False)
for ch in ("Cplus", "Cminus"):
    w = D[D.ch == ch].pivot_table(index="x", columns="tmax", values=["omega", "sd"]); w["qmc"] = D[D.ch == ch].groupby("x").qmc.first()
    print(f"\n{ch}:"); print(w.round(2).to_string())
    for tm in (0.30, 0.35):
        r = D[(D.ch == ch) & (D.tmax == tm)]; ok = r.sd < 0.3; d = r.omega - r.qmc
        print(f"  iso t<={tm}: resolved {ok.sum()}/{len(r)}, median Δ vs QMC {d[ok].median():+.3f}, median σ {r.sd.median():.3f}")
