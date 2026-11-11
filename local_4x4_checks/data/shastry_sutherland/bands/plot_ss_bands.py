# Figures for the 16-site Shastry–Sutherland check (J'/J = 0.63): S(q,ω) along Γ–X–M–Γ from rank-2 PSD-Prony poles
# (t ≤ 1, Lorentzian η = 0.04 J), exact ground state vs projected RBM, and Re S(q,t) for every q of the 4×4 grid.
#   python3 plot_ss_bands.py   (reads compare_ss_exact_{poles,series}.csv; writes ../../../figures/ss_4x4_*.png)
#   python3 plot_ss_bands.py [<dir> <J'> <tag>]   (default: . 0.63 ss_4x4)
import csv, os, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d, jp, tag = (sys.argv[1], sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else (".", "0.63", "ss_4x4")
P = list(csv.DictReader(open(os.path.join(d, "compare_ss_exact_poles.csv")))); S = list(csv.DictReader(open(os.path.join(d, "compare_ss_exact_series.csv"))))
path = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 1), (0, 0)]
lab = {(0, 0): "Γ", (2, 0): "X", (2, 2): "M"}
w = np.linspace(-0.2, 2.2, 600); eta = 0.04
fig, ax = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True, constrained_layout=True)
for a, st, title in zip(ax, ("exact", "rbm"), ("exact ground state", "projected RBM (α = 4)")):
    M = np.zeros((len(w), len(path)))
    for k, (m, n) in enumerate(path):
        for p in P:
            if int(p["m"]) == m and int(p["n"]) == n and p["state"] == st:
                M[:, k] += float(p["weight"]) * eta / np.pi / ((w - float(p["omega_J"])) ** 2 + eta ** 2)
    edges = np.arange(len(path) + 1) - 0.5; wedges = np.concatenate([w - (w[1] - w[0]) / 2, [w[-1] + (w[1] - w[0]) / 2]])
    a.pcolormesh(edges, wedges, M, cmap="magma", shading="flat")
    a.set_xticks(range(len(path))); a.set_xticklabels([lab.get(q, f"({q[0]}π/2,{q[1]}π/2)") for q in path], fontsize=8)
    a.set_title(title, fontsize=10)
ax[0].set_ylabel("ω / J"); fig.suptitle(f"Shastry–Sutherland 16 sites, J′/J = {jp}: S(q,ω), rank-2 PSD-Prony, t ≤ 1", fontsize=10)
fig.savefig(f"../../../figures/{tag}_freq_momentum.png", dpi=150)
qs = sorted({(int(r["m"]), int(r["n"])) for r in S})
fig, axs = plt.subplots(4, 4, figsize=(10, 8), sharex=True, constrained_layout=True)
for (m, n) in qs:
    a = axs[n][m]; rows = [r for r in S if int(r["m"]) == m and int(r["n"]) == n]
    t = [float(r["time"]) for r in rows]
    a.plot(t, [float(r["exact_re"]) for r in rows], color="black", lw=1.5, label="exact")
    a.plot(t, [float(r["proj_re"]) for r in rows], color="tab:orange", lw=1.5, ls="--", label="RBM")
    a.set_title(f"q = ({m}π/2, {n}π/2)", fontsize=8); a.tick_params(labelsize=7)
axs[0][1].legend(fontsize=7, frameon=False)
for a in axs[-1]: a.set_xlabel("t (Pauli units)", fontsize=8)
fig.suptitle(f"Shastry–Sutherland 16 sites, J′/J = {jp}: Re S(q,t), exact ground state vs projected RBM (both evolved exactly)", fontsize=10)
fig.savefig(f"../../../figures/{tag}_correlations.png", dpi=150)
print(f"wrote ../../../figures/{tag}_freq_momentum.png, {tag}_correlations.png")
