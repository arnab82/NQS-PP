"""build_tfim.py -- TFIM C^zz(k,t) on Gamma-X-M-Gamma from per-task site files: pooled (real 0) + leave-one-block-out jackknife
replicas (real 1..NB). Sites in snake order (square_bands.jl): row y = (s-1)//L, column x = (s-1)%L on even rows, L-1-(s-1)%L on odd rows;
C(k) averaged over the 8 D4 images of k, as in square_bands.jl; checked against the stored k-space data (extq)."""
import os, sys, glob, numpy as np, pandas as pd
CR = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/TFIM"); U = f"{CR}/PP-NQS-TFIM-update-2026-11-07"
R20 = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/analysis_2026-11-08/tfim/L20/w6")
SRC = {8: f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_8x8_g3.044/results", 12: f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_12x12_g3.044/results",
       16: f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_16x16_g3.044/results", 20: R20, 24: f"{U}/PP-NQS-TFIM-t1/tfim_24x24_g3.044/results",
       30: f"{CR}/PP-NQS-TFIM-rerun__tfim_30x30_g3.044/completed_raw_csv"}
H = os.path.dirname(os.path.abspath(__file__)); PI = np.pi
def build(L, NB=8):
    fs = sorted(glob.glob(f"{SRC[L]}/nqs_corr_*_t1_s*.csv")); A = []
    for f in fs:
        q = pd.read_csv(f, usecols=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4)
        q = q.drop_duplicates(["time", "site"], keep="last"); p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
        A.append(p.reindex(columns=range(1, L * L + 1)))
    tmin = min(a.index.max() for a in A); ts = A[0].index[A[0].index <= tmin + 1e-9]; A = np.array([a.loc[ts].values for a in A])
    s = np.arange(L * L); y = s // L; x = np.where(y % 2 == 0, s % L, L - 1 - s % L)
    path = [(m, 0) for m in range(L // 2 + 1)] + [(L // 2, n) for n in range(1, L // 2 + 1)] + [(m, m) for m in range(L // 2 - 1, -1, -1)]
    blocks = np.array_split(np.arange(len(A)), min(NB, len(A))); reps = [A.mean(0)] + [np.delete(A, b, 0).mean(0) for b in blocks]
    rows = []
    for r, C in enumerate(reps):
        for (m, n) in dict.fromkeys(path):
            kx, ky = 2 * PI * m / L, 2 * PI * n / L
            imgs = {(a * p, b * q) for (p, q) in ((kx, ky), (ky, kx)) for a in (1, -1) for b in (1, -1)}
            v = np.mean([C @ np.exp(1j * (qx * x + qy * y)) for qx, qy in imgs], axis=0)
            rows += [(L, kx, ky, r, t, z.real, z.imag) for t, z in zip(ts, v)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(f"{H}/tfim_{L}_path_signals.csv", index=False)
    print(L, len(fs), "tasks, t <=", ts[-1], "blocks", len(blocks))
for L in map(int, sys.argv[1:]): build(L)
