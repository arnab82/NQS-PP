#!/usr/bin/env python3
"""fullbz_j1j2_10.py -- lowest line on all 100 momenta of the 10x10 J1-J2 lattice at J2/J1 = 0.5 (user 2026-12-02: sixth panel of
fig_fullbz_all_v2). Same task set as the paper's band figure (pool_thu_T040: the five 24-26 Nov results folders, tasks reaching t = 0.40,
229 xx / 208 zz tasks, 53 650 / 83 200 samples), C_iso = (2 C^xx + C^zz)/3, task bootstrap (NB replicas), rank-2 PSD-Prony on t <= 0.40,
lowest line with the soft-mode rule of fullbz.py. Writes out/fullbz/j1j2_05_10_signals.csv, poles/j1j2_05_10_boot_r2.csv and
out/fullbz/j1j2_05_10_fullbz.csv (tag, kx, ky, S, omega, sd).
    python3 fullbz_j1j2_10.py"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "j1j2"))
S_ = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper")
os.environ.setdefault("SOURCES", ":".join([
    f"{S_}/Nov26-result/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results",
    f"{S_}/Nov25-result/quartz-bigred/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results",
    f"{S_}/Nov25-result/Co-worker/c8l4_pp1118/dyn_cut2e-6_w10/results",
    f"{S_}/NOV24-results/own/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results",
    f"{S_}/NOV24-results/x/c8l4_pp1118/dyn_cut2e-6_w10/results"]))
os.environ["TFULL"] = "0.40"
import protocol_bands as pb, fullbz as fb
import j1j2_10_preview_cluster as jc
TAG, L, TM = "j1j2_05_10", 10, 0.40; NB = int(os.environ.get("NB", "50")); rng = np.random.default_rng(11)

def main():
    W = pd.read_csv(os.path.join(H, "w", "j1j2_10.csv")); N = W.site.max()
    X, Z = jc.tasks("xtx", N), jc.tasks("ztz", N); print(len(X), "xx tasks,", len(Z), "zz tasks reach t =", TM)
    TS = jc.TS; keep = TS <= TM + 1e-9
    Wm = {mn: g.sort_values("site") for mn, g in W.groupby(["m", "n"])}; rows = []
    for b in range(NB + 1):
        ix = range(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = range(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        Cx, _ = jc.pooled(X, ix); Cz, _ = jc.pooled(Z, iz); C = ((2 * Cx + Cz) / 3)[keep]
        for mn, g in Wm.items():
            s = C @ (g.wre + 1j * g.wim).values; rows += [(L, g.kx.iloc[0], g.ky.iloc[0], b, t, v.real, v.imag) for t, v in zip(TS[keep], s)]
    fb.write(TAG, rows); fb.fit(TAG, TM)
    P = pd.read_csv(os.path.join(fb.FO, "poles", f"{TAG}_boot_r2.csv")); S = pd.read_csv(os.path.join(fb.FO, f"{TAG}_signals.csv"))
    S0 = S[(S.real == 0) & (S.t == 0)]; out = []
    for (kx, ky), g in P.groupby([P.kx.round(5), P.ky.round(5)]):
        s0 = S0[np.isclose(S0.kx, kx, atol=1e-4) & np.isclose(S0.ky, ky, atol=1e-4)].Re
        reps = [fb.low_soft(h) for _, h in g[g.real > 0].groupby("real")]
        out.append(dict(tag=TAG, kx=kx, ky=ky, S=s0.iloc[0] if len(s0) else np.nan, omega=fb.low_soft(g[g.real == 0]), sd=np.nanstd(reps) if reps else np.nan))
    D = pd.DataFrame(out); D.to_csv(os.path.join(fb.FO, f"{TAG}_fullbz.csv"), index=False)
    print(D.omega.describe().round(3)); print("sd > 0.3 J at", int((D.sd > 0.3).sum()), "of", len(D), "momenta")

if __name__ == "__main__":
    main()
