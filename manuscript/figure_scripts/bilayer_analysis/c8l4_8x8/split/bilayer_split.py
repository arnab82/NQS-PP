#!/usr/bin/env python3
"""bilayer_split.py -- is a two-patch momentum of the 8x8x2 bilayer one line split by the rank-2 fit, or two lines?

For every momentum of both channels (k_z = 0: Cplus, k_z = pi: Cminus), on the pooled signal and its 200 task-bootstrap replicas:
  psd1/psd2/psd3   PSD-Prony rank 1/2/3 (psd_ranks_damp.jl, run before), t <= 0.30 and 0.35, damping eta = 0, 0.25, 0.5, 1 J
  smp2/smp3        symmetric matrix pencil, rank capped at 2 / 3 (poles on the unit circle, NNLS weights)
  fdmW             windowed filter diagonalization restricted to [2.2, 3.0] J (user window) and [1.5, 3.8] J
  chi2             rank 1 vs rank 2 on the pooled data: chi^2 per point with the bootstrap variance of Re and Im at every t;
                   if rank 1 already fits to chi^2/dof ~ 1, the data do not resolve two lines.
Times in code time t (signals), frequencies in J (omega_code = 4 omega_J). Writes split_summary.csv.
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(H)
sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis"))
from j1j2_05_methods import sym, nnls_w, fdm_window
DT = 0.05; WMIN = 0.20

def smp(c, cap):
    n, cs = sym(c); Nn = len(cs); Lh = Nn // 2
    Y = np.array([cs[i:i + Lh + 1] for i in range(Nn - Lh)]); _, s, Vh = np.linalg.svd(Y, full_matrices=False)
    V = Vh[:cap].T; z = np.linalg.eigvals(np.linalg.pinv(V[:-1]) @ V[1:]); z = z / np.abs(z)
    return -np.angle(z) / DT / 4, nnls_w(n, cs, z)

def fdmw(c, lo, hi, K=3):
    n, cs = sym(c); Nm = -n[0]; c0 = abs(cs[Nm]); u, a = fdm_window(cs, Nm, lo, hi, K=K)
    om = -np.angle(u) / DT / 4; ga = -np.log(np.abs(u)) / DT / 4
    k = (om >= lo) & (om < hi) & (np.abs(ga) < 1.0) & (np.abs(a) < 2 * c0)
    if not k.any(): return np.array([]), np.array([])
    z = u[k] / np.abs(u[k]); return -np.angle(z) / DT / 4, nnls_w(n, cs, z)

def low(om, w):
    om, w = np.asarray(om, float), np.abs(np.asarray(w, float))
    if w.sum() <= 0: return np.nan
    f = w / w.sum(); c = sorted(o for o, ff in zip(om, f) if ff >= WMIN and o > 0.05); return c[0] if c else np.nan

def model(t, om, w):                      # C(t) = sum_l w_l e^{-i 4 omega_l t}
    return (np.asarray(w)[None, :] * np.exp(-1j * 4 * np.asarray(om)[None, :] * t[:, None])).sum(1)

rows = []
for ch in ("Cplus", "Cminus"):
    S = pd.read_csv(os.path.join(D, f"bilayer_8_{ch}_signals.csv")); S["t"] = S.t.round(4)
    for tm in (0.30, 0.35):
        P = pd.read_csv(os.path.join(H, f"psd_{ch}_{tm:.2f}.csv")); P["tmax"] = P.tmax.round(2)
        for (kx, ky), g in S.groupby([S.kx.round(4), S.ky.round(4)]):
            if np.isclose(kx, 0) and np.isclose(ky, 0) and ch == "Cplus": continue      # Gamma, k_z = 0: not measured
            sig = {r: (h.sort_values("t").Re + 1j * h.sort_values("t").Im).values for r, h in g[g.t <= tm + 1e-9].groupby("real")}
            t = np.sort(g[g.t <= tm + 1e-9].t.unique()); B = np.array([sig[r] for r in sorted(sig) if r > 0])
            var = np.concatenate([B.real.var(0), B.imag.var(0)])[1:]; var[var <= 0] = np.nan   # t = 0 imag is ~0
            pk = P[np.isclose(P.kx, kx, atol=1e-4) & np.isclose(P.ky, ky, atol=1e-4)]
            row = dict(channel=ch, kx=kx, ky=ky, tmax=tm, S=sig[0][0].real)
            for rank in (1, 2, 3):
                for eta in (0.0, 0.25, 0.5, 1.0):
                    q = pk[(pk["rank"] == rank) & np.isclose(pk.eta, eta)]
                    q0 = q[q.real == 0]; reps = [low(h.omega, h.weight) for _, h in q[q.real > 0].groupby("real")]
                    tag = f"psd{rank}" + ("" if eta == 0 else f"_eta{eta:g}")
                    row[tag] = low(q0.omega, q0.weight); row[tag + "_sd"] = np.nanstd(reps)
                    if eta == 0 and rank in (1, 2):
                        r_ = model(t, q0.omega.values, q0.weight.values) - sig[0]
                        res = np.concatenate([r_.real, r_.imag])[1:]
                        row[f"chi2_r{rank}"] = np.nansum(res ** 2 / var) / np.isfinite(var).sum()
                    if eta == 0 and rank == 2:
                        f = q0.weight / q0.weight.sum()
                        row["psd2_poles"] = " ".join(f"{o:.2f}({ff:.2f})" for o, ff in sorted(zip(q0.omega, f)))
            for cap in (2, 3):
                om, w = smp(sig[0], cap); row[f"smp{cap}"] = low(om, w)
                row[f"smp{cap}_sd"] = np.nanstd([low(*smp(b, cap)) for b in B])
            for lab, (lo, hi) in (("fdm_2.2_3.0", (2.2, 3.0)), ("fdm_1.5_3.8", (1.5, 3.8))):
                def one(c):
                    try:
                        om, w = fdmw(c, lo, hi); return om[np.argmax(w)] if len(om) else np.nan   # strongest line in the window
                    except Exception: return np.nan
                row[lab] = one(sig[0]); row[lab + "_sd"] = np.nanstd([one(b) for b in B])
            rows.append(row)
T = pd.DataFrame(rows); T.to_csv(os.path.join(H, "split_summary.csv"), index=False)
cols = ["channel", "kx", "ky", "tmax", "psd2_poles", "psd1", "psd2", "psd2_sd", "psd3", "smp2", "smp3", "fdm_2.2_3.0", "fdm_1.5_3.8",
        "psd2_eta0.5", "psd2_eta1", "chi2_r1", "chi2_r2"]
pd.set_option("display.width", 250)
print(T[cols].round(2).to_string(index=False))
