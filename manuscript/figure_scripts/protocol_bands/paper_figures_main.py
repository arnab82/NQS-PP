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
PI = np.pi; WIN = pf.WIN; ps.apply()
OUT = os.path.join(ps.FIGROOT, "main")

HEAD = {}
def tag(a, text): HEAD.setdefault(id(a), [None, None])[0] = text          # system (line 1 of the heading)
def ref_note(a, text, loc=None): HEAD.setdefault(id(a), [None, None])[1] = text.replace("\n", " ")   # reference (line 2)
def heading(a, letter):
    sysname, ref = HEAD.get(id(a), ["", ""])
    a.text(0.0, 1.03, rf"$\bf{{({letter})}}$ " + (sysname or ""), transform=a.transAxes, ha="left", va="bottom", fontsize=7.3, color=ps.INK)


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
    OMe = np.linspace(0, 11, 221); OM = 0.5 * (OMe[1:] + OMe[:-1]); Z = np.zeros((len(OM), len(path))); dom = []
    for i, (m, n) in enumerate(path):
        p = po[(np.abs(po.kx - k(m)) < 1e-4) & (np.abs(po.ky - k(n)) < 1e-4)]
        p = p[(p.weight > 1e-3 * p.weight.sum()) & (p.omega > -1) & (p.omega < 14)]
        for om, wt in zip(p.omega, p.weight): Z[:, i] += wt * np.exp(-0.5 * ((OM - om) / 0.15) ** 2)
        Z[:, i] /= max(Z[:, i].max(), 1e-12); dom.append(p.omega.values[np.argmax(p.weight.values)] if len(p) else np.nan)
    x = np.arange(len(path)); a.set_facecolor(ps.HEAT_BG)
    a.pcolormesh(np.r_[x - 0.5, x[-1] + 0.5], OMe, Z, cmap=ps.SEQ, shading="flat", rasterized=True)
    pf.connect(a, x, dom, lw=0.8); a.plot(x[::2], np.array(dom)[::2], ps.MK["ours"], ms=2.6, color=ps.ON_OURS, mec="white", mew=0.3, zorder=4)
    ps.kpath(a, [0, L // 2, L, len(path) - 1], ["Γ", "X", "M", "Γ"]); a.set_ylim(0, 11)
    tag(a, r"TFIM, $g_c$, $30\times30$"); ref_note(a, "vs CNN: Fig. 3")

def p_square(a):
    P8 = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/poles/nqs_tJ1.2_boot_r2.csv"))
    im, xs, ticks, low = pf.heat_poles(a, P8, 8, pb.GXM, 3.2)
    isg = np.array([(m % 8, n % 8) == (0, 0) for m, n in pb.path_points(8, pb.GXM)[0]])
    B = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/bands_compare.csv")); B = B[(B.tJ.astype(str) == WIN) & (B.method == "qmc")]
    lk = {pf.key(r.kx, r.ky): r.omega for _, r in B.iterrows()}
    pts = pb.path_points(8, pb.GXM)[0]; q = np.array([np.nan if (m % 8, n % 8) == (0, 0) else lk.get(pf.key(2 * PI * m / 8, 2 * PI * n / 8), np.nan) for m, n in pts])
    a.plot(xs[~isg], q[~isg], ps.MK["ref"], ms=4.2, mfc="none", mec=ps.ON_REF, mew=1.0, zorder=5)
    ours(a, xs, low, isg); ps.kpath(a, ticks, pb.GXML); a.set_ylim(0, 3.2)
    tag(a, r"square, $8\times8$"); ref_note(a, "◇ PP-QMC, same $W(t)$")
    return im

def p_bilayer(a, ch):
    D = os.path.join(H, "..", "bilayer_analysis", "c8l4_8x8", pf.BIL_POLES); P = pd.read_csv(os.path.join(D, f"bilayer_8_{ch}_boot_r2.csv"))
    im, xs, ticks, low = pf.heat_poles(a, P, 8, pb.GXM, 3.6)
    isg = np.array([(m % 8, n % 8) == (0, 0) for m, n in pb.path_points(8, pb.GXM)[0]])
    if ch == "Cminus":
        g = P[(P.real == 0) & np.isclose(P.kx, 0, atol=1e-4) & np.isclose(P.ky, 0, atol=1e-4)]; low[isg] = pb.lowest(g)
    Q = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv") \
        if os.path.isfile("/Users/arnab/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv") \
        else pd.read_csv(os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, 0.0 if ch == "Cplus" else PI)].sort_values("i"); f = seg_map(ticks)
    a.plot(f(q.i.values), q.value, "-", color=ps.ON_REF, lw=0.9, zorder=3)
    if ch == "Cplus": ours(a, xs, low, isg)
    else: ours(a, xs, low, np.zeros(len(xs), bool), gamma_zero=False)
    ps.kpath(a, ticks, pb.GXML); a.set_ylim(0, 3.6)
    tag(a, r"bilayer, " + (r"$k_z=0$" if ch == "Cplus" else r"$k_z=\pi$"))
    ref_note(a, "— QMC [Lohöfer et al. 2015]")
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
    note = "-- / ⋯ VMC, $J_2=0$ / 0.3 [F&B 2018]" if ref == "vmc02" else \
           "◇ Lanczos, same cluster [F&B 2018]"
    ref_note(a, note, "lower right" if ref == "lanczos" else "upper right")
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

def _finish(fig, axes, letters, im, name, j1j2_axes=(), legend_y=1.0, zero_label="zero mode"):
    for a, l_ in zip(axes, letters):
        a.grid(False); heading(a, l_); a.tick_params(labelsize=6.6)
        a.yaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 5, 10]))
        lg = a.get_legend()
        if lg: lg.remove()
    for a in j1j2_axes:    # J1-J2 path: Σ = (π/2,π/2), X' = (0,π)
        a.set_xticklabels([{"(π/2,π/2)": "Σ", "(0,π)": "X′"}.get(l_, l_) for l_ in pb.SYS["j1j2_02_8"]["labels"]], fontsize=6.6)
    hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, label=zero_label),
          Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4, mfc="white", label="reference (see caption)")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.46, legend_y), ncol=3, fontsize=6.6, frameon=False)
    cb = fig.colorbar(im, ax=list(axes), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, f"{name}.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

def fig_signfree():
    """sign-problem-free models, each against an unbiased reference (QMC) on the same or a larger cluster"""
    fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.25), gridspec_kw=dict(wspace=0.28))
    p_tfim(ax[0]); p_square(ax[1]); p_bilayer(ax[2], "Cplus"); im = p_bilayer(ax[3], "Cminus")
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, ax, "abcd", im, "fig_bands_signfree", legend_y=0.97, zero_label="Goldstone mode")

def fig_frustrated():
    """frustrated models (QMC sign problem): Shastry-Sutherland at three couplings (top), J1-J2 at J2 = 0.2 and 0.5 (bottom)"""
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 4.3)); gs = fig.add_gridspec(2, 6, wspace=0.9, hspace=0.42)
    top = [fig.add_subplot(gs[0, 2 * i:2 * i + 2]) for i in range(3)]; bot = [fig.add_subplot(gs[1, 0:3]), fig.add_subplot(gs[1, 3:6])]
    p_ss(top[0], "0.63"); p_ss(top[1], "0.72"); im = p_ss(top[2], "0.80")
    p_j1j2(bot[0], "j1j2_02_8", "vmc02", r"$J_1$–$J_2$, $J_2=0.2$, $8\times8$"); p_j1j2(bot[1], "j1j2_05_6", "lanczos", r"$J_1$–$J_2$, $J_2=0.5$, $6\times6$")
    for a in top[1:]: a.set_yticklabels([])
    top[0].set_ylabel(r"$\omega\,/\,J$"); bot[0].set_ylabel(r"$\omega\,/\,J$")
    _finish(fig, top + bot, "abcde", im, "fig_bands_frustrated", j1j2_axes=bot, legend_y=0.93, zero_label="soft mode")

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
    AJ = os.path.join(STUDY, "benchmarks/mps_pp", "acc_j1j2_pp_n4"); A = pd.read_csv(os.path.join(AJ, "acc_lines.csv"))
    for k, q in K.items():
        e = A[(A.route == "exact") & (A.k == k)].omega.iloc[0]; n = A[(A.route == "PP-NQS") & (A.k == k)].iloc[0]
        rows.append(("j1j2_05_4", e, n.omega, n.sd, _sig0(os.path.join(AJ, "sig_exact.csv"), *q)))
    # 8x8 square: PP-NQS vs PP-QMC on the same W(t)
    B = pd.read_csv(os.path.join(H, "..", "heisenberg_sizes", "ppqmc8", "bands_compare.csv")); B = B[np.isclose(B.tJ, 1.2)]
    for _, n in B[B.method == "nqs"].iterrows():
        q = B[(B.method == "qmc") & np.isclose(B.kx, n.kx) & np.isclose(B.ky, n.ky)]
        if len(q): rows.append(("sq8", q.omega.iloc[0], n.omega, np.hypot(n.sd, q.sd.iloc[0]), n.S))
    # 6x6 J1-J2 J2 = 0.5: PP-NQS vs the lowest exact Lanczos peak of the same cluster
    c = pb.SYS["j1j2_05_6"]; D = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_lines.csv")); seen = set()
    for _, r in D.iterrows():
        ref = pb.ref_lines(c, r.kx, r.ky); kk = pf.key(r.kx, r.ky)
        if ref and kk not in seen and np.isfinite(r["w1.2"]):
            seen.add(kk); rows.append(("j1j2_05_6", min(ref), r["w1.2"], r["sd1.2"], r.S))
    return pd.DataFrame(rows, columns=["set", "ref", "w", "sd", "S"])

ACC_STYLE = {"sq4": (ps.OURS, "o", r"square $4\times4$ vs exact dynamics"),
             "j1j2_02_4": (ps.OURS, "^", r"$J_1$–$J_2$ 0.2, $4\times4$ vs exact dynamics"),
             "j1j2_05_4": (ps.OURS, "v", r"$J_1$–$J_2$ 0.5, $4\times4$ vs exact dynamics"),
             "sq8": (ps.REF, "s", r"square $8\times8$ vs PP-QMC, same $W(t)$"),
             "j1j2_05_6": (ps.ALT, "D", r"$J_1$–$J_2$ 0.5, $6\times6$ vs exact Lanczos")}

def fig_accuracy():
    D = accuracy_pairs(); D.to_csv(os.path.join(pb.OUT, "accuracy_pairs.csv"), index=False)
    fig, (a, b) = plt.subplots(2, 1, figsize=(ps.WIDTH_1COL, 4.6), gridspec_kw=dict(hspace=0.42))
    lim = (0, 3.0); xx = np.linspace(*lim, 2)
    a.fill_between(xx, xx - 0.1, xx + 0.1, color=ps.GRID, alpha=0.6, lw=0, zorder=0); a.plot(xx, xx, color=ps.INK2, lw=0.8, zorder=1)
    for s_, (col, mk, lab) in ACC_STYLE.items():
        q = D[D.set == s_]
        a.errorbar(q.ref, q.w, yerr=q.sd, fmt=mk, ms=4.2, color=col, mec="white", mew=0.4, elinewidth=0.8, zorder=3)
        b.plot(q.S, (q.w - q.ref).abs(), mk, ms=4.2, color=col, mec="white", mew=0.4, label=lab, zorder=3)   # |difference|: no error bars (they belong to the full value, panel a)
    a.set_xlim(*lim); a.set_ylim(*lim); a.set_aspect("equal"); a.set_xlabel(r"reference line, $\omega\,/\,J$"); a.set_ylabel(r"PP-NQS line, $\omega\,/\,J$")
    b.legend( loc="upper right", fontsize=5.4, handletextpad=0.3, borderaxespad=0.3, framealpha=0.9)
    b.set_xscale("log"); b.axhline(0.1, color=ps.INK2, ls=":", lw=0.8); b.set_ylim(-0.1, 0.5)
    b.set_xlabel(r"static structure factor $S(\mathbf{k})=C(\mathbf{k},0)$"); b.set_ylabel(r"$|\omega-\omega_{\rm ref}|\,/\,J$")
    from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
    b.xaxis.set_major_locator(FixedLocator([0.2, 0.5, 1, 2, 5, 10])); b.xaxis.set_major_formatter(FixedFormatter(["0.2", "0.5", "1", "2", "5", "10"]))
    b.xaxis.set_minor_locator(NullLocator()); b.set_xlim(0.12, 22)
    for ax_, l_ in ((a, "a"), (b, "b")):
        ax_.text(0.0, 1.03, rf"$\bf{{({l_})}}$", transform=ax_.transAxes, ha="left", va="bottom", fontsize=7.3); ax_.tick_params(labelsize=6.6)
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, "fig_accuracy.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, "fig_accuracy.png"), dpi=220, bbox_inches="tight")
    plt.close(fig); print(D.assign(d=(D.w - D.ref)).round(3).to_string(index=False))

def fig_fss():
    """(a) square S(π,π)/N vs QMC; (b) Shastry-Sutherland S(M)/N; (c) TFIM S(Γ) vs the CNN; (d) bilayer S(π,π,π)/N vs our SSE QMC"""
    fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.15), gridspec_kw=dict(wspace=0.58))
    a, b, c, d = ax
    SV = pd.DataFrame(dict(L=[6, 8, 10, 12, 14, 16], S=[2.51799, 3.7939, 5.3124, 7.0780, 9.090, 11.352]))
    B8 = pd.read_csv(os.path.join(H, "..", "heisenberg_sizes", "ppqmc8", "bands_compare.csv")); B8 = B8[np.isclose(B8.tJ, 1.2)]
    S8n = B8[(B8.method == "nqs") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]
    S8q = B8[(B8.method == "qmc") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]
    D10 = pd.read_csv(os.path.join(H, "square", "sq10", "sq10_lines.csv")); S10 = D10[(D10.m == 5) & (D10.n == 5)].S.iloc[0]
    a.plot(1 / SV.L, SV.S / SV.L ** 2, ps.MK["ref"] + "-", color=ps.ON_REF, mfc="white", ms=3.8, lw=0.9)
    a.errorbar([1 / 8], [S8q.S / 4 / 64], [S8q.S_sd / 4 / 64], fmt=ps.MK["ref2"], color=ps.REF, ms=4.2)
    a.plot([1 / 8, 1 / 10], [S8n.S / 4 / 64, S10 / 4 / 100], ps.MK["ours"] + "-", color=ps.OURS, ms=4.2, mec="white", mew=0.4, lw=0.9)
    a.set_xlim(0, 0.18); a.set_xlabel(r"$1/L$"); a.set_ylabel(r"$S(\pi,\pi)/N$"); tag(a, "square")
    T = pd.read_csv(os.path.join(H, "fss", "ss_fss.csv")); T["jp"] = T.jp.astype(float)
    for jp, mk, col in ((0.72, "D", "#6250d6"), (0.80, "^", "#2e2273")):
        q = T[np.isclose(T.jp, jp)]; nq = q[q.src == "PP-NQS"].sort_values("L"); ex = q[q.src == "4×4 exact"]
        xs_ = np.r_[1 / ex.L.values, 1 / nq.L.values]; ys_ = np.r_[ex.SMN.values, nq.SMN.values]; o = np.argsort(xs_)
        b.plot(xs_[o], ys_[o], "-", color=col, lw=0.9)
        b.errorbar(1 / nq.L, nq.SMN, nq.SMN_sd, fmt=mk, color=col, ms=4.2, mec="white", mew=0.4, elinewidth=0.8, label=rf"$J'/J={jp:.2f}$")
        b.plot(1 / ex.L, ex.SMN, mk, ms=4.4, mfc="white", mec=col, mew=1.1)
    b.set_xlim(0.07, 0.27); b.set_xlabel(r"$1/L$"); b.set_ylabel(r"$S(M)/N$"); b.legend(loc="upper left", fontsize=5.8, handletextpad=0.3)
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
    c.set_xlabel(r"$L$"); c.set_ylabel(r"$S^{zz}(\Gamma)$"); tag(c, r"TFIM, $g_c$")
    # (d) square bilayer J_perp = J: staggered structure factor S(pi,pi,pi)/N (z component, S units) against 1/L; our SSE QMC
    # (L = 6-12, seeds averaged) and PP-NQS (k_z = pi channel at M, t = 0: C(M)/(4N), task bootstrap; bilayer_analysis/)
    BA = os.path.join(H, "..", "bilayer_analysis"); QS = pd.read_csv(os.path.join(BA, "sse_bilayer_Jp1.csv")).groupby("L").agg(S=("Sstag_per_N", "mean"), e=("err_S", "mean")).reset_index()
    NB = pd.read_csv(os.path.join(BA, "bilayer_Sstag_fss.csv"))
    d.errorbar(1 / QS.L, QS.S, QS.e, fmt=ps.MK["ref"] + "-", color=ps.ON_REF, mfc="white", ms=3.8, lw=0.9, elinewidth=0.8)
    d.errorbar(1 / NB.L, NB.S_N, NB.S_N_sd, fmt=ps.MK["ours"] + "-", color=ps.OURS, ms=4.2, mec="white", mew=0.4, lw=0.9, elinewidth=0.8)
    d.set_xlim(0, 0.18); d.set_xlabel(r"$1/L$"); d.set_ylabel(r"$S(\pi,\pi,\pi)/N$"); tag(d, "bilayer")
    for a_, l_ in zip(ax, "abcd"):
        a_.tick_params(labelsize=6.4); heading(a_, l_); a_.xaxis.label.set_size(7.5); a_.yaxis.label.set_size(7.5)
    hl = [Line2D([], [], color=ps.OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS"),
          Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4, mfc="white", label="reference (QMC; 16-site exact; CNN; SSE QMC)"),
          Line2D([], [], color=ps.REF, marker=ps.MK["ref2"], ms=4, ls="none", label="PP-QMC, same $W(t)$")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 1.05), ncol=3, fontsize=6.4, frameon=False)
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, "fig_fss.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, "fig_fss.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

FIGS = {"overview": fig_overview, "signfree": fig_signfree, "frustrated": fig_frustrated, "accuracy": fig_accuracy, "fss": fig_fss}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(FIGS):
        FIGS[n](); print("wrote", n)
