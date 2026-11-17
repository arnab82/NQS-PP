#!/usr/bin/env python3
"""methods_at_k.py -- one momentum, three extraction methods on the same task-bootstrap replicas and windows:
PSD-Prony rank 2 (from out/poles/<name>_tJ*_boot_r2.csv), symmetric matrix pencil (SMP, C(−t) = C(t)*), and windowed
filter diagonalization (FDM; diagnostic only — not used for the bands). For each window (t·J ≤ 1.0, 1.2): S(k) and its
σ, the data C(k,t)/C(k,0), and every pole with ≥ 5 % weight (pooled value, bootstrap 16–84 % of the lowest ≥ 20 % pole).
    python3 methods_at_k.py <name> <kx/π> <ky/π>        e.g. ss_8_0.72 1 1
Writes out/<name>_methods_k<kx>_<ky>.csv and prints a summary.
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis"))
from j1j2_05_methods import smp, fdm                                   # same implementations as the 2026-11-11 method test
PI = np.pi; name = sys.argv[1]; kx, ky = float(sys.argv[2]) * PI, float(sys.argv[3]) * PI
S = pd.read_csv(os.path.join(H, "out", f"{name}_signals.csv")); S["t"] = S.t.round(4)
g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
S0 = piv[0.0].values; print(f"{name} k = ({sys.argv[2]},{sys.argv[3]})π: S(k) = {S0[0].real:.4f} ± {np.std(S0[1:].real):.4f}")
r0 = (piv.loc[0] / piv.loc[0, 0.0]).values; print("  C(k,t)/C(k,0), t·J = 0, 0.2, …, 1.2:")
print("   Re", np.round(r0.real, 3)); print("   Im", np.round(r0.imag, 3))
def low(om, w, thr=0.20):
    f = w / max(w.sum(), 1e-300); c = [o for o, ff in sorted(zip(om, f)) if ff >= thr and o > 0.05]; return c[0] if c else np.nan
rows = []
for tm, tj in ((0.25, "1.0"), (0.30, "1.2")):
    cols = [t for t in piv.columns if t <= tm + 1e-9]
    P = pd.read_csv(os.path.join(H, "out", "poles", f"{name}_tJ{tj}_boot_r2.csv")); P = P[np.isclose(P.kx, kx) & np.isclose(P.ky, ky)]
    for meth in ("psd2", "smp", "fdm"):
        lows, pooled = [], None
        for b in piv.index:
            if meth == "psd2":
                q = P[P.real == b]; om, w = q.omega.values, q.weight.values
            else:
                c = piv.loc[b, cols].values
                try: om, w = (smp if meth == "smp" else fdm)(c)
                except Exception: continue
            if b == 0: pooled = (om, w)
            else: lows.append(low(om, w))
        lows = np.array(lows); lows = lows[np.isfinite(lows)]
        om, w = pooled; f = w / max(w.sum(), 1e-300); keep = f >= 0.05
        poles = "  ".join(f"{o:.2f} J ({100 * ff:.0f} %)" for o, ff in sorted(zip(om[keep], f[keep])))
        lo = low(om, w); band = (np.percentile(lows, 16), np.percentile(lows, 84)) if len(lows) > 10 else (np.nan, np.nan)
        rows.append(dict(window=tj, method=meth, lowest=lo, lo16=band[0], hi84=band[1], frac_replicas=len(lows) / (len(piv) - 1), poles=poles))
        print(f"  t·J ≤ {tj}  {meth:5s} lowest {lo:5.2f} J  [{band[0]:.2f}–{band[1]:.2f}]  ({100 * len(lows) / (len(piv) - 1):.0f} % of replicas have a ≥ 20 % line)   poles: {poles}")
pd.DataFrame(rows).to_csv(os.path.join(H, "out", f"{name}_methods_k{sys.argv[2]}_{sys.argv[3]}.csv"), index=False)
