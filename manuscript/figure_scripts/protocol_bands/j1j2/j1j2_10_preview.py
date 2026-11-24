#!/usr/bin/env python3
"""j1j2_10_preview.py -- PREVIEW bands of the 10x10 J1-J2 model at J2 = 0.5 (state c8l4_pp1118, 2e-6 + w10) from the LOCAL Mac
contraction (tasks 9001: t <= 0.20, 40 samples; 9101: t <= 0.30, 50 samples), before the cluster tiers arrive.
Same protocol as protocol_bands.py (C_iso = (2 C_xx + C_zz)/3, rank-2 PSD-Prony, lowest pole with >= 20 % of the weight at
w > 0.05 J, windows t <= 0.25 and 0.30), with one difference: only one task reaches t = 0.30, so the error bars are a
PARAMETRIC bootstrap from the per-site standard errors of the task means (independent Gaussian per site and time), which
underestimates the error where the site errors are correlated (large S(k)): at M the task-to-task scatter of C(M, 0) with
40-50 samples is +-3 (values 3-17 per task), about 5-8x the parametric error, so this preview's error bars at M are too small.  t <= 0.20 pools both tasks (90 samples).
    python3 j1j2_10_preview.py -> out/j1j2_05_10_signals.csv, poles, fig_j1j2_05_10_{freq_momentum,correlations}.png
"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb
RES = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/j1j2-10x10-J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results")
NAME = "j1j2_05_10"
pb.SYS[NAME] = dict(res=RES, w="w/j1j2_10.csv", L=10, nodes=pb.FBN, labels=pb.FBL, ref="vmc05",
                    title="10×10 J1–J2, J2 = 0.5, RBM × pair product (+0.24 % vs Nomura & Imada 2021), 2e-6 + w10 — LOCAL PREVIEW (tasks 9001, 9101, 9102: 140 samples to t = 0.20, 100 at 0.25–0.30)")
TS = np.round(np.arange(0, pb.TMAX + 1e-9, 0.05), 4)

def channel(ch, N):
    """pooled mean and standard error per (t, site), weighting tasks by their sample counts"""
    acc = {}
    for f in sorted(glob.glob(os.path.join(RES, f"nqs_corr_{ch}_*_t1_s9*.csv"))):
        q = pd.read_csv(f); q["time"] = q.time.round(4)
        if q.time.max() < 0.20 - 1e-9: continue                      # skip tasks still at their first steps (e.g. a new batch)
        for (t, j), r in q.groupby(["time", "site"]):
            r = r.iloc[-1]; n = r.n_samples; acc.setdefault((t, int(j)), []).append((n, r.Re + 1j * r.Im, r.err_Re, r.err_Im))
    M = np.full((len(TS), N), np.nan, complex); E = np.zeros((len(TS), N, 2))
    for k, t in enumerate(TS):
        for j in range(1, N + 1):
            v = acc.get((t, j))
            if not v: continue
            n = np.array([a[0] for a in v], float); w = n / n.sum()
            M[k, j - 1] = sum(wi * a[1] for wi, a in zip(w, v))
            E[k, j - 1] = [np.sqrt(sum((wi * a[2]) ** 2 for wi, a in zip(w, v))), np.sqrt(sum((wi * a[3]) ** 2 for wi, a in zip(w, v)))]
    return M, E

def signals():
    c = pb.SYS[NAME]; W = pd.read_csv(os.path.join(P, c["w"])); N = W.site.max(); L = c["L"]
    MX, EX = channel("xtx", N); MZ, EZ = channel("ztz", N)
    ok = ~np.isnan(MX).any(1) & ~np.isnan(MZ).any(1); print(f"{NAME}: complete times {TS[ok]}")
    pts, xs, ticks = pb.path_points(L, c["nodes"]); rng = np.random.default_rng(5)
    Wm = {(m, n): g.sort_values("site") for (m, n), g in W.groupby(["m", "n"])}
    wv = {mn: (Wm[mn].wre + 1j * Wm[mn].wim).values for mn in set(pts)}
    rows = []
    for b in range(pb.NB + 1):
        draw = lambda M, E: M if b == 0 else M + rng.normal(size=M.shape) * E[..., 0] + 1j * rng.normal(size=M.shape) * E[..., 1]
        Cb = (2 * draw(MX, EX) + draw(MZ, EZ)) / 3
        for mn in sorted(set(pts)):
            kx, ky = Wm[mn].kx.iloc[0], Wm[mn].ky.iloc[0]; s = Cb @ wv[mn]
            rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v, o in zip(TS, s, ok) if o]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, f"{NAME}_signals.csv"), index=False)

if __name__ == "__main__":
    signals(); pb.fits(NAME); pb.plot(NAME)
