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
    (r"2D Heisenberg $10\times10$", f"{CR}/incoming_20261116_tushar/square_10x10_cut2e-6_w8_results/rbm_square_10x10_proj_a8_l4.log.csv", 100,
     -0.671549 * 4, "QMC [Sandvik 1997]"),
    (r"Heisenberg bilayer $2\times8\times8$", f"{CR}/incoming_20261114/bilayer_8x8_Jp1/c8l4/rbm_bilayer_8x8_Jp1_proj_a8_l4.log.csv", 128,
     None, ""),          # no published finite-size energy (our SSE value removed 2026-11-21)
    (r"Shastry–Sutherland $8\times8$, $J'/J=0.80$", f"{CR}/ShastrySutherland/ss-projected/ss_8x8_jp0.80/c4l4/rbm_ss_8x8_jp0.80_proj_a4_l4.log.csv", 64, None, ""),
    (r"$J_1$–$J_2$ $6\times6$, $J_2/J_1=0.5$", f"{CR}/J1-J2/projected_c8l4_pp/6x6_J20.5/c8l4_pp/rbm_j1j2_6x6_J2_0.5_proj_a8_l4.log.csv", 36,
     -0.503810 * 4, "exact [Schulz et al. 1996]"),
    (r"$J_1$–$J_2$ $10\times10$, $J_2/J_1=0.5$", f"{CR}/incoming_20261118/states_10x10/c8l4_pp1118/rbm_j1j2_10x10_J2_0.5_proj_a8_l4.log.csv", 100,
     -1.990516, "RBM+PP [Nomura & Imada 2021]"),   # 2026-11-22: 8x8 J2 = 0.5 not reported; the 10x10 state is the J2 = 0.5 production state
]
def load_log(f, N):
    d = pd.read_csv(f).dropna(subset=["E", "varE"]); d = d[np.isfinite(d.E) & np.isfinite(d.varE)]
    d = d.drop_duplicates("iter", keep="last").sort_values("iter")
    for key, mx in MAXIT.items():                     # snapshot states: only the iterations up to the saved snapshot
        if key in f: d = d[d.iter <= mx]
    d["e"] = d.E / N; d["v"] = d.varE / N; return d

V3 = os.environ.get("V3", "0") == "1"   # 2 Dec (reviewer list D): label/axis/legend fixes -> *_v3 (fig_cost_8x8 -> _v2); old files untouched
NOSS = os.environ.get("NOSS", "0") == "1"   # user 2026-12-02: Shastry-Sutherland removed from the paper -> figures without it, saved as *_v2
def _states(): return [x for x in STATES if not (NOSS and x[0].startswith("Shastry"))]
def fig_training():
    STATES = _states()
    n = len(STATES); fig, ax = plt.subplots(3, n, figsize=(ps.WIDTH_2COL, 4.6), sharex="col", gridspec_kw=dict(hspace=0.12, wspace=0.45))
    for j, (lab, f, N, eref, rname) in enumerate(STATES):
        d = load_log(f, N); sm = lambda s: s.rolling(25, min_periods=1, center=True).median(); cl = MCOL[model_of(lab)]   # one colour per model (user 2026-11-26)
        a = ax[0, j]
        if eref is not None:
            rel = (d.e - eref) / abs(eref); a.semilogy(d.iter, np.clip(rel, 1e-5, None), color=cl, lw=0.5, alpha=0.35)
            a.semilogy(d.iter, np.clip(sm(rel), 1e-5, None), color=cl, lw=1.3); a.set_ylim(5e-4, 1)
        else:
            a.plot(d.iter, d.e, color=cl, lw=0.5, alpha=0.35); a.plot(d.iter, sm(d.e), color=cl, lw=1.3)
            a.set_ylim(d.e.quantile(0.02) - 0.02, d.e.iloc[: max(len(d) // 10, 5)].median()); a.set_ylabel(r"$E/N$", fontsize=7)
        a.set_title(lab.replace(" $", "\n$", 1), fontsize=7.0, loc="left")
        S2F = 3e-4 if V3 else 1e-3
        b = ax[1, j]; b.semilogy(d.iter, np.clip(d.S2, S2F, None), color=cl, lw=0.5, alpha=0.4)
        b.semilogy(d.iter, np.clip(sm(d.S2), S2F, None), color=cl, lw=1.3); b.set_ylim(S2F if V3 else 5e-3, 30)
        c = ax[2, j]; c.semilogy(d.iter, d.v, color=cl, lw=0.5, alpha=0.4); c.semilogy(d.iter, sm(d.v), color=cl, lw=1.3)
        c.set_xlabel("iteration")
        for a_ in (a, b, c): a_.tick_params(labelsize=6.5)
    ax[0, 0].set_ylabel(r"$\Delta E/|E|$", fontsize=8); ax[1, 0].set_ylabel(r"$\langle S^2\rangle$", fontsize=8); ax[2, 0].set_ylabel(r"var$(E)/N$", fontsize=8)
    ps.save(fig, "fig_training" + ("_v3" if V3 else "_v2" if NOSS else ""))

CRJ, CRS, CRT = f"{CR}/J1-J2/projected_c8l4", f"{CR}/ShastrySutherland/ss-projected", f"{CR}/TFIM/PP-NQS-TFIM-update-2026-11-07"
TUSS = f"{CR}/incoming_20261116_tushar/pp_nqs_10x10_SS_results/ss-projected"
# every production state for the V-score panel: (group, label, log, N)
VSTATES = [   # user 2026-11-26: the production states of the paper; Shastry-Sutherland left out (spin-contaminated, qualitative only)
    ("2D Heisenberg", r"$8\times8$", f"{CR}/incoming_20261118/heis8-singlet/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin.log.csv", 64),
    ("2D Heisenberg", r"$10\times10$", STATES[0][1], 100),
    ("Heisenberg bilayer", r"$2\times6\times6$", f"{CR}/incoming_20261111/bilayer-projected/bilayer_6x6_Jp1/c8l4/rbm_bilayer_6x6_Jp1_proj_a8_l4.log.csv", 72),
    ("Heisenberg bilayer", r"$2\times8\times8$", STATES[1][1], 128),
    ("Heisenberg bilayer", r"$2\times10\times10$", {"V": 200 * (200 * 0.0996) / (200 * -3.146739) ** 2}, 200),   # independent check (1e5 samples) of the used it1210 state; its training log alternates between two sampled levels
    ("$\\mathbf{J_1}$–$\\mathbf{J_2}$", r"$6\times6$, $J_2/J_1=0.2$", f"{CR}/incoming_20261118/j1j2-projected/6x6_J20.2/c8l4/rbm_j1j2_6x6_J2_0.2_proj_a8_l4.log.csv", 36),
    ("$\\mathbf{J_1}$–$\\mathbf{J_2}$", r"$8\times8$, $J_2/J_1=0.2$", f"{CR}/incoming_20261118/j1j2-projected/8x8_J20.2/c8l4/rbm_j1j2_8x8_J2_0.2_proj_a8_l4.log.csv", 64),
    ("$\\mathbf{J_1}$–$\\mathbf{J_2}$", r"$6\times6$, $J_2/J_1=0.3$", "/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.3/state_6x6/rbm_j1j2_6x6_J2_0.3_proj_a8_l4.log.csv", 36),
    ("$\\mathbf{J_1}$–$\\mathbf{J_2}$", r"$8\times8$, $J_2/J_1=0.3$", "/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.3/marshall/state_8x8/rbm_j1j2_8x8_J2_0.3_proj_a8_l4.log.csv", 64),
    ("$\\mathbf{J_1}$–$\\mathbf{J_2}$", r"$6\times6$, $J_2/J_1=0.5$", STATES[3][1], 36),
    ("$\\mathbf{J_1}$–$\\mathbf{J_2}$", r"$10\times10$, $J_2/J_1=0.5$", f"{CR}/incoming_20261118/states_10x10/c8l4_pp1118/rbm_j1j2_10x10_J2_0.5_proj_a8_l4.log.csv", 100),
    ("Shastry–Sutherland", r"$6\times6$, $J'/J=0.72$", f"{CRS}/ss_6x6_jp0.72/c4l4/rbm_ss_6x6_jp0.72_proj_a4_l4.log.csv", 36),
    ("Shastry–Sutherland", r"$6\times6$, $J'/J=0.80$", f"{CRS}/ss_6x6_jp0.80/c4l4/rbm_ss_6x6_jp0.80_proj_a4_l4.log.csv", 36),
    ("Shastry–Sutherland", r"$8\times8$, $J'/J=0.72$", f"{CRS}/ss_8x8_jp0.72/c4l4/rbm_ss_8x8_jp0.72_proj_a4_l4.log.csv", 64),
    ("Shastry–Sutherland", r"$8\times8$, $J'/J=0.80$", STATES[2][1], 64),
    ("Shastry–Sutherland", r"$10\times10$, $J'/J=0.72$", f"{TUSS}/ss_10x10_jp0.72/c4l4/rbm_ss_10x10_jp0.72_proj_a4_l4.log.csv", 100),
    ("Shastry–Sutherland", r"$10\times10$, $J'/J=0.80$", f"{TUSS}/ss_10x10_jp0.80/c4l4/rbm_ss_10x10_jp0.80_proj_a4_l4.log.csv", 100),
    ("TFIM", r"$8\times8$", f"{CRT}/PP-NQS-TFIM-small-2026-11-06/tfim_8x8_g3.044/rbm_tfim_8x8_g3.044_alpha4.bin.log.csv", 64),
    ("TFIM", r"$12\times12$", f"{CRT}/PP-NQS-TFIM-small-2026-11-06/tfim_12x12_g3.044/rbm_tfim_12x12_g3.044_alpha4.bin.log.csv", 144),
    ("TFIM", r"$16\times16$", f"{CRT}/PP-NQS-TFIM-small-2026-11-06/tfim_16x16_g3.044/rbm_tfim_16x16_g3.044_alpha4.bin.log.csv", 256),
    ("TFIM", r"$24\times24$", f"{CRT}/PP-NQS-TFIM-t1/tfim_24x24_g3.044/rbm_tfim_24x24_g3.044_alpha4.bin.log.csv", 576),
]

MAXIT = {"c8l4_pp1118": 2474, "c8l4_it1210": 1210}          # states used as a snapshot of a longer run: V from the iterations up to the snapshot
NI_V = {r"$6\times6$, $J_2/J_1=0.5$": 36 * 0.037 / 72.54722 ** 2, r"$8\times8$, $J_2/J_1=0.5$": 64 * 0.25 / 127.73465 ** 2,
        r"$10\times10$, $J_2/J_1=0.5$": 100 * 0.79 / 199.05174 ** 2}      # Nomura & Imada 2021 RBM+PP, VarBench (J1J2/square_*_P_0.5.md)
NI_6x6 = (36 * 0.037 / 72.54722 ** 2, (72.548590160286 - 72.54722) / 72.548590160286)   # (V, rel. error vs exact)
# one colour and marker per Hamiltonian (validated categorical palette, violet first; green stays reserved for references)
MCOL = {"2D Heisenberg": "#6250d6", "$\\mathbf{J_1}$–$\\mathbf{J_2}$": "#eb6834", "Heisenberg bilayer": "#1baf7a",
        "Shastry–Sutherland": "#eda100", "TFIM": "#e87ba4"}
MMK = {"2D Heisenberg": "o", "$\\mathbf{J_1}$–$\\mathbf{J_2}$": "^", "Heisenberg bilayer": "s", "Shastry–Sutherland": "v", "TFIM": "p"}
def model_of(lab):
    for k, g in (("2D Heisenberg", "2D Heisenberg"), ("Heisenberg bilayer", "Heisenberg bilayer"), ("Shastry", "Shastry–Sutherland"),
                 ("TFIM", "TFIM")):
        if lab.startswith(k): return g
    return "$\\mathbf{J_1}$–$\\mathbf{J_2}$"

def vscore(d, N):
    """V = N var(E) / E^2 (VarBench; E, var(E) totals, Tr H = 0 for every model here, so E_inf = 0)."""
    return N * d.varE / d.E ** 2

def fig_var_energy():
    """(a) relative energy error against the V-score along training (25-iteration blocks, log–log), states with a reference;
    (b) V-score of every production state (median of the last 100 iterations, bar: 16–84 % range). Writes table_var_energy.csv
    (incl. the zero-variance extrapolation of E against var(E) over the lowest-variance 40 % of blocks, indicative only)."""
    rows = []; STATES = _states(); VST = [v for v in VSTATES if not (NOSS and v[0].startswith("Shastry"))]
    if NOSS:   # user 2026-12-02: model order TFIM, 2D Heisenberg, bilayer, J1-J2 (stable within a model)
        GO = ["TFIM", "2D Heisenberg", "Heisenberg bilayer"]; VST = sorted(VST, key=lambda v: GO.index(v[0]) if v[0] in GO else len(GO))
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
        cl = MCOL[model_of(lab)]
        a.plot(T.V, T.rel, "-", color=cl, lw=0.9, alpha=0.6, zorder=2)
        a.plot(T.V.iloc[:-4], T.rel.iloc[:-4], mk, ms=2.2, color=cl, alpha=0.45, mew=0, zorder=2)
        a.plot([V], [rows[-1]["rel_last"]], mk, ms=7, color=cl, mec="white", mew=0.8, zorder=4)
        off = {0: (7, -3, "left", "top"), 1: (7, -3, "left", "top"), 2: (10, 9, "left", "bottom"), 3: (7, -2, "left", "top")}[k]
        a.annotate(lab, (V, rows[-1]["rel_last"]), xytext=off[:2], textcoords="offset points", fontsize=6.6, color=ps.INK, ha=off[2], va=off[3])
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel(r"V-score $N\,\mathrm{var}(E)/E^2$"); a.set_ylabel(r"$(E-E_{\rm ref})/|E_{\rm ref}|$")
    vv = np.logspace(-4.5, 1, 12); a.plot(vv, 0.3 * vv, ls=":", color=ps.LIT, lw=1.0, zorder=1, label=r"$0.3\,V$ (guide, this work)")
    a.plot(vv, 10 ** -1.8 * vv, ls="-.", color=ps.REF, lw=1.0, zorder=1, label=r"$10^{-1.8}V$ (Wu et al. 2024, fit)")
    a.plot([NI_6x6[0]], [NI_6x6[1]], "D", ms=6, mfc="none", mec=ps.REF, mew=1.1, zorder=4, label=r"Nomura & Imada, $6\times6$, $J_2/J_1=0.5$")
    a.legend(loc="upper left", fontsize=6.0, frameon=False)
    a.set_xlim(1e-4, 8); a.set_ylim(8e-6, 1.2); ps.panel(a, "a")
    # (b) V-score of every production state
    ys, labs, grp_y = [], [], {}
    for i, (grp, lab, f, N) in enumerate(VST):
        if isinstance(f, dict):                          # fixed V from an independent check (open marker, no bar)
            y = -len(ys) - 0.6 * len(grp_y) if grp not in grp_y else -len(ys) - 0.6 * (len(grp_y) - 1)
            if grp not in grp_y: grp_y[grp] = y
            b.plot([f["V"]], [y], MMK[grp], ms=4.8, mfc="white", mec=MCOL[grp], mew=1.1, zorder=3); ys.append(y); labs.append(lab); continue
        if not os.path.exists(f): print("missing", f); continue
        d = pd.read_csv(f).dropna(subset=["E", "varE"]); d = d[np.isfinite(d.E)].drop_duplicates("iter", keep="last").sort_values("iter")
        for key, mx in MAXIT.items():
            if key in f: d = d[d.iter <= mx]
        d = d.tail(100)
        V = vscore(d, N); y = -len(ys) - 0.6 * len(grp_y) if grp not in grp_y else -len(ys) - 0.6 * (len(grp_y) - 1)
        if grp not in grp_y: grp_y[grp] = y
        b.errorbar([V.median()], [y], xerr=[[V.median() - V.quantile(0.16)], [V.quantile(0.84) - V.median()]], fmt=MMK[grp], ms=4.8,
                   color=MCOL[grp], mec="white", mew=0.5, elinewidth=0.9, zorder=3)
        ys.append(y); labs.append(lab)
        if lab in NI_V: b.plot([NI_V[lab]], [y], "D", ms=5, mfc="none", mec=ps.REF, mew=1.0, zorder=4,
                               label="Nomura & Imada 2021 (VarBench)" if not b.get_legend_handles_labels()[0] else None)
    b.set_yticks(ys); b.set_yticklabels(labs, fontsize=6.4); b.set_xscale("log"); b.grid(axis="y", visible=False)
    for g, y0 in grp_y.items():
        b.text(1.02, y0 + 0.15, g, transform=b.get_yaxis_transform(), fontsize=7, color=ps.INK, fontweight="bold", va="bottom", ha="left")
    b.set_xlabel(r"V-score (last 100 iterations)"); b.set_ylim(min(ys) - 0.8, 0.8); ps.panel(b, "b")
    if V3: b.legend(loc="center", bbox_to_anchor=(0.5, 0.735), fontsize=6.0, frameon=False)   # empty region between TFIM and Heisenberg points
    else: b.legend(loc="lower left" if NOSS else "upper left", fontsize=6.0, frameon=False)   # NOSS: TFIM now on top, legend moved off its points
    T = pd.DataFrame(rows); T.to_csv(ps.outpath("table_var_energy" + ("_v3" if V3 else "_v2" if NOSS else "")) + ".csv", index=False); print(T.round(5).to_string(index=False))
    ps.save(fig, "fig_var_energy" + ("_v3" if V3 else "_v2" if NOSS else ""))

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
    ks = [(PI, 0, r"X $=(\pi,0)$"), (PI / 2, PI / 2, r"$(\pi/2,\pi/2)$"), (PI, 3 * PI / 4, r"$(\pi,3\pi/4)$"), (PI, PI, r"M $=(\pi,\pi)$")]
    corr_figure("fig_square_correlations", [("", [(sn, pn, ps.OURS, "o", "PP-NQS")], ks)], 4, 2.5)   # PP-QMC removed 2026-11-21 (own QMC: other project)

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
    """Square Heisenberg, size dependence, PP-NQS 8x8 (190k samples) and 10x10 (106k samples), t <= TWF (default 0.35); no PP-QMC.
    (a) S(pi,pi)/N vs 1/L: QMC (Sandvik 1997, Table II) and PP-NQS from C_iso(M, t = 0) (Pauli -> S.S units: /4).
    (b) zone-boundary lines vs 1/L: QMC magnon energies L = 8-32 (Sandvik & Singh 2001, Fig. 2b, read from the figure),
        series L = inf (Zheng, Oitmaa & Hamer 2005); (pi/2, pi/2) is not a 10x10 momentum."""
    TWF = os.environ.get("TWF", "0.35")
    SV = pd.DataFrame(dict(L=[6, 8, 10, 12, 14, 16], S=[2.51799, 3.7939, 5.3124, 7.0780, 9.090, 11.352]))
    SS = pd.DataFrame(dict(L=[8, 12, 16, 20, 24, 32], X=[2.273, 2.196, 2.182, 2.170, 2.168, 2.163], D=[2.440, 2.414, 2.411, 2.402, 2.399, 2.403]))
    B8 = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/bands_compare.csv"))
    S8 = B8[(B8.method == "nqs") & np.isclose(B8.kx, PI) & np.isclose(B8.ky, PI)].iloc[0]          # 190k samples, S(M) and its error
    L8 = pd.read_csv(os.path.join(H, "..", "heisenberg_sizes", "ppqmc8_t040", "bands_compare.csv"))
    L8 = L8[(L8.method == "nqs") & np.isclose(L8["T"].astype(float), float(TWF))]
    q8 = lambda kx, ky: L8[np.isclose(L8.kx, kx, atol=1e-3) & np.isclose(L8.ky, ky, atol=1e-3)].iloc[0]
    x8, d8 = q8(PI, 0), q8(PI / 2, PI / 2)
    F10 = pd.read_csv(os.path.join(H, "square", "sq10", "sq10_100k_fullbz.csv"))
    S10 = F10[np.isclose(F10.kx, PI) & np.isclose(F10.ky, PI)].iloc[0]
    D10 = pd.read_csv(os.path.join(H, "square", "sq10", "sq10_100k_lines.csv")); x10 = D10[(D10.m == 5) & (D10.n == 0)].iloc[0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.85, 2.6), gridspec_kw=dict(wspace=0.34))
    a.plot(1 / SV.L, SV.S / SV.L ** 2, "s-", color=ps.INK, mfc="white", ms=4.5, lw=1.0, label="QMC [Sandvik 1997]")
    a.errorbar([1 / 8, 1 / 10], [S8.S / 4 / 64, S10.S / 4 / 100], [S8.S_sd / 4 / 64, S10.S_sd / 4 / 100], fmt="o", color=ps.OURS, ms=5,
               mec="white", mew=0.5, capsize=1.5, label="PP-NQS (8$\\times$8: 190k, 10$\\times$10: 106k samples)")
    a.set_xlabel(r"$1/L$"); a.set_ylabel(r"$S(\pi,\pi)/N$ ($S\cdot S$ units)"); a.legend(loc="upper left", fontsize=6.2, frameon=False)
    a.set_xlim(0, 0.18); ps.panel(a, "a")
    for key, mk, lab in (("X", "o", r"$(\pi,0)$"), ("D", "^", r"$(\pi/2,\pi/2)$")):
        b.plot(1 / SS.L, SS[key], mk + "-", color=ps.INK, mfc="white", ms=4.5, lw=0.9, zorder=3)
        b.plot([0], [2.18 if key == "X" else 2.385], mk, color=ps.INK, ms=5, clip_on=False, zorder=4)
        b.text(0.004, (2.18 - 0.045) if key == "X" else (2.385 + 0.045), lab, fontsize=7, va="center")
    b.errorbar([1 / 8, 1 / 10], [x8.omega, x10["w" + TWF]], [x8.sd, x10["sd" + TWF]], fmt="o", color=ps.OURS, ms=5, mec="white", mew=0.5, capsize=1.5, zorder=5)
    b.errorbar([1 / 8], [d8.omega], [d8.sd], fmt="^", color=ps.OURS, ms=5, mec="white", mew=0.5, capsize=1.5, zorder=5)
    b.plot([], [], "o", color=ps.OURS, ms=5, mec="white", mew=0.5, label="PP-NQS, $t\\leq" + TWF + "$")
    b.plot([], [], "o-", color=ps.INK, mfc="white", ms=4.5, lw=0.9, label="QMC, $L=8$–32\n[Sandvik & Singh 2001]")
    b.plot([], [], "o", color=ps.INK, ms=5, label="series, $L=\\infty$\n[Zheng, Oitmaa & Hamer 2005]")
    b.set_xlim(0, 0.135); b.set_ylim(2.05, 2.8); b.set_xticks([0, 1 / 16, 1 / 10, 1 / 8]); b.set_xticklabels(["0", "1/16", "1/10", "1/8"])
    b.set_xlabel(r"$1/L$"); b.set_ylabel(r"zone-boundary line, $\omega\,/\,J$"); b.legend(loc="upper left", fontsize=6.0, frameon=False)
    b.text(0.97, 0.03, "circles $(\\pi,0)$, triangles $(\\pi/2,\\pi/2)$", transform=b.transAxes, fontsize=6.0, color=ps.INK2, ha="right")
    ps.panel(b, "b")
    ps.save(fig, "fig_square_fss")
    print(f"S(M)/N: 8x8 {S8.S/256:.5f}({S8.S_sd/256:.5f}) vs QMC {3.7939/64:.5f};  10x10 {S10.S/400:.5f}({S10.S_sd/400:.5f}) vs QMC {5.3124/100:.5f}")
    print(f"t<={TWF}: 8x8 X {x8.omega:.3f}({x8.sd:.3f}) D {d8.omega:.3f}({d8.sd:.3f}); 10x10 X {x10['w'+TWF]:.3f}({x10['sd'+TWF]:.3f})")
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

def fig_tfim_benchmark(axes=None, letters="abc"):
    """(a) energy per site relative to the CNN of Mendes-Santos et al. 2023; (b) energy variance per site, ours vs CNN;
    (c) |S(Gamma,t)|/S(Gamma,0) (conserved by the exact dynamics up to the gap phase) as a truncation check, all sizes."""
    T = pd.read_csv(f"{TF}/analysis/tfim_summary.csv"); T = T[T.L >= 8]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.5), gridspec_kw=dict(wspace=0.42)) if axes is None else (None, axes)
    q = T.dropna(subset=["E_lit"])
    a.errorbar(q.L, (q.E - q.E_lit) * 1e5, q.dE * 1e5, fmt="o-", color=ps.OURS, ms=4.5, mec="white", mew=0.4, lw=1.1)
    a.axhline(0, color=ps.REF, ls="--", lw=1.0, label="CNN (Mendes-Santos 2023)")
    a.set_xlabel(r"$L$"); a.set_ylabel(r"$(E_{\rm ours}-E_{\rm CNN})/N$  [$10^{-5}$]"); a.set_ylim(-6.5, 1.5); a.legend(loc="upper left", fontsize=5.6, frameon=False)
    a.set_xticks([8, 12, 16, 20, 24]); ps.panel(a, letters[0])
    b.semilogy(T.L, T["var"], "o-", color=ps.OURS, ms=4.5, mec="white", mew=0.4, lw=1.1, label="PP-NQS (RBM)")
    b.semilogy(q.L, q.var_lit, ps.MK["ref"] + "--", color=ps.REF, mfc="white", ms=4.5, mew=1.1, lw=1.0, label="CNN (Mendes-Santos 2023)")
    b.set_xlabel(r"$L$"); b.set_ylabel(r"var$(E)/N$"); b.legend(loc="lower left", fontsize=5.6, frameon=False); b.set_ylim(1.5e-5, 1.5e-3); b.set_xticks([8, 12, 16, 20, 24]); ps.panel(b, letters[1])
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
    c.legend(loc="lower left", fontsize=6.0, ncol=2); ps.panel(c, letters[2])
    fig is not None and ps.save(fig, "fig_tfim_benchmark")

def fig_tfim_truncation(axes=None, letters="ab"):
    """20x20: the same samples contracted with W(t) at weight cap 6 and 8 (1e-6 cutoff): (a) the band (rank 1, t <= 0.5) for both,
    (b) the paired difference omega(w6) - omega(w8) with jackknife errors over chunks (bands_L20.csv)."""
    B = pd.read_csv(f"{TF20}/bands_L20.csv").sort_values("path_index")
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.85, 2.4), gridspec_kw=dict(wspace=0.42)) if axes is None else (None, axes)
    x = B.path_index.values - 1; tk = [i for i, l in zip(x, B.path_label) if isinstance(l, str) and l.strip()]
    tl = [l for l in B.path_label if isinstance(l, str) and l.strip()]
    a.plot(x, B.w8_r1, "-", color=ps.OURS, lw=1.2, label=r"$w\leq8$"); a.plot(x, B.w6_8_r1, "o", ms=3, color=ps.ALT, mec="white", mew=0.3, label=r"$w\leq6$, same samples")
    ps.kpath(a, tk, tl); a.set_ylabel(r"$\omega\,/\,J$ (rank 1, $t\leq0.5$)"); a.legend(loc="upper left", fontsize=6.5); ps.panel(a, letters[0])
    b.errorbar(x, B.d_r1, B.d_r1_err, fmt="o", ms=3.5, color=ps.OURS, mec="white", mew=0.3, elinewidth=0.8)
    b.axhline(0, color=ps.LIT, lw=0.8); ps.kpath(b, tk, tl); b.set_ylim(-0.02, 0.02)
    b.set_ylabel(r"$\Delta\omega=\omega_{w6}-\omega_{w8}$ ($J$)", labelpad=1); ps.panel(b, letters[1])
    fig is not None and ps.save(fig, "fig_tfim_truncation")

FIGS.update({"tfim_corr": fig_tfim_correlations, "tfim_bench": fig_tfim_benchmark, "tfim_trunc": fig_tfim_truncation})

# ------------------------------------------------------------------ TFIM: 4x4 vs exact, 30x30 real space, Gamma gap vs window, training
T4 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/local_4x4_checks/data/tfim")
GJK = "label,L,nch,tmax,rank,gap,gap_err,w_gap,dom,dom_err,resid,S0,S0_err,m1,m1_err".split(",")
CNN_GAPL = 4.37      # CNN, L <= 12: Delta * L (z = 1), Mendes-Santos et al. 2023

def fig_tfim_4x4(axes=None, letters="ab"):
    """4x4, g_c: (a) C_j(t) for three sites, PP-NQS (80k samples) vs exact dynamics of the exact ground state; (b) dominant line on
    Gamma-X-M-Gamma from t <= 0.5, PP-NQS rank 1 and 2 vs the exact signal (rank 3), ED gap."""
    import re
    ex = pd.read_csv(f"{T4}/exact_4x4_g3.044.csv"); nq = pd.read_csv(f"{T4}/nqs_corr_tfim4_t1_s1.csv")
    gap = float(re.search(r"\u0394\(\u0393, Z\u2082-odd\) = ([0-9.]+)", open(f"{T4}/exact.log").read()).group(1))
    pe = pd.read_csv(f"{T4}/b_exact_4x4_g3.044_poles.csv"); pn = pd.read_csv(f"{T4}/b_nqs_corr_tfim4_t1_s1_poles.csv")
    def dom(p, kx, ky, rk):
        g = p[np.isclose(p.kx, kx, atol=1e-4) & np.isclose(p.ky, ky, atol=1e-4) & (p["rank"] == rk) & (p.weight > 0)]
        return g.sort_values("weight").omega.iloc[-1] if len(g) else np.nan
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.9, 2.5), gridspec_kw=dict(wspace=0.3)) if axes is None else (None, axes)
    for site, col, lab in ((1, ps.OURS, "$j=c$"), (2, ps.ALT, "nearest neighbour"), (6, ps.LIT, "next-nearest")):
        e = ex[(ex.site == site) & (ex.time <= 1.0)]; n = nq[(nq.site == site) & (nq.time <= 1.0)]
        a.plot(e.time, e.Re, "-", color=ps.REF, lw=1.0, zorder=2)
        a.plot(n.time, n.Re, "o", ms=2.6, color=col, mec="white", mew=0.2, zorder=3, label=lab)
    a.plot([], [], "-", color=ps.REF, label="exact")
    a.set_xlabel(r"$t$"); a.set_ylabel(r"Re $C_j(t)$"); a.legend(fontsize=6.3, loc="lower left"); ps.panel(a, letters[0])
    pts = [(0, 0), (PI / 2, 0), (PI, 0), (PI, PI / 2), (PI, PI), (PI / 2, PI / 2), (0, 0)]; x = np.arange(len(pts))
    b.plot(x, [dom(pe, kx, ky, 3) for kx, ky in pts], ps.MK["ref"] + "-", color=ps.REF, mfc="white", ms=5, lw=1.0, label="exact signal")
    b.plot(x, [dom(pn, kx, ky, 1) for kx, ky in pts], "o-", color=ps.OURS, ms=4, mec="white", mew=0.4, lw=1.0, label="PP-NQS, rank 1")
    b.plot(x, [dom(pn, kx, ky, 2) for kx, ky in pts], ps.MK["alt"], color=ps.ALT, ms=4, mec="white", mew=0.3, label="PP-NQS, rank 2")
    b.axhline(gap, color=ps.LIT, ls=":", lw=1.0, label=(rf"exact gap, $4\times4$ Lanczos: {gap:.3f}" if os.environ.get("REFK") == "1" else rf"ED gap {gap:.3f}"))
    ps.kpath(b, list(x), ["Γ", "", "X", "", "M", "", "Γ"]); b.set_ylabel(r"dominant line, $\omega\,/\,J$"); b.legend(fontsize=6.3, loc="upper left")
    ps.panel(b, letters[1]); fig is not None and ps.save(fig, "fig_tfim_4x4")

def fig_tfim_realspace():
    """30x30: C(r,t) = <Z_0(t) Z_r> at r = 0, (1,0), (1,1), (2,0), (L/2,L/2); data t <= 0.5 and the rank-1 model continued."""
    d = pd.read_csv(f"{TF30}/tfim_30x30_g3.044_r.csv")
    R = [("r=(0;0)", r"$r=0$", 1), ("r=(1;0)", r"$(1,0)$", 1), ("r=(1;1)", r"$(1,1)$", 1), ("r=(2;0)", r"$(2,0)$", 1), ("r=(L/2;L/2)", r"$(L/2,L/2)\times10$", 10)]
    cols = [ps.OURS, ps.ALT, ps.REF, ps.LIT, "#2e2273"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.9, 2.5), gridspec_kw=dict(wspace=0.28))
    for (r, lab, f), col in zip(R, cols):
        q = d[d.r == r]; dd = q[q.source == "data"].sort_values("time"); m = q[(q.source == "rank 1") & (q.time <= 2.0)].sort_values("time")
        for ax_, comp in ((a, "Re"), (b, "Im")):
            ax_.plot(m.time, f * m[comp], "-", color=col, lw=0.9, zorder=2)
            ax_.plot(dd.time, f * dd[comp], "o", ms=2.2, color=col, mew=0, zorder=3, label=lab if comp == "Re" else None)
    for ax_, lab, lt in ((a, r"Re $C(\mathbf{r},t)$", "a"), (b, r"Im $C(\mathbf{r},t)$", "b")):
        ax_.axvspan(0, 0.5, color="#eef6ec", zorder=0); ax_.axhline(0, color=ps.GRID, lw=0.8); ax_.set_xlim(0, 2); ax_.set_xlabel(r"$t$")
        ax_.set_ylabel(lab); ps.panel(ax_, lt)
    a.legend(fontsize=6.2, loc="upper right", ncol=1); ps.save(fig, "fig_tfim_realspace")

def fig_tfim_window(axes=None, letters="ab"):
    """Gamma gap vs fit window: (a) 30x30, rank 1/2/3, jackknife over 24 tasks, with the sum-rule centroid; (b) Delta*L vs t_max for
    every size (rank 1), CNN z = 1 value."""
    G = pd.concat([pd.read_csv(f"{TF}/analysis/gap_scan_jk.csv", names=GJK), pd.read_csv(f"{TF}/analysis/gap_scan_jk_L30_rerun.csv", names=GJK),
                   pd.read_csv(f"{TF20}/gap_scan_jk_L20.csv", names=GJK)])
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.9, 2.5), gridspec_kw=dict(wspace=0.3)) if axes is None else (None, axes)
    q = G[G.label == "rerun_30"]
    for rk, col, mk, off in ((1, ps.OURS, "o", -0.004), (2, ps.ALT, "^", 0.0), (3, ps.LIT, "s", 0.004)):
        r = q[q["rank"] == rk].sort_values("tmax")
        a.errorbar(r.tmax + off, r.gap, r.gap_err, fmt=mk + "-", color=col, ms=3.5, mec="white", mew=0.3, lw=1.0, elinewidth=0.8, label=f"rank {rk}")
    a.set_xlabel(r"fit window $t_{\max}$"); a.set_ylabel(r"$\Gamma$ gap, $\omega\,/\,J$"); a.set_title(r"$30\times30$", loc="left", fontsize=8.5)
    a.legend(fontsize=6.3, loc="upper right"); ps.panel(a, letters[0])
    sizes = [("new_8", 8, "#c9c2f4"), ("new_12", 12, "#a99ef0"), ("new_16", 16, "#8577e2"), ("L20_w6", 20, "#6250d6"), ("new_24_t1", 24, "#3f2fa8"), ("rerun_30", 30, "#1f1460")]
    for lab, L, col in sizes:
        r = G[(G.label == lab) & (G["rank"] == 1) & (G.tmax <= 0.5 + 1e-9)].sort_values("tmax")
        b.errorbar(r.tmax, r.gap * L, r.gap_err * L, fmt="o-", color=col, ms=3, mec="white", mew=0.3, lw=1.0, elinewidth=0.7, label=rf"$L={L}$")
    b.axhline(CNN_GAPL, color=ps.REF, ls="--", lw=1.0, label=r"CNN, $L\leq12$ [Mendes-Santos et al. 2023]")
    b.set_xlabel(r"fit window $t_{\max}$"); b.set_ylabel(r"$\Delta(\Gamma)\cdot L$ (rank 1)"); b.legend(fontsize=5.8, ncol=2, loc="upper left")
    b.set_ylim(3.5, 8.5); ps.panel(b, letters[1]); fig is not None and ps.save(fig, "fig_tfim_window")

def fig_tfim_training(ax=None):
    """TFIM training (no spin penalty, so no <S^2> row): energy per site relative to the CNN (where available) and variance per site."""
    U = f"{TF}/PP-NQS-TFIM-update-2026-11-07"
    logs = [(4, f"{T4}/rbm_tfim_4x4_g3.044_alpha4.bin.log.csv"), (8, f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_8x8_g3.044/rbm_tfim_8x8_g3.044_alpha4.bin.log.csv"),
            (12, f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_12x12_g3.044/rbm_tfim_12x12_g3.044_alpha4.bin.log.csv"),
            (16, f"{U}/PP-NQS-TFIM-small-2026-11-06/tfim_16x16_g3.044/rbm_tfim_16x16_g3.044_alpha4.bin.log.csv"),
            (20, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/tfim_20x20_g3.044/rbm_tfim_20x20_g3.044_alpha4.bin.log.csv")),
            (24, f"{U}/PP-NQS-TFIM-t1/tfim_24x24_g3.044/rbm_tfim_24x24_g3.044_alpha4.bin.log.csv")]
    lit = pd.read_csv(f"{TF}/analysis/lit_tfim.csv").set_index("L")
    fig = None
    if ax is None: fig, ax = plt.subplots(2, len(logs), figsize=(ps.WIDTH_2COL, 3.2), sharex="col", gridspec_kw=dict(hspace=0.12, wspace=0.55))
    for j, (L, f) in enumerate(logs):
        d = pd.read_csv(f).dropna(subset=["E", "varE"]).drop_duplicates("iter", keep="last").sort_values("iter"); N = L * L
        sm = lambda s: s.rolling(25, min_periods=1, center=True).median(); e, v = d.E / N, d.varE / N
        a, b = ax[0, j], ax[1, j]
        if L == 4:      # exact diagonalization is available: compare with it, not with the CNN
            import re
            eref, rl = float(re.search(r"E0/N = (-?[0-9.]+)", open(f"{T4}/exact.log").read()).group(1)), "ED"
        elif L in lit.index: eref, rl = lit.loc[L, "E"], "CNN"
        else: eref, rl = e.iloc[-100:].median(), "final"
        rel = (e - eref) * 1e4; a.plot(d.iter, rel, color=ps.OURS, lw=0.5, alpha=0.35); a.plot(d.iter, sm(rel), color=ps.OURS, lw=1.2)
        a.axhline(0, color=ps.REF if rl != "final" else ps.LIT, ls="--", lw=0.9); a.set_ylim(-1, 6)
        if L in lit.index: b.axhline(lit.loc[L, "var"], color=ps.REF, ls="--", lw=0.9)
        a.text(0.97, 0.93, f"vs {rl}", transform=a.transAxes, ha="right", va="top", fontsize=6.3, color=ps.INK2)
        b.semilogy(d.iter, v, color=ps.INK2, lw=0.5, alpha=0.4); b.semilogy(d.iter, sm(v), color=ps.INK2, lw=1.2)
        a.set_title(rf"${L}\times{L}$", fontsize=8, loc="left"); b.set_xlabel("iteration", fontsize=7.5)
        for a_ in (a, b): a_.tick_params(labelsize=6.2)
    ax[0, 0].set_ylabel(r"$(E-E_{\rm ref})/N$ [$10^{-4}$]", fontsize=7.5); ax[1, 0].set_ylabel(r"var$(E)/N$", fontsize=7.5)
    fig is not None and ps.save(fig, "fig_tfim_training")

FIGS.update({"tfim_4x4": fig_tfim_4x4, "tfim_rs": fig_tfim_realspace, "tfim_win": fig_tfim_window, "tfim_train": fig_tfim_training})

# ------------------------------------------------------------------ full Brillouin zone: lowest line and S(k) on every site-grid momentum
from matplotlib.colors import LinearSegmentedColormap, LogNorm as _LogNorm
FBZ = os.path.join(pb.OUT, "fullbz", "fullbz_lines.csv")
VIOLET = LinearSegmentedColormap.from_list("paper_violet", ["#ffffff", "#e7e3fb", "#b9aff1", "#8577e2", "#6250d6", "#2e2273"])
GAPLESS = {"square_10", "square_10_106k", "bilayer_8_Cplus", "bilayer_10_Cplus", "j1j2_02_8", "j1j2_05_10"}            # Goldstone mode at Gamma (not measured, drawn at 0)
NOGAMMA = {"ss_10_0.72", "ss_10_0.80", "ss_10_0.63_exact"}           # S(Gamma) = 0 in the singlet: no line

def _grid(D, L, col):
    """values on k = 2 pi (m, n)/L shifted to [-pi, pi] (the k = pi row/column repeated at -pi so the zone is symmetric)"""
    ms = np.arange(-L // 2, L // 2 + 1); Z = np.full((len(ms), len(ms)), np.nan); lut = {}
    for _, r in D.iterrows(): lut[(int(round(r.kx * L / (2 * PI))) % L, int(round(r.ky * L / (2 * PI))) % L)] = r[col]
    for i, m in enumerate(ms):
        for j, n in enumerate(ms): Z[j, i] = lut.get((m % L, n % L), np.nan)
    k = 2 * PI * ms / L; e = np.r_[k - PI / L, k[-1] + PI / L]; return e, k, Z

def bz_panel(ax, D, L, col, cmap, norm=None, hatch_sd=None, label="", vmin=None, vmax=None):
    e, k, Z = _grid(D, L, col); ax.set_facecolor("#f2f1ee")
    im = ax.pcolormesh(e, e, Z, cmap=cmap, norm=norm, vmin=None if norm else vmin, vmax=None if norm else vmax, shading="flat", rasterized=True)
    if hatch_sd is not None:
        _, _, SD = _grid(D, L, "sd"); bad = np.ma.masked_where(~(SD > hatch_sd), np.ones_like(SD))
        ax.pcolor(e, e, bad, hatch="////", alpha=0, shading="flat")
    ax.plot([0, PI, PI, 0], [0, 0, PI, 0], "--", color=ps.INK, lw=0.7)
    for (x_, y_, t_) in ((0, 0, "Γ"), (PI, 0, "X"), (PI, PI, "M")): ax.text(x_ + 0.12, y_ + 0.12, t_, fontsize=6.5, color=ps.INK)
    ax.set_xlim(-PI - PI / L, PI + PI / L); ax.set_ylim(-PI - PI / L, PI + PI / L); ax.set_aspect("equal"); ax.grid(False)
    ax.set_xticks([-PI, 0, PI]); ax.set_xticklabels([r"$-\pi$", "0", r"$\pi$"]); ax.set_yticks([-PI, 0, PI]); ax.set_yticklabels([r"$-\pi$", "0", r"$\pi$"])
    ax.tick_params(labelsize=6.5); ax.set_xlabel(r"$k_x$", fontsize=7.5, labelpad=1); ax.set_ylabel(r"$k_y$", fontsize=7.5, labelpad=0)
    cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03); cb.ax.tick_params(labelsize=6); cb.set_label(label, fontsize=7)
    return im

FBZ_EXTRA = {"square_10_106k": os.path.join(H, "square", "sq10", "sq10_100k_fullbz.csv"),
             "j1j2_05_10": os.path.join(pb.OUT, "fullbz", "j1j2_05_10_fullbz.csv"),
             "bilayer_10_Cplus": os.path.join(pb.OUT, "fullbz", "bilayer_10_fullbz.csv"), "bilayer_10_Cminus": os.path.join(pb.OUT, "fullbz", "bilayer_10_fullbz.csv")}   # 2x10x10, t <= 0.35, paper tasks (fullbz_bilayer_10.py)   # 10x10 J2 = 0.5, t <= 0.40, paper task set (fullbz_j1j2_10.py)   # 10x10 square, 106k samples, t <= 0.35
def _prep(tag):
    D = pd.read_csv(FBZ_EXTRA.get(tag, FBZ)); D = D[D.tag == tag].copy(); g0 = np.isclose(D.kx % (2 * PI), 0, atol=1e-4) & np.isclose(D.ky % (2 * PI), 0, atol=1e-4)
    if tag in GAPLESS: D.loc[g0, "omega"] = 0.0; D.loc[g0, "sd"] = 0.0
    if tag in NOGAMMA: D.loc[g0, ["omega", "S"]] = np.nan
    return D

def _fullbz(name, tags, L, titles, hatch=0.3, wmax=None):
    n = len(tags)
    if n == 1:
        fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.78, 2.5), gridspec_kw=dict(wspace=0.75)); ax = np.array(ax).reshape(2, 1)
    else:
        fig, ax = plt.subplots(2, n, figsize=(ps.WIDTH_2COL if n > 2 else ps.WIDTH_2COL * 0.72, 4.5), gridspec_kw=dict(hspace=0.32, wspace=0.32))
    for j, (tag, tt) in enumerate(zip(tags, titles)):
        D = _prep(tag); last = (j == n - 1) or n == 1
        bz_panel(ax[0, j], D, L, "omega", VIOLET, hatch_sd=hatch, label=r"lowest line, $\omega/J$" if last else "", vmin=0,
                 vmax=wmax or np.nanpercentile(D.omega, 99))
        S = D.S.clip(lower=1e-3); D["Sp"] = S
        bz_panel(ax[1, j], D, L, "Sp", ps.SEQ, norm=_LogNorm(vmin=max(S.min(), S.max() * 1e-3), vmax=S.max()), label=r"$S(\mathbf{k})$" if last else "")
        ax[0, j].set_title(tt, fontsize=7.8, loc="left", pad=8)
        if tag in GAPLESS: ax[0, j].plot([0], [0], "o", ms=4, mfc="white", mec=ps.OURS, mew=1.0)
        if j > 0 and n > 1:
            for a_ in (ax[0, j], ax[1, j]): a_.set_ylabel("")
    k = 0
    for j in range(n):
        for i_ in range(2): ps.panel(ax[i_, j], "abcdefgh"[k if n == 1 else i_ * n + j]); k += 1
    ps.save(fig, name)

def fig_fullbz_square(): _fullbz("fig_square_fullbz", ["square_10_106k"], 10, [r"square $10\times10$, $t\leq0.35$"])
def fig_fullbz_bilayer(): _fullbz("fig_bilayer_fullbz", ["bilayer_8_Cplus", "bilayer_8_Cminus"], 8, [r"bilayer $8\times8\times2$, $k_z=0$", r"$k_z=\pi$"], wmax=3.2)
def fig_fullbz_j1j2(): _fullbz("fig_j1j2_fullbz", ["j1j2_02_8"], 8, [r"$J_1$–$J_2$ $8\times8$, $J_2=0.2$"], wmax=2.6)
def fig_fullbz_ss(): _fullbz("fig_ss_fullbz", ["ss_10_0.63_exact", "ss_10_0.72", "ss_10_0.80"], 10,
                             [r"$J'/J=0.63$ (exact state)", r"$J'/J=0.72$", r"$J'/J=0.80$"], wmax=1.6)
def fig_fullbz_tfim(): _fullbz("fig_tfim_fullbz", ["tfim_30"], 30, [r"TFIM $30\times30$, $g_c$"], hatch=None, wmax=10)
FIGS.update({"bz_square": fig_fullbz_square, "bz_bilayer": fig_fullbz_bilayer, "bz_j1j2": fig_fullbz_j1j2, "bz_ss": fig_fullbz_ss, "bz_tfim": fig_fullbz_tfim})



# TFIM path data rebuilt from the per-task files (out/tfim/build_tfim.py: snake order, D4 average over k images, pooled + 8 leave-one-
# block-out jackknife replicas) and fitted with out/tfim_ranks.jl (dt = 0.025, omega in J, ranks 1-3, t <= 0.5).
TFO = os.path.join(pb.OUT, "tfim")
def _tfim_path(L):
    return [(m, 0) for m in range(L // 2 + 1)] + [(L // 2, n) for n in range(1, L // 2 + 1)] + [(m, m) for m in range(L // 2 - 1, -1, -1)]
def _tfim_lines(L, tag="t05", rank=1):
    P = pd.read_csv(f"{TFO}/tfim_{L}_poles_{tag}.csv"); P = P[P["rank"] == rank]
    def dom(p):
        p = p[(p.weight > 1e-3 * p.weight.sum()) & (p.omega > -1) & (p.omega < 14)]
        return (p.omega.values[np.argmax(p.weight.values)], p) if len(p) else (np.nan, p)
    out = []
    for (m, n) in _tfim_path(L):
        g = P[np.isclose(P.kx, 2 * PI * m / L, atol=1e-4) & np.isclose(P.ky, 2 * PI * n / L, atol=1e-4)]
        v0, p0 = dom(g[g.real == 0]); v = np.array([dom(h)[0] for _, h in g[g.real > 0].groupby("real")]); nb = len(v)
        out.append((v0, np.sqrt((nb - 1) / nb * np.nansum((v - np.nanmean(v)) ** 2)) if nb else np.nan, p0))
    return out
def _tfim_heat(a, L, sigma=0.4, ms=3.0):
    lines = _tfim_lines(L); path = _tfim_path(L); OMe = np.linspace(-0.3, 11, 227); OM = 0.5 * (OMe[1:] + OMe[:-1])
    Z = np.zeros((len(OM), len(path)))
    for i, (_, _, p) in enumerate(lines):
        for om, wt in zip(p.omega, p.weight): Z[:, i] += wt * np.exp(-0.5 * ((OM - om) / sigma) ** 2)
        Z[:, i] /= max(Z[:, i].max(), 1e-12)
    x = np.arange(len(path)); a.set_facecolor(ps.HEAT_BG)
    im = a.pcolormesh(np.r_[x - 0.5, x[-1] + 0.5], OMe, Z, cmap=ps.SEQ, vmin=0, vmax=1, shading="flat", rasterized=True)
    w = np.array([l[0] for l in lines]); e = np.array([l[1] for l in lines])
    a.errorbar(x, w, e, fmt="o", ms=ms, color=ps.OURS, mec="white", mew=0.3, elinewidth=0.8, zorder=3, label="PP-NQS, pole (jackknife)")
    ps.kpath(a, [0, L // 2, L, len(path) - 1], ["Γ", "X", "M", "Γ"]); a.grid(False); a.set_ylim(-0.3, 11)
    return im

def fig_tfim_heatmaps():
    """S^zz(k, omega) on Gamma-X-M-Gamma for L = 8-30 at g_c, PSD-Prony rank 1 on t <= 0.5, each k normalised (Gaussian sigma = 0.4 J),
    with the pole and its jackknife error (8 blocks; 4 for L <= 16)."""
    fig, ax = plt.subplots(2, 3, figsize=(ps.WIDTH_2COL, 4.3), sharey=True, gridspec_kw=dict(hspace=0.38, wspace=0.08))
    for k_, (a, L) in enumerate(zip(ax.ravel(), (8, 12, 16, 20, 24, 30))):
        im = _tfim_heat(a, L, ms=3.0 if L <= 16 else 2.2); a.set_title(rf"${L}\times{L}$", loc="left", fontsize=8.5); ps.panel(a, "abcdef"[k_])
    for a in ax[:, 0]: a.set_ylabel(r"$\omega\,/\,J$")
    h, l = ax[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.45, 0.97), fontsize=6.8)
    cb = fig.colorbar(im, ax=list(ax.ravel()), pad=0.012, fraction=0.025); cb.set_label(r"$S^{zz}(\mathbf{k},\omega)$, each $\mathbf{k}$ normalised", fontsize=7.5)
    ps.save(fig, "fig_tfim_heatmaps")

def fig_tfim_spectrum(L=30):
    """30x30, g_c: (a) S(k, omega), rank 1, t <= 0.5, each k normalised, pole + jackknife; (b) ranks 1-3 agree; (c) S(k) along the
    path; (d) Re C(k,t)/C(k,0): data for t <= 0.5, the rank-1 model above."""
    path = _tfim_path(L); x = np.arange(len(path)); tk = [0, L // 2, L, len(path) - 1]; tl = ["Γ", "X", "M", "Γ"]
    fig, ax = plt.subplots(2, 2, figsize=(ps.WIDTH_2COL, 5.0), gridspec_kw=dict(hspace=0.38, wspace=0.42))
    a, b, c, d = ax.ravel()
    im = _tfim_heat(a, L, ms=2.4); a.set_ylabel(r"$\omega\,/\,J$"); ps.panel(a, "a")
    cb = fig.colorbar(im, ax=a, pad=0.015, fraction=0.045); cb.set_label(r"$S^{zz}(\mathbf{k},\omega)$, normalised", fontsize=7)
    for rk, mk, col, ms_, z in ((3, "^", ps.LIT, 6.0, 2), (2, "s", ps.ALT, 4.6, 3), (1, "o", ps.OURS, 2.6, 4)):
        l = _tfim_lines(L, rank=rk)
        b.plot(x, [q[0] for q in l], mk, ms=ms_, color=col, mfc="none" if rk > 1 else col, mec=col, mew=0.9, zorder=z, label=f"rank {rk}")
    ps.kpath(b, tk, tl); b.set_ylabel(r"dominant pole, $\omega\,/\,J$"); h_, l_ = b.get_legend_handles_labels(); b.legend(h_[::-1], l_[::-1], fontsize=6.5, loc="upper left"); ps.panel(b, "b")
    S = pd.read_csv(f"{TFO}/tfim_{L}_path_signals.csv"); S["t"] = S.t.round(4); S0 = S[(S.real == 0) & (S.t == 0)]
    sk = [S0[np.isclose(S0.kx, 2 * PI * m / L, atol=1e-4) & np.isclose(S0.ky, 2 * PI * n / L, atol=1e-4)].Re.iloc[0] for m, n in path]
    c.semilogy(x, sk, "o-", color=ps.OURS, ms=3, mec="white", mew=0.3, lw=1.0); ps.kpath(c, tk, tl); c.set_ylabel(r"$S^{zz}(\mathbf{k})$"); ps.panel(c, "c")
    P = pd.read_csv(f"{TFO}/tfim_{L}_poles_t05.csv"); P = P[(P["rank"] == 1) & (P.real == 0)]
    tt = np.round(np.arange(0, 1.5 + 1e-9, 0.025), 4); M = np.zeros((len(tt), len(path)))
    for i, (m, n) in enumerate(path):
        kx, ky = 2 * PI * m / L, 2 * PI * n / L; g = S[(S.real == 0) & np.isclose(S.kx, kx, atol=1e-4) & np.isclose(S.ky, ky, atol=1e-4)].sort_values("t")
        p = P[np.isclose(P.kx, kx, atol=1e-4) & np.isclose(P.ky, ky, atol=1e-4)]; c0 = g.Re.iloc[0]
        model = (p.weight.values[None, :] * np.exp(-1j * p.omega.values[None, :] * tt[:, None])).sum(1)
        data = dict(zip(g.t, g.Re)); M[:, i] = [data[t] / c0 if t <= 0.5 + 1e-9 and t in data else model[k].real / c0 for k, t in enumerate(tt)]
    im2 = d.pcolormesh(np.r_[x - 0.5, x[-1] + 0.5], np.r_[tt - 0.0125, tt[-1] + 0.0125], M, cmap=ps.DIV, vmin=-1, vmax=1, shading="flat", rasterized=True)
    d.axhline(0.5, color=ps.INK, lw=0.9); ps.kpath(d, tk, tl, vlines=False); d.set_ylabel(r"$t$"); d.grid(False); ps.panel(d, "d")
    for y_, t_, va in ((0.47, "data", "top"), (0.53, "rank-1 model", "bottom")):
        d.text(0.02, y_, t_, transform=d.get_yaxis_transform(), ha="left", va=va, fontsize=6.5, color=ps.INK, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
    cb2 = fig.colorbar(im2, ax=d, pad=0.015, fraction=0.045); cb2.set_label(r"Re $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=7)
    ps.save(fig, "fig_tfim_spectrum")
FIGS.update({"tfim_heat": fig_tfim_heatmaps, "tfim_spec": fig_tfim_spectrum})

# ------------------------------------------------------------------ 8x8 square Heisenberg: cost of the ground state and of the contraction
H8 = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/heis8-singlet")
DMRG8 = f"{CR}/incoming_20261117/dmrg_8x8_quartz/dmrg_8x8.csv"
MPS8 = f"{CR}/incoming_20261117/dmrg_8x8_quartz/contract"            # MPS timing (Quartz job 12952865), when it exists
E8_QMC = -0.673487                                                  # Sandvik 1997, S.S units

def _nqs8_training():
    """relative energy error vs core-hours for the 8x8 state of the bands (rbm_8x8_alpha8_c_s2_sym, 32 threads, two segments)"""
    import re
    d = pd.read_csv(f"{H8}/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin.log.csv").drop_duplicates("iter", keep="last").sort_values("iter")
    sec = {}
    for f in ("train_12713825.out", "train_12720201.out"):
        for l in open(f"{H8}/train/8x8/logs/{f}"):
            m = re.match(r"^\s+(\d+)\s+-?[\d.]+\s.*\s([\d.]+)\s*$", l)
            if m: sec[int(m.group(1))] = float(m.group(2))
    s = pd.Series(sec).reindex(range(1, int(d.iter.max()) + 1)).interpolate().bfill()
    ch = s.cumsum() * 32 / 3600
    rel = ((d.E / 64 / 4 - E8_QMC) / abs(E8_QMC)).values; its = d.iter.values
    return ch.reindex(its).values, rel, pd.Series(rel).rolling(15, min_periods=1, center=True).median().values

def fig_cost_8x8():
    """(a) ground state: relative energy error vs core-hours, DMRG (D = 200-2000, 64 cores) and NQS training (32 threads);
    (b) contraction: core-seconds per sample at each time step for the stored W(t), PP-NQS (RBM, measured) and PP-MPS (D = 2000,
    when the timing run exists)."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.7), gridspec_kw=dict(wspace=0.32))
    ch, rel, sm = _nqs8_training(); ok = rel > 0
    a.loglog(ch[ok], rel[ok] * 100, color=ps.OURS, lw=0.5, alpha=0.3)
    a.loglog(ch[ok], sm[ok] * 100, color=ps.OURS, lw=1.4, label="NQS training (complex $\\alpha=8$)")
    D = pd.read_csv(DMRG8); D["ch"] = D.cum_s * 64 / 3600
    a.loglog(D.ch, D.dE_rel_vs_Sandvik1997 * 100, ps.MK["ref2"] + "-", color=ps.REF, mfc="white", ms=4.5, lw=1.1, label="DMRG, $D=200$-2000")
    OFF = {800: (-14, -10), 1200: (-7, 5), 1600: (-7, 5), 2000: (-7, 5)} if V3 else {}
    for _, r in D.iterrows(): a.annotate(f"{int(r.D)}", (r.ch, r.dE_rel_vs_Sandvik1997 * 100), xytext=OFF.get(int(r.D), (4, 3)), textcoords="offset points", fontsize=5.8, color=ps.INK2)
    e_end, ch_end = D.dE_rel_vs_Sandvik1997.iloc[-1] * 100, D.ch.iloc[-1]          # same accuracy: NQS at 45 core-h, DMRG at ch_end
    a.plot([45, ch_end], [e_end, e_end], ls=":", color=ps.LIT, lw=0.9)
    a.text(np.sqrt(45 * ch_end), e_end * 0.93, f"{ch_end / 45:.1f}$\\times$", ha="center", va="top", fontsize=6.2, color=ps.INK2)
    a.scatter([45], [0.465], s=30, facecolor="white", edgecolor=ps.OURS, zorder=5)
    a.annotate("NQS at the DMRG\nenergy: 45 core-h", (45, 0.465), xytext=(-8, -24), textcoords="offset points", fontsize=6.2, ha="right", color=ps.INK)
    a.scatter([378], [0.16], marker="*", s=60, color=ps.OURS, zorder=5)
    a.annotate("NQS final: +0.16 %\n378 core-h", (378, 0.16), xytext=(1.0e3, 0.107), textcoords="data", fontsize=6.2, ha="left", va="center", color=ps.INK,
               arrowprops=dict(arrowstyle="-", color=ps.INK2, lw=0.6, shrinkA=1, shrinkB=3))
    # DMRG extrapolated to the NQS accuracy: error ~ D^b (fit D >= 800); cost = cumulative to D = 2000 plus one stage at D*,
    # stage time ~ D^p (measured, D >= 400) as the lower end and ~ D^3 (asymptotic) as the upper end
    f = D[D.D >= 800]; b_, a_ = np.polyfit(np.log(f.D), np.log(f.dE_rel_vs_Sandvik1997 * 100), 1)
    g = D[D.D >= 400]; p_, c_ = np.polyfit(np.log(g.D), np.log(g.stage_s), 1)
    Ds = np.exp((np.log(0.16) - a_) / b_); last = D.iloc[-1]
    lo = (last.cum_s + np.exp(c_) * Ds ** p_) * 64 / 3600; hi = (last.cum_s + last.stage_s * (Ds / last.D) ** 3) * 64 / 3600
    a.plot([last.ch, lo], [last.dE_rel_vs_Sandvik1997 * 100, 0.16], "--", color=ps.REF, lw=0.9)
    a.scatter([lo], [0.16], marker="s", s=22, facecolor="white", edgecolor=ps.REF, zorder=5)
    r2 = lambda v: float(f"{v:.2g}")
    a.annotate(f"DMRG extrap., $D\\approx{Ds/1e4:.1f}\\times10^4$\n{r2(lo):,.0f}–{r2(hi):,.0f} core-h", (lo, 0.16), xytext=((1.3e3, 1.9) if V3 else (lo, 0.3)),
               textcoords="data", fontsize=6.0, ha="center", va="center", color=ps.INK,
               arrowprops=(dict(arrowstyle="-", color=ps.INK2, lw=0.6, shrinkA=6, shrinkB=3) if V3 else None))
    a.set_xlabel("core-hours"); a.set_ylabel(r"$(E-E_{\rm QMC})/|E_{\rm QMC}|$ (%)"); a.set_xlim(2, 2e4); a.set_ylim(0.08, 30)
    a.legend(fontsize=6.3, loc="upper right"); ps.panel(a, "a")
    import glob
    # (b) both channels (x + z string groups) for both routes, so the two curves contract exactly the same operator
    N = {}; G = {}
    for ch_ in ("xtx", "ztz"):
        T = pd.concat([pd.read_csv(f) for f in glob.glob(f"{H8}/cutoff/8x8/results/timing_{ch_}_8x8_cut1e-6_w8_a8_s*.csv") if os.path.getsize(f) > 50])
        T["t"] = T.t.round(3); T = T[T.t > 0].drop_duplicates(["t", "samples", "contract_s"])
        N[ch_] = T.groupby("t")[["contract_s", "threads", "samples"]].apply(lambda q: (q.contract_s * q.threads / q.samples).median())
        G[ch_] = T.groupby("t").n_groups.median()
    nqs = N["xtx"] + N["ztz"]; grp = G["xtx"] + G["ztz"]
    b.semilogy(nqs.index, nqs.values, ps.MK["ours"] + "-", color=ps.OURS, ms=4, mec="white", mew=0.4, lw=1.2, label="PP-NQS (RBM, $\\alpha=8$)")
    mf = os.path.join(MPS8, "mps_timing_12952865.csv")
    if os.path.isfile(mf):
        M = pd.read_csv(mf); M = M[M.t > 0]
        b.semilogy(M.t, M.core_s_per_sample, ps.MK["ref"] + "-", color=ps.REF, mfc="white", ms=4.5, lw=1.2, label="PP-MPS ($D=2000$), measured")
        last = M.iloc[-1]; per = last.core_s_per_sample / (last.groups_x + last.groups_z)       # core-s per string group (constant, 1.5-1.65)
        ext = grp[grp.index >= last.t - 1e-9] * per
        b.semilogy(ext.index, ext.values, "--", color=ps.REF, lw=1.0, label="PP-MPS, $\\propto$ string groups")
        r = ext.iloc[-1] / nqs.loc[ext.index[-1]]
        b.annotate(f"{r:.1e}".replace("e+0", "$\\times10^{") + "}$" + "$\\times$", (ext.index[-1], np.sqrt(ext.values[-1] * nqs.loc[ext.index[-1]])),
                   xytext=(-4, 0), textcoords="offset points", ha="right", va="center", fontsize=6.3, color=ps.INK)
        b.annotate("", (ext.index[-1], ext.values[-1]), xytext=(ext.index[-1], nqs.loc[ext.index[-1]]),
                   arrowprops=dict(arrowstyle="<->", color=ps.INK2, lw=0.7, shrinkA=2, shrinkB=2))
    b.set_ylim(0.1, 1e7)
    b.set_xlabel(r"$t$"); b.set_ylabel("core-seconds per sample, per time step"); b.legend(fontsize=6.3, loc="center left", bbox_to_anchor=(0.01, 0.43)); ps.panel(b, "b")
    ps.save(fig, "fig_cost_8x8" + ("_v2" if V3 else ""))
FIGS.update({"cost8": fig_cost_8x8})

# ------------------------------------------------------------------ all correlation functions in one compact figure (2026-11-22)
KCOL = [ps.OURS, ps.REF, ps.ALT, ps.LIT]; KMK = ["o", "s", "^", "D"]
def _overlay(a, sig, pol, ks, tfit, tend=1.0):
    from matplotlib.lines import Line2D
    hs = []
    for i, (kx, ky, lab) in enumerate(ks):
        col, mk = KCOL[i], KMK[i]
        S = sig[np.isclose(sig.kx % (2 * PI), kx % (2 * PI), atol=1e-5) & np.isclose(sig.ky % (2 * PI), ky % (2 * PI), atol=1e-5)]
        if S.empty: continue
        piv = S.pivot_table(index="real", columns="t", values="Re") + 1j * S.pivot_table(index="real", columns="t", values="Im")
        r = piv.div(piv[0.0], axis=0); m = np.real(r.loc[0].values); tt = np.array(r.columns)
        sd = np.real(r.loc[1:].values).std(axis=0) if len(r) > 1 else np.zeros_like(m)
        keep = tt <= tfit + 1e-9
        a.errorbar(tt[keep], m[keep], sd[keep], fmt=mk, color=col, ms=2.6, lw=0, elinewidth=0.6, mec="white", mew=0.25, zorder=3)
        P = pol[(pol.real == 0) & (pol.weight > 0) & np.isclose(pol.kx % (2 * PI), kx % (2 * PI), atol=1e-5) & np.isclose(pol.ky % (2 * PI), ky % (2 * PI), atol=1e-5)]
        if len(P):
            tx = np.linspace(0, tend, 300); ce = sum(w * np.exp(-1j * o * 4 * tx) for o, w in zip(P.omega, P.weight))
            a.plot(tx, np.real(ce / ce[0]), "-", color=col, lw=0.9, zorder=2)
        hs.append(Line2D([], [], color=col, marker=mk, ms=3, mec="white", mew=0.25, lw=0.9, label=lab))
    a.axvspan(0, tfit, color="#eef6ec", zorder=0); a.axhline(0, color=ps.GRID, lw=0.7); a.set_xlim(0, tend); a.set_ylim(-1.15, 1.15)
    lg = a.legend(handles=hs, loc="best", fontsize=5.2, frameon=True, framealpha=0.9, edgecolor="none", handlelength=1.5, borderaxespad=0.25, labelspacing=0.15, borderpad=0.25); lg.set_zorder(10)

def _tfim_overlay(a):
    from matplotlib.lines import Line2D
    ex = pd.read_csv(f"{TF30}/tfim_30x30_g3.044_extq.csv"); L = 30; k = lambda m: 2 * PI * m / L; hs = []
    sel = [((0, 0), r"$\Gamma$"), ((15, 0), "X"), ((7, 7), r"$(\frac{7\pi}{15},\frac{7\pi}{15})$"), ((15, 15), "M")]
    for i, ((m, n), lab) in enumerate(sel):
        g = ex[np.isclose(ex.kx, k(m), atol=1e-4) & np.isclose(ex.ky, k(n), atol=1e-4)]
        d = g[(g.data == 1) & (g["rank"] == 2)].sort_values("time"); c0 = d.Re.iloc[0]
        e = pd.concat([d.head(1), d, g[(g.data == 0) & (g["rank"] == 2)].sort_values("time")])
        a.plot(e.time, e.Re / c0, "-", color=KCOL[i], lw=0.9, zorder=2)
        a.plot(d.time, d.Re / c0, KMK[i], ms=2.6, color=KCOL[i], mec="white", mew=0.25, zorder=3)
        hs.append(Line2D([], [], color=KCOL[i], marker=KMK[i], ms=3, mec="white", mew=0.25, lw=0.9, label=lab))
    a.axvspan(0, 0.5, color="#eef6ec", zorder=0); a.axhline(0, color=ps.GRID, lw=0.7); a.set_xlim(0, 1.0); a.set_ylim(-1.15, 1.15)
    lg = a.legend(handles=hs, loc="best", fontsize=5.2, frameon=True, framealpha=0.9, edgecolor="none", handlelength=1.5, borderaxespad=0.25, labelspacing=0.15, borderpad=0.25); lg.set_zorder(10)

def fig_correlations_all():
    """Re C(k,t)/C(k,0) for every model in one figure: points = PP-NQS data in the fit window (task-bootstrap errors), lines = rank-2
    PSD-Prony model fitted in the window (shaded) and continued to t = 1; momenta overlaid per panel."""
    fig, ax = plt.subplots(3, 3, figsize=(ps.WIDTH_2COL, 5.0), sharex=True, sharey=True, gridspec_kw=dict(hspace=0.30, wspace=0.07))
    HS = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8")
    _overlay(ax[0, 0], pd.read_csv(f"{HS}/nqs_signals.csv"), pd.read_csv(f"{HS}/poles/nqs_tJ1.2_boot_r2.csv"),
             [(PI, 0, "X"), (PI / 2, PI / 2, r"$(\frac{\pi}{2},\frac{\pi}{2})$"), (PI, 3 * PI / 4, r"$(\pi,\frac{3\pi}{4})$"), (PI, PI, "M")], 0.30)
    D = os.path.join(H, "..", "bilayer_analysis", "c8l4_8x8")
    _overlay(ax[0, 1], pd.read_csv(f"{D}/bilayer_8_Cplus_signals.csv"), pd.read_csv(f"{D}/poles_t035/bilayer_8_Cplus_boot_r2.csv"),
             [(PI, 0, "X"), (PI, PI / 2, r"$(\pi,\frac{\pi}{2})$"), (PI, PI, "M")], 0.35)
    _overlay(ax[0, 2], pd.read_csv(f"{D}/bilayer_8_Cminus_signals.csv"), pd.read_csv(f"{D}/poles_t035/bilayer_8_Cminus_boot_r2.csv"),
             [(0, 0, r"$\Gamma$"), (PI, 0, "X"), (PI, PI, "M")], 0.35)
    for j, jp in enumerate(("0.63", "0.72", "0.80")):
        n = f"ss_8_{jp}"; s_, p_ = pd.read_csv(os.path.join(pb.OUT, f"{n}_signals.csv")), pd.read_csv(os.path.join(pb.OUT, "poles", f"{n}_tJ1.2_boot_r2.csv"))
        k3 = (PI / 2, PI / 2, r"$(\frac{\pi}{2},\frac{\pi}{2})$") if jp == "0.63" else (PI, PI, "M")
        _overlay(ax[1, j], s_, p_, [(PI, 0, "X"), (PI, PI / 2, r"$(\pi,\frac{\pi}{2})$"), k3], 0.30)
    for j, n in enumerate(("j1j2_02_6", "j1j2_05_6")):
        s_, p_ = pd.read_csv(os.path.join(pb.OUT, f"{n}_signals.csv")), pd.read_csv(os.path.join(pb.OUT, "poles", f"{n}_tJ1.2_boot_r2.csv"))
        _overlay(ax[2, j], s_, p_, [(PI, 0, "X"), (2 * PI / 3, PI / 3, r"$(\frac{2\pi}{3},\frac{\pi}{3})$"), (PI, PI / 3, r"$(\pi,\frac{\pi}{3})$"), (PI, PI, "M")], 0.30)
    _tfim_overlay(ax[2, 2])
    titles = [r"square $8\times8$", r"bilayer $2\times8\times8$, $k_z=0$", r"bilayer $2\times8\times8$, $k_z=\pi$",
              r"S–S $8\times8$, $J'/J=0.63$ (dimer)", r"S–S $8\times8$, $J'/J=0.72$", r"S–S $8\times8$, $J'/J=0.80$",
              r"$J_1$–$J_2$ $6\times6$, $J_2=0.2$", r"$J_1$–$J_2$ $6\times6$, $J_2=0.5$", r"TFIM $30\times30$, $g_c$"]
    for i, (a, t_) in enumerate(zip(ax.flat, titles)):
        a.set_title(rf"$\bf ({'abcdefghi'[i]})$ " + t_, fontsize=7.0, loc="left"); a.tick_params(labelsize=6.3)
        a.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); a.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"])
    for a in ax[:, 0]: a.set_ylabel(r"Re $C(\mathbf{k},t)/C(\mathbf{k},0)$", fontsize=7)
    fig.supxlabel(r"$t$   (points: PP-NQS data, task-bootstrap errors; shaded: fit window; lines: rank-2 PSD-Prony model continued to $t=1$)", fontsize=7, y=0.01)
    ps.save(fig, "fig_correlations_all")
FIGS["corr_all"] = fig_correlations_all


def fig_fullbz_all():
    """one figure for every full-zone map (2026-11-22): lowest line on all L^2 momenta, 2 x 4 panels; hatched: bootstrap error > 0.3 J"""
    spec = [("square_10_106k", 10, r"2D Heisenberg" + "\n" + r"$10\times10$", 3.2, 0.3), ("bilayer_8_Cplus", 8, r"Heisenberg bilayer" + "\n" + r"$2\times8\times8$, $k_z=0$", 3.2, 0.3),
            ("bilayer_8_Cminus", 8, r"Heisenberg bilayer" + "\n" + r"$2\times8\times8$, $k_z=\pi$", 3.2, 0.3), ("j1j2_02_8", 8, r"$J_1$–$J_2$" + "\n" + r"$8\times8$, $J_2/J_1=0.2$", 2.6, 0.3),
            ("ss_10_0.63_exact", 10, r"Shastry–Sutherland" + "\n" + r"$10\times10$, $J'/J=0.63$", 1.6, 0.3), ("ss_10_0.72", 10, r"Shastry–Sutherland" + "\n" + r"$10\times10$, $J'/J=0.72$", 1.6, 0.3),
            ("ss_10_0.80", 10, r"Shastry–Sutherland" + "\n" + r"$10\times10$, $J'/J=0.80$", 1.6, 0.3), ("tfim_30", 30, r"TFIM" + "\n" + r"$30\times30$, $g_c$", 10, None)]
    nc = 4
    if NOSS:   # 5 panels: square, bilayer x2, J1-J2, TFIM on a 2 x 3 grid, last cell empty
        spec = [x for x in spec if not x[0].startswith("ss_")]; nc = 3
        spec.append(("j1j2_05_10", 10, r"$J_1$–$J_2$" + "\n" + r"$10\times10$, $J_2/J_1=0.5$", 2.6, 0.3))   # user 2026-12-02: fills the empty cell
        spec = [x for x in spec if not x[0].startswith("bilayer_8")] + [   # user 2026-12-02: production bilayer lattice 2x10x10
            ("bilayer_10_Cplus", 10, r"Heisenberg bilayer" + "\n" + r"$2\times10\times10$, $k_z=0$", 3.2, 0.3),
            ("bilayer_10_Cminus", 10, r"Heisenberg bilayer" + "\n" + r"$2\times10\times10$, $k_z=\pi$", 3.2, 0.3)]
        order = ["tfim_30", "square_10_106k", "bilayer_10_Cplus", "bilayer_10_Cminus", "j1j2_02_8", "j1j2_05_10"]   # user 2026-12-02: TFIM, Heisenberg, bilayer, J1-J2
        spec = sorted(spec, key=lambda x: order.index(x[0]))
    fig, ax = plt.subplots(2, nc, figsize=(ps.WIDTH_2COL, 3.6 if nc == 4 else 4.4), gridspec_kw=dict(hspace=0.30, wspace=0.55))
    for a in list(ax.flat)[len(spec):]: a.set_visible(False)
    for i, (a, (tag, L, tt, wmax, hatch)) in enumerate(zip(ax.flat, spec)):
        D = _prep(tag)
        bz_panel(a, D, L, "omega", VIOLET, hatch_sd=hatch, label=r"$\omega/J$", vmin=0, vmax=wmax)
        if tag in GAPLESS: a.plot([0], [0], "o", ms=3.5, mfc="white", mec=ps.OURS, mew=0.9)
        a.set_title(rf"$\bf ({'abcdefgh'[i]})$ " + tt, fontsize=6.6, loc="left", pad=4)
        if i % nc: a.set_ylabel("")
        if i < nc and i + nc < len(spec): a.set_xlabel("")
    ps.save(fig, "fig_fullbz_all" + ("_v2" if NOSS else ""))
FIGS["bz_all"] = fig_fullbz_all

def fig_tfim_checks():
    """TFIM checks in one figure (2026-11-22): (a, b) 4x4 against exact dynamics, (c, d) Gamma gap against the fit window,
    (e, f) weight cap 6 vs 8 on 20x20, same samples"""
    fig, ax = plt.subplots(3, 2, figsize=(ps.WIDTH_2COL * 0.9, 7.0), gridspec_kw=dict(hspace=0.55, wspace=0.32))
    fig_tfim_4x4(axes=ax[0], letters="ab"); fig_tfim_window(axes=ax[1], letters="cd"); fig_tfim_truncation(axes=ax[2], letters="ef")
    ps.save(fig, "fig_tfim_checks")

def fig_tfim_gs():
    """TFIM ground states in one figure (2026-11-22): (a-c) energy and variance against the CNN, |S(Gamma,t)| check; (d) training, L = 4-24"""
    import matplotlib.gridspec as gsp
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 5.3)); G = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.35], hspace=0.42)
    top = G[0].subgridspec(1, 3, wspace=0.42); bot = G[1].subgridspec(2, 6, hspace=0.12, wspace=0.55)
    fig_tfim_benchmark(axes=[fig.add_subplot(top[0, i]) for i in range(3)], letters="abc")
    ax = np.empty((2, 6), dtype=object)
    for j in range(6):
        ax[0, j] = fig.add_subplot(bot[0, j]); ax[1, j] = fig.add_subplot(bot[1, j], sharex=ax[0, j])
    fig_tfim_training(ax=ax); ps.panel(ax[0, 0], "d")
    ps.save(fig, "fig_tfim_gs")
def fig_tfim_checks_v2():
    """user 2026-12-02: only the 4x4 check against exact dynamics (old panels a, b); the window (c, d) and weight-cap (e, f) panels
    are stated with numbers in the text"""
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL * 0.9, 2.55), gridspec_kw=dict(wspace=0.32))
    fig_tfim_4x4(axes=ax, letters="ab"); ps.save(fig, "fig_tfim_checks_v2")
FIGS.update({"tfim_checks": fig_tfim_checks, "tfim_gs": fig_tfim_gs, "tfim_checks_v2": fig_tfim_checks_v2})

if __name__ == "__main__":
    for n_ in sys.argv[1:] or list(FIGS):
        FIGS[n_](); print("wrote", n_)
