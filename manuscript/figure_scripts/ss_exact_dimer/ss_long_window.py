#!/usr/bin/env python3
"""ss_long_window.py -- SS 6×6, J′ = 0.63, exact-dimer contraction to t = 2 (Pauli) at three truncations: (a) how far the
truncations agree (max over momenta of |S_c − S_ref| / S(k,0), ref = 1e-5 + w8), (b) the lowest line (≥ 10 % weight) at X
against the fit window, PSD-Prony rank 2 and symmetric matrix pencil. Input: analysis/long/ (ss_long_window.jl)."""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "/Users/arnab/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis")
from j1j2_05_methods import smp, magnon
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analysis", "long")
CUTS = {"cut1e-4_w8": ("1e-4 + w8", "#E69F00"), "cut1e-5_w6": ("1e-5 + w6", "#56B4E9"), "cut1e-5_w8": ("1e-5 + w8", "#1d1c1a")}
S = {c: pd.read_csv(os.path.join(D, f"{c}_signals.csv")) for c in CUTS}; P = {c: pd.read_csv(os.path.join(D, f"{c}_psd_poles.csv")) for c in CUTS}
for c in S: S[c]["z"] = S[c].Re + 1j * S[c].Im
ref = S["cut1e-5_w8"]; ts = np.sort(ref.t.unique()); ks = [k for k in sorted(ref.kidx.unique()) if abs(ref[ref.kidx == k].z.values[0]) > 1e-6]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw={"wspace": 0.28})
for c in ("cut1e-4_w8", "cut1e-5_w6"):
    dev = [max(abs(S[c][S[c].kidx == k].z.values[i] - ref[ref.kidx == k].z.values[i]) / abs(ref[ref.kidx == k].z.values[0]) for k in ks) for i in range(len(ts))]
    a.plot(4 * ts, dev, "o-", ms=3, lw=1.4, color=CUTS[c][1], label=f"{CUTS[c][0]} vs 1e-5 + w8")
a.axhline(0.05, color="#8d8b84", lw=0.8, ls=(0, (4, 3))); a.text(0.1, 0.07, "5 %", color="#8d8b84", fontsize=8)
a.set_xlabel("t · J"); a.set_ylabel("max_k |ΔS(k,t)| / S(k,0)"); a.set_title("(a) truncation agreement", loc="left", fontweight="bold")
a.legend(frameon=False, fontsize=8, loc="upper left")
TM = sorted(P["cut1e-5_w8"].tmax.unique()); kX = 3
for c, (lab, col) in CUTS.items():
    s = S[c][S[c].kidx == kX].sort_values("t")
    for meth, ls, mk in (("psd2", "-", "o"), ("smp", (0, (3, 2)), "s")):
        y = []
        for tm in TM:
            if meth == "smp": om, w = smp(s.z.values[s.t.values <= tm + 1e-9]); om, w = np.asarray(om), np.asarray(w)
            else: g = P[c][(P[c].kidx == kX) & np.isclose(P[c].tmax, tm) & (P[c]["rank"] == 2)]; om, w = g.omega.values / 4, g.weight.values
            y.append(magnon(om, w)[0] if len(om) else np.nan)
        b.plot(4 * np.array(TM), y, ls=ls, marker=mk, ms=3.5, lw=1.3, color=col, label=f"{lab}, {'PSD-Prony rank 2' if meth == 'psd2' else 'matrix pencil'}")
b.axvspan(1.8, 8.2, color="#f1efe8", zorder=0); b.text(1.95, 0.95, "truncations disagree by > 5 % (panel a)", fontsize=8, color="#6b6963")
b.set_xlim(1.4, 8.2); b.set_ylim(0, 1.0); b.set_xlabel("fit window t_max · J"); b.set_ylabel("lowest line at X (≥ 10 % weight), ω / J")
b.set_title("(b) X = (π,0): line against the window", loc="left", fontweight="bold"); b.legend(frameon=False, fontsize=6.8, loc="lower left", ncol=2)
fig.suptitle("Shastry–Sutherland 6×6, J′/J = 0.63: exact-dimer contraction to t·J = 8", x=0.07, ha="left", fontweight="bold", fontsize=10.5, y=1.02)
fig.savefig(os.path.join(os.path.dirname(D), "ss6_jp0.63_long_window.png"), dpi=170, bbox_inches="tight"); print("wrote analysis/ss6_jp0.63_long_window.png")
