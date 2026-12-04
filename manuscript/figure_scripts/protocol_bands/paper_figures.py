#!/usr/bin/env python3
"""paper_figures.py -- final paper figures in one style (paper_style.py), from the existing analysis outputs; no refitting.
    python3 paper_figures.py [square ss ssfss j1j2_6 j1j2_8]      -> NQS-PP/manuscript/figures/paper/fig_*.pdf/.png
Window: WIN (default "1.2" = fit on t ≤ 0.30, the longest window with the 98 % norm verified for every operator so far;
to be raised per system once the norm sweep to t = 0.50 is in).
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
import protocol_bands as pb
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
PI = np.pi; WIN = os.environ.get("WIN", "1.2"); TWIN = pb.TCODE[WIN]
# Momenta drawn with the DOMINANT pole of the rank-2 fit instead of the lowest one (user 2026-11-24): 8x8 J2 = 0.3 at
# Sigma = (pi/2, pi/2). The lower pole there is unstable in position (1.15-1.68 J) and weight (17-44 %) across 20/40/60/all-task
# subsets and drops below 20 % at t <= 0.25, while the dominant pole stays at 2.14-2.26 J (scratchpad sigma_sub test).
DOMINANT = {}   # was {"j1j2_03_8": [(2, 2)]}; removed 2026-11-24 when the 128/147-task pool brought the lower pole below 20 % (standard rule gives the same line)
LOWEST_ONLY = False   # user 2026-12-01: main band figures show only the plotted (lowest) pole; heat_poles/heat stash the poles per column
STASH = {}            # id(ax) -> dict(ax, e, OMe, xs, cols, sig): read by paper_figures_main.apply_lowest_only
BIL_POLES = "poles_t035"      # bilayer 8x8x2: t <= 0.35 (user 2026-11-16: at t <= 0.30 rank 2 splits the k_z = 0 X line; t <= 0.35 resolves one line)
OUTF = ps.FIGROOT   # ps.save() puts each figure in its system folder (paper_style.FOLDER)
ps.apply()

def key(kx, ky):
    f = lambda k: round(min(k % (2 * PI), 2 * PI - k % (2 * PI)), 6)
    return tuple(sorted((f(kx), f(ky))))

def on_path(L, nodes, lookup):
    """values on the path: lookup[key] -> tuple; Γ gets None"""
    pts, xs, ticks = pb.path_points(L, nodes); out = []
    for m, n in pts:
        kx, ky = 2 * PI * m / L, 2 * PI * n / L
        out.append(None if (m % L, n % L) == (0, 0) else lookup.get(key(kx, ky)))
    return pts, np.array(xs), ticks, out

def band(ax, xs, vals, color, mk, label, gamma_zero=True, off=0.0):
    v = np.array([np.nan if o is None else o[0] for o in vals], float); e = np.array([np.nan if o is None else o[1] for o in vals], float)
    isg = np.array([o is None for o in vals])
    if gamma_zero: v[isg] = 0.0
    ax.plot(xs + off, v, "-", color=color, lw=1.2, zorder=2)
    ok = ~isg & np.isfinite(v)
    ax.errorbar(xs[ok] + off, v[ok], yerr=e[ok], fmt=mk, color=color, ms=4.5, lw=0, elinewidth=1, mec="white", mew=0.5, label=label, zorder=3)
    if gamma_zero: ax.plot(xs[isg] + off, v[isg], mk, ms=4.5, mfc="white", mec=color, zorder=4, clip_on=False)

def connect(ax, x, y, color=None, lw=1.1, zorder=2.5):
    """thin line through the finite band points, in path order (user 2026-11-16: connect the BZ points)"""
    x = np.asarray(x, float); y = np.asarray(y, float); m = np.isfinite(x) & np.isfinite(y); o = np.argsort(x[m])
    ax.plot(x[m][o], y[m][o], "-", color=color or ps.ON_OURS, lw=lw, zorder=zorder)

def heat(ax, name, L, nodes, win, wmax):
    """S(k, ω) from the pooled rank-2 poles (Gaussian σ = 0.1 J), grey ramp, log scale."""
    p = pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_tJ{win}_boot_r2.csv")); p = p[(p.real == 0) & (p.weight > 0)]
    pts, xs, ticks = pb.path_points(L, nodes); OMe = np.linspace(0, wmax, 241); OM = 0.5 * (OMe[1:] + OMe[:-1])
    Z = np.zeros((len(OM), len(pts))); cols = [None] * len(pts)
    for i, (m, n) in enumerate(pts):
        if (m % L, n % L) == (0, 0): continue
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = p[np.isclose(p.kx % (2 * PI), kx, atol=1e-5) & np.isclose(p.ky % (2 * PI), ky, atol=1e-5)]
        if g.empty: g = p[[key(a, b) == key(kx, ky) for a, b in zip(p.kx, p.ky)]]          # C4v image, if this k was not fitted
        g = g.drop_duplicates(["omega", "weight"]); cols[i] = g
        for o, w in zip(g.omega, g.weight): Z[:, i] += w * np.exp(-0.5 * ((OM - o) / 0.1) ** 2) / (0.1 * np.sqrt(2 * PI))
    e = np.r_[xs[0], 0.5 * (xs[1:] + xs[:-1]), xs[-1]]; vmax = Z.max()
    ax.set_facecolor(ps.HEAT_BG)
    if LOWEST_ONLY: STASH[id(ax)] = dict(ax=ax, e=e, OMe=OMe, xs=np.asarray(xs, float), cols=cols, sig=0.1)
    return ax.pcolormesh(e, OMe, np.maximum(Z, vmax * 1e-3), cmap=ps.SEQ, norm=LogNorm(vmin=vmax * 1e-3, vmax=vmax), shading="flat", rasterized=True)

# ------------------------------------------------------------------ square 8×8: PP-NQS vs PP-QMC on the same W(t)
def fig_square():
    B = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/bands_compare.csv"))
    B = B[B.tJ.astype(str) == WIN]
    fig, (a, w) = plt.subplots(2, 1, figsize=(ps.WIDTH_1COL, 4.1), sharex=True, gridspec_kw=dict(height_ratios=[2.0, 1.15], hspace=0.22))
    for meth, col, mk, lab, off in (("qmc", ps.REF, ps.MK["ref2"], "PP-QMC (same W(t))", 0.02), ("nqs", ps.OURS, ps.MK["ours"], "PP-NQS", -0.02)):
        q = B[B.method == meth]
        lk = {key(r.kx, r.ky): (r.omega, r.sd) for _, r in q.iterrows()}; lS = {key(r.kx, r.ky): (r.S, r.S_sd) for _, r in q.iterrows()}
        pts, xs, ticks, vals = on_path(8, pb.GXM, lk); band(a, xs, vals, col, mk, lab, off=off)
        _, _, _, sv = on_path(8, pb.GXM, lS); band(w, xs, sv, col, mk, None, gamma_zero=False, off=off)
    a.axhline(2.385, color=ps.LIT, ls="--", lw=0.9, label=r"series, $L=\infty$: $\omega(\pi/2,\pi/2)$")
    a.axhline(2.18, color=ps.LIT, ls=":", lw=1.1, label=r"series, $L=\infty$: $\omega(\pi,0)$")
    a.set_ylim(0, 2.95); a.set_ylabel(r"$\omega\,/\,J$"); h_, l_ = a.get_legend_handles_labels()
    w.set_ylabel(r"$S(\mathbf{k})$"); ps.kpath(w, ticks, pb.GXML); ps.kpath(a, ticks, pb.GXML)
    w.legend(h_[::-1], l_[::-1], loc="upper left", fontsize=6.3, bbox_to_anchor=(0.0, 1.05))
    ps.panel(a, "a"); ps.panel(w, "b")
    ps.save(fig, os.path.join(OUTF, "fig_square_8x8")); plt.close(fig)

# ------------------------------------------------------------------ Shastry–Sutherland 8×8 at three couplings
def fig_ss():
    fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.6), sharey=True, gridspec_kw=dict(wspace=0.08))
    for k, (jp, a) in enumerate(zip(("0.63", "0.72", "0.80"), ax)):
        name = f"ss_8_{jp}"; c = pb.SYS[name]; D = pd.read_csv(os.path.join(pb.OUT, f"{name}_lines.csv"))
        pts, xs, ticks = pb.path_points(8, c["nodes"]); xs, v, e = D.x.values, D[f"w{WIN}"].values.copy(), D[f"sd{WIN}"].values
        if jp == "0.63":
            # dimer phase: the exact ground state is known (dimer product), so W(t) is contracted with it directly -- no NQS, no
            # sampling (protocol_bands.dimer_lines -> out/ss_8_0.63_exact_signals.csv, rank 2 on t <= 0.30)
            im = heat(a, f"{name}_exact", 8, c["nodes"], WIN, 2.0)
            PX = pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_exact_tJ{WIN}_boot_r2.csv")); PX = PX[(PX.real == 0) & (PX.weight > 0)]
            ex = np.array([np.nan if (np.isclose(kx % (2 * PI), 0, atol=1e-4) and np.isclose(ky % (2 * PI), 0, atol=1e-4)) else
                           pb.lowest(PX[np.isclose(PX.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(PX.ky % (2 * PI), ky % (2 * PI), atol=1e-4)])
                           for kx, ky in zip(D.kx, D.ky)])
            connect(a, xs, ex, color=ps.ON_REF)
            a.plot(xs, ex, ps.MK["ref"], ms=5, mfc="white", mec=ps.ON_REF, mew=1.2, zorder=4, label="PP, exact dimer state (no sampling)")
            a.set_title(rf"$J'/J={jp}$", fontsize=9); ps.kpath(a, ticks, c["labels"]); a.grid(False); ps.panel(a, "abc"[k]); a.set_ylim(0, 2.0)
            continue
        im = heat(a, name, 8, c["nodes"], WIN, 2.0)
        # soft mode: a pole with >= 20 % of the weight at |omega| <= 0.5 J that the omega > 0.05 J rule drops (M at J'/J = 0.72, 0.80:
        # 60-72 % of the weight at omega = -0.18 / -0.09 J, i.e. zero within the t <= 0.30 resolution). Drawn at omega = 0, open marker,
        # and the line through it; the next line is kept as a faint marker.
        P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_tJ{WIN}_boot_r2.csv")); P = P[(P.real == 0) & (P.weight > 0)]
        soft = np.zeros(len(xs), bool)
        for i, (kx, ky) in enumerate(zip(D.kx, D.ky)):
            g = P[np.isclose(P.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(P.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
            if len(g) and not (np.isclose(kx % (2 * PI), 0, atol=1e-4) and np.isclose(ky % (2 * PI), 0, atol=1e-4)):
                f_ = g.weight / g.weight.sum(); soft[i] = bool(((f_ >= pb.WMIN) & (g.omega <= 0.05) & (g.omega > -0.5)).any())
        vline = np.where(soft, 0.0, v)
        connect(a, xs, vline)
        if soft.any():
            a.plot(xs[soft], v[soft], ps.MK["ours"], ms=3.5, mfc="none", mec=ps.OURS, mew=0.8, alpha=0.6, zorder=3,
                   label="PP-NQS, next line")
            a.plot(xs[soft], 0 * xs[soft], ps.MK["ours"], ms=5, mfc="white", mec=ps.OURS, mew=1.2, zorder=5, clip_on=False,
                   label="PP-NQS, soft mode")
            v = np.where(soft, np.nan, v)
        a.errorbar(xs, v, e, fmt=ps.MK["ours"], color=ps.ON_OURS, ms=4.5, lw=0, elinewidth=1, mec="white", mew=0.5, label="PP-NQS, lowest line", zorder=3)
        a.set_title(rf"$J'/J={jp}$", fontsize=9); ps.kpath(a, ticks, c["labels"]); a.grid(False); ps.panel(a, "abc"[k])
        a.set_ylim(0, 2.0)
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    h, l = [], []
    for a in ax:
        hh, ll = a.get_legend_handles_labels(); [ (h.append(x), l.append(y)) for x, y in zip(hh, ll) if y not in l]
    pri = ["PP, exact dimer state (no sampling)", "PP-NQS, lowest line", "PP-NQS, soft mode", "PP-NQS, next line"]
    order = sorted(range(len(l)), key=lambda i: pri.index(l[i]) if l[i] in pri else 9)
    fig.legend([h[i] for i in order], [l[i] for i in order], loc="lower center", bbox_to_anchor=(0.45, 0.99), ncol=4, fontsize=6.4, labelcolor=ps.INK)
    cb = fig.colorbar(im, ax=list(ax), pad=0.012, fraction=0.025); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=8)
    ps.save(fig, os.path.join(OUTF, "fig_ss_8x8")); plt.close(fig)

# ------------------------------------------------------------------ Shastry–Sutherland finite-size scaling
def fig_ssfss():
    """J'/J is ordered: one-hue violet ramp (light → dark) + distinct markers. Top axis names the cluster sizes."""
    T = pd.read_csv(os.path.join(H, "fss", "ss_fss.csv")); T["jp"] = T.jp.astype(float)
    RAMP = {0.63: ("#a99ef0", "o"), 0.72: ("#6250d6", "D"), 0.80: ("#2e2273", "^")}
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.7), gridspec_kw=dict(wspace=0.28))
    def sizes(ax):
        top = ax.secondary_xaxis("top"); top.set_xticks([1 / 4, 1 / 6, 1 / 8, 1 / 10])
        top.set_xticklabels(["4", "6", "8", "10"], fontsize=7.5); top.set_xlabel(r"cluster $L\times L$", fontsize=7.5, labelpad=2)
        top.tick_params(length=2, colors=ps.INK2); ax.set_xlim(0.07, 0.27); ax.set_xlabel(r"$1/L$")
    for jp in (0.72, 0.80):
        col, mk = RAMP[jp]; q = T[np.isclose(T.jp, jp)]
        nq = q[q.src == "PP-NQS"].sort_values("L"); ex = q[q.src == "4×4 exact"]
        xs_ = np.r_[1 / ex.L.values, 1 / nq.L.values]; ys_ = np.r_[ex.SMN.values, nq.SMN.values]; o = np.argsort(xs_)
        a.plot(xs_[o], ys_[o], "-", color=col, lw=1.3, zorder=2)                     # one curve per coupling, 16 sites included
        a.errorbar(1 / nq.L, nq.SMN, nq.SMN_sd, fmt=mk, color=col, ms=5, mec="white", mew=0.5, lw=0, elinewidth=1, label=rf"$J'/J={jp:.2f}$", zorder=3)
        a.plot(1 / ex.L, ex.SMN, mk, ms=5.5, mfc="white", mec=col, mew=1.3, zorder=4)
    a.plot([], [], "o", mfc="white", mec=ps.INK2, label="open: 16 sites, exact diag.; filled: PP-NQS")
    a.set_ylabel(r"$S(M)/N$"); a.set_ylim(0.15, 0.34); a.legend(loc="upper left", fontsize=6.8); sizes(a)
    a.set_title("(a) Néel correlations at $M=(\\pi,\\pi)$", loc="left", fontsize=9, pad=26)
    for jp in (0.63, 0.72, 0.80):
        col, mk = RAMP[jp]; q = T[np.isclose(T.jp, jp)]
        ex = q[q.src == "4×4 exact"]
        if jp == 0.63:      # dimer phase: W(t) contracted with the exact dimer product (no NQS, no sampling), rank 2 on t <= 0.30
            Ls = np.array([6, 8, 10]); wx = []
            for L_ in Ls:
                P_ = pd.read_csv(os.path.join(pb.OUT, "poles", f"ss_{L_}_0.63_exact_tJ{WIN}_boot_r2.csv"))
                wx.append(pb.lowest(P_[np.isclose(P_.kx, PI, atol=1e-4) & np.isclose(P_.ky, 0, atol=1e-4)]))
            nq = pd.DataFrame(dict(L=Ls, wX=wx, wX_sd=np.nan)); lab_ = rf"$J'/J={jp:.2f}$ (exact dimer state)"
        else:
            nq = q[(q.src == "PP-NQS") & (q.L <= 8)].sort_values("L"); lab_ = rf"$J'/J={jp:.2f}$"
        xs_ = np.r_[1 / ex.L.values, 1 / nq.L.values]; ys_ = np.r_[ex.wX.values, nq.wX.values]; o = np.argsort(xs_)
        b.plot(xs_[o], ys_[o], "-", color=col, lw=1.3, zorder=2)
        b.errorbar(1 / nq.L, nq.wX, nq.wX_sd, fmt=mk, color=col, ms=5, mec="white", mew=0.5, lw=0, elinewidth=1, label=lab_, zorder=3)
        b.plot(1 / ex.L, ex.wX, mk, ms=5.5, mfc="white", mec=col, mew=1.3, zorder=4)
    b.plot([], [], "o", mfc="white", mec=ps.INK2, label="open: 16 sites, exact diag.; filled: PP")
    b.set_ylabel(r"lowest line at X, $\omega\,/\,J$"); b.set_ylim(0.45, 1.85); sizes(b); b.legend(loc="upper left", fontsize=6.3, ncol=1)
    b.set_title(r"(b) lowest excitation at $X=(\pi,0)$", loc="left", fontsize=9, pad=26)
    ps.save(fig, os.path.join(OUTF, "fig_ss_fss")); plt.close(fig)

# ------------------------------------------------------------------ bilayer 8×8×2 vs QMC (Lohöfer et al. 2015)
def fig_bilayer(L=8):
    BD = os.path.join(H, "..", "bilayer_analysis"); D = os.path.join(BD, f"c8l4_{L}x{L}"); P = os.path.join(D, BIL_POLES)
    Q = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv")
    def pos(kx, ky):
        a_, b_ = sorted([abs(kx), abs(ky)], reverse=True)
        if np.isclose(b_, 0): return 10 * a_ / PI
        if np.isclose(a_, PI): return 10 + 10 * b_ / PI
        if np.isclose(a_, b_): return 20 + 10 * (1 - a_ / PI)
        return None
    def k_at(i): return (i * PI / 10, 0) if i <= 10 else ((PI, (i - 10) * PI / 10) if i <= 20 else ((30 - i) * PI / 10,) * 2)
    def sw(kx, ky, ch):
        g = (np.cos(kx) + np.cos(ky)) / 2; sg = -1 if ch == "Cminus" else 1; return 0.5 * np.sqrt(max(25 - (4 * g + sg) ** 2, 0))
    fig, axs = plt.subplots(2, 2, figsize=(ps.WIDTH_2COL, 4.2), sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1], hspace=0.24, wspace=0.22))
    CH = {"Cplus": (0.0, r"optical channel, $k_z=0$", (PI, PI), 1.15), "Cminus": (PI, r"acoustic channel, $k_z=\pi$", (0.0, 0.0), 9.5)}
    ii = np.linspace(0, 30, 400)
    for c_, (ch, (kz, lab, kref, ytop)) in enumerate(CH.items()):
        a, w = axs[0, c_], axs[1, c_]
        a.plot(ii, [sw(*k_at(i), ch) for i in ii], color=ps.LIT, lw=1.0, ls=(0, (4, 3)), label="linear spin waves")
        q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
        a.plot(q.i, q.value, ps.MK["ref"] + "-", color=ps.REF, mfc="white", ms=3.8, lw=0.9, label=r"QMC $2\times20\times20$ [Lohöfer et al. 2015]")
        s_ = Q[(Q.quantity == "S_rel") & np.isclose(Q.kz, kz)].sort_values("i"); si, sv = s_.i.values.astype(float), s_.value.values.astype(float)
        gap = np.where(np.diff(si) > 1)[0]; si = np.insert(si, gap + 1, np.nan); sv = np.insert(sv, gap + 1, np.nan)
        w.plot(si, sv, ps.MK["ref"] + "-", color=ps.REF, mfc="white", ms=3.5, lw=0.9)
        BT = pd.read_csv(os.path.join(P, f"bilayer_{L}_{ch}_boot_r2.csv")); SG = pd.read_csv(os.path.join(D, f"bilayer_{L}_{ch}_signals.csv"))
        S0 = SG[np.isclose(SG.t, 0)]
        s0 = lambda kx, ky: S0[np.isclose(S0.kx, kx, atol=1e-5) & np.isclose(S0.ky, ky, atol=1e-5)].sort_values("real").Re.values
        ref = s0(*kref); rows = {}
        for (kx, ky) in set(zip(BT.kx.round(6), BT.ky.round(6))):
            x = pos(kx, ky)
            if x is None or x in rows or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            g = BT[np.isclose(BT.kx, kx, atol=1e-5) & np.isclose(BT.ky, ky, atol=1e-5)]
            y0 = pb.lowest(g[g.real == 0]); reps = [pb.lowest(h) for _, h in g[g.real > 0].groupby("real")]
            rel = s0(kx, ky) / ref; rows[x] = (y0, np.nanstd(reps), rel[0], np.std(rel[1:]))
        if ch == "Cminus":
            g = BT[np.isclose(BT.kx, 0, atol=1e-5) & np.isclose(BT.ky, 0, atol=1e-5)]
            rows[0.0] = (pb.lowest(g[g.real == 0]), np.nanstd([pb.lowest(h) for _, h in g[g.real > 0].groupby("real")]), 1.0, 0.0); rows[30.0] = rows[0.0]
        X = np.array(sorted(rows)); Y = np.array([rows[x] for x in X]); m = ~np.isnan(Y[:, 0])
        a.plot(X[m], Y[m, 0], "-", color=ps.OURS, lw=1.3, zorder=3)
        a.errorbar(X[m], Y[m, 0], Y[m, 1], fmt="o", ms=5, color=ps.OURS, mec="white", mew=0.5, elinewidth=1, zorder=4,
                   label=rf"PP-NQS ${L}\times{L}\times2$")
        if ch == "Cplus": a.plot([0, 30], [0, 0], "o", ms=5, mfc="white", mec=ps.OURS, zorder=5, clip_on=False)
        ws = np.where(Y[:, 2] <= ytop, Y[:, 2], np.nan)
        w.plot(X, ws, "-", color=ps.OURS, lw=1.3); w.errorbar(X, ws, Y[:, 3], fmt="o", ms=4.5, color=ps.OURS, mec="white", mew=0.5, elinewidth=1)
        a.set_title(lab, loc="left", fontsize=9); a.set_ylim(-0.05, 3.4); w.set_ylim(0, ytop)
        for ax_ in (a, w):
            ax_.set_xticks([0, 10, 20, 30]); ax_.set_xticklabels(["Γ", "X", "M", "Γ"]); ax_.set_xlim(0, 30); ax_.grid(axis="x", visible=False)
            for t_ in (10, 20): ax_.axvline(t_, color=ps.GRID, lw=0.8, zorder=0)
        ps.panel(a, "ab"[c_]); ps.panel(w, "cd"[c_])
    axs[0, 0].legend(loc="lower center", fontsize=6.6); axs[0, 0].set_ylabel(r"$\omega\,/\,J$")
    axs[1, 0].set_ylabel(r"$S(\mathbf{k})/S(\pi,\pi,0)$"); axs[1, 1].set_ylabel(r"$S(\mathbf{k})/S(0,0,\pi)$")
    ps.save(fig, os.path.join(OUTF, f"fig_bilayer_{L}x{L}")); plt.close(fig)

def fig_bilayer_sk(L=8):
    """user 2026-12-02: only the static-structure-factor panels (old c, d) of fig_bilayer; the line panels repeat fig_bilayer_sizes.
    S(k) relative to S(pi,pi,0) (k_z = 0) and S(0,0,pi) (k_z = pi), PP-NQS 2xLxL against QMC 2x20x20 (Lohofer et al. 2015)."""
    BD = os.path.join(H, "..", "bilayer_analysis"); D = os.path.join(BD, f"c8l4_{L}x{L}")
    Q = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv")
    def pos(kx, ky):
        a_, b_ = sorted([abs(kx), abs(ky)], reverse=True)
        if np.isclose(b_, 0): return 10 * a_ / PI
        if np.isclose(a_, PI): return 10 + 10 * b_ / PI
        if np.isclose(a_, b_): return 20 + 10 * (1 - a_ / PI)
        return None
    fig, axs = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.3), gridspec_kw=dict(wspace=0.22))
    CH = {"Cplus": (0.0, r"$k_z=0$", (PI, PI), 1.15, r"$S(\mathbf{k})/S(\pi,\pi,0)$"), "Cminus": (PI, r"$k_z=\pi$", (0.0, 0.0), 9.5, r"$S(\mathbf{k})/S(0,0,\pi)$")}
    for c_, (ch, (kz, lab, kref, ytop, yl)) in enumerate(CH.items()):
        w = axs[c_]
        s_ = Q[(Q.quantity == "S_rel") & np.isclose(Q.kz, kz)].sort_values("i"); si, sv = s_.i.values.astype(float), s_.value.values.astype(float)
        gap = np.where(np.diff(si) > 1)[0]; si = np.insert(si, gap + 1, np.nan); sv = np.insert(sv, gap + 1, np.nan)
        w.plot(si, sv, ps.MK["ref"] + "-", color=ps.REF, mfc="white", ms=3.5, lw=0.9, label=r"QMC $2\times20\times20$ [Lohöfer et al. 2015]")
        SG = pd.read_csv(os.path.join(D, f"bilayer_{L}_{ch}_signals.csv")); S0 = SG[np.isclose(SG.t, 0)]
        s0 = lambda kx, ky: S0[np.isclose(S0.kx, kx, atol=1e-5) & np.isclose(S0.ky, ky, atol=1e-5)].sort_values("real").Re.values
        ref = s0(*kref); rows = {}
        for (kx, ky) in set(zip(S0.kx.round(6), S0.ky.round(6))):
            x = pos(kx, ky)
            if x is None or x in rows or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            rel = s0(kx, ky) / ref; rows[x] = (rel[0], np.std(rel[1:]))
        X = np.array(sorted(rows)); Y = np.array([rows[x] for x in X]); ws = np.where(Y[:, 0] <= ytop, Y[:, 0], np.nan)
        w.plot(X, ws, "-", color=ps.OURS, lw=1.3)
        w.errorbar(X, ws, Y[:, 1], fmt="o", ms=4.5, color=ps.OURS, mec="white", mew=0.5, elinewidth=1, label=rf"PP-NQS $2\times{L}\times{L}$")
        w.set_ylim(0, ytop); w.set_ylabel(yl); w.set_title(lab, loc="left", fontsize=8.5)
        w.set_xticks([0, 10, 20, 30]); w.set_xticklabels(["Γ", "X", "M", "Γ"]); w.set_xlim(0, 30); w.grid(axis="x", visible=False)
        for t_ in (10, 20): w.axvline(t_, color=ps.GRID, lw=0.8, zorder=0)
        ps.panel(w, "ab"[c_])
    axs[0].legend(loc="upper left", fontsize=6.4, frameon=False)
    ps.save(fig, os.path.join(OUTF, f"fig_bilayer_{L}x{L}_sk")); plt.close(fig)

# ------------------------------------------------------------------ extraction: rank 1 (centroid) vs rank 2 (lowest line)
def fig_extraction():
    name = "j1j2_05_6"; c = pb.SYS[name]; L = c["L"]; tm = float(pb.TCODE[WIN])
    PSF = pd.read_csv(os.path.join(H, "superres", "out", f"{name}_psd.csv")); PSF = PSF[np.isclose(PSF.tmax, tm) & np.isclose(PSF.eta, 0)]
    Dl = pd.read_csv(os.path.join(pb.OUT, f"{name}_lines.csv")); pts, xs, ticks = pb.path_points(L, c["nodes"])
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.8), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.28))
    rows = []
    for _, r in Dl.iterrows():
        if not np.isfinite(r[f"w{WIN}"]): continue
        g = PSF[np.isclose(PSF.kx, r.kx, atol=1e-5) & np.isclose(PSF.ky, r.ky, atol=1e-5)]
        out = {}
        for rk in (1, 2):
            gr = g[g["rank"] == rk]; v0 = pb.lowest(gr[gr.real == 0]) if rk == 2 else gr[gr.real == 0].omega.mean()
            vb = [(pb.lowest(h) if rk == 2 else h.omega.mean()) for _, h in gr[gr.real > 0].groupby("real")]
            out[rk] = (v0, np.nanstd(vb))
        rows.append((r.x, *out[1], *out[2]))
    R = np.array(sorted(rows))
    a.errorbar(R[:, 0], R[:, 1], R[:, 2], fmt=ps.MK["alt"] + "-", color=ps.ALT, ms=5, lw=1.0, mec="white", mew=0.4, label="rank 1 (first-moment centroid)")
    a.errorbar(R[:, 0], R[:, 3], R[:, 4], fmt="o-", color=ps.OURS, ms=5, lw=1.2, mec="white", mew=0.5, label="rank 2, lowest line")
    first = True
    for i, (x_, (_, r)) in enumerate(zip(Dl.x, Dl.iterrows())):
        for val in pb.ref_lines(c, r.kx, r.ky):
            a.plot(x_, val, ps.MK["ref"], ms=5.5, mfc="none", mec=ps.INK, mew=1.2, label="exact Lanczos, same 36 sites [Ferrari & Becca 2018]" if first else None); first = False
    lab = {"(π/2,π/2)": r"$(\frac{\pi}{2},\frac{\pi}{2})$", "(0,π)": r"$(0,\pi)$"}
    ps.kpath(a, ticks, [lab.get(l, l) for l in c["labels"]]); a.set_ylim(0, 2.6); a.set_ylabel(r"$\omega\,/\,J$")
    a.set_title(rf"(a) $6\times6$, $J_2=0.5$, fit on $t\leq{pb.TCODE[WIN]}$", loc="left", fontsize=9); a.legend(loc="upper right", fontsize=6.4)
    E = pd.read_csv(os.path.join(H, "superres", "exact4", "rank_window_exact.csv"))
    for sysn, ls in (("j1j2_05", "-"), ("j1j2_02", "--")):
        for src, col, mk in (("exact", ps.REF, "D"), ("ppnqs", ps.OURS, "o")):
            q = E[(E.sys == sysn) & (E.src == src)].groupby("T")[["e1_low", "e2"]].median().reset_index(); q = q[q["T"] <= 0.5]
            b.plot(q["T"], q.e2, mk + ls, color=col, ms=4, lw=1.1, mec="white", mew=0.4)
            b.plot(q["T"], q.e1_low, mk + ls, color=col, ms=4, lw=1.1, alpha=0.35, mec="white", mew=0.4)
    from matplotlib.lines import Line2D
    hl = [Line2D([], [], color=ps.REF, marker="D", label="exact dynamics"), Line2D([], [], color=ps.OURS, marker="o", label="PP-NQS"),
          Line2D([], [], color=ps.INK2, ls="-", label=r"$J_2=0.5$"), Line2D([], [], color=ps.INK2, ls="--", label=r"$J_2=0.2$"),
          Line2D([], [], color=ps.INK2, alpha=0.35, lw=3, label="rank 1 (faint)"), Line2D([], [], color=ps.INK2, lw=3, label="rank 2")]
    b.legend(handles=hl, loc="upper right", fontsize=6.2, ncol=2)
    b.set_xlabel(r"fit window $t_{\max}$"); b.set_ylabel(r"median error of the lowest line, $J$"); b.set_ylim(0, 0.28)
    b.set_title(r"(b) $4\times4$: error vs. window", loc="left", fontsize=9)
    ps.save(fig, os.path.join(OUTF, "fig_extraction")); plt.close(fig)

# ------------------------------------------------------------------ J1–J2 6×6 (J2 = 0.2, 0.5) and 8×8 (J2 = 0.2)
J1J2_WEAK = None  # S(k) threshold: momenta below it drawn open/grey (sampling-limited); fig_bands_j1j2 sets 0.5 (user 2026-11-25)
J1J2_ERR = True   # error bars on the J1-J2 band panels; fig_bands_j1j2 switches them off (user 2026-11-25: less cluttered)

def j1j2_panel(a, name, ref):
    c = pb.SYS[name]; L = c["L"]; D = pd.read_csv(os.path.join(pb.OUT, f"{name}_lines.csv"))
    for (m_, n_) in DOMINANT.get(name, ()):          # dominant pole instead of the lowest one (see DOMINANT)
        P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_tJ{WIN}_boot_r2.csv")); P = P[P.weight > 0]
        kx_, ky_ = 2 * PI * m_ / L, 2 * PI * n_ / L
        g = P[np.isclose(P.kx % (2 * PI), kx_ % (2 * PI), atol=1e-4) & np.isclose(P.ky % (2 * PI), ky_ % (2 * PI), atol=1e-4)]
        dom = lambda h: (lambda q: q.omega.loc[q.weight.idxmax()] if len(q) else np.nan)(h[h.omega > 0.05])   # dominant pole above 0.05 J (no negative/zero-frequency pole)
        sel = (D.m % L == m_ % L) & (D.n % L == n_ % L)
        D.loc[sel, f"w{WIN}"] = dom(g[g.real == 0]); D.loc[sel, f"sd{WIN}"] = np.std([dom(h) for _, h in g[g.real > 0].groupby("real")])
    im = heat(a, name, L, c["nodes"], WIN, 3.2)
    pts, xs, ticks = pb.path_points(L, c["nodes"]); kof = {mn: (r.kx, r.ky) for mn, (_, r) in zip(pts, D.iterrows())}
    connect(a, D.x, np.where((D.m % L == 0) & (D.n % L == 0), 0.0, D[f"w{WIN}"]))   # through Γ at 0 (no weight; user 2026-11-24)
    a.errorbar(D.x, D[f"w{WIN}"], D[f"sd{WIN}"] if J1J2_ERR else None, fmt=ps.MK["ours"], color=ps.ON_OURS, ms=4.5, lw=0, elinewidth=1, mec="white", mew=0.5, label="PP-NQS, lowest line", zorder=3)
    if J1J2_WEAK:   # weak momenta (sampling-limited), as fig_j1j2_03_sizes
        wk = ((D.S < J1J2_WEAK) & ~((D.m % L == 0) & (D.n % L == 0))).values
        a.plot(D.x[wk], D[f"w{WIN}"][wk], ps.MK["ours"], ms=4.5, mfc="white", mec="0.45", mew=0.9, zorder=4)
    if ref == "lanczos":
        first = True
        for i, mn in enumerate(pts):
            for val in pb.ref_lines(c, D.kx.iloc[i], D.ky.iloc[i]):
                a.plot(xs[i], val, ps.MK["ref"], ms=5.5, mfc="none", mec=ps.ON_REF, mew=1.3, zorder=4,
                       label="exact Lanczos, same 36 sites [Ferrari & Becca 2018]" if first else None); first = False
    if ref in ("vmc02", "vmc03"):     # VMC 22x22 (Ferrari & Becca 2018): J2 = 0 (--) and 0.3 (:) for J2 = 0.2; J2 = 0.3 (:) alone for J2 = 0.3
        sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis")); from fb_path import arcpos
        FB = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/ferrari_becca_2018_fig3_peaks.csv")
        for j2, ls in (((0.0, "--"), (0.3, ":")) if ref == "vmc02" else ((0.3, ":"),)):
            d = FB[(FB.J2 == j2) & (FB.kind == "magnon")].copy(); d["x"] = [arcpos(p, q) for p, q in zip(d.kx, d.ky)]
            d = d[~((d.m == 0) & (d.n == 0))].dropna(subset=["x"]).sort_values("x")
            d = pd.concat([d, pd.DataFrame({"x": [arcpos(0.0, 0.0)], "omega": [np.nan]})]).sort_values("x")   # F&B give no Γ point: break the curve there
            a.plot(d.x, d.omega, color=ps.ON_REF, lw=1.1, ls=ls, label=rf"VMC $22\times22$, $J_2={j2:g}$ [Ferrari & Becca 2018]")
    lab = {"(π/2,π/2)": r"$(\frac{\pi}{2},\frac{\pi}{2})$", "(0,π)": r"$(0,\pi)$", "X": "X", "M": "M", "Γ": "Γ"}
    ps.kpath(a, ticks, [lab.get(l, l) for l in c["labels"]]); a.grid(False); a.set_ylim(0, 3.2)
    a.get_xticklabels()[0].set_horizontalalignment("left"); a.get_xticklabels()[-1].set_horizontalalignment("right")
    return im

def fig_j1j2_6():
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.9), sharey=True, gridspec_kw=dict(wspace=0.10))
    im = j1j2_panel(ax[0], "j1j2_02_6", "vmc02"); ax[0].set_title(r"$6\times6$, $J_2=0.2$", fontsize=9)
    j1j2_panel(ax[1], "j1j2_05_6", "lanczos"); ax[1].set_title(r"$6\times6$, $J_2=0.5$", fontsize=9)
    ax[0].set_ylabel(r"$\omega\,/\,J$"); ps.panel(ax[0], "a"); ps.panel(ax[1], "b")
    for a in ax: a.legend(loc="upper right", fontsize=6.3, labelcolor=ps.INK)
    cb = fig.colorbar(im, ax=list(ax), pad=0.012, fraction=0.025); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=8)
    ps.save(fig, os.path.join(OUTF, "fig_j1j2_6x6")); plt.close(fig)

def fig_j1j2_8():
    fig, a = plt.subplots(figsize=(ps.WIDTH_1COL, 2.8))
    im = j1j2_panel(a, "j1j2_02_8", "vmc02"); a.set_title(r"$8\times8$, $J_2=0.2$", fontsize=9); a.set_ylabel(r"$\omega\,/\,J$")
    a.legend(loc="upper right", fontsize=6.0, labelcolor=ps.INK); cb = fig.colorbar(im, ax=a, pad=0.02, fraction=0.05); cb.set_label(r"$S(\mathbf{k},\omega)$", fontsize=8)
    ps.save(fig, os.path.join(OUTF, "fig_j1j2_8x8_J2_0.2")); plt.close(fig)

# ------------------------------------------------------------------ TFIM at g_c = 3.044: benchmark vs the CNN of Mendes-Santos et al. 2023
def fig_tfim():
    T = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/TFIM")
    po = pd.read_csv(f"{T}/PP-NQS-TFIM-rerun__tfim_30x30_g3.044/completed_raw_csv/tfim_30x30_g3.044_poles.csv")
    L = 30; k = lambda m: 2 * PI * m / L
    path = [(m, 0) for m in range(0, L // 2 + 1)] + [(L // 2, n) for n in range(1, L // 2 + 1)] + [(m, m) for m in range(L // 2 - 1, -1, -1)]
    c = "label,L,nch,tmax,rank,gap,gap_err,w_gap,dom,dom_err,resid,S0,S0_err,m1,m1_err".split(",")
    G = pd.concat([pd.read_csv(f"{T}/analysis/gap_scan_jk.csv", names=c), pd.read_csv(f"{T}/analysis/gap_scan_jk_L30_rerun.csv", names=c),
                   pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/analysis_2026-11-08/tfim/gap_scan_jk_L20.csv"), names=c)])
    G = G[(G.tmax == 0.5) & (G["rank"] == 1) & G.label.isin(["new_8", "new_12", "new_16", "L20_w6", "new_24_t1", "rerun_30"])].sort_values("L")
    lit = pd.read_csv(f"{T}/analysis/lit_tfim.csv"); eta = 0.0363
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 2.5)); gs = fig.add_gridspec(1, 3, wspace=0.42)   # same frame as fig_tfim_benchmark (user 2026-11-26)
    a, b, d = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    OMe = np.linspace(0, 11, 221); OM = 0.5 * (OMe[1:] + OMe[:-1]); Z = np.zeros((len(OM), len(path))); dom = []
    for i, (m, n) in enumerate(path):
        p = po[(np.abs(po.kx - k(m)) < 1e-4) & (np.abs(po.ky - k(n)) < 1e-4) & (po["rank"] == 2)]
        p = p[(p.weight > 1e-3 * p.weight.sum()) & (p.omega > -1) & (p.omega < 14)]
        for om, wt in zip(p.omega, p.weight): Z[:, i] += wt * np.exp(-0.5 * ((OM - om) / 0.15) ** 2)
        Z[:, i] /= max(Z[:, i].max(), 1e-12); dom.append(p.omega.values[np.argmax(p.weight.values)] if len(p) else np.nan)
    x = np.arange(len(path)); a.set_facecolor(ps.HEAT_BG)
    a.pcolormesh(np.r_[x - 0.5, x[-1] + 0.5], OMe, Z, cmap=ps.SEQ, shading="flat", rasterized=True)
    connect(a, x, dom, lw=0.8); a.plot(x, dom, "o", ms=2.6, color=ps.OURS, mec="white", mew=0.3, label="PP-NQS, dominant line")
    tk = [0, L // 2, L, len(path) - 1]; ps.kpath(a, tk, ["Γ", "X", "M", "Γ"]); a.grid(False); a.set_ylim(0, 11)
    a.set_ylabel(r"$\omega\,/\,J$"); a.set_title(r"$30\times30$, $g=3.044$", loc="left", fontsize=8.5); ps.panel(a, "a")
    a.legend(loc="lower center", fontsize=6.5)
    A = np.mean(G[G.L.isin([8, 12])].S0 / G[G.L.isin([8, 12])].L ** (1 - eta)); LL = np.linspace(6, 32, 50)
    b.plot(LL, A * LL ** (1 - eta), color=ps.LIT, ls="--", lw=1, label=r"$A\,L^{1-\eta}$, 3D Ising $\eta$")
    b.plot(lit.L, lit.S0, ps.MK["ref"], color=ps.REF, mfc="white", ms=5, mew=1.2, label="CNN (Mendes-Santos 2023)")
    b.errorbar(G.L, G.S0, G.S0_err, fmt="o", color=ps.OURS, ms=4.5, mec="white", mew=0.4, label="PP-NQS")
    b.set_xlabel(r"$L$"); b.set_ylabel(r"$S^{zz}(\Gamma)$"); b.legend(loc="upper left", fontsize=5.8, frameon=False)
    ps.panel(b, "b")
    d.plot(lit.L, lit.gap * lit.L, ps.MK["ref"], color=ps.REF, mfc="white", ms=5, mew=1.2, label="CNN (Mendes-Santos 2023)")
    d.errorbar(G.L, G.gap * G.L, G.gap_err * G.L, fmt="o", color=ps.OURS, ms=4.5, mec="white", mew=0.4, label=r"PP-NQS, $t\leq0.5$")
    d.set_xlabel(r"$L$"); d.set_ylabel(r"$\Delta(\Gamma)\cdot L$"); d.legend(loc="upper left", fontsize=5.8, frameon=False); d.set_ylim(3.8, 6.4)
    ps.panel(d, "c")
    ps.save(fig, os.path.join(OUTF, "fig_tfim")); plt.close(fig)

# ------------------------------------------------------------------ appendix: PSD-Prony rank 2 vs symmetric matrix pencil (and rank 3)
SR_SYS = ["j1j2_02_6", "j1j2_05_6", "j1j2_02_8", "ss_6_0.63", "ss_6_0.72", "ss_6_0.80", "ss_8_0.63", "ss_8_0.72", "ss_8_0.80"]
SR_LAB = {"j1j2_02_6": r"$J_1$–$J_2$ 0.2, 6×6", "j1j2_05_6": r"$J_1$–$J_2$ 0.5, 6×6", "j1j2_02_8": r"$J_1$–$J_2$ 0.2, 8×8",
          "ss_6_0.63": "S–S 0.63, 6×6", "ss_6_0.72": "S–S 0.72, 6×6", "ss_6_0.80": "S–S 0.80, 6×6",
          "ss_8_0.63": "S–S 0.63, 8×8", "ss_8_0.72": "S–S 0.72, 8×8", "ss_8_0.80": "S–S 0.80, 8×8"}
NOSS = os.environ.get("NOSS", "0") == "1"
NEW6 = os.environ.get("NEW6", "0") == "1"   # 2 Dec: 6x6 J2 = 0.5 from the 58 xx / 58 zz pool (superres/out/j1j2_05_6n_superres.csv) -> *_v3
SFX = "_v3" if NEW6 else ("_v2" if NOSS else "")   # user 2026-12-02: Shastry-Sutherland removed from the paper -> figures without it, saved as *_v2
def fig_psd_vs_pencil():
    rows = []
    for n in [x for x in SR_SYS if not (NOSS and x.startswith("ss"))]:
        d = pd.read_csv(os.path.join(H, "superres", "out", f"{n + ('n' if NEW6 and n == 'j1j2_05_6' else '')}_superres.csv")); d = d[np.isclose(d.eta, 0)]
        if os.environ.get("PEN6_035") == "1" and n == "j1j2_05_6":   # user 2026-12-03: 6x6 J2 = 0.5 at its production window t <= 0.35 (tJ = 1.4), as in tab:app-methods
            d = pd.read_csv(os.path.join(H, "superres", "out", "j1j2_05_6n_superres_t035.csv")); d = d[np.isclose(d.eta, 0) & np.isclose(d.tJ.astype(float), 1.4)].assign(tJ=float(WIN))
        piv = d.pivot_table(index=["m", "n", "tJ"], columns="method", values="omega").reset_index(); piv["system"] = n
        e2 = d[d.method == "psd2"].groupby(["m", "n", "tJ"]).agg(lo=("lo", "mean"), hi=("hi", "mean")).reset_index()
        piv = piv.merge(e2, on=["m", "n", "tJ"], how="left"); piv["sd2"] = (piv.hi - piv.lo) / 2
        rows.append(piv)
    R = pd.concat(rows); R = R[np.isfinite(R.psd2)]
    R["d_smp"] = R.smp - R.psd2; R["d_r3"] = R.psd3 - R.psd2; R["d_r1"] = R.psd1 - R.psd2
    T = R.groupby(["system", "tJ"]).agg(n=("psd2", "size"), med_smp=("d_smp", lambda v: np.nanmedian(np.abs(v))),
                                       med_r3=("d_r3", lambda v: np.nanmedian(np.abs(v))), med_r1=("d_r1", "median"),
                                       within=("d_smp", lambda v: 0)).reset_index()
    T["within"] = [float(np.mean(np.abs(g.d_smp.values) <= np.maximum(g.sd2.values, 1e-9))) for _, g in R.groupby(["system", "tJ"])]
    T.to_csv(ps.outpath("table_psd_vs_pencil" + SFX) + ".csv", index=False); print(T.round(3).to_string(index=False))
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.9), gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.3))
    q = R[R.tJ.astype(str) == WIN]
    for fam, col, mk in ((("j1j2", ps.OURS, "o"),) if NOSS else (("j1j2", ps.OURS, "o"), ("ss", ps.ALT, "^"))):
        g = q[q.system.str.startswith(fam)]
        a.errorbar(g.psd2, g.smp, xerr=g.sd2, fmt=mk, color=col, ms=4, mec="white", mew=0.4, elinewidth=0.7, alpha=0.9,
                   label=r"$J_1$–$J_2$" if fam == "j1j2" else "Shastry–Sutherland")
    lim = [0, 3.2]; a.plot(lim, lim, color=ps.LIT, lw=0.9, ls="--", label=r"$y=x$"); a.set_xlim(lim); a.set_ylim(lim)
    a.set_xlabel(r"PSD-Prony rank 2, $\omega\,/\,J$"); a.set_ylabel(r"symmetric matrix pencil, $\omega\,/\,J$"); a.legend(loc="upper left", fontsize=6.6)
    a.set_title(rf"lowest line, every resolved $\mathbf{{k}}$, $t\leq{pb.TCODE[WIN]}$", loc="left", fontsize=8.5); ps.panel(a, "a")
    bins = np.linspace(-1.0, 1.0, 41)
    b.hist(q.d_smp.dropna(), bins=bins, color=ps.OURS, alpha=0.75, label="pencil − rank 2")
    b.hist(q.d_r3.dropna(), bins=bins, histtype="step", color=ps.INK, lw=1.2, label="rank 3 − rank 2")
    b.hist(q.d_r1.dropna(), bins=bins, histtype="step", color=ps.ALT, lw=1.2, ls="--", label="rank 1 − rank 2")
    b.axvline(0, color=ps.LIT, lw=0.8); b.set_xlabel(r"difference of the lowest line, $J$"); b.set_ylabel("momenta"); b.legend(loc="upper left", fontsize=6.6)
    b.set_title("method sensitivity", loc="left", fontsize=8.5); ps.panel(b, "b")
    ps.save(fig, os.path.join(OUTF, "fig_psd_vs_pencil" + SFX)); plt.close(fig)

# ------------------------------------------------------------------ appendix: window sensitivity and the operator norm
def fig_window_norm():
    WN = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261114/wnorm")
    import glob
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 2.55)); gsw = fig.add_gridspec(1, 3, wspace=0.42)   # one row (user 2026-11-26)
    ax = [fig.add_subplot(gsw[0, i]) for i in range(3)]
    a = ax[0]   # production operators only (tab:norm), one colour per model (user 2026-11-26)
    PROD = {"xtx_square_8x8_cut1e-6_w8_a8": "square", "xtx_bilayer_8x8_Jp1_cut1e-6_w8_a8": "bilayer",
            "xtx_6x6_J20.2_cut1e-6_w8_a8": "j1j2", "xtx_8x8_J20.2_cut1e-6_w8_a8": "j1j2", "xtx_6x6_J20.5_cut1e-6_w10_a8": "j1j2",
            "xtx_ss_8x8_jp0.63_cut1e-6_w8_a4": "ss", "xtx_ss_8x8_jp0.72_cut1e-6_w8_a4": "ss", "xtx_ss_8x8_jp0.80_cut1e-6_w8_a4": "ss"}
    if NOSS: PROD = {k: v for k, v in PROD.items() if v != "ss"}
    NAME = {"square": "2D Heisenberg", "bilayer": "Heisenberg bilayer", "j1j2": r"$J_1$–$J_2$", "ss": "Shastry–Sutherland"}
    seen = set()
    for f in sorted(glob.glob(os.path.join(WN, "*.csv"))):
        if "wnorm_all" in f: continue
        d = pd.read_csv(f); nc = [c for c in d.columns if c.startswith("norm")][0]
        for lab, g in d.groupby("label"):
            fam = PROD.get(lab)
            if fam is None or (lab == "xtx_6x6_J20.5_cut1e-6_w10_a8" and "c8l4_pp_" not in f): continue
            g = g.sort_values("t"); a.plot(g.t, 100 * g[nc], "-", color=ps.MODEL[fam], lw=1.1, alpha=0.9, label=None if fam in seen else NAME[fam]); seen.add(fam)
    # tabulated operators (tab:norm and the text): 10x10 square (2e-6 + w8) to t = 0.40, 10x10 J1-J2 J2 = 0.5 (2e-6 + w10) to 0.40, 8x8 J2 = 0.3 to 0.30
    TAB = (("square", (0, 0.25, 0.30, 0.35, 0.40), (1, 0.9995, 0.9970, 0.9884, 0.9681), r"2D Heisenberg $10\times10$"),
           ("j1j2", (0, 0.20, 0.25, 0.30, 0.35, 0.40), (1, 0.999695, 0.9983, 0.9944, 0.9850, 0.9651), r"$J_1$–$J_2$: $10\times10$, $8\times8$"),
           ("j1j2", (0, 0.25, 0.30, 0.35, 0.40), (1, 0.9995, 0.9969, 0.9875, 0.9643), None))   # 8x8 J2 = 0.3 to t = 0.40 (production from 27 Nov)
    for fam, tt, nn, txt in TAB:
        a.plot(tt, 100 * np.array(nn), "-", color=ps.MODEL[fam], lw=1.1, alpha=0.9, marker=ps.MODEL_MK[fam], ms=3.2, mec="white", mew=0.4)
        # 27 Nov: no in-panel labels (three operators end near 96.5 %); the caption names the curves with markers
    RULE = 95 if os.environ.get("N95") == "1" else 98   # user 2026-12-02: norm rule 95 %, windows 0.30-0.40
    a.axhline(RULE, color=ps.REF, ls="--", lw=1, label=f"{RULE} % rule"); a.set_ylim(RULE - 0.4 if RULE == 95 else 96.2, 100.15); a.set_xlim(0, 0.41)
    h_, l_ = a.get_legend_handles_labels(); LO = ["2D Heisenberg", "Heisenberg bilayer", r"$J_1$–$J_2$", "Shastry–Sutherland", f"{RULE} % rule"]   # user 2026-12-02: model order
    o_ = sorted(range(len(l_)), key=lambda i: LO.index(l_[i]) if l_[i] in LO else len(LO))
    a.set_xlabel(r"$t$"); a.set_ylabel(r"retained norm $\sum_P|c_P|^2$ (%)", fontsize=8); a.legend([h_[i] for i in o_], [l_[i] for i in o_], loc=("lower left" if RULE == 98 else (0.02, 0.12)), fontsize=5.4, frameon=False)
    a.set_title("production operators", loc="left", fontsize=7.5); ps.panel(a, "a")
    W8 = pd.read_csv(os.path.join(H, "square", "sq8win", "sq8_windows.csv"))
    b = ax[1]
    KS = (((4, 0), "X", ps.OURS, "o"), ((2, 2), r"$(\frac{\pi}{2},\frac{\pi}{2})$", "#a99ff0", "^"), ((4, 3), r"$(\pi,\frac{3\pi}{4})$", "#35279a", "s"))   # square: violet shades
    for (mn, lab, col, mk) in KS:
        for meth, ls, mfc, off in (("psd2", "-", None, 0.0), ("psd3", ":", "white", -0.006), ("smp", "--", "white", 0.006)):
            q = W8[(W8.method == meth) & (W8.m == mn[0]) & (W8.n == mn[1])].sort_values("tmax")
            b.errorbar(q.tmax + off, q.omega, q.sd if meth == "psd2" else None, fmt=mk + ls, color=col, ms=4 if meth == "psd2" else 3.5,
                       mfc=mfc or col, mec=col if mfc else "white", mew=0.8 if mfc else 0.4, lw=1.1 if meth == "psd2" else 0.8,
                       label=lab if meth == "psd2" else None)
    from matplotlib.lines import Line2D
    h_, l_ = b.get_legend_handles_labels()
    h_ += [Line2D([], [], color=ps.INK2, ls="-", label="rank 2"), Line2D([], [], color=ps.INK2, ls=":", marker="o", mfc="white", label="rank 3"),
           Line2D([], [], color=ps.INK2, ls="--", marker="o", mfc="white", label="pencil")]
    b.legend(handles=h_, loc="center right", fontsize=5.4, ncol=2, frameon=False, columnspacing=0.8, handlelength=1.6)
    b.set_xlabel(r"fit window $t_{\max}$"); b.set_ylabel(r"lowest line, $\omega\,/\,J$"); b.set_xticks([0.25, 0.30, 0.35, 0.40]); b.set_ylim(1.1, 2.75)
    b.set_title(r"2D Heisenberg $8\times8$", loc="left", fontsize=7.5); ps.panel(b, "b")
    # (c) the window alone: exact evolution of the exact 4x4 ground state (no truncation, no sampling; superres/exact4_window.py,
    # exact4_window_analyse.py), rank-2 lowest line on t <= t_max, every momentum of the irreducible wedge, J2 = 0, 0.2, 0.5
    c = ax[2]; X4 = pd.read_csv(os.path.join(H, "superres", "exact4", "win_rank_lines.csv")); X4 = X4[X4["rank"] == 2]
    om = lambda tm: X4[np.isclose(X4["T"], tm)].set_index(["J2", "kx", "ky"]).omega
    MOD = ((0.0, r"$J_2/J_1=0$", ps.MODEL["square"], "o"), (0.2, r"$J_2/J_1=0.2$", ps.J1J2_SHADE["0.2"], "^"), (0.5, r"$J_2/J_1=0.5$", ps.J1J2_SHADE["0.5"], "v"))
    labs = []
    for k_, tm in enumerate((0.25, 0.30, 0.35, 0.40)):   # successive windows: omega(t_max) - omega(t_max - 0.05)
        d_ = (om(tm) - om(round(tm - 0.05, 2))).dropna(); labs.append(rf"${tm - 0.05:.2f}\to{tm:.2f}$")
        bp = c.boxplot([d_.values], positions=[k_ + 1], vert=False, widths=0.5, patch_artist=True, showfliers=False, whis=(0, 100),
                       medianprops=dict(color=ps.INK))
        for patch in bp["boxes"]: patch.set(facecolor="#f2f1ee", edgecolor=ps.INK2)
        for m_, (j2, lab, col, mk) in enumerate(MOD):
            v = d_.xs(j2, level="J2").values
            c.plot(v, np.full(len(v), k_ + 1) + (m_ - 1) * 0.13, mk, ms=3.2, color=col, alpha=0.85, label=lab if k_ == 0 else None)
    c.set_yticks([1, 2, 3, 4]); c.set_yticklabels(labs, fontsize=6.4); c.axvline(0, color=ps.LIT, lw=0.8); c.set_xlim(-0.0068, 0.0012); c.set_xticks([-0.006, -0.003, 0.0]); c.set_xticklabels(["$-0.006$", "$-0.003$", "0"])
    c.legend(loc="lower left", fontsize=5.4, ncol=1, frameon=False)
    c.set_xlabel(r"$\omega(t_{\max})-\omega(t_{\max}-0.05)$ ($J$)")
    c.set_title(r"$4\times4$, exact dynamics: window change", loc="left", fontsize=7.5); ps.panel(c, "c")
    ps.save(fig, os.path.join(OUTF, "fig_window_norm" + ("_v2" if NOSS else ""))); plt.close(fig)

# ------------------------------------------------------------------ heatmaps: square 8×8 and 10×10, bilayer 8×8×2
def heat_poles(ax, P, L, nodes, wmax, kfilter=None):
    """S(k, ω) along `nodes` from pooled rank-2 poles P (columns kx, ky, real, omega, weight); Gaussian σ = 0.1 J, log scale."""
    P = P[(P.real == 0) & (P.weight > 0)]; pts, xs, ticks = pb.path_points(L, nodes)
    OMe = np.linspace(0, wmax, 241); OM = 0.5 * (OMe[1:] + OMe[:-1]); Z = np.zeros((len(OM), len(pts))); low = np.full(len(pts), np.nan); cols = [None] * len(pts)
    for i, (m, n) in enumerate(pts):
        if (m % L, n % L) == (0, 0):   # not in the full heat map; stashed for the line-only map (user 2026-12-01: Gamma of k_z = pi has a real line)
            if LOWEST_ONLY:
                g0 = P[np.isclose(P.kx % (2 * PI), 0, atol=1e-4) & np.isclose(P.ky % (2 * PI), 0, atol=1e-4)]; cols[i] = g0.drop_duplicates(["omega", "weight"]) if len(g0) else None
            continue
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = P[np.isclose(P.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P.ky % (2 * PI), ky, atol=1e-4)]
        if g.empty: g = P[[key(a, b) == key(kx, ky) for a, b in zip(P.kx, P.ky)]]
        g = g.drop_duplicates(["omega", "weight"]); cols[i] = g
        for o, w in zip(g.omega, g.weight): Z[:, i] += w * np.exp(-0.5 * ((OM - o) / 0.1) ** 2) / (0.1 * np.sqrt(2 * PI))
        low[i] = pb.lowest(g) if len(g) else np.nan
    e = np.r_[xs[0], 0.5 * (xs[1:] + xs[:-1]), xs[-1]]; vmax = Z.max(); ax.set_facecolor(ps.HEAT_BG)
    if LOWEST_ONLY: STASH[id(ax)] = dict(ax=ax, e=e, OMe=OMe, xs=np.asarray(xs, float), cols=cols, sig=0.1)
    im = ax.pcolormesh(e, OMe, np.maximum(Z, vmax * 1e-3), cmap=ps.SEQ, norm=LogNorm(vmin=vmax * 1e-3, vmax=vmax), shading="flat", rasterized=True)
    return im, xs, ticks, low

def fig_square_heatmaps():
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.8), sharey=True, gridspec_kw=dict(wspace=0.08))
    P8 = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/poles/nqs_tJ1.2_boot_r2.csv"))
    P10 = pd.read_csv(os.path.join(pb.OUT, "poles", "sq10_tJ1.2_boot_r2.csv"))
    for a, P, L, lab, lt in ((ax[0], P8, 8, r"$8\times8$, PP-NQS", "a"), (ax[1], P10, 10, r"$10\times10$, PP-NQS", "b")):
        im, xs, ticks, low = heat_poles(a, P, L, pb.GXM, 3.2)
        isg = np.array([(m % L, n % L) == (0, 0) for m, n in pb.path_points(L, pb.GXM)[0]])
        connect(a, xs, np.where(isg, 0.0, low))
        a.plot(xs[~isg], low[~isg], "o", ms=4, color=ps.ON_OURS, mec="white", mew=0.5, label="PP-NQS, lowest line (rank 2)", zorder=3)
        a.plot(xs[isg], np.zeros(isg.sum()), "o", ms=4.5, mfc="white", mec=ps.ON_OURS, zorder=4, clip_on=False)
        a.axhline(2.385, color=ps.ON_REF, ls="--", lw=0.9, label=r"series, $L=\infty$: $\omega(\pi/2,\pi/2)$")
        a.axhline(2.18, color=ps.ON_REF, ls=":", lw=1.1, label=r"series, $L=\infty$: $\omega(\pi,0)$")
        ps.kpath(a, ticks, pb.GXML); a.grid(False); a.set_ylim(0, 3.2); a.set_title(lab, loc="left", fontsize=8.5); ps.panel(a, lt)
    ax[0].set_ylabel(r"$\omega\,/\,J$"); h_, l_ = ax[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", bbox_to_anchor=(0.45, 0.98), ncol=3, fontsize=6.8, labelcolor=ps.INK)
    cb = fig.colorbar(im, ax=list(ax), pad=0.012, fraction=0.025); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=8)
    ps.save(fig, os.path.join(OUTF, "fig_square_heatmaps")); plt.close(fig)

def fig_bilayer_heatmaps(L=8):
    D = os.path.join(H, "..", "bilayer_analysis", f"c8l4_{L}x{L}", BIL_POLES)
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.8), sharey=True, gridspec_kw=dict(wspace=0.08))
    for a, ch, lab, lt in ((ax[0], "Cplus", r"$k_z=0$", "a"), (ax[1], "Cminus", r"$k_z=\pi$", "b")):
        P = pd.read_csv(os.path.join(D, f"bilayer_{L}_{ch}_boot_r2.csv"))
        im, xs, ticks, low = heat_poles(a, P, L, pb.GXM, 3.6)
        isg = np.array([(m % L, n % L) == (0, 0) for m, n in pb.path_points(L, pb.GXM)[0]])
        sel = ~isg if ch == "Cplus" else np.ones(len(xs), bool)
        if ch == "Cminus":                                    # Γ of the k_z = π channel is a real momentum (0,0,π)
            g = P[(P.real == 0) & np.isclose(P.kx, 0, atol=1e-4) & np.isclose(P.ky, 0, atol=1e-4)]; low[isg] = pb.lowest(g)
        connect(a, xs, np.where(isg & (ch == "Cplus"), 0.0, low))
        a.plot(xs[sel], low[sel], "o", ms=4, color=ps.ON_OURS, mec="white", mew=0.5, label="PP-NQS, lowest line", zorder=3)
        if ch == "Cplus": a.plot(xs[isg], np.zeros(isg.sum()), "o", ms=4.5, mfc="white", mec=ps.ON_OURS, zorder=4, clip_on=False)
        ps.kpath(a, ticks, pb.GXML); a.grid(False); a.set_ylim(0, 3.6); a.set_title(rf"bilayer ${L}\times{L}\times2$, {lab}", loc="left", fontsize=8.5); ps.panel(a, lt)
    ax[0].set_ylabel(r"$\omega\,/\,J$"); ax[0].legend(loc="lower center", fontsize=6.5, labelcolor=ps.INK)
    cb = fig.colorbar(im, ax=list(ax), pad=0.012, fraction=0.025); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=8)
    ps.save(fig, os.path.join(OUTF, f"fig_bilayer_{L}x{L}_heatmaps")); plt.close(fig)

FIGS = {"square": fig_square, "ss": fig_ss, "ssfss": fig_ssfss, "j1j2_6": fig_j1j2_6, "j1j2_8": fig_j1j2_8,
        "bilayer": fig_bilayer, "extraction": fig_extraction, "tfim": fig_tfim, "psd_pencil": fig_psd_vs_pencil, "bilayer_sk": fig_bilayer_sk, "window_norm": fig_window_norm, "square_heat": fig_square_heatmaps, "bilayer_heat": fig_bilayer_heatmaps}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(FIGS):
        FIGS[n](); print("wrote", n)
