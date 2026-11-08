#!/usr/bin/env python3
"""
make_tfim4_figure.py -- 4×4 TFIM at g = 3.044: PP-NQS (t ≤ 0.5) vs exact (Lanczos + Krylov). Writes fig_tfim_4x4.png and
summary.json (numbers for the results deck). Inputs in this folder: exact_4x4_g3.044.csv, exact.log (ED energy and
gap), nqs_corr_tfim4_t1_s1.csv, rbm_tfim_4x4_g3.044_alpha4.bin.log.csv, b_*_poles.csv (square_bands.jl GAMMA=1).
"""
import os, re, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.dirname(os.path.abspath(__file__)); N = 16; PI = np.pi
ex = pd.read_csv(os.path.join(D, "exact_4x4_g3.044.csv")); nq = pd.read_csv(os.path.join(D, "nqs_corr_tfim4_t1_s1.csv"))
log = open(os.path.join(D, "exact.log")).read()
E0 = float(re.search(r"E0/N = (-?[0-9.]+)", log).group(1)); gap = float(re.search(r"Δ\(Γ, Z₂-odd\) = ([0-9.]+)", log).group(1))
tr = pd.read_csv(os.path.join(D, "rbm_tfim_4x4_g3.044_alpha4.bin.log.csv")); Ev = tr.E.iloc[-50:] / N
pe = pd.read_csv(os.path.join(D, "b_exact_4x4_g3.044_poles.csv")); pn = pd.read_csv(os.path.join(D, "b_nqs_corr_tfim4_t1_s1_poles.csv"))

def dom(p, kx, ky, rk):
    g = p[np.isclose(p.kx, kx, atol=1e-4) & np.isclose(p.ky, ky, atol=1e-4) & (p["rank"] == rk) & (p.weight > 0)]
    return g.sort_values("weight").omega.iloc[-1] if len(g) else np.nan

ex["t"] = ex.time.round(4); nq["t"] = nq.time.round(4)
m = nq.merge(ex, on=["t", "site"], suffixes=("", "_ex"))
cerr = np.abs(m.Re - m.Re_ex + 1j * (m.Im - m.Im_ex)).max()

fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
a = ax[0]
for site, col in ((1, "#2a78d6"), (2, "#1baf7a"), (6, "#eb6834")):
    e = ex[ex.site == site]; n = nq[nq.site == site]
    a.plot(e.time, e.Re, "-", color=col, lw=1.8, label=f"exact, site {site} (Re)")
    a.plot(n.time, n.Re, "o", ms=4, color=col, label=f"PP-NQS, site {site} (Re)")
    a.plot(e.time, e.Im, ":", color=col, lw=1.4); a.plot(n.time, n.Im, "s", ms=3, mfc="none", color=col)
a.set_xlabel("t (units of 1/J)"); a.set_ylabel("C_j(t) = ⟨Z_c(t) Z_j⟩"); a.legend(fontsize=7, frameon=False)
a.set_title(f"4×4, g = 3.044: correlations (dotted / open: Im); max error {cerr:.3f}", fontsize=10)
pts = [(0, 0, "Γ"), (PI / 2, 0, ""), (PI, 0, "X"), (PI, PI / 2, ""), (PI, PI, "M"), (PI / 2, PI / 2, ""), (0, 0, "Γ")]
x = range(len(pts)); b = ax[1]
b.plot(x, [dom(pe, kx, ky, 3) for kx, ky, _ in pts], "k-o", lw=2, label="exact data, rank 3 (≈ converged)")
b.plot(x, [dom(pn, kx, ky, 1) for kx, ky, _ in pts], "o--", color="#eb6834", label="PP-NQS, rank 1")
b.plot(x, [dom(pn, kx, ky, 2) for kx, ky, _ in pts], "s:", color="#2a78d6", mfc="none", label="PP-NQS, rank 2")
b.axhline(gap, color="#7a7f87", lw=0.8, ls="--"); b.text(0.1, gap + 0.25, f"ED gap {gap:.4f}", fontsize=8, color="#555")
b.set_xticks(list(x)); b.set_xticklabels([l for *_, l in pts]); b.set_ylabel("ω / J (dominant pole of S^zz(q,t))")
b.set_title("Dominant poles from t ≤ 0.5", fontsize=10); b.legend(fontsize=8, frameon=False)
for a_ in ax: a_.grid(color="#e6e5e0"); a_.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(D, "fig_tfim_4x4.png"), dpi=170)

gn = dom(pn, 0, 0, 1); xe, me = dom(pe, PI, 0, 3), dom(pe, PI, PI, 3); xn, mn = dom(pn, PI, 0, 1), dom(pn, PI, PI, 1)
pct = lambda a, b: f"{100 * (a - b) / abs(b):+.1f} %"
S = {"TFIM_E": f"{Ev.mean():.5f} ± {Ev.std() / np.sqrt(len(Ev)):.5f}", "TFIM_EDEV": f"{100 * (Ev.mean() - E0) / abs(E0):+.4f} %",
     "TFIM_GEX": f"{gap:.4f}", "TFIM_GNQ": f"{gn:.3f} (rank 1)", "TFIM_GDEV": pct(gn, gap),
     "TFIM_XMEX": f"{xe:.3f} / {me:.3f}", "TFIM_XMNQ": f"{xn:.3f} / {mn:.3f}", "TFIM_XMDEV": f"{pct(xn, xe)} / {pct(mn, me)}",
     "TFIM_CERR": f"{cerr:.3f}"}
json.dump(S, open(os.path.join(D, "summary.json"), "w"), indent=1, ensure_ascii=False); print(S)
