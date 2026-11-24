#!/usr/bin/env python3
"""fig_j1j2_sizes.py -- appendix: J1-J2 model, S(k, w) along Γ–X–M–Γ for every lattice size, PP-NQS lowest line, references.
  top    J2 = 0.2: 4x4 (exact Lanczos lines, ours), 6x6 and 8x8 (VMC 22x22 at J2 = 0 and 0.3, Ferrari & Becca 2018)
  bottom J2 = 0.5: 4x4 (exact Lanczos lines, ours), 6x6 (exact Lanczos, same 36 sites, Ferrari & Becca 2018), 10x10 (VMC 22x22 at J2 = 0.45 and 0.55)
Poles: rank-2 PSD-Prony, t <= 0.30 (4x4, 6x6, 8x8) and t <= 0.40 (10x10, J10WIN; was 0.35; (2 C_xx + C_zz)/3, tasks reaching t = 0.35 only:
49 500 xx / 92 000 zz samples, 22 Nov evening pool); task-bootstrap errors where replicas exist (4x4: one data set, no bootstrap).
    python3 j1j2/fig_j1j2_sizes.py -> figures/J1J2/fig_j1j2_sizes.{pdf,png}
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb, paper_style as ps, paper_figures as pf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
PI = np.pi
EX4 = os.path.join(P, "superres", "exact4")
FB = "/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/ferrari_becca_2018_fig3_peaks.csv"

def fold(kx, ky):
    a, b = abs((kx + PI) % (2 * PI) - PI), abs((ky + PI) % (2 * PI) - PI); return max(a, b), min(a, b)
def arc(kx, ky):                      # position on Γ–X–M–Γ in the units of pb.path_points (X = π, M = 2π, Γ = 2π + √2 π)
    a, b = fold(kx, ky)
    if abs(b) < 1e-6: return a
    if abs(a - PI) < 1e-6: return PI + b
    if abs(a - b) < 1e-6: return 2 * PI + np.sqrt(2) * (PI - a)
    return None

def poles(j2, L):
    if (j2, L) == (0.3, 4):                      # 4x4 J2 = 0.3: benchmarks/mps_pp/acc_j1j2_03 (16 000 samples, task bootstrap)
        q = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/benchmarks/mps_pp/acc_j1j2_03/poles_PP-NQS.csv"); return q[q["rank"] == 2]
    if L == 4:
        q = pd.read_csv(os.path.join(EX4, f"psd_j1j2_{'02' if j2 == 0.2 else '05'}_ppnqs_T0.30.csv")); return q[q["rank"] == 2]
    if (j2, L) == (0.5, 10):                     # user 2026-11-22: t <= 0.40 pool (J10WIN = "0.35" for the t <= 0.35 pool)
        w = os.environ.get("J10WIN", "0.40")
        return pd.read_csv(os.path.join(pb.OUT, f"{os.environ.get('J10POOL', 'pool_nov23b')}_T{w.replace('.', '')[:3]}", f"j1j2_05_10c_iso_t{w}_boot_r2.csv"))
    f = {(0.2, 6): "j1j2_02_6_tJ1.2", (0.2, 8): "j1j2_02_8_tJ1.2", (0.5, 6): "j1j2_05_6_tJ1.2",
         (0.3, 6): "j1j2_03_6_tJ1.2", (0.3, 8): "j1j2_03_8_tJ1.2"}[(j2, L)]
    return pd.read_csv(os.path.join(pb.OUT, "poles", f + "_boot_r2.csv"))

def s_of_k(j2, L):
    """S(k) per folded momentum (for marking weak, sampling-limited momenta)"""
    if L == 4:
        e = pd.read_csv(os.path.join(EX4, f"j1j2_{str(j2).replace('.', '')[:2].ljust(2, '0')}_4x4_lines.csv"))
        e = e[e.src == "exact"].drop_duplicates("k"); out = {}
        for k, S in zip(e.k, e.S):
            kx, ky = [float(v) for v in __import__("re").findall(r"[-\d.]+\)", k.replace("np.float64(", ""))[:2]] if False else \
                     [float(v) for v in __import__("re").findall(r"np\.float64\(([-\d.]+)\)", k)]
            out[tuple(np.round(fold(kx, ky), 2))] = S
        return out
    D = pd.read_csv(os.path.join(pb.OUT, f"j1j2_{str(j2).replace('.', '')[:2].ljust(2, '0')}_{L}_lines.csv"))
    return {tuple(np.round(fold(kx, ky), 2)): S for kx, ky, S in zip(D.kx, D.ky, D.S)}

SWEAK = 0.5   # S(k) below this: sampling-limited, drawn open/grey (main03 only)

def panel(a, j2, L, title, weak=False):
    Pp = poles(j2, L)
    im, xs, ticks, low = pf.heat_poles(a, Pp, L, pb.GXM, 3.0)
    pts = pb.path_points(L, pb.GXM)[0]; isg = np.array([(m % L, n % L) == (0, 0) for m, n in pts])
    err = np.full(len(xs), np.nan)
    for i, (m, n) in enumerate(pts):
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = Pp[(Pp.real > 0) & np.isclose(Pp.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Pp.ky % (2 * PI), ky, atol=1e-4)]
        if g.empty: g = Pp[(Pp.real > 0) & np.isclose(Pp.kx % (2 * PI), ky, atol=1e-4) & np.isclose(Pp.ky % (2 * PI), kx, atol=1e-4)]   # star representative (ky, kx)
        if g.empty:   # other star members: same folded momentum
            fk = fold(kx, ky); g = Pp[(Pp.real > 0) & np.array([fold(p, q) == fk for p, q in zip(Pp.kx, Pp.ky)])]
        if len(g): err[i] = np.nanstd([pb.lowest(h) for _, h in g.groupby("real")])
    soft = np.zeros(len(xs), bool)                     # soft mode: >= 20 % of the weight at -0.5 < w <= 0.05 J (as in fullbz.py) -> drawn at 0
    for i, (m, n) in enumerate(pts):
        if isg[i]: continue
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g0 = Pp[(Pp.real == 0) & np.isclose(Pp.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Pp.ky % (2 * PI), ky, atol=1e-4) & (Pp.weight > 0)]
        if len(g0): soft[i] = ((g0.omega > -0.5) & (g0.omega <= 0.05) & (g0.weight / g0.weight.sum() >= 0.2)).any()
        if soft[i]:                                    # user 2026-11-23: plot the soft pole's value and bootstrap spread, not 0
            low[i] = pb.lowest_soft(g0)
            g = Pp[(Pp.real > 0) & np.isclose(Pp.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Pp.ky % (2 * PI), ky, atol=1e-4)]
            err[i] = np.nanstd([pb.lowest_soft(h) for _, h in g.groupby("real")]) if len(g) else np.nan
    for (m_, n_) in pf.DOMINANT.get(f"j1j2_{str(j2).replace('.', '')[:2].ljust(2, '0')}_{L}", ()):   # dominant pole as in fig_bands_j1j2 (8x8 J2 = 0.3, Sigma)
        for i, (m, n) in enumerate(pts):
            if (m % L, n % L) != (m_ % L, n_ % L): continue
            kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
            g = Pp[np.isclose(Pp.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Pp.ky % (2 * PI), ky, atol=1e-4) & (Pp.weight > 0)]
            dom = lambda h: h.omega.loc[h.weight.idxmax()]
            low[i] = dom(g[g.real == 0]); err[i] = np.std([dom(h) for _, h in g[g.real > 0].groupby("real")])
    pf.connect(a, xs, np.where(isg, 0.0, low))
    a.plot(xs[soft], low[soft], ps.MK["ours"], ms=3.8, color=ps.ON_OURS, mec="white", mew=0.4, zorder=5, clip_on=False)
    ok = ~isg & np.isfinite(low)
    wk = np.zeros(len(xs), bool)
    if weak:
        Sk = s_of_k(j2, L)
        wk = np.array([Sk.get(tuple(np.round(fold(2 * PI * m / L, 2 * PI * n / L), 2)), 9.9) < SWEAK for m, n in pts]) & ok
    e_ = np.where(np.isfinite(err), err, 0)
    a.errorbar(xs[ok & ~wk], low[ok & ~wk], e_[ok & ~wk], fmt=ps.MK["ours"], color=ps.ON_OURS, ms=3.8, lw=0,
               elinewidth=0.8, mec="white", mew=0.4, zorder=4)
    if wk.any():
        a.errorbar(xs[wk], low[wk], e_[wk], fmt=ps.MK["ours"], color="0.55", mfc="white", mec="0.45", ms=3.8, lw=0,
                   elinewidth=0.8, mew=0.9, zorder=4)
    a.plot(xs[isg], 0 * xs[isg], ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, mew=1.1, zorder=5, clip_on=False)
    if L == 4:                       # exact Lanczos lowest lines of the same 4x4 lattice (ours)
        e = pd.read_csv(os.path.join(EX4, "win_exact_lines.csv")); e = e[np.isclose(e.J2, j2)]
        for x, (m, n) in zip(xs, pts):
            if (m % L, n % L) == (0, 0): continue
            r = e[[fold(p, q) == fold(2 * PI * m / L, 2 * PI * n / L) for p, q in zip(e.kx, e.ky)]]
            if len(r): a.plot([x], [r.omega_low.iloc[0]], ps.MK["ref"], ms=5, mfc="none", mec=ps.ON_REF, mew=1.1, zorder=6)
    elif j2 == 0.5 and L == 6:       # exact Lanczos peaks of the same 36-site lattice (Ferrari & Becca 2018)
        for (kx, ky), vals in pb.LANCZOS6.items():
            x = arc(kx, ky)
            if x is None: continue
            for v in vals: a.plot([x], [v], ps.MK["ref"], ms=5, mfc="none", mec=ps.ON_REF, mew=1.1, zorder=6)
    elif j2 == 0.3:                  # VMC 22x22 at the same coupling (Ferrari & Becca 2018)
        F = pd.read_csv(FB); d = F[(F.J2 == 0.3) & (F.kind == "magnon")].copy(); d["x"] = [arc(p, q) for p, q in zip(d.kx, d.ky)]
        d = d.dropna(subset=["x"]).sort_values("x"); a.plot(d.x, d.omega, color=ps.ON_REF, lw=1.0, ls=":", zorder=3)
    elif j2 == 0.2 or (j2, L) == (0.5, 10):   # VMC 22x22 (Ferrari & Becca 2018): J2 = 0 and 0.3 for J2 = 0.2; 0.45 and 0.55 (bracketing 0.5) for 10x10
        F = pd.read_csv(FB)
        for jj, ls in (((0.0, "--"), (0.3, ":")) if j2 == 0.2 else ((0.45, "--"), (0.55, ":"))):
            d = F[(F.J2 == jj) & (F.kind == "magnon")].copy(); d["x"] = [arc(p, q) for p, q in zip(d.kx, d.ky)]
            d = d.dropna(subset=["x"]).sort_values("x"); a.plot(d.x, d.omega, color=ps.ON_REF, lw=1.0, ls=ls, zorder=3)
    ps.kpath(a, ticks, ["Γ", "X", "M", "Γ"]); a.grid(False); a.set_ylim(0, 3.0)
    a.set_title(title, loc="left", fontsize=8)
    return im

def main03():
    """appendix: J1-J2 at J2 = 0.3 on 4x4 (exact Lanczos, same lattice), 6x6 and 8x8 (VMC 22x22 at J2 = 0.3); t <= 0.30"""
    ps.apply()
    fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.3), sharey=True, gridspec_kw=dict(wspace=0.08))
    for k, (a, L) in enumerate(zip(ax, (4, 6, 8))):
        im = panel(a, 0.3, L, rf"$\bf ({'abc'[k]})$ ${L}\times{L}$, $J_2=0.3$", weak=True)
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    for a in ax: a.tick_params(labelsize=6.6)
    hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, label=r"$\Gamma$ ($S=0$, not fitted)"),
          Line2D([], [], color="none", marker=ps.MK["ref"], ms=5, mfc="none", mec=ps.ON_REF, label="exact Lanczos, same lattice (a)"),
          Line2D([], [], color=ps.ON_REF, ls=":", lw=1.0, label=r"VMC $22\times22$, $J_2=0.3$ (b, c)"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4, mfc="white", mec="0.45", mew=0.9, label=r"$S(\mathbf{k})<0.5$, sampling-limited")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.46, 0.98), ncol=3, fontsize=6.3, frameon=False)
    cb = fig.colorbar(im, ax=list(ax), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    out = os.path.join(ps.FIGROOT, "J1J2"); os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, "fig_j1j2_03_sizes.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(out, "fig_j1j2_03_sizes.png"), dpi=220, bbox_inches="tight")
    plt.close(fig); print("wrote", os.path.join(out, "fig_j1j2_03_sizes.pdf"))

def main():
    ps.apply()
    fig, ax = plt.subplots(2, 3, figsize=(ps.WIDTH_2COL, 4.3), sharey=True, gridspec_kw=dict(wspace=0.08, hspace=0.42))
    spec = [(0.2, 4), (0.2, 6), (0.2, 8), (0.5, 4), (0.5, 6), (0.5, 10)]
    for k, (a, (j2, L)) in enumerate(zip(ax.flat, spec)):
        im = panel(a, j2, L, rf"$\bf ({'abcdef'[k]})$ ${L}\times{L}$, $J_2={j2:g}$")
    for a in ax[:, 0]: a.set_ylabel(r"$\omega\,/\,J$")
    for a in ax.flat: a.tick_params(labelsize=6.6)
    hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, label=r"$\Gamma$ ($S=0$, not fitted)"),
          Line2D([], [], color="none", marker=ps.MK["ref"], ms=5, mfc="none", mec=ps.ON_REF, label="exact Lanczos, same lattice"),
          Line2D([], [], color=ps.ON_REF, ls="--", lw=1.0, label=r"VMC $22\times22$, $J_2=0$ (b, c) / 0.45 (f)"),
          Line2D([], [], color=ps.ON_REF, ls=":", lw=1.0, label=r"VMC $22\times22$, $J_2=0.3$ (b, c) / 0.55 (f)")]
    hl = [hl[0], hl[1], hl[3], hl[4], hl[2]]          # column-major fill: (PP-NQS, Γ/soft) | (VMC --, VMC :) | (exact Lanczos)
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.46, 0.94), ncol=3, fontsize=6.3, frameon=False)
    cb = fig.colorbar(im, ax=list(ax.flat), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    out = os.path.join(ps.FIGROOT, "J1J2"); os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, "fig_j1j2_sizes.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(out, "fig_j1j2_sizes.png"), dpi=220, bbox_inches="tight")
    plt.close(fig); print("wrote", os.path.join(out, "fig_j1j2_sizes.pdf"))

if __name__ == "__main__":
    main03() if sys.argv[1:] == ["03"] else main()
