#!/usr/bin/env python3
"""Shastry–Sutherland band figures from ss_bands.jl output (analysis/ss<L>_jp<J′>_<src>_{sq,poles}.csv).
Per run: <run>_freq_momentum.png (S(q,ω) along Γ–X–M–Γ from rank-2 PSD-Prony poles, t ≤ 0.4, Lorentzian η = 0.05 J,
normalised per q; poles as markers, area ∝ weight; negative-ω weight shown: it flags spin contamination) and
<run>_correlations.png (Re S(q,t)/S(q,0) at five momenta with the rank-2 extension).
Summary: ss_jp0.63_exact_vs_sampled.png (lowest/dominant line along the path, exact dimer state vs sampled RBM).
    python3 plot_ss_bands.py
"""
import glob, os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analysis")
INK, BG = "#1b1a18", "#fcfcfb"
plt.rcParams.update({"font.size": 9, "figure.facecolor": BG, "axes.facecolor": BG, "legend.frameon": False})

def path(L):
    h = L // 2
    return [(m, 0) for m in range(0, h + 1)] + [(h, n) for n in range(1, h + 1)] + [(m, m) for m in range(h - 1, -1, -1)]

def ext(poles, m, n, t, T=0.4):
    p = poles[(poles.m == m) & (poles.n == n) & (np.isclose(poles["T"], T)) & (poles["rank"] == 2)]
    return sum(a * np.exp(-1j * 4 * w * t) for w, a in zip(p.omega_J, p.weight))   # Pauli time: e^{-i ω_P t}, ω_P = 4 ω_J

runs = sorted(glob.glob(os.path.join(D, "ss*_poles.csv")))
for fp in runs:
    run = os.path.basename(fp).replace("_poles.csv", ""); L = int(run[2:run.index("_")]); jp = run.split("_jp")[1].split("_")[0]
    src = "exact dimer state" if run.endswith("exact") else "sampled RBM state"
    po = pd.read_csv(fp); sq = pd.read_csv(fp.replace("_poles", "_sq"))
    P = path(L); w = np.linspace(-1.0, 3.0, 600); eta = 0.05; M = np.zeros((len(w), len(P)))
    fig, ax = plt.subplots(figsize=(7.5, 3.8), constrained_layout=True)
    for i, (m, n) in enumerate(P):
        p = po[(po.m == m) & (po.n == n) & (np.isclose(po["T"], 0.4)) & (po["rank"] == 2)]
        for om, a in zip(p.omega_J, p.weight): M[:, i] += max(a, 0) * eta / np.pi / ((w - om) ** 2 + eta ** 2)
        if M[:, i].max() > 0: M[:, i] /= M[:, i].max()
        tot = p.weight.clip(lower=0).sum()
        if tot > 0: ax.scatter([i] * len(p), p.omega_J, s=40 * p.weight.clip(lower=0) / tot, color="#7fd3ff", edgecolor="none", zorder=3)
    ax.pcolormesh(np.arange(len(P) + 1) - 0.5, np.concatenate([w - (w[1] - w[0]) / 2, [w[-1] + (w[1] - w[0]) / 2]]), M, cmap="magma", shading="flat")
    ax.axhline(0, color="white", lw=0.6, ls=":")
    h = L // 2; ax.set_xticks([0, h, 2 * h, len(P) - 1]); ax.set_xticklabels(["Γ", "X", "M", "Γ"]); ax.set_ylim(-1, 3)
    ax.set_ylabel("ω / J"); ax.set_title(f"Shastry–Sutherland {L}×{L}, J′/J = {jp}, {src}: S(q,ω), rank-2 PSD-Prony, t ≤ 0.4", fontsize=9)
    fig.savefig(os.path.join(D, f"{run}_freq_momentum.png"), dpi=150); plt.close(fig)
    sel = [(1, 0), (h // 2, 0), (h, 0), (h, h // 2), (h // 2, h // 2)]
    fig, axs = plt.subplots(1, len(sel), figsize=(13, 3), constrained_layout=True, sharey=True)
    tt = np.linspace(0, 1.2, 200)
    for a, (m, n) in zip(axs, sel):
        d = sq[(sq.m == m) & (sq.n == n)].sort_values("t"); c0 = d.Re.iloc[0]
        if abs(c0) < 1e-6: a.set_title(f"q = ({m},{n})·2π/{L}: S = 0", fontsize=8); continue
        a.plot(tt, np.real(ext(po, m, n, tt)) / c0, color="#e05a2b", lw=1.2, label="rank-2 extension")
        a.plot(d.t, d.Re / c0, "o", color=INK, ms=3, label="PP-NQS data")
        a.set_title(f"q = ({m},{n})·2π/{L}", fontsize=8); a.set_xlabel("t (Pauli units)")
    axs[0].set_ylabel("Re S(q,t)/S(q,0)"); axs[0].legend(fontsize=7)
    fig.suptitle(f"Shastry–Sutherland {L}×{L}, J′/J = {jp}, {src}", fontsize=9)
    fig.savefig(os.path.join(D, f"{run}_correlations.png"), dpi=150); plt.close(fig)
# 0.63: exact vs sampled, dominant line along the path
fig, axs = plt.subplots(1, 3, figsize=(13, 3.4), constrained_layout=True, sharey=True)
for a, L in zip(axs, (6, 8, 10)):
    P = path(L); h = L // 2
    for src, col, mk in (("exact", INK, "o"), ("nqs", "#e05a2b", "s")):
        f = os.path.join(D, f"ss{L}_jp0.63_{src}_poles.csv")
        if not os.path.exists(f): continue
        po = pd.read_csv(f); xs, ys = [], []
        for i, (m, n) in enumerate(P):
            p = po[(po.m == m) & (po.n == n) & (np.isclose(po["T"], 0.4)) & (po["rank"] == 2)]
            if len(p): r = p.loc[p.weight.idxmax()]; xs.append(i); ys.append(r.omega_J)
        a.plot(xs, ys, mk + "-", color=col, ms=4, label="exact dimer state" if src == "exact" else "sampled RBM")
    a.set_xticks([0, h, 2 * h, len(P) - 1]); a.set_xticklabels(["Γ", "X", "M", "Γ"]); a.set_ylim(0, 1.5); a.set_title(f"{L}×{L}")
    a.grid(alpha=0.3)
axs[0].set_ylabel("dominant line ω / J (t ≤ 0.4)"); axs[0].legend(fontsize=8)
fig.suptitle("Shastry–Sutherland J′/J = 0.63: exact dimer state contracted exactly vs sampled RBM (same W(t))", fontsize=9)
fig.savefig(os.path.join(D, "ss_jp0.63_exact_vs_sampled.png"), dpi=150)
print("figures in", D)
