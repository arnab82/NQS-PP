#!/usr/bin/env python3
"""square10_100k_fullbz.py -- square Heisenberg 10x10, full Brillouin zone from the 106k-sample run (same tasks as square10_100k.py:
C4v-projected complex alpha = 8, 2e-6 + w8, 106 000 samples per channel, records to t = 0.40).
Every one of the L^2 = 100 momenta is fitted independently: C_iso = (2 C_xx + C_zz)/3, rank-2 PSD-Prony on t <= TW (default 0.35),
lowest line >= 20 % weight at w > 0.05 J, task bootstrap (whole tasks resampled, xx and zz independently, sample-count weighted).
    python3 square10_100k_fullbz.py -> sq10_100k_fullbz.csv (tag square_10_106k; columns as fullbz_lines.csv)
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); import protocol_bands as pb
D0 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/Nov19-results/square_10x10_c8l4_cut2e-6_w8")
L, NB, PI, TM = 10, 200, np.pi, 0.40
TW = os.environ.get("TW", "0.35")
geo = pd.read_csv(f"{D0}/results/geometry_xtx_square_10x10_cut2e-6_w8_a8.csv"); x = dict(zip(geo.site, geo.x)); y = dict(zip(geo.site, geo.y))
sites = sorted(geo.site); ts = np.round(np.arange(0, float(TW) + 1e-9, 0.05), 4)

def tasks(ch):
    A, n = [], []
    for f in sorted(glob.glob(f"{D0}/results*/nqs_corr_{ch}_*_t1_s*.csv")):
        q = pd.read_csv(f); q["time"] = q.time.round(4); q = q[q.time <= TM + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.time.max() < TM - 1e-9: continue                     # same task set as square10_100k.py (records to t = 0.40)
        p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
        A.append(p.reindex(index=ts, columns=sites).values); n.append(int(q.n_samples.iloc[-1]))
    return np.array(A), np.array(n, float)

X, nx = tasks("xtx"); Z, nz = tasks("ztz")
print(f"xtx {len(X)} tasks / {int(nx.sum())} samples, ztz {len(Z)} tasks / {int(nz.sum())} samples; fit window t <= {TW}")
mns = [(m, n) for m in range(L) for n in range(L)]
ph = np.array([[np.exp(1j * 2 * PI / L * (m * (x[s] - x[1]) + n * (y[s] - y[1]))) for s in sites] for m, n in mns])   # (100, N)
rng = np.random.default_rng(11); rows = []
wavg = lambda A, w, i: np.tensordot(w[i], A[i], 1) / w[i].sum()
for b in range(NB + 1):
    ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
    C = (2 * wavg(X, nx, ix) + wavg(Z, nz, iz)) / 3                 # (t, site)
    Ck = C @ ph.T                                                     # (t, k)
    for j, (m, n) in enumerate(mns):
        k = 2 * PI * np.array([m, n]) / L
        rows += [(L, k[0], k[1], b, t, v.real, v.imag) for t, v in zip(ts, Ck[:, j])]
SIG = f"sq10k_fbz_signals_t{TW}.csv"; OTAG = f"sq10k_fbz_t{TW}"
pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, SIG), index=False)
subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")],
               env=dict(os.environ, SIG=SIG, OTAG=OTAG, TMAX=TW), check=True, cwd=pb.OUT, stdout=subprocess.DEVNULL)
S = pd.read_csv(os.path.join(pb.OUT, SIG)); S = S[S.t == 0]
p = pd.read_csv(os.path.join(pb.OUT, "poles", f"{OTAG}_boot_r2.csv")); out = []
for m, n in mns:
    k = 2 * PI * np.array([m, n]) / L; s0 = S[np.isclose(S.kx, k[0]) & np.isclose(S.ky, k[1])]
    r = dict(tag="square_10_106k", kx=k[0], ky=k[1], S=s0[s0.real == 0].Re.iloc[0], S_sd=s0[s0.real > 0].Re.std())
    g = p[np.isclose(p.kx, k[0]) & np.isclose(p.ky, k[1])]
    if (m, n) == (0, 0) or g.empty or abs(r["S"]) < 3 * r["S_sd"]: r["omega"] = r["sd"] = np.nan
    else:
        r["omega"] = pb.lowest(g[g.real == 0]); r["sd"] = np.nanstd([pb.lowest(q) for _, q in g[g.real > 0].groupby("real")])
    out.append(r)
D = pd.DataFrame(out)[["tag", "kx", "ky", "S", "S_sd", "omega", "sd"]]
D.to_csv(os.path.join(H, "sq10_100k_fullbz.csv"), index=False)
print(f"{np.isfinite(D.omega).sum()} of {len(D)} momenta fitted; bootstrap error > 0.3 J at {(D.sd > 0.3).sum()}")
print(D.assign(m=(D.kx * L / (2 * PI)).round().astype(int), n=(D.ky * L / (2 * PI)).round().astype(int))
      .query("m >= n and m <= 5")[["m", "n", "S", "omega", "sd"]].round(3).to_string(index=False))
