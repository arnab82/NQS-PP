#!/usr/bin/env python3
"""paper_figures_extra.py -- training, variance–energy, correlation-function and square finite-size figures (paper style).
    python3 paper_figures_extra.py [training varE corr_square corr_bilayer corr_ss corr_j1j2 fss_square]
Training logs (iter, E, err, varE, acc, S2; E and varE are totals in Pauli units) from PP-NQS-cluster-results.
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
import protocol_bands as pb
import matplotlib.pyplot as plt
PI = np.pi; ps.apply()
CR = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results")
# one production state per system: (label, log, N, reference E/N in Pauli units or None, reference name)
STATES = [
    (r"square $10\times10$", f"{CR}/incoming_20261116_tushar/square_10x10_cut2e-6_w8_results/rbm_square_10x10_proj_a8_l4.log.csv", 100,
     -0.671549 * 4, "QMC [Sandvik 1997]"),
    (r"bilayer $8\times8\times2$", f"{CR}/incoming_20261114/bilayer_8x8_Jp1/c8l4/rbm_bilayer_8x8_Jp1_proj_a8_l4.log.csv", 128,
     -0.7886298 * 4, "our SSE QMC"),
    (r"S–S $8\times8$, $J'/J=0.80$", f"{CR}/ShastrySutherland/ss-projected/ss_8x8_jp0.80/c4l4/rbm_ss_8x8_jp0.80_proj_a4_l4.log.csv", 64, None, ""),
    (r"$J_1$–$J_2$ $6\times6$, $J_2=0.5$", f"{CR}/J1-J2/projected_c8l4_pp/6x6_J20.5/c8l4_pp/rbm_j1j2_6x6_J2_0.5_proj_a8_l4.log.csv", 36,
     -0.503810 * 4, "exact [Schulz et al. 1996]"),
    (r"$J_1$–$J_2$ $8\times8$, $J_2=0.5$", f"{CR}/incoming_20261114/8x8_J20.5/c8l4_pp_sp/rbm_j1j2_8x8_J2_0.5_proj_a8_l4.log.csv", 64,
     -1.995544, "RBM+PP [Nomura & Imada 2021]"),
]
def load_log(f, N):
    d = pd.read_csv(f).dropna(subset=["E", "varE"]); d = d[np.isfinite(d.E) & np.isfinite(d.varE)]
    d = d.drop_duplicates("iter", keep="last").sort_values("iter")
    d["e"] = d.E / N; d["v"] = d.varE / N; return d

def fig_training():
    n = len(STATES); fig, ax = plt.subplots(3, n, figsize=(ps.WIDTH_2COL, 4.6), sharex="col", gridspec_kw=dict(hspace=0.12, wspace=0.45))
    for j, (lab, f, N, eref, rname) in enumerate(STATES):
        d = load_log(f, N); sm = lambda s: s.rolling(25, min_periods=1, center=True).median()
        a = ax[0, j]
        if eref is not None:
            rel = (d.e - eref) / abs(eref); a.semilogy(d.iter, np.clip(rel, 1e-5, None), color=ps.OURS, lw=0.5, alpha=0.35)
            a.semilogy(d.iter, np.clip(sm(rel), 1e-5, None), color=ps.OURS, lw=1.3); a.set_ylim(5e-4, 1)
        else:
            a.plot(d.iter, d.e, color=ps.OURS, lw=0.5, alpha=0.35); a.plot(d.iter, sm(d.e), color=ps.OURS, lw=1.3)
            a.set_ylim(d.e.quantile(0.02) - 0.02, d.e.iloc[: max(len(d) // 10, 5)].median())
        a.set_title(lab, fontsize=7.2, loc="left")
        b = ax[1, j]; b.semilogy(d.iter, np.clip(d.S2, 1e-3, None), color=ps.ALT, lw=0.5, alpha=0.4)
        b.semilogy(d.iter, np.clip(sm(d.S2), 1e-3, None), color=ps.ALT, lw=1.3); b.set_ylim(5e-3, 30)
        c = ax[2, j]; c.semilogy(d.iter, d.v, color=ps.INK2, lw=0.5, alpha=0.4); c.semilogy(d.iter, sm(d.v), color=ps.INK2, lw=1.3)
        c.set_xlabel("iteration")
        for a_ in (a, b, c): a_.tick_params(labelsize=6.5)
    ax[0, 2].set_ylabel(r"$E/N$", fontsize=7); ax[0, 0].set_ylabel(r"$\Delta E/|E|$", fontsize=8); ax[1, 0].set_ylabel(r"$\langle S^2\rangle$", fontsize=8); ax[2, 0].set_ylabel(r"var$(E)/N$", fontsize=8)
    ps.save(fig, "fig_training")

CRJ, CRS, CRT = f"{CR}/J1-J2/projected_c8l4", f"{CR}/ShastrySutherland/ss-projected", f"{CR}/TFIM/PP-NQS-TFIM-update-2026-11-07"
TUSS = f"{CR}/incoming_20261116_tushar/pp_nqs_10x10_SS_results/ss-projected"
# every production state for the V-score panel: (group, label, log, N)
VSTATES = [
    ("square", r"$10\times10$", STATES[0][1], 100),
    ("bilayer", r"$6\times6\times2$", f"{CR}/incoming_20261111/bilayer-projected/bilayer_6x6_Jp1/c8l4/rbm_bilayer_6x6_Jp1_proj_a8_l4.log.csv", 72),
    ("bilayer", r"$8\times8\times2$", STATES[1][1], 128),
    ("J1–J2", r"$10\times10$, $J_2=0.2$", f"{CRJ}/10x10_J20.2/c8l4/rbm_j1j2_10x10_J2_0.2_proj_a8_l4.log.csv", 100),
    ("J1–J2", r"$12\times12$, $J_2=0.2$", f"{CRJ}/12x12_J20.2/c8l4/rbm_j1j2_12x12_J2_0.2_proj_a8_l4.log.csv", 144),
    ("J1–J2", r"$6\times6$, $J_2=0.5$", STATES[3][1], 36),
    ("J1–J2", r"$8\times8$, $J_2=0.45$", f"{CR}/incoming_20261114/8x8_J20.45/c8l4_pp_sp/rbm_j1j2_8x8_J2_0.45_proj_a8_l4.log.csv", 64),
    ("J1–J2", r"$8\times8$, $J_2=0.5$", STATES[4][1], 64),
    ("J1–J2", r"$8\times8$, $J_2=0.55$", f"{CR}/incoming_20261114/8x8_J20.55/c8l4_pp_sp/rbm_j1j2_8x8_J2_0.55_proj_a8_l4.log.csv", 64),
    ("S–S", r"$6\times6$, $J'/J=0.72$", f"{CRS}/ss_6x6_jp0.72/c4l4/rbm_ss_6x6_jp0.72_proj_a4_l4.log.csv", 36),
    ("S–S", r"$6\times6$, $J'/J=0.80$", f"{CRS}/ss_6x6_jp0.80/c4l4/rbm_ss_6x6_jp0.80_proj_a4_l4.log.csv", 36),
    ("S–S", r"$8\times8$, $J'/J=0.72$", f"{CRS}/ss_8x8_jp0.72/c4l4/rbm_ss_8x8_jp0.72_proj_a4_l4.log.csv", 64),
    ("S–S", r"$8\times8$, $J'/J=0.80$", STATES[2][1], 64),
    ("S–S", r"$10\times10$, $J'/J=0.72$", f"{TUSS}/ss_10x10_jp0.72/c4l4/rbm_ss_10x10_jp0.72_proj_a4_l4.log.csv", 100),
    ("S–S", r"$10\times10$, $J'/J=0.80$", f"{TUSS}/ss_10x10_jp0.80/c4l4/rbm_ss_10x10_jp0.80_proj_a4_l4.log.csv", 100),
    ("TFIM", r"$8\times8$", f"{CRT}/PP-NQS-TFIM-small-2026-11-06/tfim_8x8_g3.044/rbm_tfim_8x8_g3.044_alpha4.bin.log.csv", 64),
    ("TFIM", r"$12\times12$", f"{CRT}/PP-NQS-TFIM-small-2026-11-06/tfim_12x12_g3.044/rbm_tfim_12x12_g3.044_alpha4.bin.log.csv", 144),
    ("TFIM", r"$16\times16$", f"{CRT}/PP-NQS-TFIM-small-2026-11-06/tfim_16x16_g3.044/rbm_tfim_16x16_g3.044_alpha4.bin.log.csv", 256),
    ("TFIM", r"$24\times24$", f"{CRT}/PP-NQS-TFIM-t1/tfim_24x24_g3.044/rbm_tfim_24x24_g3.044_alpha4.bin.log.csv", 576),
]

def vscore(d, N):
    """V = N var(E) / E^2 (VarBench; E, var(E) totals, Tr H = 0 for every model here, so E_inf = 0)."""
    return N * d.varE / d.E ** 2

def fig_var_energy():
    """(a) relative energy error against the V-score along training (25-iteration blocks, log–log), states with a reference;
    (b) V-score of every production state (median of the last 100 iterations, bar: 16–84 % range). Writes table_var_energy.csv
    (incl. the zero-variance extrapolation of E against var(E) over the lowest-variance 40 % of blocks, indicative only)."""
    rows = []
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 3.5)); gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.0], wspace=0.62)
    a, b = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    MKS = ["o", "s", "^", "D"]
    for j, (lab, f, N, eref, rname) in enumerate(STATES):
        d = load_log(f, N); start = 1000 if "8x8_J20.5" in f else int(0.15 * d.iter.max())
        dd = d[d.iter >= start].copy(); dd["blk"] = (dd.iter - dd.iter.min()) // 25
        B = dd.groupby("blk").agg(e=("e", "mean"), v=("v", "mean")).dropna(); B = B[B.v < B.v.quantile(0.9)]
        lo = B[B.v <= B.v.quantile(0.4)]; c = np.polyfit(lo.v, lo.e, 1); e0 = c[1] if c[0] > 0 else np.nan
        last = d.tail(100); V = float(vscore(last, N).median())
        rows.append(dict(state=lab, N=N, E_last=last.e.mean(), var_last=last.v.mean(), V_score=V, E_extrap=e0, E_ref=eref,
                         rel_last=(last.e.mean() - eref) / abs(eref) if eref else np.nan,
                         rel_extrap=(e0 - eref) / abs(eref) if eref else np.nan, S2=last.S2.median()))
        if eref is None: continue
        d["blk"] = d.iter // 25; T = d.groupby("blk").agg(E=("E", "median"), varE=("varE", "median"), e=("e", "median"))
        T["V"] = vscore(T, N); T["rel"] = (T.e - eref) / abs(eref); T = T[(T.rel > 0) & (T.V > 0)]
        k = len([r for r in rows if r["E_ref"] is not None]) - 1; mk = MKS[k % 4]
        a.plot(T.V, T.rel, "-", color=ps.OURS, lw=0.8, alpha=0.45, zorder=2)
        a.plot(T.V.iloc[:-4], T.rel.iloc[:-4], mk, ms=2.2, color=ps.OURS, alpha=0.35, mew=0, zorder=2)
        a.plot([V], [rows[-1]["rel_last"]], mk, ms=7, color=ps.OURS, mec="white", mew=0.8, zorder=4)
        off = {0: (7, -3, "left", "top"), 1: (7, -3, "left", "top"), 2: (-6, 5, "right", "bottom"), 3: (7, -2, "left", "top")}[k]
        a.annotate(lab, (V, rows[-1]["rel_last"]), xytext=off[:2], textcoords="offset points", fontsize=6.6, color=ps.INK, ha=off[2], va=off[3])
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel(r"V-score $N\,\mathrm{var}(E)/E^2$"); a.set_ylabel(r"$(E-E_{\rm ref})/|E_{\rm ref}|$")
    vv = np.logspace(-3, 1, 10); a.plot(vv, 0.3 * vv, ls=":", color=ps.LIT, lw=1.0, zorder=1); a.text(1.0, 0.13, r"$\propto V$", fontsize=7, color=ps.INK2)
    a.set_xlim(2e-3, 8); a.set_ylim(3e-4, 1.2); ps.panel(a, "a")
    # (b) V-score of every production state
    ys, labs, grp_y = [], [], {}
    for i, (grp, lab, f, N) in enumerate(VSTATES):
        if not os.path.exists(f): print("missing", f); continue
        d = pd.read_csv(f).dropna(subset=["E", "varE"]); d = d[np.isfinite(d.E)].drop_duplicates("iter", keep="last").sort_values("iter").tail(100)
        V = vscore(d, N); y = -len(ys) - 0.6 * len(grp_y) if grp not in grp_y else -len(ys) - 0.6 * (len(grp_y) - 1)
        if grp not in grp_y: grp_y[grp] = y
        b.errorbar([V.median()], [y], xerr=[[V.median() - V.quantile(0.16)], [V.quantile(0.84) - V.median()]], fmt="o", ms=4.5,
                   color=ps.OURS, mec="white", mew=0.5, elinewidth=0.9, zorder=3)
        ys.append(y); labs.append(lab)
    b.set_yticks(ys); b.set_yticklabels(labs, fontsize=6.4); b.set_xscale("log"); b.grid(axis="y", visible=False)
    for g, y0 in grp_y.items():
        b.text(1.02, y0 + 0.15, g, transform=b.get_yaxis_transform(), fontsize=7, color=ps.INK, fontweight="bold", va="bottom", ha="left")
    b.set_xlabel(r"V-score (last 100 iterations)"); b.set_ylim(min(ys) - 0.8, 0.8); ps.panel(b, "b")
    T = pd.DataFrame(rows); T.to_csv(ps.outpath("table_var_energy") + ".csv", index=False); print(T.round(5).to_string(index=False))
    ps.save(fig, "fig_var_energy")

FIGS = {"training": fig_training, "varE": fig_var_energy}

# ------------------------------------------------------------------ time-correlation functions with the rank-2 extension
def corr_panel(a, sig, pol, kx, ky, col, mk, lab, tfit=0.30, tend=1.0, off=0.0):
    """Re C(k,t)/C(k,0): data (pooled, bootstrap σ over replicas) and the rank-2 PSD-Prony extension fitted on t ≤ tfit."""
    S = sig[np.isclose(sig.kx % (2 * PI), kx % (2 * PI), atol=1e-5) & np.isclose(sig.ky % (2 * PI), ky % (2 * PI), atol=1e-5)]
    if S.empty: return False
    piv = S.pivot_table(index="real", columns="t", values="Re") + 1j * S.pivot_table(index="real", columns="t", values="Im")
    r = piv.div(piv[0.0], axis=0); m = np.real(r.loc[0].values); sd = np.real(r.loc[1:].values).std(axis=0); tt = np.array(r.columns)
    a.errorbar(tt + off, m, sd, fmt=mk, color=col, ms=3.2, lw=0, elinewidth=0.8, mec="white", mew=0.3, label=f"{lab}, data", zorder=3)
    P = pol[(pol.real == 0) & (pol.weight > 0) & np.isclose(pol.kx % (2 * PI), kx % (2 * PI), atol=1e-5) & np.isclose(pol.ky % (2 * PI), ky % (2 * PI), atol=1e-5)]
    if len(P):
        tx = np.linspace(0, tend, 300); ce = sum(w * np.exp(-1j * o * 4 * tx) for o, w in zip(P.omega, P.weight))   # ω in J, t in Pauli units
        a.plot(tx, np.real(ce / ce[0]), "-", color=col, lw=1.1, label=f"{lab}, rank-2 extension", zorder=2)
    a.axvspan(0, tfit, color="#eef6ec", zorder=0); a.axhline(0, color=ps.GRID, lw=0.8); a.set_xlim(0, tend); a.set_ylim(-1.15, 1.15)
    return True

def corr_figure(name, rows, ncol, height, tfit=0.30):
    """rows: list of (row title, [(sig_df, pol_df, colour, marker, label), ...], [(kx, ky, k label), ...])"""
    nr = len(rows); fig, ax = plt.subplots(nr, ncol, figsize=(ps.WIDTH_2COL, height), sharex=True, sharey=True, squeeze=False,
                                           gridspec_kw=dict(hspace=0.35, wspace=0.08))
    for i, (rt, series, ks) in enumerate(rows):
        for j in range(ncol):
            a = ax[i, j]
            if j >= len(ks): a.axis("off"); continue
            kx, ky, kl = ks[j]
            for k_, (sig, pol, col, mk, lab) in enumerate(series): corr_panel(a, sig, pol, kx, ky, col, mk, lab, tfit=tfit, off=0.004 * k_)
            a.set_title(kl if not rt else f"{rt}: {kl}", fontsize=7.2, loc="left"); a.tick_params(labelsize=6.5)
        ax[i, 0].set_ylabel(r"Re $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=7)
    for a in ax.flat: a.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); a.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"])
    fig.supxlabel(rf"$t$   (shaded: fit window $t\leq{tfit:.2f}$; line: rank-2 PSD-Prony extension)", fontsize=7.5, y=0.0)
    h, l = ax[0, 0].get_legend_handles_labels(); order = sorted(range(len(l)), key=lambda i: (l[i].split(",")[0], "data" not in l[i]))
    fig.legend([h[i] for i in order], [l[i] for i in order], loc="lower center", ncol=4, fontsize=6.6, bbox_to_anchor=(0.5, 1.0 - 0.02))
    fig.subplots_adjust(top=0.84 if nr == 1 else 0.92, bottom=0.2 if nr == 1 else 0.1)
    ps.save(fig, name)

def fig_corr_square():
    HS = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8")
    sn, pn = pd.read_csv(f"{HS}/nqs_signals.csv"), pd.read_csv(f"{HS}/poles/nqs_tJ1.2_boot_r2.csv")
    sq, pq = pd.read_csv(f"{HS}/qmc_signals.csv"), pd.read_csv(f"{HS}/poles/qmc_tJ1.2_boot_r2.csv")
    ks = [(PI, 0, r"X $=(\pi,0)$"), (PI / 2, PI / 2, r"$(\pi/2,\pi/2)$"), (PI, 3 * PI / 4, r"$(\pi,3\pi/4)$"), (PI, PI, r"M $=(\pi,\pi)$")]
    corr_figure("fig_square_correlations", [("", [(sn, pn, ps.OURS, "o", "PP-NQS"), (sq, pq, ps.REF, "s", "PP-QMC")], ks)], 4, 2.5)

def fig_corr_bilayer():
    D = os.path.join(H, "..", "bilayer_analysis", "c8l4_8x8")
    sp, pp = pd.read_csv(f"{D}/bilayer_8_Cplus_signals.csv"), pd.read_csv(f"{D}/poles_t035/bilayer_8_Cplus_boot_r2.csv")
    sm, pm = pd.read_csv(f"{D}/bilayer_8_Cminus_signals.csv"), pd.read_csv(f"{D}/poles_t035/bilayer_8_Cminus_boot_r2.csv")
    rows = [(r"$k_z=0$", [(sp, pp, ps.OURS, "o", "PP-NQS")], [(PI, 0, r"$(\pi,0)$"), (PI, PI / 2, r"$(\pi,\pi/2)$"), (PI, PI, r"$(\pi,\pi)$")]),
            (r"$k_z=\pi$", [(sm, pm, ps.OURS, "o", "PP-NQS")], [(0, 0, r"$(0,0)$"), (PI, 0, r"$(\pi,0)$"), (PI, PI, r"$(\pi,\pi)$")])]
    corr_figure("fig_bilayer_correlations", rows, 3, 3.8, tfit=0.35)

def fig_corr_ss():
    rows = []
    for jp in ("0.63", "0.72", "0.80"):
        n = f"ss_8_{jp}"; s_, p_ = pd.read_csv(os.path.join(pb.OUT, f"{n}_signals.csv")), pd.read_csv(os.path.join(pb.OUT, "poles", f"{n}_tJ1.2_boot_r2.csv"))
        k3 = (PI / 2, PI / 2, r"$(\pi/2,\pi/2)$") if jp == "0.63" else (PI, PI, r"M")      # dimer state: S(M) = 0, C(M,t)/C(M,0) undefined
        rows.append((rf"$J'/J={jp}$", [(s_, p_, ps.OURS, "o", "PP-NQS")], [(PI, 0, r"X"), (PI, PI / 2, r"$(\pi,\pi/2)$"), k3]))
    corr_figure("fig_ss_correlations", rows, 3, 5.2)

def fig_corr_j1j2():
    rows = []
    for n, rt in (("j1j2_02_6", r"$6\times6$, $J_2=0.2$"), ("j1j2_05_6", r"$6\times6$, $J_2=0.5$")):
        s_, p_ = pd.read_csv(os.path.join(pb.OUT, f"{n}_signals.csv")), pd.read_csv(os.path.join(pb.OUT, "poles", f"{n}_tJ1.2_boot_r2.csv"))
        rows.append((rt, [(s_, p_, ps.OURS, "o", "PP-NQS")], [(PI, 0, r"X"), (2 * PI / 3, PI / 3, r"$(2\pi/3,\pi/3)$"), (PI, PI / 3, r"$(\pi,\pi/3)$"), (PI, PI, r"M")]))
    corr_figure("fig_j1j2_correlations", rows, 4, 3.8)

FIGS.update({"corr_square": fig_corr_square, "corr_bilayer": fig_corr_bilayer, "corr_ss": fig_corr_ss, "corr_j1j2": fig_corr_j1j2})

# ------------------------------------------------------------------ square Heisenberg finite-size dependence
def fig_fss_square():
    """(a) S(π,π)/N vs 1/L: QMC (Sandvik 1997, Table II), PP-NQS and PP-QMC from C_iso(M, t = 0) (Pauli → S·S: /4).
    (b) zone-boundary lowest lines vs 1/L (rank 2, t ≤ 0.30) with the series values for L = ∞ (Zheng, Oitmaa & Hamer 2005)."""
    SV = pd.DataFrame(dict(L=[6, 8, 10, 12, 14, 16], S=[2.51799, 3.7939, 5.3124, 7.0780, 9.090, 11.352]))
    B8 = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/bands_compare.csv"))
    B8 = B8[B8.tJ.astype(str) == "1.2"]
    S8n = B8[(B8.method == "nqs") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]
    S8q = B8[(B8.method == "qmc") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]
    D10 = pd.read_csv(os.path.join(H, "square", "sq10", "sq10_lines.csv"))
    S10 = D10[(D10.m == 5) & (D10.n == 5)].S.iloc[0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.85, 2.6), gridspec_kw=dict(wspace=0.32))
    a.plot(1 / SV.L, SV.S / SV.L ** 2, "s-", color=ps.REF, mfc="white", ms=4.5, lw=1.0, label="QMC [Sandvik 1997]")
    a.errorbar([1 / 8], [S8q.S / 4 / 64], [S8q.S_sd / 4 / 64], fmt="D", color=ps.REF, ms=5, label="PP-QMC, same $W(t)$")
    a.errorbar([1 / 8, 1 / 10], [S8n.S / 4 / 64, S10 / 4 / 100], [S8n.S_sd / 4 / 64, np.nan], fmt="o-", lw=1.0, color=ps.OURS, ms=5,
               mec="white", mew=0.5, label="PP-NQS")
    a.set_xlabel(r"$1/L$"); a.set_ylabel(r"$S(\pi,\pi)/N$ ($S\cdot S$ units)"); a.legend(loc="upper left", fontsize=6.6)
    a.set_xlim(0, 0.18); ps.panel(a, "a")
    q8 = B8[B8.method == "nqs"]; x8 = q8[np.isclose(q8.kx, PI) & np.isclose(q8.ky, 0)].iloc[0]; d8 = q8[np.isclose(q8.kx, PI / 2) & np.isclose(q8.ky, PI / 2)].iloc[0]
    x10 = D10[(D10.m == 5) & (D10.n == 0)].iloc[0]
    b.errorbar([1 / 8], [x8.omega], [x8.sd], fmt="o", color=ps.OURS, ms=5, mec="white", mew=0.5, label=r"PP-NQS, $\omega(\pi,0)$")
    b.errorbar([1 / 10], [x10["w1.2"]], [x10["sd1.2"]], fmt="o", color=ps.OURS, mfc="white", ms=5, label=r"PP-NQS $10\times10$, 6000 samples")
    b.errorbar([1 / 8], [d8.omega], [d8.sd], fmt="^", color=ps.ALT, ms=5, mec="white", mew=0.5, label=r"PP-NQS, $\omega(\pi/2,\pi/2)$")
    b.plot([0], [2.18], "s", color=ps.LIT, ms=5, clip_on=False); b.plot([0], [2.385], "^", color=ps.LIT, ms=5, clip_on=False)
    b.axhline(2.18, color=ps.LIT, ls=":", lw=1.0, label=r"series, $L=\infty$"); b.axhline(2.385, color=ps.LIT, ls="--", lw=0.9)
    b.set_xlim(0, 0.13); b.set_ylim(2.0, 2.85); b.set_xlabel(r"$1/L$"); b.set_ylabel(r"zone-boundary line, $\omega\,/\,J$")
    b.legend(loc="upper left", fontsize=6.2); ps.panel(b, "b")
    ps.save(fig, "fig_square_fss")
FIGS["fss_square"] = fig_fss_square


# ------------------------------------------------------------------ TFIM at g_c = 3.044: correlations, benchmark vs CNN, truncation
TF = f"{CR}/TFIM"; TF30 = f"{TF}/PP-NQS-TFIM-rerun__tfim_30x30_g3.044/completed_raw_csv"
TF20 = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/analysis_2026-11-08/tfim")

def fig_tfim_correlations():
    """30x30: Re C(k,t)/C(k,0) at five momenta along the path; data t <= 0.5 (24 chunks x 20k samples) and the rank-2 PSD-Prony
    model fitted on t <= 0.5, continued (tfim_30x30_g3.044_extq.csv: data = 1 rows are measured, data = 0 the model)."""
    ex = pd.read_csv(f"{TF30}/tfim_30x30_g3.044_extq.csv"); L = 30; k = lambda m: 2 * PI * m / L
    sel = [((0, 0), r"$\Gamma$"), ((5, 0), r"$(\pi/3,0)$"), ((15, 0), r"X $=(\pi,0)$"), ((7, 7), r"$(7\pi/15,7\pi/15)$"), ((15, 15), r"M $=(\pi,\pi)$")]
    fig, ax = plt.subplots(1, 5, figsize=(ps.WIDTH_2COL, 2.0), sharey=True, gridspec_kw=dict(wspace=0.08))
    for a, ((m, n), lab) in zip(ax, sel):
        g = ex[np.isclose(ex.kx, k(m), atol=1e-4) & np.isclose(ex.ky, k(n), atol=1e-4)]
        d = g[(g.data == 1) & (g["rank"] == 2)].sort_values("time"); c0 = d.Re.iloc[0]
        e = pd.concat([d.tail(1), g[(g.data == 0) & (g["rank"] == 2)].sort_values("time")])     # line continues from the last data point
        a.axvspan(0, 0.5, color="#eef6ec", zorder=0); a.axhline(0, color=ps.GRID, lw=0.8)
        a.plot(e.time, e.Re / c0, "-", color=ps.OURS, lw=1.0, zorder=2, label="rank-2 extension")
        a.plot(d.time, d.Re / c0, "o", ms=2.6, color=ps.OURS, mec="white", mew=0.3, zorder=3, label="PP-NQS, data")
        a.set_xlim(0, 1.0); a.set_ylim(-1.15, 1.15); a.set_title(lab, fontsize=7.8, loc="left"); a.tick_params(labelsize=6.5)
        a.set_xticks([0, 0.5, 1.0]); a.set_xticklabels(["0", "0.5", "1"])
    ax[0].set_ylabel(r"Re $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=8)
    h, l = ax[0].get_legend_handles_labels(); fig.legend(h[::-1], l[::-1], loc="lower center", bbox_to_anchor=(0.5, 0.97), ncol=2, fontsize=6.8)
    fig.supxlabel(r"$t$   (shaded: fit window $t\leq0.5$)", fontsize=7.5, y=-0.08)
    ps.save(fig, "fig_tfim_correlations")

def _sgamma(globpat):
    import glob
    S = []
    for f in sorted(glob.glob(globpat)):
        d = pd.read_csv(f); d["time"] = d.time.round(6); S.append(d.groupby("time")[["Re", "Im"]].sum())
    if not S: return None
    mm = sum(S) / len(S); a = np.abs(mm.Re + 1j * mm.Im); return a / a.iloc[0]

def fig_tfim_benchmark():
    """(a) energy per site relative to the CNN of Mendes-Santos et al. 2023; (b) energy variance per site, ours vs CNN;
    (c) |S(Gamma,t)|/S(Gamma,0) (conserved by the exact dynamics up to the gap phase) as a truncation check, all sizes."""
    T = pd.read_csv(f"{TF}/analysis/tfim_summary.csv"); T = T[T.L >= 8]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.4), gridspec_kw=dict(wspace=0.42))
    q = T.dropna(subset=["E_lit"])
    a.errorbar(q.L, (q.E - q.E_lit) * 1e5, q.dE * 1e5, fmt="o-", color=ps.OURS, ms=4.5, mec="white", mew=0.4, lw=1.1)
    a.axhline(0, color=ps.REF, ls="--", lw=1.0, label="CNN [Mendes-Santos et al. 2023]")
    a.set_xlabel(r"$L$"); a.set_ylabel(r"$(E_{\rm ours}-E_{\rm CNN})/N$  [$10^{-5}$]"); a.set_ylim(-6.5, 1.5); a.legend(loc="upper left", fontsize=6.0)
    a.set_xticks([8, 12, 16, 20, 24]); ps.panel(a, "a")
    b.semilogy(T.L, T["var"], "o-", color=ps.OURS, ms=4.5, mec="white", mew=0.4, lw=1.1, label="PP-NQS (RBM)")
    b.semilogy(q.L, q.var_lit, ps.MK["ref"] + "--", color=ps.REF, mfc="white", ms=4.5, mew=1.1, lw=1.0, label="CNN [Mendes-Santos et al. 2023]")
    b.set_xlabel(r"$L$"); b.set_ylabel(r"var$(E)/N$"); b.legend(loc="lower left", fontsize=6.0); b.set_ylim(1.5e-5, 1.5e-3); b.set_xticks([8, 12, 16, 20, 24]); ps.panel(b, "b")
    U = f"{TF}/PP-NQS-TFIM-update-2026-11-07"
    sets = [(r"$8\times8$", f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_8x8_g3.044/results/nqs_corr_*_t1_s*.csv", "#c9c2f4"),
            (r"$16\times16$", f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_16x16_g3.044/results/nqs_corr_*_t1_s*.csv", "#9a8de8"),
            (r"$20\times20$", f"{TF20}/L20/w6/nqs_corr_*_w6_a4_t1_s*.csv", "#6250d6"),
            (r"$24\times24$", f"{U}/PP-NQS-TFIM-t1/tfim_24x24_g3.044/results/nqs_corr_*_t1_s*.csv", "#3f2fa8"),
            (r"$30\times30$", f"{TF30}/nqs_corr_*_t1_s*.csv", "#1f1460")]
    c.axhspan(0.98, 1.02, color=ps.GRID, alpha=0.6, lw=0)
    for lab, gl, col in sets:
        s = _sgamma(gl)
        if s is not None: c.plot(s.index, s.values, "-", color=col, lw=1.1, label=lab)
    c.set_xlim(0, 0.5); c.set_ylim(0.9, 1.06); c.set_xlabel(r"$t$"); c.set_ylabel(r"$|S(\Gamma,t)|/S(\Gamma,0)$")
    c.legend(loc="lower left", fontsize=6.0, ncol=2); ps.panel(c, "c")
    ps.save(fig, "fig_tfim_benchmark")

def fig_tfim_truncation():
    """20x20: the same samples contracted with W(t) at weight cap 6 and 8 (1e-6 cutoff): (a) the band (rank 1, t <= 0.5) for both,
    (b) the paired difference omega(w6) - omega(w8) with jackknife errors over chunks (bands_L20.csv)."""
    B = pd.read_csv(f"{TF20}/bands_L20.csv").sort_values("path_index")
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.85, 2.4), gridspec_kw=dict(wspace=0.42))
    x = B.path_index.values - 1; tk = [i for i, l in zip(x, B.path_label) if isinstance(l, str) and l.strip()]
    tl = [l for l in B.path_label if isinstance(l, str) and l.strip()]
    a.plot(x, B.w8_r1, "-", color=ps.OURS, lw=1.2, label=r"$w\leq8$"); a.plot(x, B.w6_8_r1, "o", ms=3, color=ps.ALT, mec="white", mew=0.3, label=r"$w\leq6$, same samples")
    ps.kpath(a, tk, tl); a.set_ylabel(r"$\omega\,/\,J$ (rank 1, $t\leq0.5$)"); a.legend(loc="upper left", fontsize=6.5); ps.panel(a, "a")
    b.errorbar(x, B.d_r1, B.d_r1_err, fmt="o", ms=3.5, color=ps.OURS, mec="white", mew=0.3, elinewidth=0.8)
    b.axhline(0, color=ps.LIT, lw=0.8); ps.kpath(b, tk, tl); b.set_ylim(-0.02, 0.02)
    b.set_ylabel(r"$\Delta\omega=\omega_{w6}-\omega_{w8}$ ($J$)", labelpad=1); ps.panel(b, "b")
    ps.save(fig, "fig_tfim_truncation")

FIGS.update({"tfim_corr": fig_tfim_correlations, "tfim_bench": fig_tfim_benchmark, "tfim_trunc": fig_tfim_truncation})

if __name__ == "__main__":
    for n_ in sys.argv[1:] or list(FIGS):
        FIGS[n_](); print("wrote", n_)
