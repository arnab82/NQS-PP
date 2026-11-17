#!/usr/bin/env python3
"""compare4.py -- appendix A4: TDVP-NQS vs PP-NQS on 4×4 against exact dynamics, J2 = 0 (w8) and J2 = 0.5 (w10).
Error metric: rms over sites of |C^zz_j(t) − C^zz_j,exact(t)| (zz channel: the one TDVP evolves).
  TDVP (exact sums): tdvp/out_L4_J2{0.0,0.5}_dt0.005_ns0*_corr.csv, own exact reference (expm), NetKet site order.
  PP × exact state (truncation only) and PP-NQS (2000 samples per time): mps_pp/cmp4/, exact = untruncated Strang Trotter
  (test_lattice_trotter.jl) on the exact ground state, our site order.
    python3 compare4.py  -> compare4.csv, NQS-PP/manuscript/figures/paper/fig_tdvp_vs_ppnqs.{pdf,png}
"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H)
sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/protocol_bands")); import paper_style as ps
import matplotlib.pyplot as plt
ps.apply(); OUT = os.path.expanduser("~/arnab/workspace/NQS-PP/manuscript/figures/paper")
rows = []
def rms(a): return float(np.sqrt(np.mean(np.abs(a) ** 2)))
for j2, lat in (("0.0", "square"), ("0.5", "j1j2")):
    f = sorted(glob.glob(os.path.join(B, "tdvp", f"out_L4_J2{j2}_dt0.005_ns0*_corr.csv")))[0]
    d = pd.read_csv(f); st = pd.read_csv(f.replace("_corr", "_steps"))
    for t, g in d.groupby("t"):
        rows.append(dict(J2=float(j2), method="TDVP-NQS", t=round(t, 3), err=rms((g.re + 1j * g.im) - (g.exact_re + 1j * g.exact_im)),
                         fid=float(st[np.isclose(st.t, t)].fidelity_vs_exact.iloc[0])))
    ex = pd.read_csv(os.path.join(B, "mps_pp", "cmp4", f"exact_{lat}.csv")); ex["time"] = ex.time.round(3)
    pe = os.path.join(B, "mps_pp", "cmp4", f"ppexact_{lat}.csv")
    if os.path.isfile(pe):
        q = pd.read_csv(pe); q["time"] = q.time.round(3); m = q.merge(ex, on=["time", "site"], suffixes=("", "_ex"))
        for t, g in m.groupby("time"):
            rows.append(dict(J2=float(j2), method="PP × exact state", t=t, err=rms((g.zz_re + 1j * g.zz_im) - (g.zz_re_ex + 1j * g.zz_im_ex))))
    pn = os.path.join(B, "mps_pp", "cmp4", f"nqs_corr_ztz_{lat}_t1_s1.csv")
    if os.path.isfile(pn):
        q = pd.read_csv(pn); q["time"] = q.time.round(3); m = q.merge(ex, left_on=["time", "site"], right_on=["time", "site"])
        for t, g in m.groupby("time"):
            rows.append(dict(J2=float(j2), method="PP-NQS", t=t, err=rms((g.Re + 1j * g.Im) - (g.zz_re + 1j * g.zz_im)),
                             noise=rms(np.hypot(g.err_Re, g.err_Im))))
    mc = sorted(glob.glob(os.path.join(B, "tdvp", f"out_L4_J2{j2}_dt0.005_ns2000*_mccorr.csv")))
    if mc:
        q = pd.read_csv(mc[0]).merge(d[["t", "site", "exact_re", "exact_im"]], on=["t", "site"])
        for t, g in q.groupby("t"):
            rows.append(dict(J2=float(j2), method="TDVP-NQS, 2000 samples", t=round(t, 3), err=rms((g.re + 1j * g.im) - (g.exact_re + 1j * g.exact_im))))
R = pd.DataFrame(rows); R.to_csv(os.path.join(H, "compare4.csv"), index=False); print(R.pivot_table(index="t", columns=["J2", "method"], values="err").round(4).to_string())
fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.5), gridspec_kw=dict(wspace=0.35))
STY = {"TDVP-NQS": (ps.ALT, "D", "-"), "TDVP-NQS, 2000 samples": (ps.ALT, "D", ":"), "PP-NQS": (ps.OURS, "o", "-"),
       "PP × exact state": (ps.OURS, "s", ":")}
LAB = {"TDVP-NQS": "TDVP-NQS, exact sums", "TDVP-NQS, 2000 samples": "TDVP-NQS, 2000 samples", "PP-NQS": "PP-NQS, 2000 samples",
       "PP × exact state": "PP × exact state (truncation)"}
for k, j2 in enumerate((0.0, 0.5)):
    a = ax[k]
    for m, (col, mk, ls) in STY.items():
        q = R[(R.J2 == j2) & (R.method == m)].sort_values("t")
        if len(q): a.plot(q.t, q.err, mk + ls, color=col, ms=4, lw=1.2, mfc="white" if ls == ":" else col, label=LAB[m])
        if m == "PP-NQS" and len(q): a.fill_between(q.t, 0, q.noise, color=ps.OURS, alpha=0.12, lw=0, label="PP-NQS sampling noise (1σ)")
    a.set_xlabel(r"$t$"); a.set_ylabel(r"rms error of $C^{zz}_j(t)$" if k == 0 else ""); a.set_ylim(0, None)
    a.set_title(rf"$4\times4$, $J_2={j2:g}$ ({'w8' if j2 == 0 else 'w10'})", loc="left", fontsize=8.5); ps.panel(a, "ab"[k])
ax[0].legend(loc="upper right", fontsize=5.8); [a_.set_ylim(0, 0.09) for a_ in ax[:2]]
a = ax[2]
for j2, col, mk in ((0.0, ps.INK2, "o"), (0.5, ps.ALT, "^")):
    q = R[(R.J2 == j2) & (R.method == "TDVP-NQS")].sort_values("t")
    a.plot(q.t, 1 - q.fid, mk + "-", color=col, ms=4, lw=1.2, label=rf"$J_2={j2:g}$")
a.set_xlabel(r"$t$"); a.set_ylabel(r"$1-F$ (TDVP vs exact)"); a.legend(loc="upper left", fontsize=6.6)
a.set_title("TDVP infidelity", loc="left", fontsize=8.5); ps.panel(a, "c")
ps.save(fig, os.path.join(OUT, "fig_tdvp_vs_ppnqs")); print("wrote fig_tdvp_vs_ppnqs")
