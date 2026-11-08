#!/usr/bin/env python3
"""
plot_lattice_bands.py -- multi-band cluster (lattice_bands.jl output): poles vs ED per q and signal,
and C(q,t) data + PSD-Prony extensions vs exact Trotter.

    python NQS/plot_lattice_bands.py <DATA_DIR> <TAG> [NQS source label, e.g. "PP-NQS c=1e-6 t≤0.6"] [rank=3]
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D, T = sys.argv[1], sys.argv[2]
SRC = sys.argv[3] if len(sys.argv) > 3 else "PP-NQS c=1e-6 t≤0.6"
RK = int(sys.argv[4]) if len(sys.argv) > 4 else 3
B = os.path.join(D, "bands"); OUT = os.path.join(D, "figures"); os.makedirs(OUT, exist_ok=True)
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e6e5e0"
CS = {"exact Trotter t≤0.3": "#9a9890", "exact Trotter t≤1.0": INK, SRC: "#eb6834"}
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
                     "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "savefig.dpi": 170})
p = pd.read_csv(os.path.join(B, f"poles_{T}.csv")); e = pd.read_csv(os.path.join(B, f"ed_{T}.csv")); e = e[e.weight > 0]
sg = pd.read_csv(os.path.join(B, f"signals_{T}.csv")); xt = pd.read_csv(os.path.join(B, f"extended_{T}.csv"))
e = e.groupby(["iq", "signal", "kx", "ky", e.omega.round(3)]).weight.sum().reset_index()      # merge X/Z ED channels
have = set(p.signal)
sigs = [s for s in (["S", "Codd", "Ceven", "C22"] if "Codd" in have else ["S", "Cminus", "Cplus"] if "Cminus" in have
                     else ["S", "CdAminus", "CdBminus", "CdAplus"] if "CdAminus" in have else ["S", "C11", "C22", "C33"]) if s in have]
NAMES = {"S": "S(q,ω)", "Codd": "odd (a−c): doublon", "Ceven": "even (a+c)", "C22": "middle / corner site",
         "Cminus": "C₋ (antibonding)", "Cplus": "C₊ (bonding)",
         "CdAminus": "dimer A odd (triplon)", "CdBminus": "dimer B odd (triplon)", "CdAplus": "dimer A even", "C11": "C₁₁", "C33": "C₃₃"}
U = 4.0                                            # plot ω/J (spin units) = ω_Pauli/4
qlab = e.drop_duplicates("iq").set_index("iq")
qlab = {i: f"({r.kx:.2f},{r.ky:.2f})" for i, r in qlab.iterrows()}
iqs = sorted(qlab)

fig, ax = plt.subplots(1, len(sigs), figsize=(4.2 * len(sigs), 4.4), sharey=True)
for a, s in zip(ax, sigs):
    E = e[e.signal == s]; tot = E.groupby("iq").weight.transform("sum")
    a.scatter(E.iq, E.omega / U, s=700 * E.weight / tot, color="#2a78d6", alpha=0.25, lw=0, label="ED (area ∝ weight)")
    for src, col in CS.items():
        P = p[(p.source == src) & (p.signal == s) & (p["rank"] == RK) & (p.weight > 0)]
        P = P[P.weight > 0.02 * P.groupby("iq").weight.transform("sum")]          # drop negligible poles
        off = {"exact Trotter t≤0.3": -0.15, "exact Trotter t≤1.0": 0.0, SRC: 0.15}[src]
        a.scatter(P.iq + off, P.omega / U, s=12 + 160 * P.weight / P.groupby("iq").weight.transform("sum"), marker="s" if src == SRC else "o",
                  facecolor=col if src == SRC else "none", edgecolor=col, label=f"{src}, rank {RK}")
    a.set_xticks(iqs); a.set_xticklabels([qlab[i] for i in iqs], rotation=20); a.set_title(NAMES.get(s, s), color=INK)
    a.set_ylim(-0.1, 4.0)
ax[0].set_ylabel("ω / J1 (spin units)"); ax[0].legend(fontsize=7, loc="upper left")
fig.suptitle(f"{T}: PSD-Prony poles (weight > 2%) vs ED", color=INK, fontsize=10)
fig.tight_layout(rect=(0, 0, 1, 0.94)); p1 = os.path.join(OUT, f"fig_bands_{T}.png"); fig.savefig(p1); print("wrote", p1)

fig, ax = plt.subplots(len(sigs), len(iqs), figsize=(3.3 * len(iqs), 2.4 * len(sigs)), sharex=True)
for r, s in enumerate(sigs):
    for c, iq in enumerate(iqs):
        a = ax[r, c]
        ex = sg[(sg.source == "exact Trotter t≤1.0") & (sg.signal == s) & (sg.iq == iq)]
        a.plot(ex.time, ex.Re, color=INK, lw=2, label="exact Trotter")
        d = sg[(sg.source == SRC) & (sg.signal == s) & (sg.iq == iq)]
        a.plot(d.time, d.Re, "o", ms=3.5, color="#eb6834", label="PP-NQS data")
        X = xt[(xt.source == SRC) & (xt.signal == s) & (xt.iq == iq) & (xt["rank"] == RK)]
        a.plot(X.time, X.Re, "--", color="#eb6834", lw=1.3, label=f"rank-{RK} extension")
        a.axvspan(0, d.time.max() if len(d) else 0, color="#f4f3ef", zorder=0)
        if r == 0: a.set_title(f"q={qlab[iq]}", fontsize=8.5, color=INK)
        if c == 0: a.set_ylabel(f"Re {NAMES.get(s, s)}", fontsize=7.5)
        if r == len(sigs) - 1: a.set_xlabel("t")
ax[0, 0].legend(fontsize=7)
fig.suptitle(f"{T}: Re C(q,t), PP-NQS ({SRC}) and rank-{RK} extension vs exact Trotter", color=INK, fontsize=10)
fig.tight_layout(rect=(0, 0, 1, 0.95)); p2 = os.path.join(OUT, f"fig_signals_{T}.png"); fig.savefig(p2); print("wrote", p2)
