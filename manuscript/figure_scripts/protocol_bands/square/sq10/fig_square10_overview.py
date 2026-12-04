#!/usr/bin/env python3
"""fig_square10_overview.py -- appendix overviews of one PP-NQS spectrum each, in the layout of Fig. 6 of the CAMPS-PP paper
(Kemper et al., arXiv:2607.24924), C_iso = (2 C^xx + C^zz)/3, source site 1:
  (a) static structure factor S(k) = C_iso(k, t = 0) on the full Brillouin zone (log colour scale)
  (b) real-space spreading |C_iso(r, t) - C_iso(r, 0)| around the source at three times
  (c) Re C(k, t)/C(k, 0) at three momenta: the signal the fit uses (points, production window shaded) and the rank-2
      PSD-Prony model continued to t = 1 (lines)
  (d) S(k, w) with the lowest line and the references (same panel as the main-text band figure)
Systems:
  square  2D Heisenberg 10x10 (C4v RBM alpha 8, 2e-6 + w8, 106 000 samples, t <= 0.35)  -> figures/Heisenberg/fig_square10_overview
  j1j2    J1-J2 J2/J1 = 0.5 10x10 (RBM x pair product, 2e-6 + w10, tasks reaching t = 0.40, pool_tue2)
                                                                                        -> figures/J1J2/fig_j1j2_10_overview
    python3 square/sq10/fig_square10_overview.py [square|j1j2|both]
"""
import os, sys, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); import protocol_bands as pb, paper_style as ps, paper_figures_main as M
L, PI = 10, np.pi
STUDY = os.path.expanduser("~/arnab/workspace/NQS-PP-study")

def square():
    D0 = f"{STUDY}/paper/Nov19-results/square_10x10_c8l4_cut2e-6_w8"; TM = 0.35; ts = np.round(np.arange(0, TM + 1e-9, 0.05), 4)
    geo = pd.read_csv(f"{D0}/results/geometry_xtx_square_10x10_cut2e-6_w8_a8.csv"); sites = sorted(geo.site)
    def pooled(ch):
        num, den = 0, 0
        for f in sorted(glob.glob(f"{D0}/results*/nqs_corr_{ch}_*_t1_s*.csv")):
            q = pd.read_csv(f); q["time"] = q.time.round(4); q = q[q.time <= TM + 1e-9].drop_duplicates(["time", "site"], keep="last")
            if q.time.max() < TM - 1e-9: continue
            p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
            n = float(q.n_samples.iloc[-1]); num = num + n * p.reindex(index=ts, columns=sites).values; den += n
        return num / den
    C = (2 * pooled("xtx") + pooled("ztz")) / 3
    xy = geo.set_index("site").loc[sites, ["x", "y"]].values
    sig = pd.read_csv(os.path.join(pb.OUT, "sq10k_signals.csv")); P = pd.read_csv(os.path.join(pb.OUT, "poles", "sq10k_t0.35_boot_r2.csv"))
    ks = ((5, 0, "X"), (3, 2, r"$(3\pi/5,2\pi/5)$"), (5, 5, "M"))
    return dict(C=C, ts=ts, xy=xy, TM=TM, sig=sig, P=P, ks=ks, panel=M.p_square, name="Heisenberg/fig_square10_overview",
                tag=r"2D Heisenberg, $10\times10$")

def j1j2():
    sys.path.insert(0, os.path.join(PB, "j1j2")); os.environ["TFULL"] = "0.40"
    os.environ["SOURCES"] = ":".join([f"{STUDY}/paper/NOV24-results/own/j1j2-projected/10x10_J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results",
                                      f"{STUDY}/paper/NOV24-results/x/c8l4_pp1118/dyn_cut2e-6_w10/results"])
    import j1j2_10_preview_cluster as J
    W = pd.read_csv(os.path.join(PB, "w/j1j2_10.csv")); N = W.site.max()
    X, Z = J.tasks("xtx", N), J.tasks("ztz", N)
    Cx, _ = J.pooled(X, range(len(X))); Cz, _ = J.pooled(Z, range(len(Z))); C = (2 * Cx + Cz) / 3
    ts = J.TS; xy = W.drop_duplicates("site").sort_values("site")[["x", "y"]].values
    os.environ["J10POOL"] = "pool_tue2"; os.environ["J10WIN"] = "0.40"
    sig = pd.read_csv(os.path.join(pb.OUT, "pool_tue2_T040", "j1j2_05_10c_iso_signals.csv"))
    P = pd.read_csv(os.path.join(pb.OUT, "pool_tue2_T040", "j1j2_05_10c_iso_t0.40_boot_r2.csv"))
    ks = ((5, 0, "X"), (5, 4, r"$(\pi,4\pi/5)$"), (5, 5, "M"))
    return dict(C=C, ts=ts, xy=xy, TM=0.40, sig=sig, P=P, ks=ks, panel=lambda a: M.p_j1j2_10(a, ""), name="J1J2/fig_j1j2_10_overview",
                tag=r"$J_1$–$J_2$, $J_2/J_1=0.5$, $10\times10$", relabel=True)

def sel(D, kx, ky):
    g = D[np.isclose(D.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(D.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
    return g if len(g) else D[np.isclose(D.kx % (2 * PI), ky % (2 * PI), atol=1e-4) & np.isclose(D.ky % (2 * PI), kx % (2 * PI), atol=1e-4)]

def draw(s):
    C, ts, xy, TM = s["C"], s["ts"], s["xy"], s["TM"]; r = xy - xy[0]
    Ck = lambda kx, ky: C @ np.exp(1j * (kx * r[:, 0] + ky * r[:, 1]))
    ps.apply(); fig = plt.figure(figsize=(ps.WIDTH_2COL, 4.6)); gs = fig.add_gridspec(2, 2, wspace=0.28, hspace=0.42)
    # (a) S(k), log scale
    a = fig.add_subplot(gs[0, 0]); ks = 2 * PI * np.arange(L) / L - PI + 2 * PI / L
    Sk = np.array([[Ck(kx, ky)[0].real for kx in ks] for ky in ks])
    im = a.imshow(np.clip(Sk, 1e-2, None), origin="lower", extent=[ks[0] - PI / L, ks[-1] + PI / L] * 2, cmap="Greens", aspect="equal",
                  norm=LogNorm(vmin=max(np.clip(Sk, 1e-2, None).min(), 0.05), vmax=Sk.max()))
    a.grid(False); a.set_xlabel(r"$k_x$"); a.set_ylabel(r"$k_y$")
    tk = [-PI / 2, 0, PI / 2, PI]; tl = [r"$-\pi/2$", "0", r"$\pi/2$", r"$\pi$"]
    a.set_xticks(tk); a.set_yticks(tk); a.set_xticklabels(tl); a.set_yticklabels(tl)
    cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.03); cb.set_label(r"$S(\mathbf{k})$", fontsize=7); cb.ax.tick_params(labelsize=6)
    a.set_title(r"$\bf(a)$ static structure factor", loc="left", fontsize=7.5)
    # (b) spreading around the source
    sub = gs[0, 1].subgridspec(1, 3, wspace=0.08); vmax = np.nanmax(np.abs(C[np.searchsorted(ts, 0.30)] - C[0]))
    for j, tt in enumerate((0.10, 0.20, 0.30)):
        b = fig.add_subplot(sub[0, j]); d = np.abs(C[np.searchsorted(ts, tt)] - C[0]); g = np.zeros((L, L))
        for (rx, ry), v in zip(r, d): g[int(round(ry)) % L, int(round(rx)) % L] = v
        g = np.roll(np.roll(g, L // 2, 0), L // 2, 1)
        b.imshow(g, origin="lower", cmap="Purples", vmin=0, vmax=vmax); b.set_xticks([]); b.set_yticks([]); b.grid(False)
        b.set_xlabel(rf"$t={tt:.2f}$", fontsize=6.6)
        if j == 0: b.set_title(r"$\bf(b)$ $|C(\mathbf{r},t)-C(\mathbf{r},0)|$", loc="left", fontsize=7.5)
    # (c) the fitted signal and its rank-2 continuation
    c = fig.add_subplot(gs[1, 0]); sig = s["sig"]; sig = sig[sig.real == 0]; P = s["P"]; P = P[(P.real == 0) & (P.weight > 0)]
    tl_ = np.linspace(0, 1.0, 400); cols = (ps.OURS, "#2a9d8f", "#c2185b")
    for (m, n, lab), col in zip(s["ks"], cols):
        kx, ky = 2 * PI * m / L, 2 * PI * n / L
        q = sel(sig, kx, ky).sort_values("t"); q = q[q.t <= TM + 1e-9]; g = sel(P, kx, ky)
        model = (g.weight.values[None, :] * np.exp(-1j * 4 * g.omega.values[None, :] * tl_[:, None])).sum(1)   # omega in J; H = 4 sum S.S
        c.plot(tl_, model.real / model[0].real, "-", color=col, lw=1.0)
        c.plot(q.t, q.Re / q.Re.iloc[0], "o", color=col, ms=3.2, mec="white", mew=0.4, label=lab)
    c.axvspan(0, TM, color=ps.GRID, alpha=0.5, lw=0, zorder=0); c.axhline(0, color=ps.INK2, lw=0.5)
    c.set_xlabel(r"$t$"); c.set_ylabel(r"${\rm Re}\,C(\mathbf{k},t)/C(\mathbf{k},0)$"); c.set_xlim(0, 1.0)
    c.legend(fontsize=6.3, frameon=False, loc="lower left"); c.set_title(r"$\bf(c)$ signal and rank-2 continuation", loc="left", fontsize=7.5)
    # (d) S(k, w) and lowest line
    d = fig.add_subplot(gs[1, 1]); s["panel"](d); d.set_ylabel(r"$\omega\,/\,J$")
    if s.get("relabel"):   # J1-J2 path labels as in fig:bands-frustrated: Sigma = (pi/2,pi/2), X' = (0,pi)
        d.set_xticklabels([{"(π/2,π/2)": "Σ", "(0,π)": "X′"}.get(l_, l_) for l_ in pb.FBL], fontsize=6.6)
    lg = d.get_legend()
    if lg: lg.remove()
    d.set_title(r"$\bf(d)$ $S(\mathbf{k},\omega)$ and lowest line", loc="left", fontsize=7.5)
    for ax in fig.axes:
        ax.tick_params(labelsize=6.6)
        for ln in list(ax.get_lines()):
            if len(ln.get_xdata()) == 0: ln.remove()
    fig.suptitle(s["tag"], fontsize=8, y=0.995)
    out = os.path.join(ps.FIGROOT, s["name"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    for e in ("pdf", "png"): fig.savefig(f"{out}.{e}", dpi=220, bbox_inches="tight")
    plt.close(fig); print("wrote", out + ".pdf")

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("square", "both"): draw(square())
    if which in ("j1j2", "both"): draw(j1j2())
