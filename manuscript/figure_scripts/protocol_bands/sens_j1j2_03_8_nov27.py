"""8x8 J1-J2, J2 = 0.3, pooled t <= 0.40 data (pool_j1j2_03_8_t040_nov27.py): bootstrap + window + super-resolution checks.

Same signals file for every window (tasks reaching t = 0.40, sample-weighted, 200 task-bootstrap replicas + central), so the
window and method comparisons are on identical data. Windows t <= 0.25 / 0.30 / 0.35 / 0.40 (code time); methods PSD-Prony
rank 1 / 2 / 3 (out/psd_rank2 family: superres/psd_ranks_damp.jl, no damping) and the symmetric matrix pencil (no FDM).
Lowest line: lowest pole with >= 20 % of the weight at omega > 0.05 J; at M the soft rule (omega > -0.5 J).
Writes out/pool_nov27_j1j2_03_8/sens_lines.csv (rewritten after every window) and figures/preview_j1j2_03_8_sens_nov27.png.
    SIG=pool_T0.40_signals.csv (default) python3 sens_j1j2_03_8_nov27.py
"""
import os, sys, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis"))
import protocol_bands as pb
from j1j2_05_methods import smp
D = os.path.join(pb.OUT, os.environ.get("OUT_NAME", "pool_nov27_j1j2_03_8")); SIG = os.path.join(D, os.environ.get("SIG", "pool_T0.40_signals.csv"))
WINS = (0.25, 0.30, 0.35, 0.40); NORM = {0.25: 0.9995, 0.30: 0.9969, 0.35: 0.9875, 0.40: 0.9643}; WMIN = 0.20; PI = np.pi

def low_w(om, w, soft=False):
    om, w = np.asarray(om, float), np.abs(np.asarray(w, float)); f = w / max(w.sum(), 1e-300)
    c = sorted(o for o, ff in zip(om, f) if ff >= WMIN and o > (-0.5 if soft else 0.05)); return c[0] if c else np.nan

c = pb.SYS["j1j2_03_8"]; W = pd.read_csv(os.path.join(H, c["w"])); pts, xs, ticks = pb.path_points(8, c["nodes"])
kof = {(m, n): (g.kx.iloc[0], g.ky.iloc[0]) for (m, n), g in W.groupby(["m", "n"])}
S = pd.read_csv(SIG); S["t"] = S.t.round(4); smax = np.abs(S[(S.t == 0) & (S.real == 0)].Re).max()
rows = []
for T in WINS:
    pf = os.path.join(D, f"sens_psd_T{T:.2f}.csv")
    if not os.path.isfile(pf):
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(H, "superres", "psd_ranks_damp.jl")], check=True,
                       stdout=subprocess.DEVNULL, env=dict(os.environ, SIG=SIG, OUT=pf, TMAX=f"{T:.2f}", RANKS="1 2 3", ETAS="0"))
    PS = pd.read_csv(pf)
    for mn, x in zip(pts, xs):
        if mn == (0, 0) or any(r["m"] == mn[0] and r["n"] == mn[1] and r["T"] == T for r in rows): continue
        kx, ky = kof[mn]; soft = mn == (4, 4); g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
        piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
        Sk = piv.loc[0, 0.0].real; Ssd = np.real(piv.loc[1:, 0.0].values).std()
        if not abs(Sk) > max(3 * Ssd, 0.01 * smax): continue
        cols = [t for t in piv.columns if t <= T + 1e-9]; q = PS[np.isclose(PS.kx, kx) & np.isclose(PS.ky, ky)]
        res = {m: [] for m in ("psd1", "psd2", "psd3", "smp")}
        for b in piv.index:
            qb = q[q.real == b]
            for r in (1, 2, 3):
                qr = qb[qb["rank"] == r]; res[f"psd{r}"].append(low_w(qr.omega, qr.weight, soft) if len(qr) else np.nan)
            try: om, w = smp(piv.loc[b, cols].values); res["smp"].append(low_w(om, w, soft))
            except Exception: res["smp"].append(np.nan)
        for m, v in res.items():
            v = np.array(v, float); vb = v[1:][np.isfinite(v[1:])]
            rows.append(dict(T=T, norm=NORM[T], m=mn[0], n=mn[1], kx=kx, ky=ky, x=x, S=Sk, method=m, omega=v[0],
                             sd=vb.std() if len(vb) > 5 else np.nan, median=np.median(vb) if len(vb) else np.nan,
                             lo=np.percentile(vb, 16) if len(vb) > 10 else np.nan, hi=np.percentile(vb, 84) if len(vb) > 10 else np.nan,
                             frac=len(vb) / (len(v) - 1)))
    pd.DataFrame(rows).to_csv(os.path.join(D, "sens_lines.csv"), index=False); print(f"T={T:.2f} done", flush=True)
