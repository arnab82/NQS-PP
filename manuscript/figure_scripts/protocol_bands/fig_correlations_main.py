#!/usr/bin/env python3
"""fig_correlations_main.py -- main-text real-time correlation functions (user 2026-11-30: replaces Fig. 3, the 16-site accuracy
scatter, which moves to the appendix). Same production lattices, pools and windows as Figs. 4 and 5:
  row 1: (a) TFIM 30x30 (t <= 0.5), (b) square 10x10 (t <= 0.35), (c, d) bilayer 2x10x10 k_z = 0, pi (t <= 0.35, 21 xx / 21 zz)
  row 2: (e) J1-J2 8x8 J2 = 0.2 (t <= 0.30), (f) 8x8 J2 = 0.3 (t <= 0.40), (g) 6x6 J2 = 0.5 (t <= 0.30), (h) 10x10 J2 = 0.5 (t <= 0.40)
Points: Re C(k,t)/C(k,0) from PP-NQS in the fit window (task-bootstrap errors); lines: rank-2 PSD-Prony model fitted in the
window, continued to t = TEND. Writes figures/main/fig_correlations_main.{pdf,png}.
    python3 fig_correlations_main.py"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
import protocol_bands as pb
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import paper_figures_extra as px
NEW6 = os.environ.get("J205_6_NEW", "1") == "1"   # 2 Dec: new 6x6 J2 = 0.5 pool (t <= 0.35) in panel (g)
PI = np.pi; O = pb.OUT; TEND = float(os.environ.get("TEND", "1.0")); V5 = os.environ.get("V5", "1") == "1"   # 2 Dec review: visible |C/C0|=1 lines, first series on top, no grey reference-style series
KCOL, KMK = ([ps.OURS, ps.REF, ps.ALT, "#eb6834"], ["o", "s", "^", "v"]) if V5 else (px.KCOL, px.KMK)

def _match(D, kx, ky):
    m = lambda a, b: np.isclose(D.kx % (2 * PI), a % (2 * PI), atol=1e-5) & np.isclose(D.ky % (2 * PI), b % (2 * PI), atol=1e-5)
    g = D[m(kx, ky)]
    return g if len(g) else D[m(ky, kx)]          # star representative may be stored as (ky, kx)

def overlay(a, sig, pol, ks, tfit):
    hs = []
    for i, (kx, ky, lab) in enumerate(ks):
        S = _match(sig, kx, ky)
        if S.empty: print("  missing", lab); continue
        S = S.assign(t=S.t.round(4))
        piv = S.pivot_table(index="real", columns="t", values="Re") + 1j * S.pivot_table(index="real", columns="t", values="Im")
        r = piv.div(piv[0.0], axis=0); m = np.real(r.loc[0].values); tt = np.array(r.columns)
        sd = np.real(r.loc[1:].values).std(axis=0) if len(r) > 1 else np.zeros_like(m); keep = tt <= tfit + 1e-9
        a.errorbar(tt[keep], m[keep], sd[keep], fmt=KMK[i], color=KCOL[i], ms=2.8, lw=0, elinewidth=0.6, mec="white", mew=0.25, zorder=(4 if (V5 and i == 0) else 3))
        P = _match(pol[(pol.real == 0) & (pol.weight > 0)], kx, ky)
        if len(P):
            tx = np.linspace(0, TEND, 2000); ce = sum(w * np.exp(-1j * o * 4 * tx) for o, w in zip(P.omega, P.weight))
            a.plot(tx, np.real(ce / ce[0]), "-", color=KCOL[i], lw=0.9, zorder=2)
        hs.append(Line2D([], [], color=KCOL[i], marker=KMK[i], ms=3, mec="white", mew=0.25, lw=0.9, label=lab))
    a.axvspan(0, tfit, color="#eef6ec", zorder=0); a.axhline(0, color=ps.GRID, lw=0.7); WIN[a] = tfit
    lg = a.legend(handles=hs, loc="upper center", ncol=2, columnspacing=0.6, fontsize=5.0, frameon=False, handlelength=1.3, handletextpad=0.3,
                  borderaxespad=0.25, labelspacing=0.15, borderpad=0.25); lg.set_zorder(10)

def tfim(a):
    ex = pd.read_csv(f"{px.TF30}/tfim_30x30_g3.044_extq.csv"); L = 30; k = lambda m: 2 * PI * m / L; hs = []
    for i, ((m, n), lab) in enumerate([((15, 0), "X"), ((15, 15), "M"), ((3, 0), r"$(\frac{\pi}{5},0)$")]):
        g = ex[np.isclose(ex.kx, k(m), atol=1e-4) & np.isclose(ex.ky, k(n), atol=1e-4)]
        d = g[(g.data == 1) & (g["rank"] == 2)].sort_values("time"); c0 = d.Re.iloc[0]
        e = pd.concat([d.head(1), d, g[(g.data == 0) & (g["rank"] == 2)].sort_values("time")]); e = e[e.time <= TEND + 1e-9]
        a.plot(e.time, e.Re / c0, "-", color=KCOL[i], lw=0.9, zorder=2)
        a.plot(d.time, d.Re / c0, KMK[i], ms=2.8, color=KCOL[i], mec="white", mew=0.25, zorder=(4 if (V5 and i == 0) else 3))
        hs.append(Line2D([], [], color=KCOL[i], marker=KMK[i], ms=3, mec="white", mew=0.25, lw=0.9, label=lab))
    a.axvspan(0, 0.5, color="#eef6ec", zorder=0); a.axhline(0, color=ps.GRID, lw=0.7); WIN[a] = 0.5
    lg = a.legend(handles=hs, loc="upper center", ncol=2, columnspacing=0.6, fontsize=5.0, frameon=False, handlelength=1.3, handletextpad=0.3,
                  borderaxespad=0.25, labelspacing=0.15, borderpad=0.25); lg.set_zorder(10)

XT = [0, 1, 2, 3, 4] if TEND > 2 else ([0, 0.25, 0.5, 0.75] if TEND > 0.7 else [0, 0.2, 0.4])
WIN = {}
def rd(sig, pol): return pd.read_csv(os.path.join(O, sig)), pd.read_csv(os.path.join(O, pol))

def main():
    fig, ax = plt.subplots(2, 4, figsize=(ps.WIDTH_2COL, 3.9), sharex=True, sharey=("row" if NEW6 else True), gridspec_kw=dict(hspace=0.32, wspace=0.07))
    f5 = lambda n: rf"$(\frac{{{n}\pi}}{{5}}" if n > 1 else r"$(\frac{\pi}{5}"
    tfim(ax[0, 0])
    overlay(ax[0, 1], *rd("sq10k_signals.csv", "poles/sq10k_t0.35_boot_r2.csv"),
            [(PI, 0, "X"), (3 * PI / 5, 2 * PI / 5, r"$(\frac{3\pi}{5},\frac{2\pi}{5})$"), (PI, PI, "M")], 0.35)
    overlay(ax[0, 2], *rd("bil10iso035_Cplus_signals.csv", "poles/bil10iso035_Cplus_t0.35_boot_r2.csv"),
            [(PI, PI, r"M (optical gap)"), (PI, 4 * PI / 5, r"$(\pi,\frac{4\pi}{5})$"), (3 * PI / 5, 2 * PI / 5, r"$(\frac{3\pi}{5},\frac{2\pi}{5})$")], 0.35)
    overlay(ax[0, 3], *rd("bil10iso035_Cminus_signals.csv", "poles/bil10iso035_Cminus_t0.35_boot_r2.csv"),
            [(PI, PI, r"M (Goldstone)"), (PI, 4 * PI / 5, r"$(\pi,\frac{4\pi}{5})$"), (3 * PI / 5, 2 * PI / 5, r"$(\frac{3\pi}{5},\frac{2\pi}{5})$")], 0.35)
    j8 = [(PI, 0, "X"), (PI / 2, PI / 2, r"$\Sigma$"), (PI, PI, "M"), (PI / 4, 0, r"$(\frac{\pi}{4},0)$")]
    overlay(ax[1, 0], *rd("j1j2_02_8_signals.csv", "poles/j1j2_02_8_tJ1.2_boot_r2.csv"), j8, 0.30)
    overlay(ax[1, 1], *rd("pool_nov28_j1j2_03_8_final/pool_T0.40_signals.csv", "poles/j1j2_03_8_tJ1.2_boot_r2.csv"), j8, 0.40)
    if NEW6:   # user 2026-12-02: 6x6 J2 = 0.5 from the 58 xx / 58 zz pool, t <= 0.35 -> fig_correlations_main_v2
        overlay(ax[1, 2], *rd("j1j2_05_6_dec02_x58z58_signals.csv", "poles/j1j2_05_6_dec02_x58z58_t0.35_boot_r2.csv"),
                [(PI, 0, "X"), (2 * PI / 3, PI / 3, r"$(\frac{2\pi}{3},\frac{\pi}{3})$"), (PI, PI, "M")], 0.35)
    else:
        overlay(ax[1, 2], *rd("j1j2_05_6_signals.csv", "poles/j1j2_05_6_tJ1.2_boot_r2.csv"),
                [(PI, 0, "X"), (2 * PI / 3, PI / 3, r"$(\frac{2\pi}{3},\frac{\pi}{3})$"), (PI, PI, "M")], 0.30)
    J = os.environ.get("J10POOL", "pool_thu")
    overlay(ax[1, 3], *rd(f"{J}_T040/j1j2_05_10c_iso_signals.csv", f"{J}_T040/j1j2_05_10c_iso_t0.40_boot_r2.csv"),
            [(PI, 0, "X"), (3 * PI / 5, 2 * PI / 5, r"$(\frac{3\pi}{5},\frac{2\pi}{5})$"), (PI, PI, "M")], 0.40)
    titles = [("TFIM", r"$30\times30$"), ("2D Heisenberg", r"$10\times10$"), (r"bilayer $k_z=0$", r"$2\times10\times10$"), (r"bilayer $k_z=\pi$", r"$2\times10\times10$"),
              (r"$J_1$–$J_2$, $J_2=0.2$", r"$8\times8$"), (r"$J_1$–$J_2$, $J_2=0.3$", r"$8\times8$"), (r"$J_1$–$J_2$, $J_2=0.5$", r"$6\times6$"), (r"$J_1$–$J_2$, $J_2=0.5$", r"$10\times10$")]
    for i, (a, (t_, L_)) in enumerate(zip(ax.flat, titles)):
        a.set_title(rf"$\bf ({'abcdefgh'[i]})$ " + t_ + ", " + L_, fontsize=6.3, loc="left"); a.tick_params(labelsize=6.3)
        a.set_xlim(0, TEND)
        if NEW6:   # 2 Dec (v4): white background; |C/C0| = 1 as thin dashed lines; top row tall enough for the bilayer points beyond the bound
            a.set_ylim(*(((-1.95 if V5 else -1.75), 1.85) if i < 4 else (-1.15, 1.85)))
            for y0 in (1, -1): a.axhline(y0, color="0.45", lw=0.6, ls=(0, (3, 2)), zorder=(2.2 if V5 else 1))
        else: a.set_ylim(-1.15, 1.85)
        a.set_xticks(XT); a.set_yticks([-1, -0.5, 0, 0.5, 1])
    for a in ax.flat: a.text(0.98, 0.04, rf"data: $t\leq{WIN[a]:.2f}$".replace("0.50", "0.5"), transform=a.transAxes, ha="right", va="bottom", fontsize=5.6, color="#333", bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.8), zorder=12)
    for a in ax[:, 0]: a.set_ylabel(r"Re $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=7)
    for a in ax[1]: a.set_xlabel(r"$t$", fontsize=7)
    od = os.path.join(ps.FIGROOT, "main"); os.makedirs(od, exist_ok=True)
    NAME = ("fig_correlations_main_v5" if V5 else "fig_correlations_main_v4") if NEW6 else "fig_correlations_main"   # the Overleaf file name is never overwritten
    fig.savefig(os.path.join(od, NAME + ".pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, NAME + ".png"), dpi=200, bbox_inches="tight")
    print("wrote", os.path.join(od, NAME))

if __name__ == "__main__":
    main()
