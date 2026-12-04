#!/usr/bin/env python3
"""fullbz_bilayer_10.py -- lowest line on all 100 in-plane momenta of the 2x10x10 bilayer, both channels (k_z = 0: C_plus, k_z = pi: C_minus)
(user 2026-12-02: the full-zone figure uses the production lattice 2x10x10, not 2x8x8). Same task set as the paper's band figure
(bil10_pool035: tasks reaching t = 0.35, 21 xx / 21 zz with matching task ids), C_iso = (2 C^xx + C^zz)/3, task bootstrap (NB replicas;
zz drawn from all zz tasks reaching 0.35, as bilayer_10_iso035.py), rank-2 PSD-Prony on t <= 0.35, lowest line with the soft-mode rule of
fullbz.py. Writes out/fullbz/bilayer_10_<ch>_signals.csv, poles/bilayer_10_<ch>_boot_r2.csv and out/fullbz/bilayer_10_fullbz.csv.
    python3 fullbz_bilayer_10.py"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import protocol_bands as pb, fullbz as fb
R = os.environ.get("BIL10_RES", os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/Nov26-result/bil10_pool035/results"))
L, TM, NZZ = 10, 0.35, int(os.environ.get("NZZ", "21")); NB = int(os.environ.get("NB", "50")); PI = np.pi; rng = np.random.default_rng(1)
geo = pd.read_csv(glob.glob(os.path.join(R, "geometry_ztz_*.csv"))[0]).set_index("site"); N = len(geo)
x, y, lay = (geo.loc[range(1, N + 1), c].values for c in ("x", "y", "basis"))
ts = np.round(np.arange(0, TM + 1e-9, 0.05), 4)

def load(ch):
    T, I = [], []
    for f in sorted(glob.glob(os.path.join(R, f"nqs_corr_{ch}_*_t1_s*.csv"))):
        q = pd.read_csv(f)
        for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int); q = q.drop_duplicates(["time", "site"], keep="last")
        p = (q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")).reindex(index=ts, columns=range(1, N + 1))
        if p.isna().values.any(): continue
        T.append(p.values); I.append(int(f.rsplit("_s", 1)[1][:-4]))
    return np.array(T), np.array(I)

def main():
    X, IX = load("xtx"); Z, IZ = load("ztz"); both = np.intersect1d(IX, IZ); Zall = Z
    zsel = list(both) + [i for i in sorted(IZ) if i not in set(both)]; zsel = np.array(zsel[:NZZ]); Zc = Z[np.isin(IZ, zsel)]
    print(len(X), "xx and", len(Zc), "zz tasks in the central pool (", len(Zall), "zz drawn from in the bootstrap )")
    reps = [(2 * X.mean(0) + Zc.mean(0)) / 3] + [(2 * X[rng.integers(0, len(X), len(X))].mean(0) + Zall[rng.integers(0, len(Zall), NZZ)].mean(0)) / 3 for _ in range(NB)]
    sgn = {"Cplus": np.ones(N), "Cminus": np.where(lay == 1, 1.0, -1.0)}; out = []
    for ch, s in sgn.items():
        tag = f"bilayer_10_{ch}"; rows = []
        for b, Cb in enumerate(reps):
            for m in range(L):
                for n in range(L):
                    kx, ky = 2 * PI * m / L, 2 * PI * n / L; v = Cb @ (s * np.exp(1j * (kx * x + ky * y)))
                    rows += [(L, kx, ky, b, t, z.real, z.imag) for t, z in zip(ts, v)]
        fb.write(tag, rows); fb.fit(tag, TM)
        P = pd.read_csv(os.path.join(fb.FO, "poles", f"{tag}_boot_r2.csv")); S = pd.read_csv(os.path.join(fb.FO, f"{tag}_signals.csv")); S0 = S[(S.real == 0) & (S.t == 0)]
        for (kx, ky), g in P.groupby([P.kx.round(5), P.ky.round(5)]):
            s0 = S0[np.isclose(S0.kx, kx, atol=1e-4) & np.isclose(S0.ky, ky, atol=1e-4)].Re
            r_ = [fb.low_soft(h) for _, h in g[g.real > 0].groupby("real")]
            out.append(dict(tag=tag, kx=kx, ky=ky, S=s0.iloc[0] if len(s0) else np.nan, omega=fb.low_soft(g[g.real == 0]), sd=np.nanstd(r_) if r_ else np.nan))
    D = pd.DataFrame(out); D.to_csv(os.path.join(fb.FO, "bilayer_10_fullbz.csv"), index=False)
    print(D.groupby("tag").omega.describe().round(3)); print(D.groupby("tag").apply(lambda d: int((d.sd > 0.3).sum()), include_groups=False))

if __name__ == "__main__":
    main()
