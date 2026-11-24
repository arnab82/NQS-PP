#!/usr/bin/env python3
"""j1j2_10_window_compare.py -- 10x10 J1-J2, J2 = 0.5 (pp1118, 2e-6 + w10): S(k, w) and the PP-NQS lowest line along Γ–X–M–Γ for
(a) t <= 0.35 (tasks reaching 0.35: production window, norm 98.5 %) and (b) t <= 0.40 (tasks reaching 0.40: sensitivity, norm 96.5 %),
with the VMC magnon of Ferrari & Becca 2018 on 22x22 at J2 = 0.45 and 0.55 (dashed / dotted). Working figure, not for the paper. Now three windows, each from the tasks that reach it, plus the lowest lines overlaid.
Inputs: out/pool_nov23b_T030/T035/T040/j1j2_05_10c_iso_t*_boot_r2.csv (23 Nov copy)
    python3 j1j2/j1j2_10_window_compare.py -> figures/J1J2/fig_j1j2_10x10_t035_vs_t040.{png,pdf}
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P); sys.path.insert(0, H)
import protocol_bands as pb, paper_style as ps, paper_figures as pf
import fig_j1j2_sizes as fjs
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
SRC = {0.30: ("T030", "t0.30", "413 xx / 365 zz tasks (88 900 / 113 200 samples)"),
       0.35: ("T035", "t0.35", "250 xx / 257 zz tasks (61 700 / 102 800 samples)"),
       0.40: ("T040", "t0.40", "73 xx / 151 zz tasks (17 650 / 60 400 samples)")}

def lowest_line(T):
    d, tag, _ = SRC[T]
    Pp = pd.read_csv(os.path.join(P, "out", f"{os.environ.get('J10POOL', 'pool_nov23b')}_{d}", f"j1j2_05_10c_iso_{tag}_boot_r2.csv"))
    pts, xs, ticks = pb.path_points(10, pb.GXM); rows = []
    for x, (m, n) in zip(xs, pts):
        if (m % 10, n % 10) == (0, 0): rows.append((x, 0.0, 0.0, True)); continue
        kx, ky = (2 * np.pi * m / 10) % (2 * np.pi), (2 * np.pi * n / 10) % (2 * np.pi)
        g = Pp[np.isclose(Pp.kx % (2 * np.pi), kx, atol=1e-4) & np.isclose(Pp.ky % (2 * np.pi), ky, atol=1e-4)]
        g0 = g[(g.real == 0) & (g.weight > 0)]
        soft = len(g0) and ((g0.omega > -0.5) & (g0.omega <= 0.05) & (g0.weight / g0.weight.sum() >= 0.2)).any()
        fn = pb.lowest_soft if soft else pb.lowest     # user 2026-11-23: soft mode at its value with its spread, not 0
        om = fn(g0); err = np.nanstd([fn(h) for _, h in g[g.real > 0].groupby("real")])
        rows.append((x, om, err, bool(soft)))
    return np.array(rows, dtype=object), ticks

def main():
    ps.apply(); F = pd.read_csv(fjs.FB)
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 5.6)); gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05], hspace=0.42, wspace=0.07)
    ax = [fig.add_subplot(gs[0, i]) for i in range(3)]; b = fig.add_subplot(gs[1, :])
    def vmc(a):
        for jj, ls in ((0.45, "--"), (0.55, ":")):
            q = F[(F.J2 == jj) & (F.kind == "magnon")].copy(); q["x"] = [fjs.arc(p, r) for p, r in zip(q.kx, q.ky)]
            q = q.dropna(subset=["x"]).sort_values("x"); a.plot(q.x, q.omega, color=ps.ON_REF, lw=1.0, ls=ls, zorder=3)
    for k, (a, T) in enumerate(zip(ax, (0.30, 0.35, 0.40))):
        d, tag, lab = SRC[T]
        Pp = pd.read_csv(os.path.join(P, "out", f"{os.environ.get('J10POOL', 'pool_nov23b')}_{d}", f"j1j2_05_10c_iso_{tag}_boot_r2.csv"))
        fjs.poles = lambda j2, L, Pp=Pp: Pp
        im = fjs.panel(a, 0.5, 10, rf"$\bf ({'abc'[k]})$ $t\leq{T:.2f}$" + "\n" + lab.replace(" tasks ", " tasks\n"))
        vmc(a); a.set_ylim(0, 3.0); a.title.set_fontsize(6.4)
        if k: a.set_yticklabels([])
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    cols = {0.30: "#2a9df4", 0.35: ps.OURS, 0.40: ps.ALT}; mks = {0.30: "s", 0.35: "o", 0.40: "^"}
    for i, T in enumerate((0.30, 0.35, 0.40)):
        R, ticks = lowest_line(T); x = R[:, 0].astype(float) + (i - 1) * 0.045; om = R[:, 1].astype(float); er = R[:, 2].astype(float); sf = R[:, 3].astype(bool)
        b.plot(x, om, "-", color=cols[T], lw=0.9, alpha=0.7)
        b.errorbar(x[~sf], om[~sf], er[~sf], fmt=mks[T], color=cols[T], ms=3.6, lw=0, elinewidth=0.8, capsize=1.5, label=rf"$t\leq{T:.2f}$ ({SRC[T][2].split(' (')[0]})")
        b.errorbar(x[sf], om[sf], er[sf], fmt=mks[T], color=cols[T], ms=3.6, lw=0, elinewidth=0.8, capsize=1.5)
    vmc(b); ps.kpath(b, ticks, ["Γ", "X", "M", "Γ"]); b.set_ylim(0, 2.6); b.set_ylabel(r"lowest line ($\omega/J$)")
    b.text(0.0, 1.03, r"$\bf(d)$ lowest line, three windows (each its own task set); open: Γ", transform=b.transAxes, fontsize=7)
    b.legend(fontsize=6.3, loc="upper right", frameon=False)
    hl = [Line2D([], [], color=ps.ON_REF, ls="--", lw=1.0, label=r"VMC $22\times22$, $J_2=0.45$"),
          Line2D([], [], color=ps.ON_REF, ls=":", lw=1.0, label=r"VMC $22\times22$, $J_2=0.55$")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 0.985), ncol=2, fontsize=6.8, frameon=False)
    cb = fig.colorbar(im, ax=ax, pad=0.012, fraction=0.025); cb.set_label(r"$S(\mathbf{k},\omega)$", fontsize=7)
    out = os.path.join(ps.FIGROOT, "J1J2"); os.makedirs(out, exist_ok=True)
    for e in ("png", "pdf"): fig.savefig(os.path.join(out, f"fig_j1j2_10x10_three_windows.{e}"), dpi=220, bbox_inches="tight")
    print("wrote", os.path.join(out, "fig_j1j2_10x10_three_windows.png"))
    for T in (0.30, 0.35, 0.40):
        R, _ = lowest_line(T); print(f"t<={T:.2f}:", " ".join(f"{float(o):.2f}({float(e)*100:.0f})" + ("s" if s_ else "") for _, o, e, s_ in R))

if __name__ == "__main__":
    main()
