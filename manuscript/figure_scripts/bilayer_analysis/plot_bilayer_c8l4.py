#!/usr/bin/env python3
"""plot_bilayer_c8l4.py -- square bilayer J⊥ = J, C4v-projected α = 8 state (E/N +0.063 % vs our SSE at 6×6, ⟨S²⟩ 0.033),
1e-6 + w8, t ≤ 0.3 Pauli (1.2/J). Inputs from bilayer_c8l4_signals.py + poles_c8l4_ranks.jl / psd_rank2_boot.jl (TMAX = 0.30).
  fig_bilayer_c8l4_<L>_heatmaps.png   Ferrari–Becca-style all-poles maps: rows C− (k_z = π) and C+ (k_z = 0), columns
                                      PSD-Prony rank 1, 2, 3; Gaussian σ = 0.1 J, log colour; linear spin waves dashed.
  fig_bilayer_c8l4_<L>_vs_sw.png      top: lowest line per channel with bootstrap σ, connected, every pole ≥ 5 % as a disc
                                      (area ∝ weight); bottom: weight of the lowest line relative to (π,0), per channel;
                                      linear spin waves ω_∓(k) = ½√[(4J+J⊥)² − (4Jγ_k ∓ J⊥)²] (C− ↔ ω_−, gapless at (π,π)).
  fig_bilayer_c8l4_<L>_correlations.png   Re C_±(k,t)/C_±(k,0): data and rank-2 extension.
    python3 plot_bilayer_c8l4.py [L=6]
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "j1j2_analysis"))
from fb_path import fb_path, NLAB, NODES, PI
L = int(sys.argv[1]) if len(sys.argv) > 1 else 6
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, f"c8l4_{L}x{L}"); P = os.path.join(D, os.environ.get("POLES", "poles"))
TJ = os.environ.get("TJ", "1.2"); OS = os.environ.get("OSUF", "")       # fit window t·J (label only) and output suffix
DE = {6: "+0.063 %", 8: "+0.110 %"}.get(L, "")                            # E/N vs our SSE QMC (check.txt)
SIG = 0.1; OME = np.linspace(-0.6, 4.5, 409); OM = (OME[1:] + OME[:-1]) / 2; JP = 1.0
CH = {"Cminus": r"$C_-$ ($k_z=\pi$)", "Cplus": r"$C_+$ ($k_z=0$)"}
def sw(kx, ky, ch):
    g = (np.cos(kx) + np.cos(ky)) / 2; s = -1 if ch == "Cminus" else 1
    return 0.5 * np.sqrt(max((4 + JP) ** 2 - (4 * g + s * JP) ** 2, 0))
def k_of(x):
    x0 = 0.0
    for p0, p1 in zip(NODES[:-1], NODES[1:]):
        p0, p1 = np.array(p0), np.array(p1); seg = np.linalg.norm(p1 - p0)
        if x <= x0 + seg + 1e-12: return p0 + (x - x0) / seg * (p1 - p0)
        x0 += seg
    return np.array(NODES[-1])
pts, X, ticks = fb_path(L); xx = np.linspace(0, ticks[-1], 500)
def smap(pf, ch):
    p = pd.read_csv(pf); Z = np.full((len(OM), len(pts)), np.nan); dots, cols = [], []
    for i, (kx, ky) in enumerate(pts):
        g = p[np.isclose(p.kx, kx, atol=1e-5) & np.isclose(p.ky, ky, atol=1e-5) & (p.weight > 0)]
        if len(g) == 0 or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue   # C+(Γ) = total S^z: no weight on a singlet
        Z[:, i] = sum(w * np.exp(-0.5 * ((OM - o) / SIG) ** 2) / (np.sqrt(2 * PI) * SIG) for o, w in zip(g.omega, g.weight))
        fr = g.weight / g.weight.sum(); dots += [(X[i], o, f) for o, f in zip(g.omega, fr)]
        cols.append((X[i], sorted(o for o, f in zip(g.omega, fr) if f >= 0.05 and OME[0] <= o <= OME[-1])))
    e = np.concatenate([[X[0] - (X[1] - X[0]) / 2], (X[1:] + X[:-1]) / 2, [X[-1] + (X[-1] - X[-2]) / 2]])
    nb = max((len(m) for _, m in cols), default=0)
    return e, Z, dots, {b: [(xc, m[b] if b < len(m) else np.nan) for xc, m in cols] for b in range(nb)}
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm", "font.size": 10, "axes.linewidth": 0.8})
maps = {(ch, r): smap(os.path.join(P, f"j1j2_bilayer_{L}_{ch}_L{L}_r{r}.csv"), ch) for ch in CH for r in (1, 2, 3)
        if os.path.exists(os.path.join(P, f"j1j2_bilayer_{L}_{ch}_L{L}_r{r}.csv"))}
vmax = max(np.nanmax(m[1]) for m in maps.values()); norm = LogNorm(vmin=1e-3, vmax=1)
fig, axs = plt.subplots(2, 3, figsize=(13, 7.2), sharey=True); BC = ["#00e5ff", "#7CFC00", "#ffffff"]
for (ch, r), (e, Z, dots, bands) in maps.items():
    a = axs[list(CH).index(ch), r - 1]
    im = a.pcolormesh(e, OME, np.ma.masked_invalid(Z / vmax), cmap="inferno", norm=norm, shading="flat", rasterized=True)
    for b, pb in sorted(bands.items()):
        xb, yb = zip(*pb); a.plot(xb, yb, "-", color=BC[b % 3], lw=1.1, alpha=0.9, zorder=3, label=f"band {b + 1}" if (ch, r) == ("Cminus", 3) else None)
    a.scatter([d[0] for d in dots], [d[1] for d in dots], s=[50 * d[2] for d in dots], facecolors="none", edgecolors="w", lw=0.6, alpha=0.8, zorder=4)
    a.plot(xx, [sw(*k_of(x), ch) for x in xx], color="#cfd8dc", lw=1.0, ls=(0, (5, 3)), label="linear spin waves" if (ch, r) == ("Cminus", 1) else None)
    for t in ticks[1:-1]: a.axvline(t, color="w", lw=0.4, alpha=0.4)
    a.set_xticks(ticks); a.set_xticklabels(NLAB, fontsize=8); a.set_xlim(e[0], e[-1]); a.set_ylim(-0.6, 4.5); a.set_facecolor("black")
    a.axhline(0, color="w", lw=0.6, ls=":"); a.set_title(rf"bilayer $2\times{L}\times{L}$, $J_\perp=J$, {CH[ch]}, $t\cdot J\leq${TJ}: rank {r}", fontsize=9)
for a in axs[:, 0]: a.set_ylabel(r"$\omega/J$")
axs[0, 2].legend(fontsize=7, loc="upper right", facecolor="black", labelcolor="white", framealpha=0.6)
axs[0, 0].legend(fontsize=7, loc="upper left", facecolor="black", labelcolor="white", framealpha=0.6)
fig.tight_layout(rect=(0, 0, 0.92, 1)); cax = fig.add_axes([0.93, 0.1, 0.013, 0.8]); cb = fig.colorbar(im, cax=cax); cb.set_label(r"$S(\mathbf{q},\omega)$ / max (log)")
for ext in ("png", "pdf"): fig.savefig(os.path.join(H, f"fig_bilayer_c8l4_{L}_heatmaps{OS}.{ext}"), dpi=220)
plt.close(fig)

# ---------------- energy + intensity vs spin waves
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
COL = {"Cminus": "#0072B2", "Cplus": "#D55E00"}; LBL = {"Cminus": "C− (k_z = π)", "Cplus": "C+ (k_z = 0)"}
def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return (np.nan, np.nan)
    f = g.weight / g.weight.sum(); c = g[(f >= 0.20).values & (g.omega > 0.05).values].sort_values("omega")
    return (c.omega.iloc[0], c.weight.iloc[0]) if len(c) else (np.nan, np.nan)
fig, (a, w) = plt.subplots(2, 1, figsize=(10, 8), sharex=True, gridspec_kw={"height_ratios": [1.6, 1], "hspace": 0.08})
for j, ch in enumerate(CH):
    BT = pd.read_csv(os.path.join(P, f"bilayer_{L}_{ch}_boot_r2.csv")); R = []
    a.plot(xx, [sw(*k_of(x), ch) for x in xx], color=COL[ch], lw=1.2, ls=(0, (4, 3)), alpha=0.8, label=f"linear spin waves, {LBL[ch]}")
    for k in dict.fromkeys(pts):
        g = BT[np.isclose(BT.kx, k[0], atol=1e-5) & np.isclose(BT.ky, k[1], atol=1e-5)]; g0 = g[g.real == 0]
        if ch == "Cplus" and np.isclose(k[0], 0) and np.isclose(k[1], 0): continue        # C+(Γ) = total S^z: zero on a singlet
        y0, w0 = lowest(g0); reps = np.array([lowest(h) for _, h in g[g.real > 0].groupby("real")])
        if np.isnan(y0): continue
        for x in [xv for kv, xv in zip(pts, X) if kv == k]:
            R.append((x, y0, np.nanstd(reps[:, 0]), w0, np.nanstd(reps[:, 1]), k[0], k[1]))
            gp = g0[g0.weight > 0]; fr = gp.weight / gp.weight.sum(); gp = gp[(fr >= 0.05).values & (gp.omega > -0.6).values & (gp.omega < 4.5).values]
            a.scatter([x + (j - 0.5) * 0.03] * len(gp), gp.omega, s=200 * np.minimum(gp.weight, 2.0), color=COL[ch], alpha=0.22, edgecolors="none", zorder=1)
    R = np.array(sorted(R)); dx = (j - 0.5) * 0.03
    a.plot(R[:, 0] + dx, R[:, 1], "-", color=COL[ch], lw=1.3, alpha=0.85, zorder=2)
    a.errorbar(R[:, 0] + dx, R[:, 1], yerr=R[:, 2], fmt="o", ms=5.5, color=COL[ch], mec="white", mew=0.6, elinewidth=1.1, capsize=2, zorder=3,
               label=f"PP-NQS {LBL[ch]}: lowest line, bootstrap σ")
    iX = [i for i, r in enumerate(R) if np.isclose(r[5], PI) and np.isclose(r[6], 0)][0]; wX = R[iX, 3]
    w.plot(R[:, 0] + dx, R[:, 3] / wX, "-", color=COL[ch], lw=1.3, alpha=0.85)
    w.errorbar(R[:, 0] + dx, R[:, 3] / wX, yerr=R[:, 4] / wX, fmt="o", ms=5, color=COL[ch], mec="white", mew=0.6, elinewidth=1.0, capsize=2, label=f"PP-NQS {LBL[ch]}")
a.scatter([], [], s=100, color="#4a4944", alpha=0.3, label="every pole ≥ 5 %: area ∝ weight (0.5 shown; capped at 2)")
for ax_ in (a, w):
    for t in ticks[1:-1]: ax_.axvline(t, color="#e7e5df", lw=0.8, zorder=0)
w.set_xticks(ticks); w.set_xticklabels(["(π/2,π/2)", "(π,0)", "(π,π)", "(π/2,π/2)", "(0,0)", "(0,π)"]); w.set_xlim(-0.1, ticks[-1] + 0.1)
a.set_ylim(-0.1, 4.5); a.set_ylabel("ω / J"); a.legend(fontsize=7, loc="upper right", ncol=2, frameon=False)
a.set_title(f"Square bilayer J⊥ = J, {L}×{L}×2, C4v α = 8 state ({DE} vs our SSE): energy and intensity (t·J ≤ {TJ})", loc="left", fontweight="bold", fontsize=9.5)
w.set_yscale("log"); w.set_ylabel("weight of the lowest line\n(relative to (π,0), per channel)"); w.legend(fontsize=7.5, frameon=False, loc="upper right")
fig.savefig(os.path.join(H, f"fig_bilayer_c8l4_{L}_vs_sw{OS}.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

# ---------------- correlation functions
S = {ch: pd.read_csv(os.path.join(D, f"bilayer_{L}_{ch}_signals.csv")) for ch in CH}
ks = list(dict.fromkeys(pts)); nc = 4; nr = int(np.ceil(len(ks) / nc))
fig, axs = plt.subplots(nr, nc, figsize=(3.1 * nc, 2.3 * nr), constrained_layout=True, squeeze=False); tt = np.linspace(0, 1.0, 200)
for a_, (kx, ky) in zip(axs.flat, ks):
    for ch in CH:
        d = S[ch][(S[ch].real == 0) & np.isclose(S[ch].kx, kx) & np.isclose(S[ch].ky, ky)].sort_values("t"); c0 = d.Re.iloc[0]
        if abs(c0) < 1e-6: continue
        BT = pd.read_csv(os.path.join(P, f"bilayer_{L}_{ch}_boot_r2.csv"))
        g = BT[(BT.real == 0) & np.isclose(BT.kx, kx, atol=1e-5) & np.isclose(BT.ky, ky, atol=1e-5)]
        ext = sum(wt * np.exp(-1j * 4 * o * tt) for o, wt in zip(g.omega, g.weight))
        a_.plot(4 * tt, np.real(ext) / c0, color=COL[ch], lw=1.1); a_.plot(4 * d.t, d.Re / c0, "o", color=COL[ch], ms=3, label=LBL[ch])
    a_.axvspan(0, float(TJ), color="#efece4", zorder=0); a_.set_ylim(-1.2, 1.2); a_.set_title(f"k = ({kx / PI:.2f}, {ky / PI:.2f})π", fontsize=8)
for a_ in axs.flat[len(ks):]: a_.axis("off")
axs[0, 0].legend(fontsize=7); axs[0, 0].set_ylabel("Re C(k,t)/C(k,0)")
fig.suptitle(f"bilayer {L}×{L}×2: correlation functions (dots: data, t·J ≤ {TJ} shaded; lines: rank-2 extension); x = t·J", fontsize=9)
fig.savefig(os.path.join(H, f"fig_bilayer_c8l4_{L}_correlations{OS}.png"), dpi=140); plt.close(fig)
print("wrote", f"fig_bilayer_c8l4_{L}_{{heatmaps,vs_sw,correlations}}")
