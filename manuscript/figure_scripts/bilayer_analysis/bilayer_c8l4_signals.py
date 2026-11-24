#!/usr/bin/env python3
"""bilayer_c8l4_signals.py -- layer-channel signals of the C4v-projected bilayer states on the Ferrari–Becca path.
C_iso,j(t) = (2 C^xx_j + C^zz_j)/3 from source site 1 (layer 1, r = 0); geometry_*.csv gives each site's (x, y, layer).
    C_±(k,t) = Σ_{j in layer 1} e^{ik·r_j} C_j(t) ± Σ_{j in layer 2} e^{ik·r_j} C_j(t)
C_− = k_z = π (gapless at (π,π) in the Néel phase), C_+ = k_z = 0. Pooled data (real = 0) + NB parametric-bootstrap replicas
(C_j + err_j ξ, complex Gaussian, err_iso = √(4 err_x² + err_z²)/3).
    python3 bilayer_c8l4_signals.py <results dir> <L> [NB=100]  -> c8l4_<L>x<L>/bilayer_<L>_{Cminus,Cplus}_signals.csv
"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "j1j2_analysis"))
from fb_path import fb_path
R, L = sys.argv[1], int(sys.argv[2]); NB = int(os.environ.get("NB", "100"))
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, f"c8l4_{L}x{L}" + os.environ.get("OUTTAG", "")); os.makedirs(OUT, exist_ok=True)   # OUTTAG: separate folder for another state/run
fx = [f for f in os.listdir(R) if f.startswith("nqs_corr_xtx") and f.endswith("combined.csv")][0]
geo = pd.read_csv(os.path.join(R, [f for f in os.listdir(R) if f.startswith("geometry_xtx")][0])).set_index("site")
d = {ch: pd.read_csv(os.path.join(R, fx.replace("xtx", ch))) for ch in ("xtx", "ztz")}
def task_mean(ch):                                    # combined file empty (merge failed): mean of the task files
    qs = []
    for f in sorted(os.listdir(R)):
        if f.startswith(f"nqs_corr_{ch}_") and "_t1_s" in f:
            q = pd.read_csv(os.path.join(R, f))
            for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
            q = q.dropna(subset=["time", "site", "Re", "Im"])
            if len(q): q["time"] = q.time.round(4); qs.append(q.drop_duplicates(["time", "site"], keep="last"))
    tmax = min(q.time.max() for q in qs); q = pd.concat(qs); q = q[q.time <= tmax + 1e-9]
    m = q.groupby(["time", "site"], as_index=False)[["Re", "Im"]].mean(); m["err_Re"] = m["err_Im"] = 0.0
    print(f"{ch}: combined file empty, pooled mean of {len(qs)} task files to t = {tmax}"); return m
for ch in d:
    if d[ch].empty: d[ch] = task_mean(ch)
for ch, q in d.items():                               # repeated headers (resumed tasks): coerce and drop
    for c in ("time", "site", "Re", "Im", "err_Re", "err_Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
    d[ch] = q.drop_duplicates(["time", "site"], keep="last")
ts = np.sort(sorted(set(d["xtx"].time.unique()) & set(d["ztz"].time.unique()))); N = len(geo)   # common times
piv = lambda q, c: q.pivot(index="time", columns="site", values=c).loc[ts, range(1, N + 1)].values
C = (2 * (piv(d["xtx"], "Re") + 1j * piv(d["xtx"], "Im")) + piv(d["ztz"], "Re") + 1j * piv(d["ztz"], "Im")) / 3
E = np.sqrt(4 * (piv(d["xtx"], "err_Re") ** 2 + piv(d["xtx"], "err_Im") ** 2) + piv(d["ztz"], "err_Re") ** 2 + piv(d["ztz"], "err_Im") ** 2) / 3
x = geo.loc[range(1, N + 1), "x"].values; y = geo.loc[range(1, N + 1), "y"].values; lay = geo.loc[range(1, N + 1), "basis"].values
sgn = {"Cminus": np.where(lay == 1, 1.0, -1.0), "Cplus": np.ones(N)}
pts = list(dict.fromkeys(fb_path(L)[0])); rng = np.random.default_rng(1)
if os.environ.get("BOOT", "param") == "task":       # resample whole array tasks (each task = independent samples)
    def tasks(ch):
        out = []
        for f in sorted(os.listdir(R)):
            if not (f.startswith(f"nqs_corr_{ch}_") and "_t1_s" in f): continue
            q = pd.read_csv(os.path.join(R, f))
            for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
            q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
            q = q.drop_duplicates(["time", "site"], keep="last")
            if q.empty or q.time.max() < ts[-1] - 1e-9: continue           # only tasks that reach the last common t
            out.append(piv(q, "Re") + 1j * piv(q, "Im"))
        return np.array(out)
    TX, TZ = tasks("xtx"), tasks("ztz")
    print(f"task bootstrap: {len(TX)} xtx and {len(TZ)} ztz tasks to t = {ts[-1]}")
    C = (2 * TX.mean(0) + TZ.mean(0)) / 3
    reps = [C] + [(2 * TX[rng.integers(0, len(TX), len(TX))].mean(0) + TZ[rng.integers(0, len(TZ), len(TZ))].mean(0)) / 3
                  for _ in range(NB)]
else:
    reps = [C] + [C + E * (rng.standard_normal(E.shape) + 1j * rng.standard_normal(E.shape)) / np.sqrt(2) for _ in range(NB)]
for ch, s in sgn.items():
    rows = []
    for b, Cb in enumerate(reps):
        for kx, ky in pts:
            c = Cb @ (s * np.exp(1j * (kx * x + ky * y)))
            rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, c)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(OUT, f"bilayer_{L}_{ch}_signals.csv"), index=False)
print(f"wrote {OUT}/bilayer_{L}_{{Cminus,Cplus}}_signals.csv  (t ≤ {ts[-1]}, {len(pts)} momenta, {NB} replicas)")
