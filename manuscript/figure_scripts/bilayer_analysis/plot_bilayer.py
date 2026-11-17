#!/usr/bin/env python3
"""
plot_bilayer.py -- square bilayer J⊥ = J: PP-NQS (cluster runs 8×8, 10×10, 12×12) vs our SSE QMC and spin-wave theory.
 (a) both layer channels along Γ–X–M–Γ: k_z = π (C−, gapless at M) and k_z = 0 (C+, gapped at M); rank-1 pole of the
     no-weight-cap runs at the common window t ≤ 0.25 (12×12: 5e-6, others 1e-6), with linear spin waves
     ω_∓(k) = ½ √[(4J + J⊥)² − (4Jγ_k ∓ J⊥)²] (dashed). NOT converged in the window (the zone-boundary energy is still
     falling at the longest window, see (b)).
 (b) ω(X), k_z = π vs fit window, 12×12, three truncations.
 (c) staggered structure factor S(M)/N vs 1/√N: QMC (exact) vs PP-NQS (t = 0 correlations).
-> fig_bilayer.png / .pdf
"""
import os, glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__)); PI = np.pi; JP = 1.0
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm", "font.size": 10, "axes.linewidth": 0.8,
                     "xtick.direction": "in", "ytick.direction": "in"})
d = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(H, "scan_bilayer_*.csv"))]); d["kx"] = d.kx.round(5); d["ky"] = d.ky.round(5)
COL = {8: "#8c564b", 10: "#17becf", 12: "#2ca02c"}
LAB = {8: "bilayer_8x8_Jp1.0__cut1e-6_w0", 10: "bilayer_10x10_Jp1.0__cut1e-6_w0", 12: "bilayer_12x12_Jp1.0__cut5e-6_w0"}

def path(L):
    pts = [(2 * PI * m / L, 0.0) for m in range(L // 2 + 1)] + [(PI, 2 * PI * n / L) for n in range(1, L // 2 + 1)] + \
          [(2 * PI * m / L, 2 * PI * m / L) for m in range(L // 2 - 1, -1, -1)]
    x = [0.0]
    for a, b in zip(pts[:-1], pts[1:]): x.append(x[-1] + np.hypot(b[0] - a[0], b[1] - a[1]))
    return pts, np.array(x)

def at(lab, sig, kx, ky, T, rk=1):
    g = d[(d.label == lab) & (d.signal == sig) & np.isclose(d.kx, round(kx, 5), atol=2e-5) & np.isclose(d.ky, round(ky, 5), atol=2e-5)
          & np.isclose(d.tmax, T) & (d["rank"] == rk)]
    return g.omega_dom.iloc[0] if len(g) else np.nan

def truncation_error(L, sig, kx, ky, T=0.25, rk=1):
    """Standard deviation across available truncations; a systematic sensitivity bar, not sampling bootstrap."""
    g = d[(d.signal == sig) & np.isclose(d.kx, round(kx, 5), atol=2e-5) & np.isclose(d.ky, round(ky, 5), atol=2e-5)
          & np.isclose(d.tmax, T) & (d["rank"] == rk) & d.label.str.startswith(f"bilayer_{L}x{L}_Jp1.0")]
    return g.omega_dom.std(ddof=1) if len(g) > 1 else np.nan

xs = np.concatenate([np.linspace(0, PI, 200), np.full(200, PI), np.linspace(PI, 0, 280)])
ys = np.concatenate([np.zeros(200), np.linspace(0, PI, 200), np.linspace(PI, 0, 280)])
ds = np.concatenate([np.linspace(0, PI, 200), PI + np.linspace(0, PI, 200), 2 * PI + np.linspace(0, np.sqrt(2) * PI, 280)])
g_ = (np.cos(xs) + np.cos(ys)) / 2
sw = {"Cminus": 0.5 * np.sqrt(np.clip((4 + JP) ** 2 - (4 * g_ - JP) ** 2, 0, None)), "Cplus": 0.5 * np.sqrt(np.clip((4 + JP) ** 2 - (4 * g_ + JP) ** 2, 0, None))}
tk = [0, PI, 2 * PI, 2 * PI + np.sqrt(2) * PI]

fig = plt.figure(figsize=(11, 6.6)); gs = fig.add_gridspec(2, 3, width_ratios=[1.2, 1.2, 1])
for i, (sig, name) in enumerate((("Cminus", r"$k_z=\pi$ ($C_-$)"), ("Cplus", r"$k_z=0$ ($C_+$)"))):
    a = fig.add_subplot(gs[i, 0:2])
    a.plot(ds, sw[sig], "--", color="0.5", lw=1, label="linear spin waves")
    for L in (8, 10, 12):
        pts, x = path(L)
        # C−(Γ) is a physical high-energy pole and belongs in the dispersion.  C+(Γ) is instead the conserved
        # total-spin elastic contribution; show it in the dedicated Γ diagnostic below, not as a fitted frequency.
        w = np.array([at(LAB[L], sig, kx, ky, 0.25) if sig == "Cminus" or (kx, ky) != (0.0, 0.0) else np.nan for kx, ky in pts]); ok = np.isfinite(w) & (w > 0)
        ew = np.array([truncation_error(L, sig, kx, ky, 0.25) for kx, ky in pts])
        if sig == "Cplus":
            # Connect the exactly elastic Γ endpoints to the neighboring fitted inelastic points, using the same
            # convention as the rest of the displayed band.  The line is a visual guide across different weights.
            xp = np.concatenate(([tk[0]], x[ok], [tk[-1]]))
            wp = np.concatenate(([0.0], w[ok], [0.0]))
            a.plot(xp, wp, "-", color=COL[L], lw=0.9)
        else:
            a.plot(x[ok], w[ok], "-", color=COL[L], lw=0.9)
        a.errorbar(x[ok], w[ok], yerr=ew[ok], fmt="o", color=COL[L], ms=3.8, lw=0.7, capsize=1.8,
                   mec="white", mew=0.4, label=f"${L}\\times{L}\\times2$, rank 1, $t\\leq0.25$")
    if sig == "Cplus":
        # Γ in the even channel is S_tot: an exactly elastic ω=0 contribution, not a frequency to fit.  Mark it
        # explicitly at both equivalent Γ endpoints; its measured weight and uncertainty are shown in fig_bilayer_gamma.
        marks = {8: "o", 10: "s", 12: "^"}
        for off, L in zip((-0.018, 0.0, 0.018), (8, 10, 12)):
            # Tiny horizontal offsets only separate coincident finite-size markers visually; all are Γ and ω=0.
            a.errorbar([tk[0] + off, tk[-1] - off], [0, 0], yerr=[0, 0], fmt=marks[L], ls="none",
                       ms=5, color=COL[L], capsize=2, zorder=6)
        a.annotate(r"$C_+(\Gamma)$: elastic, $\omega=0$", (tk[0], 0), xytext=(8, 13),
                   textcoords="offset points", fontsize=6.5, color="0.25")
    for xv in tk[1:-1]: a.axvline(xv, color="0.85", lw=0.6, zorder=0)
    a.set_xticks(tk); a.set_xticklabels([r"$\Gamma$", r"$X$", r"$M$", r"$\Gamma$"]); a.set_xlim(0, tk[-1]); a.set_ylim(0, 3.5)
    a.set_ylabel(r"$\omega/J$"); a.text(0.01, 0.95, f"({'ab'[i]}) {name}", transform=a.transAxes, va="top", fontsize=10)
    a.legend(fontsize=7, loc="upper right", frameon=False, ncol=2)
b = fig.add_subplot(gs[0, 2])
for lab, c in (("bilayer_12x12_Jp1.0__cut5e-6_w0", "#2A6F97"), ("bilayer_12x12_Jp1.0__cut5e-6_w8", "#E09F3E"), ("bilayer_12x12_Jp1.0__cut1e-8_w6", "#9E2A2B")):
    g = d[(d.label == lab) & (d.signal == "Cminus") & np.isclose(d.kx, round(PI, 5), atol=2e-5) & np.isclose(d.ky, 0) & (d["rank"] == 1)].sort_values("tmax")
    b.plot(g.tmax, g.omega_dom, "o-", ms=3.5, color=c, label=lab.split("__")[1])
b.axhline(0.5 * 5 * 1.18 * 0 + 2.449 * 1.18, color="0.5", ls=":", lw=1, label=r"spin waves $\times Z_c$ ($Z_c$=1.18, single layer)")
b.set_xlabel(r"$t_{\max}$ $(1/J)$"); b.set_ylabel(r"$\omega(X)/J$, $k_z=\pi$"); b.set_title(r"(c) $12\times12\times2$: $\omega(X)$ vs window", fontsize=9)
b.legend(fontsize=6.5, frameon=False)
c = fig.add_subplot(gs[1, 2])
q = pd.concat([pd.read_csv(f, header=None) for f in glob.glob(os.path.join(H, "sse_runs", "sse_*_1.0.csv"))])
q.columns = ["L", "lay", "Jp", "beta", "N", "E", "dE", "S", "dS", "ms2", "dms2"]; q = q.sort_values("L")
nq = {8: 0.061377, 10: 0.058100, 12: 0.056001}                                     # PP-NQS: C−(M, t=0) / 4N
c.errorbar(1 / np.sqrt(q.N), q.S, yerr=q.dS, fmt="ks", ms=5, label="QMC (SSE, exact)")
c.plot([1 / np.sqrt(2 * L * L) for L in nq], list(nq.values()), "o", mfc="none", mec="#2ca02c", ms=7, mew=1.4, label="PP-NQS ($t=0$)")
c.set_xlabel(r"$1/\sqrt{N}$"); c.set_ylabel(r"$S(\pi,\pi,\pi)/N$"); c.set_title("(d) staggered structure factor", fontsize=9); c.legend(fontsize=7, frameon=False, loc="lower right")
fig.tight_layout()
for ext in ("png", "pdf"): fig.savefig(os.path.join(H, f"fig_bilayer.{ext}"), dpi=300)
print(q[["L", "N", "E", "dE", "S", "dS"]].to_string(index=False))

# Γ diagnostics.  The C− frequency uncertainty shown here is the spread over truncations (systematic, not a bootstrap
# error).  The C+(Γ,0) error is propagated from the combined independent-run standard errors.  A final publication plot
# should bootstrap the original chunks through the Fourier transform and PSD-Prony fit.
def gamma_s2(L, cut):
    root = os.path.abspath(os.path.join(H, "..", "..", "PP-NQS-cluster-results", "analysis", "out", "bands",
                                         f"bilayer_{L}x{L}_Jp1.0__{cut}"))
    vals = {}
    for ob in ("xtx", "ztz"):
        f = os.path.join(root, f"nqs_corr_{ob}_bilayer_{L}x{L}_Jp1.0_c1_combined.csv")
        z = pd.read_csv(f); vals[ob] = z[np.isclose(z.time, 0.0)]
    sx, sz = vals["xtx"].Re.sum(), vals["ztz"].Re.sum()
    ex = np.sqrt(np.square(vals["xtx"].err_Re).sum()); ez = np.sqrt(np.square(vals["ztz"].err_Re).sum())
    ciso = (2 * sx + sz) / 3; eciso = np.sqrt(4 * ex**2 + ez**2) / 3
    return 3 * (2 * L * L) * ciso / 4, 3 * (2 * L * L) * eciso / 4

fg, (ga, gb) = plt.subplots(1, 2, figsize=(7.2, 3.0))
for L in (8, 10, 12):
    gl = d[(d.signal == "Cminus") & np.isclose(d.kx, 0) & np.isclose(d.ky, 0) & np.isclose(d.tmax, 0.25) & (d["rank"] == 1)]
    gl = gl[gl.label.str.startswith(f"bilayer_{L}x{L}_Jp1.0")]
    center = at(LAB[L], "Cminus", 0.0, 0.0, 0.25)
    spread = gl.omega_dom.std(ddof=1) if len(gl) > 1 else np.nan
    ga.errorbar(L, center, yerr=spread, fmt="o", color=COL[L], capsize=3)
ga.set_xlabel(r"$L$"); ga.set_ylabel(r"$\omega_-(\Gamma)/J$")
ga.set_title("odd-channel $\\Gamma$ pole\n(error: truncation spread)", fontsize=9)

for L, cut in ((8, "cut1e-6_w0"), (10, "cut1e-6_w0"), (12, "cut5e-6_w0")):
    s2, ds2 = gamma_s2(L, cut)
    gb.errorbar(L, s2, yerr=ds2, fmt="o", color=COL[L], capsize=3)
gb.axhline(0, color="0.5", ls=":", lw=1); gb.set_xlabel(r"$L$"); gb.set_ylabel(r"$\langle S^2_{\rm tot}\rangle$ from $C_+(\Gamma,0)$")
gb.set_title("even-channel $\\Gamma$ weight\n(error: propagated sampling SE)", fontsize=9)
fg.tight_layout()
for ext in ("png", "pdf"): fg.savefig(os.path.join(H, f"fig_bilayer_gamma.{ext}"), dpi=300)

# Standalone version so the C+ Γ diagnostic is unambiguous in presentations.
fc, ac = plt.subplots(figsize=(4.6, 3.4))
for L, cut in ((8, "cut1e-6_w0"), (10, "cut1e-6_w0"), (12, "cut5e-6_w0")):
    s2, ds2 = gamma_s2(L, cut)
    ac.errorbar(L, s2, yerr=ds2, fmt="o", color=COL[L], ms=6, capsize=4, label=f"$L={L}$")
ac.axhline(0, color="0.4", ls=":", lw=1)
ac.set_xlabel(r"$L$"); ac.set_ylabel(r"$\langle S^2_{\rm tot}\rangle$")
ac.set_title(r"Layer-even $C_+(\Gamma,0)$: singlet diagnostic")
ac.text(0.03, 0.97, r"$C_+(\Gamma)$ is elastic at $\omega=0$; error bars are sampling SE",
        transform=ac.transAxes, va="top", fontsize=7)
ac.legend(frameon=False, fontsize=7)
fc.tight_layout()
for ext in ("png", "pdf"): fc.savefig(os.path.join(H, f"fig_bilayer_Cplus_gamma.{ext}"), dpi=300)
