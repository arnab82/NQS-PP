#!/usr/bin/env python3
"""
plot_freq_momentum.py -- band and correlation figures for a small single-band cluster from lattice_bands.jl output.

    python3 NQS/plot_freq_momentum.py <BANDS_DIR> <TAG> <title> [lattice: triangular|square] [state source] [rank]

Reads <BANDS_DIR>/{ed,poles,signals,extended}_<TAG>.csv (lattice_bands.jl with RANKS=1,2,3) and writes
  <TAG>_freq_momentum.png : S(k, ω) in the frequency–momentum plane. Background: exact (Lanczos) spectrum, Gaussian-
                            broadened (σ = 0.05 J) and normalised per k; markers: PSD-Prony poles (area ∝ weight) of the
                            exact ground state and of the trained state (t ≤ 1); lines: their dominant / lowest line.
  <TAG>_correlations.png  : Re and Im C(k, t)/C(k, 0) per momentum class: exact ground state and trained state (data,
                            t ≤ 1), PSD-Prony extension of the trained state, and the exact C(k, t) from the Lanczos spectrum.
Momenta: one representative per symmetry class (classes = equal |C(k, 0)| and |k|), Γ omitted when its weight is zero
(singlet). Frequencies in J (S·S units, ω_Pauli / 4); time in units of 1/J_Pauli as in the code.
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
B, TAG, TITLE = sys.argv[1], sys.argv[2], sys.argv[3]
LAT = sys.argv[4] if len(sys.argv) > 4 else "square"
SRC = sys.argv[5] if len(sys.argv) > 5 else None
RK = int(sys.argv[6]) if len(sys.argv) > 6 else 2
INK, INK2, GRID, BG = "#1b1a18", "#57564f", "#e4e3df", "#fcfcfb"
CEX, CRBM, CED = "#1b1a18", "#e05a2b", "#2a78d6"
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": BG, "axes.facecolor": BG, "axes.edgecolor": INK2, "legend.frameon": False})
ed = pd.read_csv(os.path.join(B, f"ed_{TAG}.csv")); po = pd.read_csv(os.path.join(B, f"poles_{TAG}.csv"))
sg = pd.read_csv(os.path.join(B, f"signals_{TAG}.csv")); xt = pd.read_csv(os.path.join(B, f"extended_{TAG}.csv"))
ed, po, sg, xt = (d[d.signal == "S"] for d in (ed, po, sg, xt))
EXSRC = "exact Trotter t≤1.0"
SRC = SRC or [s for s in po.source.unique() if not s.startswith("exact")][0]
# momentum classes: equal C(k,0) (symmetry-related k); each k folded into the first Brillouin zone (shortest k + G)
if LAT == "triangular":
    b1 = 2 * np.pi * np.array([1, -1 / np.sqrt(3)]); b2 = 2 * np.pi * np.array([0, 2 / np.sqrt(3)])
else:
    b1 = np.array([2 * np.pi, 0.0]); b2 = np.array([0.0, 2 * np.pi])
def fold(kx, ky):
    c = [np.array([kx, ky]) + n1 * b1 + n2 * b2 for n1 in (-1, 0, 1) for n2 in (-1, 0, 1)]
    return min(c, key=lambda v: (round(np.hypot(*v), 6), -v[0], -v[1]))
s0 = sg[(sg.source == EXSRC) & (sg.time.abs() < 1e-9)].copy(); s0["c0"] = s0.Re.round(4)
s0 = s0[s0.c0.abs() > 1e-4 * s0.c0.abs().max()]
f = np.array([fold(a, b) for a, b in zip(s0.kx, s0.ky)]); s0["fx"], s0["fy"] = f[:, 0], f[:, 1]; s0["kk"] = np.hypot(s0.fx, s0.fy)
reps = s0.sort_values(["kk", "iq"]).drop_duplicates("c0").copy()
def label(r):
    k = r.kk
    if LAT == "triangular":
        M = 2 * np.pi / np.sqrt(3); K = 4 * np.pi / 3
        ang = np.degrees(np.arctan2(r.fy, r.fx)) % 60
        if abs(ang - 30) < 1:
            return "M" if abs(k - M) < 1e-3 else f"{k / M:.2g} M (Γ–M)"
        return "K" if abs(k - K) < 1e-3 else f"{k / K:.2g} K (Γ–K)"
    kx, ky = sorted((round(abs(r.fx) / np.pi, 4), round(abs(r.fy) / np.pi, 4)), reverse=True)
    return "X (π,0)" if (kx, ky) == (1, 0) else "M (π,π)" if (kx, ky) == (1, 1) else f"({kx:.2g}, {ky:.2g})π"
reps["label"] = [label(r) for _, r in reps.iterrows()]
if LAT == "triangular":    # path order Γ → M → K → Γ: points on Γ–M by |k|, then the Γ–K points by decreasing |k|
    reps["key"] = [(0, kk) if "M" in l else (1, -kk) for l, kk in zip(reps.label, reps.kk)]
else:                      # Γ → X → M → Γ: (k,0) by k, then (π,k) by k, then the diagonal by decreasing k
    def skey(r):
        kx, ky = sorted((abs(r.fx), abs(r.fy)), reverse=True)
        return (0, kx) if ky < 1e-4 else (1, ky) if abs(kx - np.pi) < 1e-4 else (2, -kx) if abs(kx - ky) < 1e-4 else (3, r.kk)
    reps["key"] = [skey(r) for _, r in reps.iterrows()]
reps = reps.sort_values("key").reset_index(drop=True)
iqs = list(reps.iq); labs = list(reps.label); x = np.arange(len(iqs))

# ---------- frequency–momentum figure
w = np.linspace(0, 4.0, 400); sig = 0.05
fig, ax = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
for j, (src, name, col) in enumerate(((EXSRC, "exact ground state (exact Trotter dynamics)", CEX), (SRC, "trained projected RBM", CRBM))):
    a = ax[j]; img = np.zeros((len(w), len(iqs)))
    for c, iq in enumerate(iqs):
        e = ed[ed.iq == iq]; e = e[e.weight > 1e-6]
        img[:, c] = sum(r.weight * np.exp(-0.5 * ((w - r.omega / 4) / sig) ** 2) for _, r in e.iterrows())
        img[:, c] /= img[:, c].max() if img[:, c].max() > 0 else 1
    a.imshow(img, origin="lower", aspect="auto", extent=(-0.5, len(iqs) - 0.5, w[0], w[-1]), cmap="Blues", vmin=0, vmax=1.15, interpolation="nearest")
    p = po[(po.source == src) & (po["rank"] == RK) & po.iq.isin(iqs)]
    dom, low = [], []
    for c, iq in enumerate(iqs):
        q = p[p.iq == iq]
        if q.empty: dom.append(np.nan); low.append(np.nan); continue
        W = q.weight.sum()
        a.scatter([c] * len(q), q.omega / 4, s=400 * q.weight / W, facecolors="none" if j == 0 else col, edgecolors=col, lw=1.4, zorder=3)
        dom.append(q.loc[q.weight.idxmax(), "omega"] / 4); ok = q[q.weight >= 0.1 * W]; low.append(ok.omega.min() / 4)
    a.plot(x, low, "-", color=col, lw=1.2, label=f"lowest line (≥ 10 % weight), rank {RK}")
    r1 = po[(po.source == src) & (po["rank"] == 1) & po.iq.isin(iqs)].set_index("iq").reindex(iqs)
    a.plot(x, r1.omega / 4, ":", color=col, lw=1.2, label="rank 1 (spectral centroid)")
    a.set_xticks(x); a.set_xticklabels(labs, rotation=20); a.set_title(name, fontsize=9.5); a.grid(False)
    a.legend(fontsize=7.5, loc="upper left")
ax[0].set_ylabel("ω (J)")
fig.suptitle(f"{TITLE}: S(k, ω) in the frequency–momentum plane\nblue: exact Lanczos spectrum (σ = 0.05 J, normalised per k)   "
             f"markers: PSD-Prony rank-{RK} poles fitted on t ≤ 1, area ∝ weight", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(B, f"{TAG}_freq_momentum.png"), dpi=160); plt.close(fig)

# ---------- correlation figure
n = len(iqs); fig, ax = plt.subplots(2, n, figsize=(3.4 * n, 5.6), sharex=True)
ax = np.atleast_2d(ax)
for c, iq in enumerate(iqs):
    e = ed[(ed.iq == iq) & (ed.weight > 1e-8)]
    tt = np.linspace(0, 4, 400); Ced = sum(r.weight * np.exp(-1j * r.omega * tt) for _, r in e.iterrows())
    Ced = Ced / Ced[0]
    C0 = complex(sg[(sg.source == EXSRC) & (sg.iq == iq)].sort_values("time").Re.iloc[0])        # data normalisation
    for i, part in enumerate(("Re", "Im")):
        a = ax[i, c]; f = np.real if part == "Re" else np.imag
        a.plot(tt, f(Ced), color=CED, lw=1.0, alpha=0.8, label="exact (Lanczos spectrum)")
        d = sg[(sg.source == EXSRC) & (sg.iq == iq)]; a.plot(d.time, getattr(d, part) / C0.real, "o", color=CEX, ms=3, mfc="none", label="exact ground state, data")
        d = sg[(sg.source == SRC) & (sg.iq == iq)]; a.plot(d.time, getattr(d, part) / C0.real, ".", color=CRBM, ms=4, label="trained RBM, data")
        d = xt[(xt.source == SRC) & (xt.iq == iq) & (xt["rank"] == RK) & (xt.time <= 4)]
        a.plot(d.time, getattr(d, part) / C0.real, "--", color=CRBM, lw=1.1, label=f"trained RBM, rank-{RK} extension")
        a.axvspan(0, 1.0, color=GRID, alpha=0.6, zorder=0); a.axhline(0, color=INK2, lw=0.5)
        a.set_title(f"{part} C(k,t)/C(k,0), k = {labs[c]}", fontsize=8.5)
        if i == 1: a.set_xlabel("t (1/J_Pauli)")
ax[0, 0].legend(fontsize=6.5, loc="lower left")
fig.suptitle(f"{TITLE}: correlation functions per momentum (grey band: fitted window t ≤ 1)", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(B, f"{TAG}_correlations.png"), dpi=160); plt.close(fig)
print("wrote", os.path.join(B, f"{TAG}_freq_momentum.png"), "and", os.path.join(B, f"{TAG}_correlations.png"))
