#!/usr/bin/env python3
"""mps_vs_nqs_fig.py -- appendix C. (a) contraction cost per sample and thread vs t on 4×4, same W(t) (1e-6 + w8, both
channels): MPS perfectly sampled (DMRG, D = 256, exact for 16 sites) vs the C4v-projected RBM (α = 8); (b) samples needed relative
to independent (perfectly sampled MPS) samples, 2·τ_int of the production Metropolis sampler (16 chains, 2 sweeps between samples),
for E_loc, S(X), S(M) per sample. The 8×8 numbers (DMRG D = 200–2000, MPS sampling) come from the cluster package.
    -> NQS-PP-study/manuscript/figures/appendix/fig_mps_vs_nqs.{pdf,png}"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/protocol_bands")); import paper_style as ps
import matplotlib.pyplot as plt
ps.apply(); OUT = os.path.join(H, "..", "..", "manuscript", "figures", "appendix")
tf = os.path.join(H, "out_sq4_t03_timing.csv"); tf = tf if os.path.isfile(tf) else os.path.join(H, "out_sq4_timing.csv")
T = pd.read_csv(tf); T = T[T.stage.str.startswith("contract_t")]; T["t"] = (T.stage.str.replace("contract_t", "").astype(int) * 0.05).round(3); T = T[T.t > 0]
nq = []
for ch in ("xtx", "ztz"):
    q = pd.read_csv(os.path.join(H, "cmp4", f"timing_{ch}_square_s1.csv")); q["per"] = q.contract_s * q.threads / q.samples
    q["t"] = q.t.round(3); nq.append(q[["t", "per", "n_groups"]])
NQ = nq[0].merge(nq[1], on="t", suffixes=("_x", "_z")); NQ["per"] = NQ.per_x + NQ.per_z; NQ = NQ[NQ.t > 0]
fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.6), gridspec_kw=dict(wspace=0.32, width_ratios=[1, 1.1]))
a.semilogy(T.t, T.seconds, "D-", color=ps.ALT, ms=4.5, label=r"perfectly sampled MPS, $D=256$")
a.semilogy(NQ.t, NQ.per, "o-", color=ps.OURS, ms=4.5, label=r"NQS (RBM, $\alpha=8$)")
a.set_xlabel(r"$t$"); a.set_ylabel("s per sample per thread"); a.legend(loc="upper left", fontsize=6.8)
a.set_title(r"$4\times4$: contraction cost, same $W(t)$", loc="left", fontsize=8.5); ps.panel(a, "a")
tau = []
for f, lab in (("sq4.txt", r"$4\times4$, $J_2=0$"), ("j4.txt", r"$4\times4$, $J_2=0.5$"), ("j6.txt", r"$6\times6$, $J_2=0.5$")):
    for l in open(os.path.join(H, "..", "autocorr", f)):
        if l.startswith("TAU,"): p = l.strip().split(","); tau.append(dict(state=lab, obs=p[2], f=float(p[4])))
TA = pd.DataFrame(tau); obs = ["E_loc/N", "S(X) per sample", "S(M) per sample"]; olab = [r"$E_{\rm loc}$", r"$S(X)$", r"$S(M)$"]
cols = [ps.INK2, ps.ALT, ps.OURS]; w = 0.25
for i, (st, col) in enumerate(zip(TA.state.unique(), cols)):
    v = [TA[(TA.state == st) & (TA.obs == o)].f.iloc[0] for o in obs]
    b.bar(np.arange(3) + (i - 1) * w, v, width=w * 0.9, color=col, label=st)
b.axhline(1, color=ps.REF, ls="--", lw=1, label="independent samples (MPS)")
b.set_xticks(range(3)); b.set_xticklabels(olab); b.set_ylabel(r"samples needed, $2\tau_{\rm int}$"); b.legend(loc="upper left", fontsize=6.6)
b.set_title("Markov chain vs independent samples", loc="left", fontsize=8.5); ps.panel(b, "b"); b.grid(axis="x", visible=False)
ps.save(fig, os.path.join(OUT, "fig_mps_vs_nqs")); print("wrote fig_mps_vs_nqs from", os.path.basename(tf))
