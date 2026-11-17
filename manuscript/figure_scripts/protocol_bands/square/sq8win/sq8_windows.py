#!/usr/bin/env python3
"""sq8_windows.py -- window sensitivity on the square Heisenberg 8×8 (PP-NQS, 1e-6 + w8, 19 tasks × 10^4 samples; data to t = 0.40):
C_iso along Γ–X–M–Γ and the zone boundary, task bootstrap (200 replicas), then PSD-Prony rank 2 and rank 3 and the symmetric matrix
pencil at t_max = 0.25, 0.30, 0.35, 0.40.  -> sq8_windows.csv (m, n, tmax, method, omega, sd)
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); sys.path.insert(0, os.path.join(PB, "..", "j1j2_analysis"))
import protocol_bands as pb
from j1j2_05_methods import smp
PI, L, N, NB, TMAX = np.pi, 8, 64, 200, 0.40; WINS = [0.25, 0.30, 0.35, 0.40]
NQSD = os.path.join(PB, "..", "heisenberg_sizes", "s2_test")
geo = pd.read_csv(os.path.join(H, "..", "sq8_geom.csv")).set_index("site"); x = geo.loc[range(1, N + 1), "x"].values; y = geo.loc[range(1, N + 1), "y"].values
def load(f):
    q = pd.read_csv(f)
    for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
    q = q[q.time <= TMAX + 1e-9].drop_duplicates(["time", "site"], keep="last")
    return q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
def tasks(files):
    ps_ = [load(f) for f in files]; ps_ = [p for p in ps_ if len(p) and p.index.max() >= TMAX - 1e-9]
    ts = ps_[0].index.values; return ts, np.array([p.loc[ts, range(1, N + 1)].values for p in ps_])
sig = os.path.join(H, "sq8w_signals.csv")
pts = sorted({(m, 0) for m in range(1, 5)} | {(4, n) for n in range(1, 5)} | {(m, m) for m in range(1, 4)} | {(3, 1), (2, 2)})
if not os.path.isfile(sig):
    ts, X = tasks(sorted(glob.glob(os.path.join(NQSD, "L8w8_t0.4_c*", "xtx.csv")))); _, Z = tasks(sorted(glob.glob(os.path.join(NQSD, "L8w8_t0.4_c*", "ztz.csv"))))
    print(f"{len(X)} xtx and {len(Z)} ztz tasks, t ≤ {ts[-1]}")
    rng = np.random.default_rng(3); C0 = (2 * X.mean(0) + Z.mean(0)) / 3
    reps = [C0] + [(2 * X[rng.integers(0, len(X), len(X))].mean(0) + Z[rng.integers(0, len(Z), len(Z))].mean(0)) / 3 for _ in range(NB)]
    rows = []
    for b, Cb in enumerate(reps):
        for m, n in pts:
            kx, ky = 2 * PI * m / L, 2 * PI * n / L; c = Cb @ np.exp(1j * (kx * x + ky * y))
            rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, c)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(sig, index=False)
S = pd.read_csv(sig); S["t"] = S.t.round(4)
psdf = os.path.join(H, "sq8w_psd.csv")
if not os.path.isfile(psdf):
    parts = []
    for tm in WINS:
        f = os.path.join(H, f"_psd_{tm:.2f}.csv")
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(PB, "superres", "psd_ranks_damp.jl")],
                       env=dict(os.environ, SIG=sig, OUT=f, TMAX=str(tm), RANKS="2 3", ETAS="0"), check=True, stdout=subprocess.DEVNULL)
        parts.append(pd.read_csv(f))
    pd.concat(parts).to_csv(psdf, index=False)
PS = pd.read_csv(psdf); PS["tmax"] = PS.tmax.round(2)
def low(om, w):
    om, w = np.asarray(om, float), np.abs(np.asarray(w)); f = w / max(w.sum(), 1e-300)
    c = sorted(o for o, ff in zip(om, f) if ff >= 0.2 and o > 0.05); return c[0] if c else np.nan
rows = []
for m, n in pts:
    kx, ky = 2 * PI * m / L, 2 * PI * n / L; g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
    piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
    for tm in WINS:
        cols = [t for t in piv.columns if t <= tm + 1e-9]; ps_ = PS[np.isclose(PS.kx, kx) & np.isclose(PS.ky, ky) & np.isclose(PS.tmax, tm)]
        res = {"psd2": [], "psd3": [], "smp": []}
        for b in piv.index:
            q = ps_[ps_.real == b]
            for r in (2, 3): qr = q[q["rank"] == r]; res[f"psd{r}"].append(low(qr.omega, qr.weight) if len(qr) else np.nan)
            try: om, w = smp(piv.loc[b, cols].values); res["smp"].append(low(om, w))
            except Exception: res["smp"].append(np.nan)
        for meth, v in res.items():
            v = np.array(v, float); vb = v[1:][np.isfinite(v[1:])]
            rows.append(dict(m=m, n=n, kx=kx, ky=ky, tmax=tm, method=meth, omega=v[0], sd=np.std(vb) if len(vb) > 10 else np.nan))
D = pd.DataFrame(rows); D.to_csv(os.path.join(H, "sq8_windows.csv"), index=False)
print(D[D.method == "psd2"].pivot_table(index=["m", "n"], columns="tmax", values="omega").round(3).to_string())
