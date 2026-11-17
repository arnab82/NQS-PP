# Band figures for the TFIM 30×30 rerun at g = 3.044 (fixed Jastrow, 24 × 20k samples, w6, t ≤ 0.5):
#   tfim30_rerun_freq_momentum.png : S(k, ω) along Γ–X–M–Γ from the rank-2 PSD-Prony poles (Lorentzian η = 0.12,
#                                    normalised per k), poles as markers (area ∝ weight)
#   tfim30_rerun_correlations.png  : Re C(k, t)/C(k, 0) at Γ, X, M and two intermediate momenta: PP-NQS data and the
#                                    rank-2 PSD-Prony extension
#   python3 plot_tfim30_rerun.py      (reads ../PP-NQS-TFIM-rerun__tfim_30x30_g3.044/completed_raw_csv/*_{poles,extq}.csv)
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "PP-NQS-TFIM-rerun__tfim_30x30_g3.044", "completed_raw_csv")
po = pd.read_csv(os.path.join(D, "tfim_30x30_g3.044_poles.csv")); ex = pd.read_csv(os.path.join(D, "tfim_30x30_g3.044_extq.csv"))
L = 30; k = lambda m: 2 * np.pi * m / L
path = [(m, 0) for m in range(0, L // 2 + 1)] + [(L // 2, n) for n in range(1, L // 2 + 1)] + [(m, m) for m in range(L // 2 - 1, -1, -1)]
ticks = {0: "Γ", L // 2: "X", L: "M", len(path) - 1: "Γ"}
def poles(m, n, rk=2):
    p = po[(np.abs(po.kx - k(m)) < 1e-4) & (np.abs(po.ky - k(n)) < 1e-4) & (po["rank"] == rk)]
    return p[(p.weight > 1e-3 * p.weight.sum()) & (p.omega > -1) & (p.omega < 14)]
w = np.linspace(0, 12, 700); eta = 0.12; M = np.zeros((len(w), len(path)))
for i, (m, n) in enumerate(path):
    p = poles(m, n)
    for om, wt in zip(p.omega, p.weight): M[:, i] += wt * eta / np.pi / ((w - om) ** 2 + eta ** 2)
    M[:, i] /= max(M[:, i].max(), 1e-12)
fig, ax = plt.subplots(figsize=(8, 4.2), constrained_layout=True)
ax.pcolormesh(np.arange(len(path) + 1) - 0.5, np.concatenate([w - (w[1] - w[0]) / 2, [w[-1] + (w[1] - w[0]) / 2]]), M, cmap="magma", shading="flat")
for i, (m, n) in enumerate(path):
    p = poles(m, n); tot = p.weight.sum()
    ax.scatter([i] * len(p), p.omega, s=40 * p.weight / tot, color="#7fd3ff", edgecolor="none", zorder=3)
ax.set_xticks(list(ticks)); ax.set_xticklabels(list(ticks.values())); ax.set_ylabel("ω (units of J)"); ax.set_ylim(0, 12)
ax.set_title("2D TFIM 30×30, g = 3.044 (rerun, fixed Jastrow): S(k, ω), rank-2 PSD-Prony, t ≤ 0.5; Γ gap 0.18, X 6.91, M 9.74", fontsize=9)
fig.savefig(os.path.join(D, "tfim30_rerun_freq_momentum.png"), dpi=150)
sel = [((0, 0), "Γ"), ((5, 0), "(π/3, 0)"), ((L // 2, 0), "X"), ((7, 7), "(7π/15, 7π/15)"), ((L // 2, L // 2), "M")]
fig, axs = plt.subplots(1, len(sel), figsize=(13, 3.2), constrained_layout=True, sharey=True)
for a, ((m, n), lab) in zip(axs, sel):
    e = ex[(np.abs(ex.kx - k(m)) < 1e-4) & (np.abs(ex.ky - k(n)) < 1e-4) & (ex["rank"] == 2)].sort_values("time")
    c0 = e.Re.iloc[0]; d = e[e.data == 1]; x = e[(e.data == 0) & (e.time <= 2.0)]
    a.plot(x.time, x.Re / c0, color="#e05a2b", lw=1.2, label="rank-2 extension")
    a.plot(d.time, d.Re / c0, "o", color="#1b1a18", ms=3, label="PP-NQS data")
    a.set_title(f"k = {lab}", fontsize=9); a.set_xlabel("t")
axs[0].set_ylabel("Re C(k, t) / C(k, 0)"); axs[0].legend(fontsize=7, frameon=False)
fig.suptitle("2D TFIM 30×30, g = 3.044 (rerun): C(k, t), 24 × 20k samples, t ≤ 0.5 data", fontsize=9)
fig.savefig(os.path.join(D, "tfim30_rerun_correlations.png"), dpi=150)
print("wrote", os.path.join(D, "tfim30_rerun_freq_momentum.png"), "and tfim30_rerun_correlations.png")
