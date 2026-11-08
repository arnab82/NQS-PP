#!/usr/bin/env python3
"""Figures for the local 4×4 checks (data/ -> figures/).
fig_training_4x4.png : relative energy error and ⟨S²⟩ vs iteration (sampled, running mean over 10 iterations) for the
                       projected RBMs on J1–J2 (J2 = 0.5), triangular and bilayer 4×4; plain α = 8 triangular for contrast.
fig_bands_4x4.png    : projected RBM vs exact ground state, both evolved exactly: rank-1 dominant and rank-2 lowest line
                       at every k (t ≤ 1.0), and the largest correlator difference max|ΔC|/|C(0)| per k."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "data"); F = os.path.join(H, "figures"); os.makedirs(F, exist_ok=True)
INK, GRID, BG = "#33322f", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": BG, "axes.facecolor": BG, "axes.edgecolor": INK})
C1, C2, C3 = "#2a78d6", "#d1495b", "#7a7a7a"
runs = [  # (panel, label, file, N, E_ref (Pauli E/N), colour, reference name)
    ("J1–J2 J2 = 0.5", "projected complex α=4, λ=4", "j1j2_J2_0.5/rbm_j1j2_4x4_J2_0.5_proj_a4_s2.log.csv", 16, -2.114481, C1, "exact"),
    ("triangular", "projected complex α=4, λ=4", "triangular/rbm_tri_4x4_proj_a4_l4.log.csv", 16, -2.1388787, C1, "exact"),
    ("triangular", "projected complex α=8, λ=4", "triangular/rbm_tri_4x4_proj_a8_l4.log.csv", 16, -2.1388787, C2, "exact"),
    ("triangular", "plain complex α=8, λ=4 (no projection)", "triangular/rbm_tri_4x4_plain_a8_l4.bin.log.csv", 16, -2.1388787, C3, "exact"),
    ("bilayer J⊥ = 1", "projected real α=8, λ=4", "bilayer/rbm_bilayer_4x4_proj_a8_l4_r.log.csv", 32, -3.2228056, C2, "our SSE QMC"),
    ("bilayer J⊥ = 1", "projected complex α=8, λ=4", "bilayer/rbm_bilayer_4x4_proj_a8_l4_c.log.csv", 32, -3.2228056, C1, "our SSE QMC"),
]
panels = ["J1–J2 J2 = 0.5", "triangular", "bilayer J⊥ = 1"]
fig, ax = plt.subplots(2, 3, figsize=(13, 6.4), sharex="col")
for p, lab, f, N, eref, c, refname in runs:
    path = os.path.join(D, f)
    if not os.path.exists(path): continue
    d = pd.read_csv(path); j = panels.index(p)
    rel = (d.E / N - eref) / abs(eref); s2 = d.S2
    ax[0, j].plot(d.iter, rel.rolling(10, min_periods=1).mean(), color=c, lw=1.3, label=lab)
    ax[1, j].plot(d.iter, s2.rolling(10, min_periods=1).mean(), color=c, lw=1.3, label=lab)
    ax[0, j].set_title(f"{p}, 4×4 (reference: {refname})", fontsize=9)
for j in range(3):
    ax[0, j].set_yscale("symlog", linthresh=1e-3); ax[0, j].axhline(0, color=INK, lw=0.6)
    ax[1, j].set_yscale("symlog", linthresh=1e-2); ax[1, j].axhline(0.05, color=INK, lw=0.6, ls=":")
    ax[1, j].set_xlabel("iteration"); ax[0, j].legend(fontsize=7)
ax[0, 0].set_ylabel("(E/N − E_ref)/|E_ref|  (sampled, mean of 10)"); ax[1, 0].set_ylabel("⟨S²⟩  (dotted: 0.05 acceptance)")
fig.suptitle("Local 4×4 checks: training of the point-group-projected RBMs (spin penalty λ⟨S²⟩, cold start)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(F, "fig_training_4x4.png"), dpi=150); plt.close(fig)

def bands(ax3, f, title, labeler):
    d = pd.read_csv(f); q = d[np.isclose(d["T"], 1.0)]
    r1 = q[q["rank"] == 1].reset_index(drop=True); r2 = q[q["rank"] == 2].reset_index(drop=True)
    lo = min(r1.exact_dom.min(), r2.exact_low.min()) - 0.1; hi = max(r1.exact_dom.max(), r2.exact_low.max()) + 0.1
    a, b, c = ax3
    a.plot([lo, hi], [lo, hi], color=INK, lw=0.7)
    a.plot(r1.exact_dom, r1.proj_dom, "o", color=C1, ms=5, mfc="none", label="rank 1, dominant line")
    a.plot(r2.exact_low, r2.proj_low, "s", color=C2, ms=4, label="rank 2, lowest line (≥10 % weight)")
    a.set(xlabel="ω exact ground state (J)", ylabel="ω projected RBM (J)", title=title); a.legend(fontsize=7)
    labs = [labeler(r) for _, r in r1.iterrows()]
    x = np.arange(len(r1))
    b.bar(x - 0.2, r1.proj_dom - r1.exact_dom, 0.4, color=C1, label="rank 1"); b.bar(x + 0.2, r2.proj_low - r2.exact_low, 0.4, color=C2, label="rank 2")
    b.axhline(0, color=INK, lw=0.6); b.set_xticks(x); b.set_xticklabels(labs, fontsize=6, rotation=60)
    b.set(ylabel="ω_RBM − ω_exact (J)", title="frequency difference per k (t ≤ 1)"); b.legend(fontsize=7)
    c.bar(x, r1.maxdC, 0.6, color=C3); c.set_xticks(x); c.set_xticklabels(labs, fontsize=6, rotation=60)
    c.set(ylabel="max_t |ΔC(k,t)| / |C(k,0)|", title="correlator difference per k")
fig, ax = plt.subplots(2, 3, figsize=(13, 7.2))
bands(ax[0], os.path.join(D, "j1j2_J2_0.5/bands/compare_proj_exact.csv"), "J1–J2 J2 = 0.5, 4×4: projected α=4 vs exact",
      lambda r: f"({r.kx/np.pi:.2g},{r.ky/np.pi:.2g})π")
bands(ax[1], os.path.join(D, "triangular/bands/compare_proj_exact_a4.csv"), "triangular 4×4: projected α=4 vs exact",
      lambda r: f"({int(r.m)},{int(r.n)})" + ("M" if isinstance(r.label, str) and r.label == "M" else ""))
fig.suptitle("Local 4×4 checks: bands of the projected RBM vs the exact ground state (both evolved exactly; C_iso, PSD-Prony)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(F, "fig_bands_4x4.png"), dpi=150); plt.close(fig)
print("wrote", os.listdir(F))
