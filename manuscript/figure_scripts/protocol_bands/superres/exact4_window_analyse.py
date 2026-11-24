#!/usr/bin/env python3
"""exact4_window_analyse.py -- rank-1/2/3 PSD-Prony lowest lines of the exact 4x4 signals (exact4_window.py) at windows
t_max = 0.20 ... 0.40, folded to the irreducible wedge, against the exact Lanczos lines (exact4_lines.py).
    python3 exact4_window_analyse.py -> exact4/win_rank_lines.csv (J2,T,rank,kx,ky,omega,omega_low,err) + summary
"""
import os, numpy as np, pandas as pd
H_ = os.path.dirname(os.path.abspath(__file__))
ex = pd.read_csv(os.path.join(H_, "exact4", "win_exact_lines.csv")); ex["kx"] = ex.kx.round(3); ex["ky"] = ex.ky.round(3)
def fold(v): v = np.mod(v, 2 * np.pi); return np.minimum(v, 2 * np.pi - v)
rows = []
for j, J2 in (("00", 0.0), ("02", 0.2), ("05", 0.5)):
    for T in (0.20, 0.25, 0.30, 0.35, 0.40):
        d = pd.read_csv(os.path.join(H_, "exact4", f"win_psd_{j}_T{T:.2f}.csv"))
        for (kx, ky, rk), g in d.groupby(["kx", "ky", "rank"]):
            S = g.weight.sum()
            if S < 1e-6: continue                                      # Gamma: zero weight for the singlet
            k = g[(g.omega > 0.05) & (g.weight >= 0.2 * S)].sort_values("omega")
            if len(k): rows.append(dict(J2=J2, T=T, rank=rk, a=fold(kx), b=fold(ky), omega=k.omega.iloc[0]))
R = pd.DataFrame(rows); R["kx"] = R[["a", "b"]].min(1).round(3); R["ky"] = R[["a", "b"]].max(1).round(3)
R = R.groupby(["J2", "T", "rank", "kx", "ky"]).omega.mean().reset_index()
M = R.merge(ex[["J2", "kx", "ky", "S", "omega_low"]], on=["J2", "kx", "ky"]); M["err"] = M.omega - M.omega_low
M.to_csv(os.path.join(H_, "exact4", "win_rank_lines.csv"), index=False)
if __name__ == "__main__":
    r2 = M[M["rank"] == 2].pivot_table(index=["J2", "kx", "ky"], columns="T", values="omega")
    print("rank-2 line against the window (J):"); print(r2.round(3).to_string())
    for a, b in ((0.20, 0.25), (0.25, 0.30), (0.30, 0.35), (0.35, 0.40)):
        d = (r2[b] - r2[a]).dropna(); print(f"{a:.2f}->{b:.2f}: n {len(d)}  median {d.median():+.4f}  median|d| {d.abs().median():.4f}  max|d| {d.abs().max():.4f}")
    for rk in (1, 2, 3):
        print(f"rank {rk}: median |error| vs exact line per window:", M[M["rank"] == rk].groupby("T").err.apply(lambda v: round(v.abs().median(), 4)).to_dict())
    print(M[M["rank"] == 2].pivot_table(index=["J2", "kx", "ky"], columns="T", values="err").round(3).to_string())
