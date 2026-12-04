#!/usr/bin/env python3
"""paper_figures_main.py -- composite main-text figures (claim-driven layout), same style and data as paper_figures.py; no refitting.
    python3 paper_figures_main.py [overview]
overview: Fig. 1, S(k, omega) of six models from one protocol (rank-2 PSD-Prony, lowest line), each against its named reference.
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps, protocol_bands as pb, paper_figures as pf
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from matplotlib.colors import LogNorm
PI = np.pi; WIN = pf.WIN; ps.apply()
OUT = os.path.join(ps.FIGROOT, "main")

HEAD = {}
SUB = {}
REFLEG = {}   # per-panel reference handles, drawn under each panel (references differ between panels)
def ref_leg(a, *items):   # items: (linestyle or None, marker or None, label)
    REFLEG[id(a)] = [Line2D([], [], color=ps.ON_REF, lw=1.1 if ls else 0, ls=ls or "none", marker=mk or "None", ms=4, mfc="white", mew=1.1, label=lb) for ls, mk, lb in items]
def tag(a, text, sub=None, right=False):                                              # system (heading); sub = size / k_z, drawn inside the panel
    HEAD.setdefault(id(a), [None, None])[0] = text
    if sub: SUB[id(a)] = (sub, right)
def ref_note(a, text, loc=None): HEAD.setdefault(id(a), [None, None])[1] = text.replace("\n", " ")   # reference (line 2)
def heading(a, letter, below=False):
    sysname, ref = HEAD.get(id(a), ["", ""])
    if below:   # subfigure-style label centred under the k-axis
        a.text(0.5, -0.12, rf"$\bf{{({letter})}}$ " + (sysname or ""), transform=a.transAxes, ha="center", va="top", fontsize=7.3, color=ps.INK)
    else: a.text(0.0, 1.03, rf"$\bf{{({letter})}}$ " + (sysname or ""), transform=a.transAxes, ha="left", va="bottom", fontsize=7.3, color=ps.INK)
    if id(a) in SUB:
        sub, right = SUB[id(a)]
        a.text(0.95 if right else 0.05, 0.965, sub, transform=a.transAxes, ha="right" if right else "left", va="top", fontsize=6.6, color=ps.INK, zorder=9,
               bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


def ours(a, xs, low, isg, gamma_zero=True):
    y = np.where(isg, 0.0, low) if gamma_zero else low
    pf.connect(a, xs, y)
    a.plot(xs[~isg], low[~isg], ps.MK["ours"], ms=3.6, color=ps.ON_OURS, mec="white", mew=0.4, zorder=4)
    if gamma_zero: a.plot(xs[isg], np.zeros(isg.sum()), ps.MK["ours"], ms=3.8, mfc="white", mec=ps.ON_OURS, zorder=5, clip_on=False)

def seg_map(ticks):
    """Lohöfer index i in [0, 30] (Γ-X 0-10, X-M 10-20, M-Γ 20-30) -> path coordinate of pb.path_points"""
    t = np.asarray(ticks, float); return lambda i: np.interp(i, [0, 10, 20, 30], t)

def p_tfim(a):
    T = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/TFIM")
    po = pd.read_csv(f"{T}/PP-NQS-TFIM-rerun__tfim_30x30_g3.044/completed_raw_csv/tfim_30x30_g3.044_poles.csv"); po = po[po["rank"] == 2]
    L = 30; k = lambda m: 2 * PI * m / L
    path = [(m, 0) for m in range(0, L // 2 + 1)] + [(L // 2, n) for n in range(1, L // 2 + 1)] + [(m, m) for m in range(L // 2 - 1, -1, -1)]
    OMe = np.linspace(0, 11, 221); OM = 0.5 * (OMe[1:] + OMe[:-1]); Z = np.zeros((len(OM), len(path))); dom = []; tcols = []
    for i, (m, n) in enumerate(path):
        p = po[(np.abs(po.kx - k(m)) < 1e-4) & (np.abs(po.ky - k(n)) < 1e-4)]
        p = p[(p.weight > 1e-3 * p.weight.sum()) & (p.omega > -1) & (p.omega < 14)]
        for om, wt in zip(p.omega, p.weight): Z[:, i] += wt * np.exp(-0.5 * ((OM - om) / 0.15) ** 2)
        Z[:, i] /= max(Z[:, i].max(), 1e-12); dom.append(p.omega.values[np.argmax(p.weight.values)] if len(p) else np.nan); tcols.append(p)
    x = np.arange(len(path)); a.set_facecolor(ps.HEAT_BG)
    if pf.LOWEST_ONLY: pf.STASH[id(a)] = dict(ax=a, e=np.r_[x - 0.5, x[-1] + 0.5], OMe=OMe, xs=x.astype(float), cols=tcols, sig=0.15, dots=(x.astype(float), np.array(dom)))
    a.pcolormesh(np.r_[x - 0.5, x[-1] + 0.5], OMe, Z, cmap=ps.SEQ, shading="flat", rasterized=True)
    pf.connect(a, x, dom, lw=0.8); a.plot(x[::2], np.array(dom)[::2], ps.MK["ours"], ms=2.6, color=ps.ON_OURS, mec="white", mew=0.3, zorder=4)
    ps.kpath(a, [0, L // 2, L, len(path) - 1], ["Γ", "X", "M", "Γ"]); a.set_ylim(0, 11)
    tag(a, "TFIM", r"$30\times30$"); ref_note(a, "vs CNN: Fig. 3")

def p_square(a):
    """square Heisenberg 10x10 (2026-11-20, replaces 8x8): C4v RBM alpha 8, 2e-6 + w8, 106k samples, rank-2 PSD-Prony on t <= 0.35
    (out/poles/sq10k_t0.35_boot_r2.csv from square/sq10/square10_100k.py); no PP-QMC on this cluster"""
    L = 10; P10 = pd.read_csv(os.path.join(pb.OUT, "poles", "sq10k_t0.35_boot_r2.csv"))
    im, xs, ticks, low = pf.heat_poles(a, P10, L, pb.GXM, 3.2)
    isg = np.array([(m % L, n % L) == (0, 0) for m, n in pb.path_points(L, pb.GXM)[0]])
    ours(a, xs, low, isg); ps.kpath(a, ticks, pb.GXML); a.set_ylim(0, 3.2)
    # task-bootstrap error bars of the lowest line (user 2026-11-25: caption says "with bootstrap errors"); star representative may be (ky, kx)
    err = np.full(len(xs), np.nan)
    for i_, (m, n) in enumerate(pb.path_points(L, pb.GXM)[0]):
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = P10[(P10.real > 0) & ((np.isclose(P10.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P10.ky % (2 * PI), ky, atol=1e-4)) |
                                  (np.isclose(P10.kx % (2 * PI), ky, atol=1e-4) & np.isclose(P10.ky % (2 * PI), kx, atol=1e-4)))]
        if len(g): err[i_] = np.nanstd([pb.lowest(h) for _, h in g.groupby("real")])
    ok = np.isfinite(low) & np.isfinite(err) & ~isg & BAND_ERR
    a.errorbar(xs[ok], low[ok], err[ok], fmt="none", ecolor=ps.ON_OURS, elinewidth=0.8, capsize=0, zorder=3)
    # QMC + SAC magnon pole, L = 48 (Shao et al. 2017, Fig. 5; digitized from the vector figure, 0.05 J grid); no points at M and Γ
    SH = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/1_square_heisenberg/digitized/shao_2017_fig5_L48.csv")
    for lo, hi, t0, t1 in ((60, 84, ticks[0], ticks[1]), (12, 36, ticks[1], ticks[2]), (36, 60, ticks[2], ticks[3])):
        q = SH[(SH.i >= lo) & (SH.i <= hi)].sort_values("i")
        a.plot(t0 + (q.i - lo) / (hi - lo) * (t1 - t0), q.omega, "-", color=ps.ON_REF, lw=0.9, zorder=3)
    # same-size reference: QMC + SAC magnon energy at (pi, 0) for L = 10 (Shao et al. 2017, Fig. 7a; marker centre from the vector figure)
    S7 = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/1_square_heisenberg/digitized/shao_2017_fig7a_pi0.csv")
    a.plot([ticks[1]], S7[S7.L == L].omega_pi0.values, ps.MK["ref"], ms=5.0, mfc="white", mec=ps.ON_REF, mew=1.2, zorder=6)
    tag(a, "2D Heisenberg", r"$10\times10$", right=True); ref_note(a, "")
    ref_leg(a, ("-", None, r"QMC + SAC, $48\times48$"), (None, ps.MK["ref"], r"QMC + SAC, $10\times10$"))
    return im

BIL_SRC = {   # bilayer poles per size (rank-2 PSD-Prony, task bootstrap)
    6: lambda ch: os.path.join(H, "..", "bilayer_analysis", "c8l4_6x6", "poles_t030", f"bilayer_6_{ch}_boot_r2.csv"),      # (2xx+zz)/3, t <= 0.30
    8: lambda ch: os.path.join(H, "..", "bilayer_analysis", "c8l4_8x8", pf.BIL_POLES, f"bilayer_8_{ch}_boot_r2.csv"),      # (2xx+zz)/3, t <= 0.35
    10: lambda ch: os.path.join(pb.OUT, "poles", f"{os.environ.get('BIL10TAG', 'bil10iso035')}_{ch}_t{os.environ.get('BIL10WIN', '0.35')}_boot_r2.csv")}   # user 2026-11-29: bilayer 2x10x10 production window t <= 0.35   # BIL10TAG=bil10iso035: t <= 0.35 pool (29 Nov)   # BIL10WIN = 0.25 / 0.30 (comparison 2026-11-24)                                      # (2xx+zz)/3, t <= 0.30 (19 xx + 27 zz, 22 Nov); -> t <= 0.35 when xx reaches it
DOM10 = []   # 10x10 J1-J2 momenta drawn at the dominant pole (> 0.05 J); fig_bands_j1j2 sets Gamma-X'
BAND_ERR = True   # error bars on the band panels; fig_signfree switches them off (user 2026-11-25: QMC references carry none)
BOOTMED_10 = {"Cminus": [], "Cplus": []}   # 2x10x10: no bootstrap-median points (user 2026-11-25: show (pi/5,0,0) and (3pi/5,0,0) as fitted, like every other momentum)
BIL_MAIN_L = int(os.environ.get("BIL_MAIN_L", "10"))  # user 2026-11-23: main figure shows 2x10x10 (t <= 0.30); re-pool when tasks 17-48 are in

def p_bilayer(a, ch, L=None, title=None):
    L = L or BIL_MAIN_L
    P = pd.read_csv(BIL_SRC[L](ch))
    im, xs, ticks, low = pf.heat_poles(a, P, L, pb.GXM, 3.6)
    isg = np.array([(m % L, n % L) == (0, 0) for m, n in pb.path_points(L, pb.GXM)[0]])
    if ch == "Cminus":
        g = P[(P.real == 0) & np.isclose(P.kx, 0, atol=1e-4) & np.isclose(P.ky, 0, atol=1e-4)]; low[isg] = pb.lowest(g)
    Q = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv") \
        if os.path.isfile("/Users/arnab/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv") \
        else pd.read_csv(os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, 0.0 if ch == "Cplus" else PI)].sort_values("i"); f = seg_map(ticks)
    a.plot(f(q.i.values), q.value, "-", color=ps.ON_REF, lw=0.9, zorder=3)
    soft = np.zeros(len(xs), bool)          # gapless/soft mode: >= 20 % of the weight at -0.5 < w <= 0.05 J -> open circle at 0 (as fullbz.py)
    for i_, (m, n) in enumerate(pb.path_points(L, pb.GXM)[0]):
        if ch == "Cplus" or (m % L, n % L) != (L // 2, L // 2): continue   # only the gapless point of k_z = pi, M = (pi, pi, pi); Gamma at k_z = 0 is handled by isg
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g0 = P[(P.real == 0) & (P.weight > 0) & np.isclose(P.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P.ky % (2 * PI), ky, atol=1e-4)]
        if len(g0): soft[i_] = ((g0.omega > -0.5) & (g0.omega <= 0.05) & (g0.weight / g0.weight.sum() >= 0.2)).any()
    zero = (isg if ch == "Cplus" else np.zeros(len(xs), bool)) | soft
    low = np.where(soft, 0.0, low)
    # 2x10x10: momenta where the fit to the current (incomplete) pool lands on an unstable pole are drawn at the task-bootstrap MEDIAN of the lowest
    # line with its 16-84 % interval (user 2026-11-24): (0,0,pi) [k_z = pi] and (pi/5,0,0) [k_z = 0]
    bm = np.zeros(len(xs), bool); lo_ = np.full(len(xs), np.nan); hi_ = np.full(len(xs), np.nan)
    if L == 10:
        for i_, (m, n) in enumerate(pb.path_points(L, pb.GXM)[0]):
            if (m % L, n % L) not in (BOOTMED_10[ch]): continue
            kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
            g = P[(P.real > 0) & ((np.isclose(P.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P.ky % (2 * PI), ky, atol=1e-4)) |
                                  (np.isclose(P.kx % (2 * PI), ky, atol=1e-4) & np.isclose(P.ky % (2 * PI), kx, atol=1e-4)))]   # star representative may be (ky, kx)
            if os.environ.get("BOOTMED_METHOD", "psd2") == "smp":   # symmetric matrix pencil on the same replicas and window
                sys.path.insert(0, "/Users/arnab/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis"); from j1j2_05_methods import smp as smp_
                Sg = pd.read_csv(os.path.join(pb.OUT, f"bil10iso_{ch}_signals.csv")); Sg["t"] = Sg.t.round(4)
                Sg = Sg[((np.isclose(Sg.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Sg.ky % (2 * PI), ky, atol=1e-4)) |
                         (np.isclose(Sg.kx % (2 * PI), ky, atol=1e-4) & np.isclose(Sg.ky % (2 * PI), kx, atol=1e-4))) & (Sg.t <= float(os.environ.get("BIL10WIN", "0.30")) + 1e-9)]
                pv = Sg.pivot(index="real", columns="t", values="Re") + 1j * Sg.pivot(index="real", columns="t", values="Im")
                def lw_(om, w):
                    f = w / max(w.sum(), 1e-300); c = [o for o, ff in sorted(zip(om, f)) if ff >= pb.WMIN and o > 0.05]; return c[0] if c else np.nan
                b_ = np.array([lw_(*smp_(pv.loc[r].values)) for r in pv.index if r > 0], float)
            else:   # rank-2 fit, bootstrap over tasks, on the BOOTMED_WIN window (default t <= 0.25; user 2026-11-24: revisit 0.30 when all tasks are in)
                Pb = pd.read_csv(os.path.join(pb.OUT, "poles", f"bil10iso_{ch}_t{os.environ.get('BOOTMED_WIN', '0.30')}_boot_r2.csv"))
                g = Pb[(Pb.real > 0) & ((np.isclose(Pb.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Pb.ky % (2 * PI), ky, atol=1e-4)) |
                                        (np.isclose(Pb.kx % (2 * PI), ky, atol=1e-4) & np.isclose(Pb.ky % (2 * PI), kx, atol=1e-4)))]
                b_ = np.array([pb.lowest(h) for _, h in g.groupby("real")], float)
            b_ = b_[np.isfinite(b_)]
            if len(b_): bm[i_] = True; lo_[i_], low[i_], hi_[i_] = np.percentile(b_, [16, 50, 84])
        # M = (pi,pi,pi), k_z = pi (user 2026-11-25): draw the fitted near-zero line at its value (0.049 J at t <= 0.30) with the
        # 16-84 % bootstrap range, not as an open circle at 0 (lowest_soft: no 0.05 J floor)
        if ch == "Cminus":
            for i_, (m, n) in enumerate(pb.path_points(L, pb.GXM)[0]):
                if (m % L, n % L) != (L // 2, L // 2): continue
                g = P[np.isclose(P.kx % (2 * PI), PI, atol=1e-4) & np.isclose(P.ky % (2 * PI), PI, atol=1e-4)]
                b_ = np.array([pb.lowest_soft(h) for _, h in g[g.real > 0].groupby("real")], float); b_ = b_[np.isfinite(b_)]
                v_ = pb.lowest_soft(g[g.real == 0])
                if len(b_) and np.isfinite(v_):
                    soft[i_] = zero[i_] = False; bm[i_] = True; low[i_] = v_; lo_[i_], hi_[i_] = np.percentile(b_, [16, 84])
    ours(a, xs, low, zero, gamma_zero=True)
    if L == 10 and os.path.isfile(os.path.join(pb.OUT, f"bil10iso_{ch}_signals.csv")):   # Lex 2026-11-29: weak momenta open grey, as in the J1-J2 figure
        Sg = pd.read_csv(os.path.join(pb.OUT, f"bil10iso_{ch}_signals.csv")); Sg = Sg[(Sg.real == 0) & np.isclose(Sg.t, 0)]
        def S_(kx, ky):
            q = Sg[(np.isclose(Sg.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Sg.ky % (2 * PI), ky, atol=1e-4)) | (np.isclose(Sg.kx % (2 * PI), ky, atol=1e-4) & np.isclose(Sg.ky % (2 * PI), kx, atol=1e-4))]
            return q.Re.iloc[0] if len(q) else np.inf   # same normalization as S(k) quoted in the text (e.g. 0.28 at (pi/5,0,0))
        wk = np.array([S_((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) < 0.5 for m, n in pb.path_points(L, pb.GXM)[0]]) & np.isfinite(low) & ~zero & ~isg
        if wk.any() and WEAK_GREY: a.plot(xs[wk], low[wk], ps.MK["ours"], ms=3.8, mfc="white", mec="0.45", mew=0.9, zorder=6); WEAK_AXES.add(id(a))
    # task-bootstrap error bars of the lowest line (spread over replicas)
    err = np.full(len(xs), np.nan)
    for i_, (m, n) in enumerate(pb.path_points(L, pb.GXM)[0]):
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = P[(P.real > 0) & ((np.isclose(P.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P.ky % (2 * PI), ky, atol=1e-4)) |
                              (np.isclose(P.kx % (2 * PI), ky, atol=1e-4) & np.isclose(P.ky % (2 * PI), kx, atol=1e-4)))]   # star representative may be (ky, kx)
        if len(g): err[i_] = np.nanstd([pb.lowest(h) for _, h in g.groupby("real")])
    ok = np.isfinite(low) & np.isfinite(err) & ~zero & ~bm & BAND_ERR
    a.errorbar(xs[ok], low[ok], err[ok], fmt="none", ecolor=ps.ON_OURS, elinewidth=0.8, capsize=0, zorder=3)
    if bm.any():
        import matplotlib.patheffects as pe_
        eb = a.errorbar(xs[bm], low[bm], [low[bm] - lo_[bm], hi_[bm] - low[bm]] if BAND_ERR else None, fmt="none", ecolor=ps.ON_OURS, elinewidth=1.0, capsize=2.0, zorder=6, clip_on=False)
        for art in eb.lines[1] + eb.lines[2]: art.set_path_effects([pe_.Stroke(linewidth=2.6, foreground="white"), pe_.Normal()])   # visible on the dark heat map
        a.plot(xs[bm], low[bm], ps.MK["ours"], ms=3.8, color=ps.ON_OURS, mec="white", mew=0.5, zorder=7, clip_on=False)
    ps.kpath(a, ticks, pb.GXML); a.set_ylim(0, 3.6)
    tag(a, title or "Heisenberg bilayer", None if title else rf"$2\times{L}\times{L}$, " + (r"$k_z=0$" if ch == "Cplus" else r"$k_z=\pi$"))
    ref_note(a, "— QMC [Lohöfer et al. 2015]")
    ref_leg(a, ("-", None, r"QMC + SAC, $2\times20\times20$"))
    return im

def p_ss(a, jp):
    name = f"ss_8_{jp}"; c = pb.SYS[name]; D = pd.read_csv(os.path.join(pb.OUT, f"{name}_lines.csv")); xs = D.x.values
    pts, _, ticks = pb.path_points(8, c["nodes"])
    if jp == "0.63":
        im = pf.heat(a, f"{name}_exact", 8, c["nodes"], WIN, 2.0)
        PX = pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_exact_tJ{WIN}_boot_r2.csv")); PX = PX[(PX.real == 0) & (PX.weight > 0)]
        ex = np.array([np.nan if (np.isclose(kx % (2 * PI), 0, atol=1e-4) and np.isclose(ky % (2 * PI), 0, atol=1e-4)) else
                       pb.lowest(PX[np.isclose(PX.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(PX.ky % (2 * PI), ky % (2 * PI), atol=1e-4)])
                       for kx, ky in zip(D.kx, D.ky)])
        pf.connect(a, xs, ex, color=ps.ON_REF); a.plot(xs, ex, ps.MK["ref"], ms=4.2, mfc="white", mec=ps.ON_REF, mew=1.0, zorder=4)
        tag(a, r"Shastry–Sutherland, $J'/J=0.63$"); ref_note(a, "◇ exact dimer state, no NQS")
    else:
        im = pf.heat(a, name, 8, c["nodes"], WIN, 2.0)
        v, e = D[f"w{WIN}"].values.copy(), D[f"sd{WIN}"].values
        P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_tJ{WIN}_boot_r2.csv")); P = P[(P.real == 0) & (P.weight > 0)]
        soft = np.zeros(len(xs), bool)
        for i, (kx, ky) in enumerate(zip(D.kx, D.ky)):
            g = P[np.isclose(P.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(P.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
            if len(g) and not (np.isclose(kx % (2 * PI), 0, atol=1e-4) and np.isclose(ky % (2 * PI), 0, atol=1e-4)):
                f_ = g.weight / g.weight.sum(); soft[i] = bool(((f_ >= pb.WMIN) & (g.omega <= 0.05) & (g.omega > -0.5)).any())
        pf.connect(a, xs, np.where(soft, 0.0, v))
        a.errorbar(xs[~soft], v[~soft], e[~soft], fmt=ps.MK["ours"], color=ps.ON_OURS, ms=3.6, lw=0, elinewidth=0.8, mec="white", mew=0.4, zorder=4)
        a.plot(xs[soft], 0 * xs[soft], ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, mew=1.2, zorder=5, clip_on=False)
        tag(a, rf"Shastry–Sutherland, $J'/J={jp}$"); ref_note(a, "○ soft mode at M (Fig. 3)")
    ps.kpath(a, ticks, c["labels"]); a.set_ylim(0, 2.0)
    return im

def p_j1j2(a, name, ref, title):
    im = pf.j1j2_panel(a, name, ref); tag(a, title)
    for ln in a.get_lines(): ln.set_markersize(min(ln.get_markersize(), 3.8))
    D = pd.read_csv(os.path.join(pb.OUT, f"{name}_lines.csv")); L = pb.SYS[name]["L"]
    xg = D.x[(D.m % L == 0) & (D.n % L == 0)].values   # Γ carries no weight (S(Γ) = 0, total spin conserved): open circle at 0, as panel d
    a.plot(xg, 0 * xg, ps.MK["ours"], ms=4.2, mfc="white", mec=ps.ON_OURS, mew=1.0, zorder=5, clip_on=False)
    note = {"vmc02": "-- / ⋯ VMC, $J_2=0$ / 0.3 [F&B 2018]", "vmc03": "⋯ VMC, $J_2=0.3$ [F&B 2018]"}.get(ref, "◇ Lanczos, same cluster [F&B 2018]")
    ref_note(a, note, "lower right" if ref == "lanczos" else "upper right")
    ref_leg(a, *{"vmc02": [("--", None, r"VMC $22\times22$, $J_2=0$"), (":", None, r"VMC $22\times22$, $J_2=0.3$")],
                 "vmc03": [(":", None, r"VMC $22\times22$, $J_2=0.3$")]}.get(ref, [(None, ps.MK["ref"], r"exact Lanczos, $6\times6$")]))
    return im

def p_j1j2_6new(a, title):
    """6x6 J2 = 0.5 panel of fig_bands_j1j2 (user 2026-12-01): interim pool 70 xx / 70 zz, t <= 0.30 (pool_j1j2_05_6_t030_dec01.py, NX=70 NZ=70);
    exact Lanczos lowest level (solid, open diamonds), the exact spectrum fitted the same way (magenta diamonds; rebuilt from the digitized Lanczos
    intensities, poles/synfull70_t0.30_boot_r2.csv) and VMC on the same lattice (dotted, open squares), all from Ferrari & Becca 2018 Suppl. Fig. 5."""
    L = 6; TAG = os.environ.get("J205_6_TAG", "j1j2_05_6_dec02_x58z58")   # 2 Dec (user): 6x6 window t <= 0.35, 58 xx / 58 zz tasks
    TM6 = float(os.environ.get("J205_6_TMAX", "0.35")); SYN6 = os.environ.get("J205_6_SYN", "synfull58")
    P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{TAG}_t{TM6:.2f}_boot_r2.csv"))
    D = pd.read_csv(os.path.join(pb.OUT, f"{TAG}_lines.csv")); D = D[np.isclose(D.tmax, TM6)]
    lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv"); lit = lit[lit.source.str.startswith("Ferrari")]
    def look(T, kx, ky, col):
        for a_, b_ in ((kx, ky), (ky, kx), ((-kx) % (2 * PI), ky), (kx, (-ky) % (2 * PI)), ((-ky) % (2 * PI), kx), (ky, (-kx) % (2 * PI))):
            q = T[np.isclose(T.kx % (2 * PI), a_, atol=1e-3) & np.isclose(T.ky % (2 * PI), b_, atol=1e-3)]
            if len(q): return q[col].iloc[0]
        return np.nan
    im, xs, ticks, _ = pf.heat_poles(a, P, L, pb.FBN, 3.2); pts = pb.path_points(L, pb.FBN)[0]
    ks = [((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) for m, n in pts]; isg = np.array([(m % L, n % L) == (0, 0) for m, n in pts])
    low = np.array([np.nan if g else look(D, kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
    lan = np.array([np.nan if g else look(lit[lit.method == "Lanczos"], kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
    vmc = np.array([np.nan if g else look(lit[lit.method == "VMC"], kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
    SYN = [(2*PI/3, PI/3), (PI, 0), (PI, PI/3), (PI, 2*PI/3), (PI, PI), (2*PI/3, 2*PI/3), (PI/3, PI/3), (0, PI/3), (0, 2*PI/3)]
    Q = pd.read_csv(os.path.join(pb.OUT, "poles", f"{SYN6}_t{TM6:.2f}_boot_r2.csv"))   # exact spectrum fitted on the same window
    W = pd.DataFrame([dict(kx=kx, ky=ky, omega=(pb.lowest_soft if (kx, ky) == (PI, PI) else pb.lowest)(Q[np.isclose(Q.kx, i) & (Q.real == 0)])) for i, (kx, ky) in enumerate(SYN)])
    win = np.array([np.nan if g else look(W, kx, ky, "omega") for (kx, ky), g in zip(ks, isg)])
    LS_LAN, LS_VMC = (0, (4, 1.6, 1, 1.6)), ":"   # user 2026-12-01: two kinds of dotted line, no markers; Lanczos dash-dot, VMC dotted (as VMC in a, b, d)
    LAN6 = "#b5410f"   # user 2026-12-02: exact Lanczos in its own colour (dark orange of the paper palette)
    a.plot(xs, np.where(isg, 0.0, lan), ls=LS_LAN, color=LAN6, lw=1.3, zorder=3)
    a.plot(xs, np.where(isg, 0.0, vmc), ls=LS_VMC, color=ps.ON_REF, lw=1.2, zorder=3)   # VMC black, as in panels a, b, d (user 2026-12-02)
    pf.connect(a, xs, np.where(isg, 0.0, low))
    a.plot(xs[~isg], win[~isg], ps.MK["ref"], color=ps.ALT, mec=ps.INK, mew=0.6, ms=4.2, zorder=4, clip_on=False)
    a.plot(xs[~isg], low[~isg], ps.MK["ours"], color=ps.ON_OURS, ms=3.8, mec="white", mew=0.5, zorder=5, clip_on=False)
    # exact Lanczos as a line only, no markers (user 2026-12-01: less crowded)
    a.plot(xs[isg], 0 * xs[isg], ps.MK["ours"], ms=4.2, mfc="white", mec=ps.ON_OURS, mew=1.0, zorder=8, clip_on=False)
    lab = {"(π/2,π/2)": r"$(\frac{\pi}{2},\frac{\pi}{2})$", "(0,π)": r"$(0,\pi)$"}
    ps.kpath(a, ticks, [lab.get(l, l) for l in pb.FBL]); a.grid(False); a.set_ylim(0, 3.2); tag(a, title)
    ref_note(a, "-· Lanczos, ⋯ VMC, ◆ exact fitted as PP-NQS, same lattice [F&B 2018]")
    REFLEG[id(a)] = [Line2D([], [], color="#b5410f", lw=1.3, ls=(0, (4, 1.6, 1, 1.6)), label=r"exact Lanczos, $6\times6$"),
                     Line2D([], [], color=ps.ALT, ls="none", marker=ps.MK["ref"], ms=4.2, mec=ps.INK, mew=0.6, label=r"exact, fitted as PP-NQS"),
                     Line2D([], [], color=ps.ON_REF, ls=":", lw=1.2, label=r"VMC, $6\times6$")]
    return im

def p_j1j2_10(a, title):
    """10x10 J1-J2, J2 = 0.5 (pp1118, 2e-6 + w10), (2C_xx + C_zz)/3 from the tasks that reach the window end (J10WIN, default 0.40);
    Ferrari-Becca path; a pole with >= 20 % of the weight at -0.5 < w <= 0.05 J is a soft mode, drawn at its value with its bootstrap spread (user 2026-11-23; was drawn at 0)."""
    L = 10; w = os.environ.get("J10WIN", "0.40")   # user 2026-11-22: t <= 0.40 (tasks reaching 0.40; norm 96.5 %); "0.35" = tasks reaching 0.35
    P = pd.read_csv(os.path.join(pb.OUT, f"{os.environ.get('J10POOL', 'pool_nov23b')}_T{w.replace('.', '')[:3]}", f"j1j2_05_10c_iso_t{w}_boot_r2.csv"))
    im, xs, ticks, low = pf.heat_poles(a, P, L, pb.FBN, 3.2); pts = pb.path_points(L, pb.FBN)[0]
    err = np.full(len(xs), np.nan); soft = np.zeros(len(xs), bool); isg = np.array([(m % L, n % L) == (0, 0) for m, n in pts])
    for i_, (m, n) in enumerate(pts):
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = P[np.isclose(P.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P.ky % (2 * PI), ky, atol=1e-4)]
        if g.empty or isg[i_]: continue
        g0 = g[(g.real == 0) & (g.weight > 0)]
        soft[i_] = len(g0) > 0 and ((g0.omega > -0.5) & (g0.omega <= 0.05) & (g0.weight / g0.weight.sum() >= 0.2)).any()
        fn = pb.lowest_soft if soft[i_] else pb.lowest          # soft mode: its own (near-zero) pole and bootstrap spread, not 0
        if (m % L, n % L) in DOM10 or ((n % L, m % L) in DOM10):   # dominant pole above 0.05 J (user 2026-11-25, Gamma-X')
            fn = lambda h: (lambda q: q.omega.loc[q.weight.idxmax()] if len(q) else np.nan)(h[(h.weight > 0) & (h.omega > 0.05)]); low[i_] = fn(g0)
        if soft[i_]: low[i_] = fn(g0)
        err[i_] = np.nanstd([fn(h) for _, h in g[g.real > 0].groupby("real")])
    low = np.where(isg, 0.0, low)
    pf.connect(a, xs, low)   # through Γ at 0, as panels a-c (user 2026-11-24)
    ok = ~isg & np.isfinite(low)
    a.errorbar(xs[ok], low[ok], np.where(np.isfinite(err[ok]), err[ok], 0) if pf.J1J2_ERR else None, fmt=ps.MK["ours"], color=ps.ON_OURS, ms=3.8, lw=0, elinewidth=0.9,
               mec="white", mew=0.5, zorder=3)
    a.plot(xs[ok & soft], low[ok & soft], ps.MK["ours"], ms=3.8, color=ps.ON_OURS, mec="white", mew=0.5, zorder=5, clip_on=False)
    if pf.J1J2_WEAK:   # weak momenta (S(k) below the threshold, from the t = 0 signal): open/grey, as panels a-c
        Sg = pd.read_csv(os.path.join(pb.OUT, f"{os.environ.get('J10POOL', 'pool_nov23b')}_T{w.replace('.', '')[:3]}", "j1j2_05_10c_iso_signals.csv"))
        Sg = Sg[(Sg.real == 0) & np.isclose(Sg.t, 0)]
        def S_(kx, ky):
            q = Sg[(np.isclose(Sg.kx % (2 * PI), kx, atol=1e-4) & np.isclose(Sg.ky % (2 * PI), ky, atol=1e-4)) |
                   (np.isclose(Sg.kx % (2 * PI), ky, atol=1e-4) & np.isclose(Sg.ky % (2 * PI), kx, atol=1e-4))]
            return q.Re.iloc[0] if len(q) else np.inf
        wk = ok & np.array([S_((2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)) < pf.J1J2_WEAK for m, n in pts])
        a.plot(xs[wk], low[wk], ps.MK["ours"], ms=3.8, mfc="white", mec="0.45", mew=0.9, zorder=5)
    a.plot(xs[isg], 0 * xs[isg], ps.MK["ours"], ms=4.2, mfc="white", mec=ps.ON_OURS, mew=1.0, zorder=5, clip_on=False)
    sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis")); from fb_path import arcpos
    FB = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/ferrari_becca_2018_fig3_peaks.csv")
    for j2, ls in ((0.45, "--"), (0.55, ":")):   # band shape along the whole path (other size and coupling; C&H give M only)
        d = FB[(FB.J2 == j2) & (FB.kind == "magnon")].copy(); d["x"] = [arcpos(p, q) for p, q in zip(d.kx, d.ky)]
        d = d[~((d.m == 0) & (d.n == 0))].dropna(subset=["x"]).sort_values("x")
        d = pd.concat([d, pd.DataFrame({"x": [arcpos(0.0, 0.0)], "omega": [np.nan]})]).sort_values("x")   # F&B give no Γ point: break the curve there
        a.plot(d.x, d.omega, color=ps.ON_REF, lw=1.1, ls=ls)
    CH = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/literature/chen_heyl_2024_gap_M_J2_0.5.csv", comment="#")
    gM = CH[CH.L == 10].Delta.iloc[0]   # S = 1 gap at M on the same 10x10 lattice and coupling (Chen & Heyl 2024, Zenodo data of Fig. 3)
    FB20 = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/literature/ferrari_becca_2020_triplet_gap_M.csv", comment="#")
    gV = FB20[(FB20.L == 10) & np.isclose(FB20.J2, 0.5)].Delta.iloc[0]   # VMC S = 1 gap at M, same 10x10 lattice and coupling (Ferrari & Becca 2020, Fig. 4)
    dM = 0.18   # the two same-lattice gaps differ by 0.005 J: drawn slightly apart along the path (user 2026-12-01) so both stay visible
    a.plot([arcpos(PI, PI) - dM], [gM], "*", ms=7.5, mfc="white", mec=ps.ON_REF, mew=1.1, zorder=7, clip_on=False)
    a.plot([arcpos(PI, PI) + dM], [gV], ps.MK["ref2"], ms=4.2, mfc="white", mec=ps.ON_REF, mew=1.1, zorder=7, clip_on=False)
    lab = {"(π/2,π/2)": r"$(\frac{\pi}{2},\frac{\pi}{2})$", "(0,π)": r"$(0,\pi)$"}
    ps.kpath(a, ticks, [lab.get(l, l) for l in pb.FBL]); a.grid(False); a.set_ylim(0, 3.2); tag(a, title)
    ref_note(a, r"-- / ⋯ VMC $22\times22$, $J_2=0.45$ / 0.55 [F&B 2018]; ☆ / □ $S=1$ gap at M, $10\times10$ [C&H 2024; F&B 2020]", "upper right")
    ref_leg(a, ("--", None, r"VMC $22\times22$, $J_2=0.45$"), (":", None, r"VMC $22\times22$, $J_2=0.55$"),
            (None, "*", r"NQS, $S=1$ gap at M [C&H]"), (None, ps.MK["ref2"], r"VMC, $S=1$ gap at M [F&B]"))
    return im

def fig_overview():
    fig, ax = plt.subplots(2, 4, figsize=(ps.WIDTH_2COL, 4.35), gridspec_kw=dict(wspace=0.26, hspace=0.42))
    p_tfim(ax[0, 0]); p_square(ax[0, 1]); p_bilayer(ax[0, 2], "Cplus"); im = p_bilayer(ax[0, 3], "Cminus")
    p_ss(ax[1, 0], "0.63"); p_ss(ax[1, 1], "0.80")
    p_j1j2(ax[1, 2], "j1j2_02_8", "vmc02", r"$J_1$–$J_2$ 0.2, $8\times8$"); p_j1j2(ax[1, 3], "j1j2_05_6", "lanczos", r"$J_1$–$J_2$ 0.5, $6\times6$")
    for i, a in enumerate(ax.flat):
        a.grid(False); heading(a, "abcdefgh"[i]); a.tick_params(labelsize=6.6)
        a.yaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 5, 10]))
        if i >= 6:   # J1-J2 path: Σ = (π/2,π/2), X' = (0,π)
            a.set_xticklabels([{"(π/2,π/2)": "Σ", "(0,π)": "X′"}.get(l_, l_) for l_ in pb.SYS["j1j2_02_8"]["labels"]], fontsize=6.6)
        lg = a.get_legend()
        if lg: lg.remove()
    for a in ax[:, 0]: a.set_ylabel(r"$\omega\,/\,J$")
    hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, label="zero mode"),
          Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4, mfc="white", label="reference (see caption)")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.46, 0.965), ncol=3, fontsize=6.6, frameon=False)
    cb = fig.colorbar(im, ax=list(ax.flat), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units, per panel)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    os.makedirs(OUT, exist_ok=True); fig.savefig(os.path.join(OUT, "fig_overview.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, "fig_overview.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

WEAK_AXES = set()   # axes with open-grey weak momenta (legend entry in _finish)
WEAK_GREY = False   # user 2026-11-29: no grey weak-momentum markers

# ---------------------------------------------------------------- lowest pole only + weight strip (user 2026-12-01)
LOWEST_ONLY = os.environ.get("LOWEST_ONLY", "0") == "1"; pf.LOWEST_ONLY = LOWEST_ONLY
STRIP_SHARED = True    # one log scale for all strips of a figure, labelled on the first panel only
STRIP_H, STRIP_GAP = 0.30, 0.05   # strip height / gap below the band panel, in axes fractions
def _dots(a):
    """(x, omega) of the plotted PP-NQS line points (filled violet circles), merged over all artists of the panel"""
    if "dots" in pf.STASH[id(a)]: return pf.STASH[id(a)]["dots"]
    pts = {}
    for ln in a.get_lines():
        if ln.get_marker() != ps.MK["ours"] or str(ln.get_color()).lower() != ps.ON_OURS.lower(): continue
        fc = ln.get_markerfacecolor()
        if isinstance(fc, str) and fc.lower() in ("white", "none", "#ffffff"): continue
        for x, y in zip(np.asarray(ln.get_xdata(), float), np.asarray(ln.get_ydata(), float)):
            if np.isfinite(y): pts[round(x, 6)] = y
    xs = np.array(sorted(pts)); return xs, np.array([pts[k] for k in xs.round(6)]) if len(xs) else np.array([])
def apply_lowest_only(a):
    """replace the panel's heat map by the plotted pole only (nearest pole to each drawn point); returns (x, w_sel, S_tot) per column"""
    st = pf.STASH[id(a)]; dx, dy = _dots(a); OMe = st["OMe"]; OM = 0.5 * (OMe[1:] + OMe[:-1]); sig = st["sig"]
    Z = np.zeros((len(OM), len(st["xs"]))); xw, ws, St = [], [], []
    for i, (x, g) in enumerate(zip(st["xs"], st["cols"])):
        if g is None or len(g) == 0: continue
        j = np.where(np.isclose(dx, x, atol=1e-4))[0]
        if not len(j): continue
        g = g[g.weight > 0]; k = np.argmin(np.abs(g.omega.values - dy[j[0]])); o, w = g.omega.values[k], g.weight.values[k]
        Z[:, i] = w * np.exp(-0.5 * ((OM - o) / sig) ** 2) / (sig * np.sqrt(2 * PI)); xw.append(x); ws.append(w); St.append(g.weight.sum())
    for c in list(a.collections):
        if c.__class__.__name__ == "QuadMesh": c.remove()
    vmax = max(Z.max(), 1e-12)
    st["mesh"] = a.pcolormesh(st["e"], OMe, np.maximum(Z, vmax * 1e-3), cmap=ps.SEQ, norm=LogNorm(vmin=vmax * 1e-3, vmax=vmax), shading="flat", rasterized=True, zorder=0)
    st["xall"] = np.asarray(st["xs"], float)
    return np.array(xw), np.array(ws), np.array(St)
STRIP_MODE = os.environ.get("STRIP_MODE", "lines")   # user 2026-12-01: "lines" = weight of the drawn line (violet) and full S(k) (black) as two lines, log scale   # user 2026-12-01: "share" = line weight / S(k), linear 0-1 (bars of the absolute weight repeated the heat map); "weight" = old bars + S(k) ticks
def add_strip(a, xw, ws, St, ylim=None, ylabel=True):
    b = a.inset_axes([0, -STRIP_GAP - STRIP_H, 1, STRIP_H]); b.set_xlim(a.get_xlim())
    if STRIP_MODE == "lines":
        o = np.argsort(xw); x_, w_, S_ = xw[o], ws[o], St[o]
        xa = np.sort(pf.STASH[id(a)].get("xall", x_)); Sa = np.full(len(xa), np.nan)   # every path momentum; NaN where nothing is fitted
        for xi, si in zip(x_, S_): Sa[np.argmin(np.abs(xa - xi))] = si                  # -> the dotted line breaks at Gamma of a singlet (S = 0)
        b.plot(xa, Sa, ":", color=ps.ON_REF, lw=1.1, zorder=3)                  # full S(k): dotted line (user 2026-12-01)
        b.plot(x_, w_, ps.MK["ours"], color=ps.ON_OURS, ms=3.0, mec="white", mew=0.3, zorder=5, clip_on=False)   # weight of the line: points, not connected
        b.set_yscale("log"); b.set_ylim(*(ylim or (10 ** np.floor(np.log10(max(min(ws), 1e-4))), 10 ** np.ceil(np.log10(max(St))))))
        b.yaxis.set_major_locator(__import__("matplotlib.ticker", fromlist=["LogLocator"]).LogLocator(base=10, numticks=3))
        b.yaxis.set_minor_formatter(__import__("matplotlib.ticker", fromlist=["NullFormatter"]).NullFormatter())
        lab = "weight"
    elif STRIP_MODE == "share":
        o = np.argsort(xw); x_, f_ = xw[o], (ws / St)[o]
        # no line at the 0.2 minimum share (user 2026-12-01)
        b.plot(x_, f_, "-", color=ps.ON_OURS, lw=0.9, zorder=3)
        b.plot(x_, f_, ps.MK["ours"], color=ps.ON_OURS, ms=2.8, mec="white", mew=0.3, zorder=4, clip_on=False)
        b.set_ylim(0, 1.05); b.set_yticks([0, 0.5, 1]); b.set_yticklabels(["0", "0.5", "1"])
        lab = "share"
    else:
        wbar = 0.6 * (np.min(np.diff(np.sort(xw))) if len(xw) > 1 else 1.0)
        b.bar(xw, ws, width=wbar, color=ps.ON_OURS, alpha=0.85, zorder=3, linewidth=0)
        b.plot(xw, St, "_", ms=max(3.0, min(7.0, 40 * wbar / max(np.ptp(a.get_xlim()), 1e-9) * 7)), mew=1.2, color=ps.ON_REF, zorder=4, clip_on=False)
        b.set_yscale("log"); b.set_ylim(*(ylim or (10 ** np.floor(np.log10(max(min(ws), 1e-4))), 10 ** np.ceil(np.log10(max(St))))))
        b.yaxis.set_major_locator(__import__("matplotlib.ticker", fromlist=["LogLocator"]).LogLocator(base=10, numticks=3))
        b.yaxis.set_minor_formatter(__import__("matplotlib.ticker", fromlist=["NullFormatter"]).NullFormatter())
        lab = "weight"
    b.set_xticks(a.get_xticks()); b.set_xticklabels([t.get_text() for t in a.get_xticklabels()], fontsize=6.6)
    for lab_, lb in zip(a.get_xticklabels(), b.get_xticklabels()): lb.set_horizontalalignment(lab_.get_horizontalalignment())
    a.tick_params(labelbottom=False); b.tick_params(labelsize=6.0, which="both"); b.grid(False)
    if ylabel: b.set_ylabel(lab, fontsize=6.6)
    else: b.tick_params(labelleft=False)
    for v in a.get_xticks(): b.axvline(v, color=ps.GRID, lw=0.6, zorder=0)
    return b
def lowest_strips(axes, shared=False):
    got = {id(a): apply_lowest_only(a) for a in axes if id(a) in pf.STASH}
    if not got: return
    lim = None
    if shared:
        allw = np.concatenate([g[1] for g in got.values()]); allS = np.concatenate([g[2] for g in got.values()])
        lim = (10 ** np.floor(np.log10(max(allw.min(), 1e-4))), 10 ** np.ceil(np.log10(allS.max())))
    for i, a in enumerate(axes):
        if id(a) in got: add_strip(a, *got[id(a)], ylim=lim, ylabel=(i == 0 or not shared))
    # weight of every drawn line (printed for the caption/text)
    for a in axes:
        if id(a) in got: xw, ws, St = got[id(a)]; print(f"  strip {HEAD.get(id(a), [''])[0]}: line weight / S(k) median {np.median(ws / St):.2f}, min {np.min(ws / St):.2f}")

def _finish(fig, axes, letters, im, name, j1j2_axes=(), legend_y=1.0, zero_label="zero mode", outdir=None, below=False):
    for a, l_ in zip(axes, letters):
        a.grid(False); heading(a, l_, below); a.tick_params(labelsize=6.6)
        a.yaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 5, 10]))
        lg = a.get_legend()
        if lg: lg.remove()
    for a in j1j2_axes:    # J1-J2 path: Σ = (π/2,π/2), X' = (0,π)
        a.set_xticklabels([{"(π/2,π/2)": "Σ", "(0,π)": "X′"}.get(l_, l_) for l_ in pb.SYS["j1j2_02_8"]["labels"]], fontsize=6.6)
    if LOWEST_ONLY: lowest_strips(axes, shared=STRIP_SHARED)
    hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, label=zero_label),
          Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4, mfc="white", label="reference (see caption)")]
    if LOWEST_ONLY and STRIP_MODE == "lines":
        hl += [Line2D([], [], color=ps.ON_OURS, ls="none", marker=ps.MK["ours"], ms=3.4, mec="white", label="weight of the line"),
               Line2D([], [], color=ps.ON_REF, ls=":", lw=1.1, label=r"full $S(\mathbf{k})$")]
    elif LOWEST_ONLY and STRIP_MODE == "share":
        hl += [Line2D([], [], color=ps.ON_OURS, lw=0.9, marker=ps.MK["ours"], ms=2.8, mec="white", label=r"share of $S(\mathbf{k})$ in the line")]
    elif LOWEST_ONLY: hl += [Line2D([], [], color=ps.ON_OURS, lw=5, alpha=0.85, label="weight of the line"),
                           Line2D([], [], color=ps.ON_REF, ls="none", marker="_", ms=7, mew=1.2, label=r"total $S(\mathbf{k})$")]
    if any(id(a) in WEAK_AXES for a in axes):   # Lex 2026-11-29: weak (sampling/window-limited) momenta drawn open grey
        hl.insert(2, Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec="0.45", mew=0.9, label=r"weak, $S(\mathbf{k})<0.5$"))
    if any(id(a) in REFLEG for a in axes):
        hl = [h for h in hl if h.get_label() != "reference (see caption)"]
        for a in axes:
            if id(a) in REFLEG:
                a.legend(handles=REFLEG[id(a)], loc="upper center", bbox_to_anchor=(0.5, -0.13 - ((STRIP_GAP + STRIP_H) if LOWEST_ONLY else 0)), fontsize=5.9, frameon=False,
                         handlelength=2.2, handletextpad=0.5, labelspacing=0.25, borderaxespad=0)
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.46, legend_y), ncol=len(hl), fontsize=6.6, frameon=False)
    if LOWEST_ONLY:   # colour bar of the line-only heat map (user 2026-12-01: keep the intensity scale), beside the band panels only
        ms_ = [pf.STASH[id(a)]["mesh"] for a in axes if id(a) in pf.STASH and "mesh" in pf.STASH[id(a)]]
        if ms_:
            cb = fig.colorbar(ms_[-1], ax=list(axes), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ of the line (arb. units)", fontsize=7)
            cb.ax.tick_params(labelsize=6)
    else:
        cb = fig.colorbar(im, ax=list(axes), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=7)
        cb.ax.tick_params(labelsize=6)
    if LOWEST_ONLY: name = name.replace("_v2", "") + "_strips"   # new designs never reuse the Overleaf file names; no dates in names (user)
    for a in axes:   # empty unclipped plots (e.g. no zero-frequency point in a panel) sit at the figure origin and widen the tight bbox
        for ln in list(a.get_lines()):
            if len(ln.get_xdata()) == 0: ln.remove()
    od = outdir or OUT; os.makedirs(od, exist_ok=True)
    fig.savefig(os.path.join(od, f"{name}.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, f"{name}.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

def fig_signfree():
    global BAND_ERR; BAND_ERR = False
    """sign-problem-free models, each against an unbiased reference (QMC) on the same or a larger cluster"""
    fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.25), gridspec_kw=dict(wspace=0.28))
    p_tfim(ax[0]); p_square(ax[1]); p_bilayer(ax[2], "Cplus"); im = p_bilayer(ax[3], "Cminus")
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, ax, "abcd", im, "fig_bands_signfree", legend_y=0.97, zero_label=r"$\Gamma$ (no weight)")   # Lex 2026-11-29: was "Goldstone mode"

def fig_bilayer_sizes():
    """appendix: square bilayer J_perp = J on 2x6x6 (t <= 0.30), 2x8x8 (t <= 0.35) and 2x10x10 ((2xx+zz)/3, t <= 0.30); rows k_z = 0, pi"""
    fig, ax = plt.subplots(2, 3, figsize=(ps.WIDTH_2COL, 4.3), sharey=True, gridspec_kw=dict(wspace=0.08, hspace=0.42))
    im = None
    for j, L in enumerate((6, 8, 10)):
        for i, ch in enumerate(("Cplus", "Cminus")):
            im = p_bilayer(ax[i, j], ch, L=L, title=rf"$2\times{L}\times{L}$, " + (r"$k_z=0$" if ch == "Cplus" else r"$k_z=\pi$"))
    for a in ax[:, 0]: a.set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, list(ax.flat), "abcdef", im, "fig_bilayer_sizes" + os.environ.get("SFX", ""), legend_y=0.95, zero_label=r"$\Gamma$ (no weight)", outdir=os.path.join(ps.FIGROOT, "bilayer-heis"))

def fig_frustrated():
    """frustrated models (QMC sign problem): Shastry-Sutherland at three couplings (top), J1-J2 at J2 = 0.2 and 0.5 (bottom)"""
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 4.3)); gs = fig.add_gridspec(2, 6, wspace=0.9, hspace=0.42)
    top = [fig.add_subplot(gs[0, 2 * i:2 * i + 2]) for i in range(3)]; bot = [fig.add_subplot(gs[1, 2 * i:2 * i + 2]) for i in range(3)]
    p_ss(top[0], "0.63"); p_ss(top[1], "0.72"); im = p_ss(top[2], "0.80")
    p_j1j2(bot[0], "j1j2_02_8", "vmc02", r"$J_1$–$J_2$, $J_2=0.2$, $8\times8$"); p_j1j2(bot[1], "j1j2_05_6", "lanczos", r"$J_1$–$J_2$, $J_2=0.5$, $6\times6$")
    p_j1j2_10(bot[2], r"$J_1$–$J_2$, $J_2=0.5$, $10\times10$")
    for a in top[1:] + bot[1:]: a.set_yticklabels([])
    top[0].set_ylabel(r"$\omega\,/\,J$"); bot[0].set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, top + bot, "abcdef", im, "fig_bands_frustrated", j1j2_axes=bot, legend_y=0.93, zero_label="soft mode")

def fig_frustrated_v2():
    """PREVIEW (user 2026-11-23): exact-dimer panel (S-S 0.63) moved to the appendix, 8x8 J2 = 0.3 added.
    Top: S-S 0.72, S-S 0.80, J1-J2 8x8 J2 = 0.2; bottom: J1-J2 8x8 J2 = 0.3, 6x6 J2 = 0.5, 10x10 J2 = 0.5. Writes fig_bands_frustrated_v2."""
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 4.3)); gs = fig.add_gridspec(2, 6, wspace=0.9, hspace=0.42)
    top = [fig.add_subplot(gs[0, 2 * i:2 * i + 2]) for i in range(3)]; bot = [fig.add_subplot(gs[1, 2 * i:2 * i + 2]) for i in range(3)]
    p_ss(top[0], "0.72"); im = p_ss(top[1], "0.80")
    p_j1j2(top[2], "j1j2_02_8", "vmc02", r"$J_1$–$J_2$, $J_2=0.2$, $8\times8$")
    p_j1j2(bot[0], "j1j2_03_8", "vmc03", r"$J_1$–$J_2$, $J_2=0.3$, $8\times8$")
    p_j1j2(bot[1], "j1j2_05_6", "lanczos", r"$J_1$–$J_2$, $J_2=0.5$, $6\times6$")
    p_j1j2_10(bot[2], r"$J_1$–$J_2$, $J_2=0.5$, $10\times10$")
    top[1].set_yticklabels([]); bot[1].set_yticklabels([]); bot[2].set_yticklabels([])
    top[0].set_ylabel(r"$\omega\,/\,J$"); bot[0].set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, top + bot, "abcdef", im, "fig_bands_frustrated_v2", j1j2_axes=[top[2]] + bot, legend_y=0.93, zero_label="soft mode")

V3F = os.environ.get("V3", "0") == "1"   # 2 Dec: fig_fss_noss_v2 (titles above the panels)
def fig_fss3():
    """size dependence without Shastry-Sutherland (user 2026-11-23): (a) TFIM, (b) square, (c) bilayer; labels and legends inside
    each panel, no shared legend. Writes main/fig_fss_noss."""
    fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.0), gridspec_kw=dict(wspace=0.55))   # (d) J1-J2 S(M)/N added (user 2026-11-23)
    t, a, d, jj = ax
    # (a) TFIM: S^zz(Gamma) against L, PP-NQS (jackknife) and the CNN; dashed A L^(1-eta), A fixed at L = 8 and 12
    TF = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/TFIM")
    cn = "label,L,nch,tmax,rank,gap,gap_err,w_gap,dom,dom_err,resid,S0,S0_err,m1,m1_err".split(",")
    G = pd.concat([pd.read_csv(f"{TF}/analysis/gap_scan_jk.csv", names=cn), pd.read_csv(f"{TF}/analysis/gap_scan_jk_L30_rerun.csv", names=cn),
                   pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/analysis_2026-11-08/tfim/gap_scan_jk_L20.csv"), names=cn)])
    G = G[(G.tmax == 0.5) & (G["rank"] == 1) & G.label.isin(["new_8", "new_12", "new_16", "L20_w6", "new_24_t1", "rerun_30"])].sort_values("L")
    lit = pd.read_csv(f"{TF}/analysis/lit_tfim.csv"); eta = 0.0363
    A_ = np.mean(G[G.L.isin([8, 12])].S0 / G[G.L.isin([8, 12])].L ** (1 - eta)); LL = np.linspace(6, 32, 50)
    t.plot(LL, A_ * LL ** (1 - eta), color=ps.INK2, ls="--", lw=0.8, label=r"$\propto L^{1-\eta}$")
    t.plot(lit.L, lit.S0, ps.MK["ref"], color=ps.ON_REF, mfc="white", ms=4.2, mew=1.0, ls="none", label="CNN")
    t.errorbar(G.L, G.S0, G.S0_err, fmt=ps.MK["ours"], color=ps.OURS, ms=4.2, mec="white", mew=0.4, label="PP-NQS")
    t.set_xlim(2, 33); t.set_ylim(0, 37); t.set_xlabel(r"$L$"); t.set_ylabel(r"$S^{zz}(\Gamma)$")
    # (b) square: S(pi,pi)/N against 1/L, QMC L = 6-16 (Sandvik 1997) + exact 4x4, PP-NQS 4x4-10x10
    SV = pd.DataFrame(dict(L=[6, 8, 10, 12, 14, 16], S=[2.51799, 3.7939, 5.3124, 7.0780, 9.090, 11.352]))
    B8 = pd.read_csv(os.path.join(H, "..", "heisenberg_sizes", "ppqmc8", "bands_compare.csv")); B8 = B8[np.isclose(B8.tJ, 1.2)]
    S8n = B8[(B8.method == "nqs") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]
    D10 = pd.read_csv(os.path.join(H, "square", "sq10", "sq10_100k_lines.csv")); S10 = D10[(D10.m == 5) & (D10.n == 5)].S.iloc[0]
    def s0(f, N):   # value and bootstrap error over tasks (user 2026-11-25: error bars in (b))
        q = pd.read_csv(os.path.join(H, "out", f)); q = q[(q.t.round(4) == 0) & np.isclose(q.kx, PI) & np.isclose(q.ky, PI)]
        return q[q.real == 0].Re.iloc[0] / 4 / N, q[q.real > 0].Re.std() / 4 / N
    (S4, E4), (S6, E6) = s0("sq4s_t0.30_signals.csv", 16), s0("sq6s_t0.35_signals.csv", 36)
    E8, E10 = S8n.S_sd / 4 / 64, D10[(D10.m == 5) & (D10.n == 5)].S_sd.iloc[0] / 4 / 100
    a.plot(np.r_[1 / 4, 1 / SV.L], np.r_[0.092176, SV.S / SV.L ** 2], ps.MK["ref"] + "-", color=ps.ON_REF, mfc="white", ms=3.8, lw=0.9,
           label=r"QMC, exact $4\times4$")
    a.errorbar([1 / 4, 1 / 6, 1 / 8, 1 / 10], [S4, S6, S8n.S / 4 / 64, S10 / 4 / 100], [E4, E6, E8, E10], fmt=ps.MK["ours"] + "-", color=ps.OURS, ms=4.2,
               mec="white", mew=0.4, lw=0.9, elinewidth=0.8, label="PP-NQS")
    a.set_xlim(0, 0.27); a.set_ylim(0, 0.106);   # Lex 2026-11-29: axes from zero
    a.set_xlabel(r"$1/L$"); a.set_ylabel(r"$S(\pi,\pi)/N$")
    # (c) bilayer J_perp = J: staggered structure factor S(pi,pi,pi)/N (z component), PP-NQS only
    NB = pd.read_csv(os.path.join(H, "..", "bilayer_analysis", "bilayer_Sstag_fss.csv"))
    d.errorbar(1 / NB.L, NB.S_N, NB.S_N_sd, fmt=ps.MK["ours"] + "-", color=ps.OURS, ms=4.2, mec="white", mew=0.4, lw=0.9, elinewidth=0.8, label="PP-NQS")
    d.set_xlim(0, 0.18); d.set_ylim(0, 0.106); d.set_xlabel(r"$1/L$"); d.set_ylabel(r"$S(\pi,\pi,\pi)/N$")
    # (d) J1-J2: S(M)/N against 1/L in the normalization of (b) (Pauli / 4); open: exact 4x4 ground state, filled: PP-NQS
    def lineS(name, N):
        q = pd.read_csv(os.path.join(pb.OUT, f"{name}_lines.csv")); q = q[np.isclose(q.kx % (2 * PI), PI) & np.isclose(q.ky % (2 * PI), PI)]
        return q.S.iloc[0] / 4 / N, q.S_sd.iloc[0] / 4 / N
    AP = pd.read_csv(os.path.join(pb.OUT, "accuracy_pairs.csv"))
    ex4 = lambda st: AP[(AP.set == st) & (AP.S > 3)].S.iloc[0] / 4 / 16
    q10 = pd.read_csv(os.path.join(pb.OUT, f"{os.environ.get('J10POOL', 'pool_nov23b')}_T030", "j1j2_05_10c_iso_signals.csv"))
    q10 = q10[np.isclose(q10.t, 0) & np.isclose(q10.kx % (2 * PI), PI) & np.isclose(q10.ky % (2 * PI), PI)]
    s10, e10 = q10[q10.real == 0].Re.iloc[0] / 4 / 100, q10[q10.real > 0].Re.std() / 4 / 100
    series = (("0.2", "#a99ff0", "^", "j1j2_02_4", [(6, "j1j2_02_6", 36), (8, "j1j2_02_8", 64)]),
              ("0.3", ps.OURS, "<", "j1j2_03_4", [(8, "j1j2_03_8", 64)]),
              ("0.5", "#35279a", "v", "j1j2_05_4", [(6, "j1j2_05_6", 36)]))
    for lab, col, mk, st4, pts in series:
        Ls = [4]; Ss = [ex4(st4)]; Es = [0.0]
        for L, nm, N in pts:
            v, e = lineS(nm, N); Ls.append(L); Ss.append(v); Es.append(e)
        if lab == "0.5": Ls.append(10); Ss.append(s10); Es.append(e10)
        x = 1 / np.array(Ls, float)
        jj.plot(x, Ss, "-", color=col, lw=0.9, zorder=2)
        jj.plot(x[:1], Ss[:1], mk, color=col, mfc="white", ms=4.2, mew=1.0, zorder=3)
        jj.errorbar(x[1:], Ss[1:], Es[1:], fmt=mk, color=col, ms=4.2, mec="white", mew=0.4, elinewidth=0.8, zorder=3, label=lab)
    jj.set_xlim(0, 0.27); jj.set_ylim(0, 0.106); jj.set_xlabel(r"$1/L$"); jj.set_ylabel(r"$S(\mathrm{M})/N$")
    for p_, (l_, name), (loc, anc) in zip((t, a, d, jj), (("a", "TFIM"), ("b", "2D Heisenberg"), ("c", "Heisenberg\nbilayer, " + r"$J_\perp=J$"), ("d", r"$J_1$–$J_2$")),
                                         (("lower right", None), ("upper left", (0.0, 0.88)), ("lower right", None), ("upper left", (0.0, 0.88)))):
        if V3F:   # 2 Dec (reviewer): titles above the frame, so they no longer run into the data or the spine
            p_.set_title(rf"$\bf({l_})$ " + name.replace("\n", " ").replace("Heisenberg bilayer", "bilayer"), fontsize=7.3, loc="left", color=ps.INK, pad=3)
            anc = (0.0, 1.0) if anc else None
        else:
            p_.text(0.04, 0.95, rf"$\bf({l_})$ {name}", transform=p_.transAxes, ha="left", va="top", fontsize=7.3, color=ps.INK)
        p_.legend(loc=loc, bbox_to_anchor=anc, fontsize=5.9, frameon=False, handletextpad=0.4, borderaxespad=0.3)
        p_.tick_params(labelsize=6.4); p_.xaxis.label.set_size(7.5); p_.yaxis.label.set_size(7.5); p_.grid(False)
    for p_ in (a, d, jj): p_.set_ylim(0, 0.106); p_.set_yticks([0, 0.02, 0.04, 0.06, 0.08, 0.10])   # user 2026-11-29: same y scale in (b)-(d)
    jj.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0 if V3F else 0.88), title=r"$J_2/J_1$", title_fontsize=6.0, fontsize=5.9, frameon=False, handletextpad=0.3, borderaxespad=0.3)
    os.makedirs(OUT, exist_ok=True)
    for e in ("pdf", "png"): fig.savefig(os.path.join(OUT, f"fig_fss_noss{'_v2' if V3F else ''}.{e}"), dpi=220, bbox_inches="tight")
    plt.close(fig)

def fig_bands_j1j2():
    """main text (user 2026-11-23, Shastry-Sutherland moved to the appendix): J1-J2 only, one row:
    (a) 8x8 J2 = 0.2, (b) 8x8 J2 = 0.3, (c) 6x6 J2 = 0.5, (d) 10x10 J2 = 0.5 (t <= 0.40). Writes main/fig_bands_j1j2."""
    pf.J1J2_ERR = False   # user 2026-11-25: no error bars on the main J1-J2 band figure
    global STRIP_SHARED; STRIP_SHARED = True   # one model: one weight scale for the four strips
    pf.J1J2_WEAK = None   # user 2026-11-29: no grey markers (kept all violet, as on 25 Nov)
    pf.DOMINANT = {}; global DOM10; DOM10 = []   # user 2026-11-25: lowest line everywhere (dominant pole at Gamma-X' tested, not stable; J2 = 0.3 points under study)
    fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.3), gridspec_kw=dict(wspace=0.12))
    p_j1j2(ax[0], "j1j2_02_8", "vmc02", r"$J_2=0.2$, $8\times8$")
    p_j1j2(ax[1], "j1j2_03_8", "vmc03", r"$J_2=0.3$, $8\times8$")
    J6NEW = os.environ.get("J205_6_NEW", "1") == "1"   # user 2026-12-01: updated 6x6 panel (70/70 pool, Lanczos + fitted-as-PP-NQS + VMC)
    im = p_j1j2_6new(ax[2], r"$J_2=0.5$, $6\times6$") if J6NEW else p_j1j2(ax[2], "j1j2_05_6", "lanczos", r"$J_2=0.5$, $6\times6$")
    p_j1j2_10(ax[3], r"$J_2=0.5$, $10\times10$")
    for a in ax: a.set_ylim(0, 2.6)   # user 2026-11-29: shorter y axis (highest feature: VMC J2 = 0 at Sigma, 2.39 J)
    for a in ax[1:]: a.set_yticklabels([])
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, list(ax), "abcd", im, "fig_bands_j1j2_v2" if J6NEW else "fig_bands_j1j2", j1j2_axes=list(ax), legend_y=0.98, zero_label=r"$\Gamma$ (no weight)")   # new 6x6 panel: own name

def fig_ss_appendix():
    """appendix (user 2026-11-23): Shastry-Sutherland 8x8 bands at J'/J = 0.63, 0.72, 0.80 and S(M)/N against 1/L.
    Writes appendix/fig_ss_bands."""
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 2.25)); gs = fig.add_gridspec(1, 5, width_ratios=[1, 1, 1, 0.42, 1.0], wspace=0.12)
    ax = [fig.add_subplot(gs[0, i]) for i in range(3)]; e = fig.add_subplot(gs[0, 4])
    p_ss(ax[0], "0.63"); p_ss(ax[1], "0.72"); im = p_ss(ax[2], "0.80")
    for a, jp in zip(ax, ("0.63", "0.72", "0.80")): tag(a, rf"$J'/J={jp}$, $8\times8$")
    for a in ax[1:]: a.set_yticklabels([])
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    T = pd.read_csv(os.path.join(H, "fss", "ss_fss.csv")); T["jp"] = T.jp.astype(float)
    for jp, mk, col in ((0.72, "D", "#6250d6"), (0.80, "^", "#2e2273")):
        q = T[np.isclose(T.jp, jp)]; nq = q[q.src == "PP-NQS"].sort_values("L"); ex = q[q.src == "4×4 exact"]
        xs_ = np.r_[1 / ex.L.values, 1 / nq.L.values]; ys_ = np.r_[ex.SMN.values, nq.SMN.values]; o = np.argsort(xs_)
        e.plot(xs_[o], ys_[o], "-", color=col, lw=0.9)
        e.errorbar(1 / nq.L, nq.SMN, nq.SMN_sd, fmt=mk, color=col, ms=4.2, mec="white", mew=0.4, elinewidth=0.8, label=rf"$J'/J={jp:.2f}$")
        e.plot(1 / ex.L, ex.SMN, mk, ms=4.4, mfc="white", mec=col, mew=1.1)
    e.set_xlim(0, 0.27); e.set_ylim(bottom=0); e.set_xlabel(r"$1/L$", fontsize=7.5); e.set_ylabel(r"$S(\mathrm{M})/N$", fontsize=7.5)
    e.legend(loc="lower right", fontsize=5.8, handletextpad=0.3); e.tick_params(labelsize=6.4); e.grid(False)
    e.yaxis.tick_right(); e.yaxis.set_label_position("right")            # keep clear of the colour-bar label
    tag(e, "size dependence"); heading(e, "d")
    _finish(fig, ax, "abc", im, "fig_ss_bands", legend_y=0.98, zero_label="soft mode", outdir=os.path.join(ps.FIGROOT, "appendix"))

STUDY = os.path.expanduser("~/arnab/workspace/NQS-PP-study")

def _sig0(path, kx, ky):
    S = pd.read_csv(path); S = S[(S.real == 0) & np.isclose(S.t, 0)] if "real" in S else S[np.isclose(S.t, 0)]
    g = S[np.isclose(S.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(S.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
    return g.Re.iloc[0] if len(g) else np.nan

def accuracy_pairs():
    """(set, omega_ref, omega, sigma, S(k)) for every momentum with a same-cluster reference; rank 2 on t <= 0.30"""
    rows = []
    # 4x4 square: PP-NQS (2000 samples) vs the exact time evolution of the exact ground state, same fit
    AD = os.path.join(STUDY, "benchmarks/mps_pp", "acc_big" if os.path.isfile(os.path.join(STUDY, "benchmarks/mps_pp/acc_big/acc_lines_final.csv")) else "acc")
    A = pd.read_csv(os.path.join(AD, "acc_lines.csv"))   # acc_big: 8 tasks x 2000 samples per channel; acc: 1 task (test run)
    K = {"(π/2,0)": (PI / 2, 0), "X": (PI, 0), "(π/2,π/2)": (PI / 2, PI / 2), "(π,π/2)": (PI, PI / 2), "M": (PI, PI)}
    for k, q in K.items():
        e = A[(A.route == "exact") & (A.k == k)].omega.iloc[0]; n = A[(A.route == "PP-NQS") & (A.k == k)].iloc[0]
        rows.append(("sq4", e, n.omega, n.sd, _sig0(os.path.join(AD, "sig_exact.csv"), *q)))
    # 4x4 J1-J2 (J2 = 0.2, 0.5): PP-NQS vs the exact time evolution, same window. Rank 2 on the C4v-star-averaged signal
    # (superres/exact4_star.jl): the sampled signals of one star differ only by Monte Carlo noise, so they are averaged first.
    E = pd.read_csv(os.path.join(H, "superres", "exact4", "star_lines.csv")); E = E[np.isclose(E["T"], 0.30)]
    for sysn in ("j1j2_02",):
        for _, r in E[(E.sys == sysn) & (E.src == "ppnqs")].iterrows():
            x = E[(E.sys == sysn) & (E.src == "exact") & np.isclose(E.kx, r.kx) & np.isclose(E.ky, r.ky)]
            if len(x): rows.append((sysn + "_4", x.omega.iloc[0], r.omega, np.nan,
                                    _sig0(os.path.join(H, "superres", "exact4", f"{sysn}_exact_signals.csv"), r.kx, r.ky)))
    # J2 = 0.5: alpha = 8 x pair-product state, 4 tasks x 2000 = 8000 samples per channel (benchmarks/mps_pp/acc_j1j2_pp_n4),
    # vs the exact time evolution of the exact ground state, same rank-2 fit on t <= 0.30
    AJ = os.path.join(STUDY, "benchmarks/mps_pp", os.environ.get("ACC_J205", "acc_j1j2_pp_x14z16"))   # user 2026-11-24: use the 14 xx / 16 zz task fit (28000 / 32000 samples)
    A = pd.read_csv(os.path.join(AJ, "acc_lines.csv"))
    print("accuracy: J2 = 0.5 4x4 from", os.path.basename(AJ))
    for k, q in K.items():
        e = A[(A.route == "exact") & (A.k == k)].omega.iloc[0]; n = A[(A.route == "PP-NQS") & (A.k == k)].iloc[0]
        rows.append(("j1j2_05_4", e, n.omega, n.sd, _sig0(os.path.join(AJ, "sig_exact.csv"), *q)))
    # 4x4 J1-J2 J2 = 0.3 (user 2026-11-23): alpha = 8 state, 8 tasks per channel (benchmarks/mps_pp/cmp4_j1j2_03 -> acc_j1j2_03), same fit
    AJ3 = os.path.join(STUDY, "benchmarks/mps_pp", "acc_j1j2_03"); A = pd.read_csv(os.path.join(AJ3, "acc_lines.csv"))
    for k, q in K.items():
        e = A[(A.route == "exact") & (A.k == k)].omega.iloc[0]; n = A[(A.route == "PP-NQS") & (A.k == k)].iloc[0]
        rows.append(("j1j2_03_4", e, n.omega, n.sd, _sig0(os.path.join(AJ3, "sig_exact.csv"), *q)))
    # 16-site Heisenberg bilayer, two tilted sqrt8 layers (user 2026-11-23; benchmarks/mps_pp/accuracy_tbilayer16.py), if fitted
    TB = os.path.join(STUDY, "benchmarks/mps_pp", os.environ.get("ACC_TB16", "acc_tbilayer16_w10_nqs"), "acc_lines.csv")   # 1e-6 + w10, all 4 xx + 4 zz tasks (8 000 samples), t <= 0.30 (user 2026-11-25)
    if os.path.isfile(TB):
        B = pd.read_csv(TB)
        for k in B.k.unique():
            e = B[(B.route == "exact") & (B.k == k)].iloc[0]; n = B[(B.route == "PP-NQS") & (B.k == k)].iloc[0]
            if np.isfinite(e.omega) and np.isfinite(n.omega): rows.append(("tbil16", e.omega, n.omega, n.sd, e.S))
    # 4x4 TFIM at g_c (user 2026-11-23): C^zz, PP-NQS 80 000 samples vs exact dynamics, same fit (benchmarks/mps_pp/accuracy_tfim4.py)
    T4 = pd.read_csv(os.path.join(STUDY, "benchmarks/mps_pp", "acc_tfim4", "acc_lines.csv"))
    for k in T4.k.unique():
        e = T4[(T4.route == "exact") & (T4.k == k)].iloc[0]; n = T4[(T4.route == "PP-NQS") & (T4.k == k)].iloc[0]
        rows.append(("tfim4", e.omega, n.omega, n.sd, e.S))
    # (8x8 square vs PP-QMC removed 2026-11-21: only literature QMC in this paper; own QMC kept for another project)
    # 6x6 J1-J2 J2 = 0.5: PP-NQS vs the lowest exact Lanczos peak of the same cluster
    c = pb.SYS["j1j2_05_6"]; D = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_lines.csv")); seen = set()
    for _, r in D.iterrows():
        ref = pb.ref_lines(c, r.kx, r.ky); kk = pf.key(r.kx, r.ky)
        if ref and kk not in seen and np.isfinite(r["w1.2"]):
            seen.add(kk); rows.append(("j1j2_05_6", min(ref), r["w1.2"], r["sd1.2"], r.S))
    return pd.DataFrame(rows, columns=["set", "ref", "w", "sd", "S"])

ACC_STYLE = {"tfim4": (ps.OURS, "s", r"TFIM"),          # 4x4 vs exact dynamics unless stated (user 2026-11-23: labels without 4x4)
             "sq4": (ps.OURS, "o", r"2D Heisenberg"),
             "tbil16": (ps.OURS, "D", r"Heisenberg bilayer"),
             "j1j2_02_4": (ps.OURS, "^", r"$J_1$–$J_2$, $J_2/J_1=0.2$"),
             "j1j2_03_4": (ps.OURS, "<", r"$J_1$–$J_2$, $J_2/J_1=0.3$"),
             "j1j2_05_4": (ps.OURS, "v", r"$J_1$–$J_2$, $J_2/J_1=0.5$")}   # 6x6 vs Lanczos removed (user 2026-11-23: discussed with the J1-J2 bands)

def fig_accuracy(row=False, name="fig_accuracy"):
    D = accuracy_pairs(); D.to_csv(os.path.join(pb.OUT, "accuracy_pairs.csv"), index=False)
    if row:   # side by side (user 2026-11-23: fig_accuracy_row)
        fig, (a, b) = plt.subplots(1, 2, figsize=(5.4, 2.7), gridspec_kw=dict(wspace=0.42))
    else:     # stacked: two square panels of equal size
        fig, (a, b) = plt.subplots(2, 1, figsize=(2.55, 5.0), gridspec_kw=dict(hspace=0.32))
    lim = (0, 3.0); xx = np.linspace(*lim, 2)   # panel (a): PP-NQS line against reference line (user 2026-11-23); inset: full range with the TFIM
    (a.plot(xx, xx - 0.1, xx, xx + 0.1, color=ps.INK2, ls="--", lw=0.6, zorder=1) if os.environ.get("NOGREY") == "1" else a.fill_between(xx, xx - 0.1, xx + 0.1, color=ps.GRID, alpha=0.6, lw=0, zorder=0)); a.plot(xx, xx, color=ps.INK2, lw=0.8, zorder=1)
    ins = a.inset_axes([0.58, 0.07, 0.38, 0.38]); xi = np.linspace(0, 10.5, 2)
    (ins.plot(xi, xi - 0.1, xi, xi + 0.1, color=ps.INK2, ls="--", lw=0.5, zorder=1) if os.environ.get("NOGREY") == "1" else ins.fill_between(xi, xi - 0.1, xi + 0.1, color=ps.GRID, alpha=0.6, lw=0, zorder=0)); ins.plot(xi, xi, color=ps.INK2, lw=0.6, zorder=1)
    for s_, (col, mk, lab) in ACC_STYLE.items():
        q = D[D.set == s_]
        if q.empty: continue   # no legend entry for systems without data yet (e.g. 16-site bilayer still running)
        ins.plot(q.ref, q.w, mk, ms=2.6, color=col, mec="white", mew=0.3, zorder=3)
        a.errorbar(q.ref, q.w, yerr=q.sd, fmt=mk, ms=4.2, color=col, mec="white", mew=0.4, elinewidth=0.8, zorder=3)
        b.plot(q.S, (q.w - q.ref).abs(), mk, ms=4.2, color=col, mec="white", mew=0.4, label=lab, zorder=3)   # |difference|: no error bars (they belong to the full value, panel a)
    a.set_xlim(*lim); a.set_ylim(*lim); a.set_box_aspect(1); b.set_box_aspect(1); a.set_xlabel(r"reference line, $\omega_{\rm ref}\,/\,J$"); a.set_ylabel(r"PP-NQS line, $\omega\,/\,J$")
    ins.set_xlim(0, 10.5); ins.set_ylim(0, 10.5); ins.set_aspect("equal"); ins.set_xticks([0, 5, 10]); ins.set_yticks([0, 5, 10])
    ins.tick_params(labelsize=5.2, length=2, pad=1); ins.grid(False); ins.set_facecolor("white")
    ins.add_patch(plt.Rectangle((0, 0), 3, 3, fill=False, ec=ps.INK2, lw=0.5, ls="--", zorder=4))
    ins.text(0.5, 0.97, "full range", transform=ins.transAxes, ha="center", va="top", fontsize=5.2)
    b.legend( loc="upper right", fontsize=5.0, handletextpad=0.3, borderaxespad=0.3, framealpha=0.9)
    b.set_xscale("log"); b.axhline(0.1, color=ps.INK2, ls=":", lw=0.8); b.set_ylim(-0.1, 0.5)
    c_ = np.nanmedian((D.w - D.ref).abs() * np.sqrt(D.S)); Sx = np.geomspace(0.12, 22, 50)   # Lex 2026-11-29: guide for the sampling scaling
    b.plot(Sx, c_ / np.sqrt(Sx), color=ps.INK2, ls="--", lw=0.8, zorder=1, label=r"$\propto S(\mathbf{k})^{-1/2}$")
    b.set_xlabel(r"$S(\mathbf{k})$"); b.set_ylabel(r"$|\omega-\omega_{\rm ref}|\,/\,J$")
    from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
    b.xaxis.set_major_locator(FixedLocator([0.2, 0.5, 1, 2, 5, 10])); b.xaxis.set_major_formatter(FixedFormatter(["0.2", "0.5", "1", "2", "5", "10"]))
    b.xaxis.set_minor_locator(NullLocator()); b.set_xlim(0.12, 22)
    for ax_, l_ in ((a, "a"), (b, "b")):
        ax_.text(0.0, 1.03, rf"$\bf{{({l_})}}$", transform=ax_.transAxes, ha="left", va="bottom", fontsize=7.3); ax_.tick_params(labelsize=6.6)
    if row:   # larger text for the side-by-side version (user 2026-11-23: read at half-page width)
        for ax_ in (a, b):
            ax_.tick_params(labelsize=8.4); ax_.xaxis.label.set_size(10); ax_.yaxis.label.set_size(10)
            for t_ in ax_.texts: t_.set_fontsize(9.5)
        ins.tick_params(labelsize=6.8); [t_.set_fontsize(6.8) for t_ in ins.texts]
        b.legend(loc="upper right", fontsize=7.0, handletextpad=0.3, borderaxespad=0.3, framealpha=0.9, labelspacing=0.3)
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, f"{name}.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=220, bbox_inches="tight")
    plt.close(fig); print(D.assign(d=(D.w - D.ref)).round(3).to_string(index=False))

def fig_fss():
    """(a) square S(π,π)/N vs QMC (Sandvik 1997); (b) Shastry-Sutherland S(M)/N; (c) TFIM S(Γ) vs the CNN. Only literature references
    (2026-11-21: the PP-QMC point and the bilayer panel against our own SSE QMC are removed)."""
    STYLE = os.environ.get("FSS_STYLE", "row")          # grid: 2x2, axes from 0 | row: 1x4, y auto, x from 0
    NOSS = os.environ.get("FSS_NO_SS", "0") == "1"       # user 2026-11-23: Shastry-Sutherland moved to the appendix -> 3 panels
    if NOSS:
        fig, ax3 = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL * 0.8, 2.15), gridspec_kw=dict(wspace=0.5))
        a, c, d = ax3; b = fig.add_axes([0, 0, 0.001, 0.001]); ax = (a, c, d)
    elif STYLE == "grid":
        fig, ax = plt.subplots(2, 2, figsize=(ps.WIDTH_1COL * 1.25, 4.2), gridspec_kw=dict(wspace=0.55, hspace=0.62)); ax = ax.ravel()
    else:
        fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.15), gridspec_kw=dict(wspace=0.58))
    if not NOSS: a, b, c, d = ax
    SV = pd.DataFrame(dict(L=[6, 8, 10, 12, 14, 16], S=[2.51799, 3.7939, 5.3124, 7.0780, 9.090, 11.352]))
    B8 = pd.read_csv(os.path.join(H, "..", "heisenberg_sizes", "ppqmc8", "bands_compare.csv")); B8 = B8[np.isclose(B8.tJ, 1.2)]
    S8n = B8[(B8.method == "nqs") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]
    D10 = pd.read_csv(os.path.join(H, "square", "sq10", "sq10_100k_lines.csv")); S10 = D10[(D10.m == 5) & (D10.n == 5)].S.iloc[0]   # 106k samples
    # 4x4 and 6x6 PP-NQS: t = 0 of the C_iso signals behind fig_square_heatmaps_sizes (appendix); 4x4 exact: our Lanczos, S/N = 0.092176
    def s0(f, N):
        q = pd.read_csv(os.path.join(H, "out", f)); q = q[(q.real == 0) & (q.t.round(4) == 0) & np.isclose(q.kx, PI) & np.isclose(q.ky, PI)]
        return q.Re.iloc[0] / 4 / N
    S4, S6 = s0("sq4s_t0.30_signals.csv", 16), s0("sq6s_t0.35_signals.csv", 36)
    a.plot(np.r_[1 / 4, 1 / SV.L], np.r_[0.092176, SV.S / SV.L ** 2], ps.MK["ref"] + "-", color=ps.ON_REF, mfc="white", ms=3.8, lw=0.9)
    a.plot([1 / 4, 1 / 6, 1 / 8, 1 / 10], [S4, S6, S8n.S / 4 / 64, S10 / 4 / 100], ps.MK["ours"] + "-", color=ps.OURS, ms=4.2, mec="white", mew=0.4, lw=0.9)
    a.set_xlim(0, 0.27); a.set_ylim(bottom=0); a.set_xlabel(r"$1/L$"); a.set_ylabel(r"$S(\pi,\pi)/N$"); tag(a, "square")
    T = pd.read_csv(os.path.join(H, "fss", "ss_fss.csv")); T["jp"] = T.jp.astype(float)
    for jp, mk, col in ((0.72, "D", "#6250d6"), (0.80, "^", "#2e2273")):
        q = T[np.isclose(T.jp, jp)]; nq = q[q.src == "PP-NQS"].sort_values("L"); ex = q[q.src == "4×4 exact"]
        xs_ = np.r_[1 / ex.L.values, 1 / nq.L.values]; ys_ = np.r_[ex.SMN.values, nq.SMN.values]; o = np.argsort(xs_)
        b.plot(xs_[o], ys_[o], "-", color=col, lw=0.9)
        b.errorbar(1 / nq.L, nq.SMN, nq.SMN_sd, fmt=mk, color=col, ms=4.2, mec="white", mew=0.4, elinewidth=0.8, label=rf"$J'/J={jp:.2f}$")
        b.plot(1 / ex.L, ex.SMN, mk, ms=4.4, mfc="white", mec=col, mew=1.1)
    b.set_xlim(0, 0.27); b.set_ylim(bottom=0); b.set_xlabel(r"$1/L$"); b.set_ylabel(r"$S(M)/N$"); b.legend(loc="upper left", fontsize=5.8, handletextpad=0.3)
    tag(b, "Shastry–Sutherland")
    TF = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/TFIM")
    cn = "label,L,nch,tmax,rank,gap,gap_err,w_gap,dom,dom_err,resid,S0,S0_err,m1,m1_err".split(",")
    G = pd.concat([pd.read_csv(f"{TF}/analysis/gap_scan_jk.csv", names=cn), pd.read_csv(f"{TF}/analysis/gap_scan_jk_L30_rerun.csv", names=cn),
                   pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/analysis_2026-11-08/tfim/gap_scan_jk_L20.csv"), names=cn)])
    G = G[(G.tmax == 0.5) & (G["rank"] == 1) & G.label.isin(["new_8", "new_12", "new_16", "L20_w6", "new_24_t1", "rerun_30"])].sort_values("L")
    lit = pd.read_csv(f"{TF}/analysis/lit_tfim.csv"); eta = 0.0363
    A_ = np.mean(G[G.L.isin([8, 12])].S0 / G[G.L.isin([8, 12])].L ** (1 - eta)); LL = np.linspace(6, 32, 50)
    c.plot(LL, A_ * LL ** (1 - eta), color=ps.INK2, ls="--", lw=0.8)
    c.plot(lit.L, lit.S0, ps.MK["ref"], color=ps.ON_REF, mfc="white", ms=4.2, mew=1.0)
    c.errorbar(G.L, G.S0, G.S0_err, fmt=ps.MK["ours"], color=ps.OURS, ms=4.2, mec="white", mew=0.4)
    c.set_xlim(left=0); c.set_ylim(bottom=0); c.set_xlabel(r"$L$"); c.set_ylabel(r"$S^{zz}(\Gamma)$"); tag(c, r"TFIM, $g_c$")
    # (d) square bilayer J_perp = J: staggered structure factor S(pi,pi,pi)/N (z component, S units) against 1/L, PP-NQS only
    # (k_z = pi channel at M, t = 0: C(M)/(4N), task bootstrap; bilayer_analysis/). No reference: our own SSE QMC is not used in this paper.
    NB = pd.read_csv(os.path.join(H, "..", "bilayer_analysis", "bilayer_Sstag_fss.csv"))
    d.errorbar(1 / NB.L, NB.S_N, NB.S_N_sd, fmt=ps.MK["ours"] + "-", color=ps.OURS, ms=4.2, mec="white", mew=0.4, lw=0.9, elinewidth=0.8)
    d.set_xlim(0, 0.18); d.set_ylim(bottom=0); d.set_xlabel(r"$1/L$"); d.set_ylabel(r"$S(\pi,\pi,\pi)/N$"); tag(d, "bilayer")
    if STYLE != "grid":                                   # y range from the data; 1/L axes still start at 0
        for ax_ in (a, b, c, d): ax_.set_ylim(auto=True); ax_.relim(); ax_.autoscale(axis="y")
        c.set_xlim(2, 33)
        if os.environ.get("FSS_LOGY", "0") == "1":       # log y for the structure factors (a, b, d): relative size dependence
            from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter
            for ax_, lim, tk in ((a, (0.02, 0.1), [0.02, 0.03, 0.05, 0.1]), (b, (0.1, 0.4), [0.1, 0.2, 0.3, 0.4]), (d, (0.02, 0.1), [0.02, 0.03, 0.05, 0.1])):
                ax_.set_yscale("log"); ax_.set_ylim(*lim)
                ax_.yaxis.set_major_locator(FixedLocator(tk)); ax_.yaxis.set_major_formatter(FixedFormatter([f"{v:g}" for v in tk]))
                ax_.yaxis.set_minor_formatter(NullFormatter())
    if NOSS: b.remove()
    for a_, l_ in zip(ax, "abcd"):
        a_.tick_params(labelsize=6.4); heading(a_, l_); a_.xaxis.label.set_size(7.5); a_.yaxis.label.set_size(7.5)
    hl = [Line2D([], [], color=ps.OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS"),
          Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4, mfc="white",
                 label="reference (QMC; exact $4\\times4$; CNN)" if NOSS else "reference (QMC; 16-site exact; CNN)")]
    if STYLE == "grid":                                   # y from 0, top just above the data
        for ax_ in (a, b, c, d):
            hi = max(np.nanmax(l.get_ydata()) for l in ax_.get_lines() if len(l.get_ydata()))
            ax_.set_ylim(0, hi * 1.12)
        fig.subplots_adjust(top=0.91)
        fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 0.95), ncol=2, fontsize=6.4, frameon=False)
    else:
        fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 1.05), ncol=2, fontsize=6.4, frameon=False)
    os.makedirs(OUT, exist_ok=True)
    sfx = "" if os.environ.get("FSS_OUT", "") == "" else "_" + os.environ["FSS_OUT"]
    fig.savefig(os.path.join(OUT, f"fig_fss{sfx}.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, f"fig_fss{sfx}.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def fig_bilayer10(win="0.30"):
    """user 2026-11-29: stand-alone 2x10x10 bilayer figure, k_z = 0 and k_z = pi, one file per fit window (BIL10WIN):
    main/fig_bilayer10_t030 and main/fig_bilayer10_t035."""
    global BAND_ERR; BAND_ERR = False; os.environ["BIL10WIN"] = win
    os.environ["BIL10TAG"] = "bil10iso035" if win == "0.35" else "bil10iso"   # t <= 0.35 pool: tasks reaching 0.35 (21 xx / 75 zz, 29 Nov)
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.62, 2.4), gridspec_kw=dict(wspace=0.28))
    p_bilayer(ax[0], "Cplus"); im = p_bilayer(ax[1], "Cminus")
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    for a_ in ax: a_.text(0.97, 0.03, rf"$t\leq{win}$", transform=a_.transAxes, ha="right", va="bottom", fontsize=6.6, color=ps.INK)
    _finish(fig, list(ax), "ab", im, f"fig_bilayer10_t{win.replace('.', '')}", legend_y=0.97, zero_label=r"$\Gamma$ (no weight)")

FIGS = {"overview": fig_overview, "signfree": fig_signfree, "bilayer_sizes": fig_bilayer_sizes, "frustrated": fig_frustrated, "frustrated_v2": fig_frustrated_v2, "accuracy": fig_accuracy, "accuracy_row": lambda: fig_accuracy(row=True, name="fig_accuracy_row" + os.environ.get("SFX", "")), "fss": fig_fss, "bands_j1j2": fig_bands_j1j2, "fss3": fig_fss3, "ss_appendix": fig_ss_appendix, "bilayer10_t030": lambda: fig_bilayer10("0.30"), "bilayer10_t035": lambda: fig_bilayer10("0.35")}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(FIGS):
        FIGS[n](); print("wrote", n)
