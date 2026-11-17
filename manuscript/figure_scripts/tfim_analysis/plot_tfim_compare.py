#!/usr/bin/env python3
"""TFIM at g_c: PP-NQS vs Mendes-Santos, Schmitt, Heyl PRL 131, 046501 (2023) (Zenodo 7766984).
Reads state_checks.txt (ROW lines from check_tfim_state.jl), gap_scan_jk.csv (gap_scan_jk.jl), lit_tfim.csv;
writes fig_tfim_compare.png and tfim_summary.csv.
Panels: (a) E/N − e_inf; (b) var(E)/N; (c) S(0) vs L with A·L^(1−η); (d) Γ gap: lit, ours (t ≤ 0.5), sum-rule centroid
2g⟨X⟩/S(0) (strict upper bound); (e) |S(Γ,t)|/S(0) vs t (truncation collapse)."""
import glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
g = 3.044; eta = 0.0363
rows = [l.strip().split(",")[1:] for l in open("state_rows_all.txt") if l.startswith("ROW,")]
st = pd.DataFrame(rows, columns="L file E dE var X dX ZZ dZZ S0 dS0 U dU far dfar P".split()).drop(columns="file").astype(float)
st["L"] = st.L.astype(int)
# sizes whose independent check is not finished: training-log energy/variance + t = 0 PP-NQS correlations (flagged)
fb = pd.read_csv("tfim_from_logs.csv"); st["src"] = "check"
for _, r in fb.iterrows():
    if r.L not in set(st.L) and np.isfinite(r.E_log):
        st.loc[len(st)] = dict(L=int(r.L), E=r.E_log, dE=r.dE_log, var=r.var_log, X=r.X_derived, dX=0.002, ZZ=r.ZZnn_t0,
                               dZZ=0.002, S0=r.S0_t0, dS0=0.4, U=np.nan, dU=np.nan, far=np.nan, dfar=np.nan, P=1.0, src="log+t0")
# L = 20: the retrained state (2026-11-09, 1500 iterations; NQS-PP-results/tfim_20x20_g3.044): training-log energy and
# variance (last 100 iterations; dE = per-iteration statistical error), t = 0 correlations of the 24-chunk w6 contraction (⟨ZZ⟩_nn, S(0)), ⟨X⟩ from E = −2⟨ZZ⟩ − g⟨X⟩
R20 = "/Users/arnab/arnab/workspace/PP-Dynamics/NQS-PP-results"
st = st[st.L != 20].reset_index(drop=True)
st.loc[len(st)] = dict(L=20, E=-3.2340756, dE=4.0e-6, var=5.22e-5, X=0.89743, dX=0.0005, ZZ=0.25115, dZZ=0.0007, S0=22.094, dS0=0.184,
                       U=np.nan, dU=np.nan, far=0.0380, dfar=np.nan, P=1.0, src="retrained, log+t0")
st = st.sort_values("L"); print(st[["L", "src"]].to_string(index=False))
lit = pd.read_csv("lit_tfim.csv")
c = "label,L,nch,tmax,rank,gap,gap_err,w_gap,dom,dom_err,resid,S0,S0_err,m1,m1_err".split(",")
gs = pd.concat([pd.read_csv("gap_scan_jk.csv", names=c), pd.read_csv(f"{R20}/analysis_2026-11-08/gap_scan_jk_L20.csv", names=c)
                if False else pd.read_csv(f"{R20}/analysis_2026-11-08/tfim/gap_scan_jk_L20.csv", names=c)], ignore_index=True)
use = {L: lab for L, lab in {8: "new_8", 12: "new_12", 16: "new_16", 20: "L20_w6", 24: "new_24_t1"}.items() if L in set(st.L)}
ours = []
for L, lab in use.items():
    q = gs[(gs.label == lab) & (gs["rank"] == 1)]
    r5 = q[np.isclose(q.tmax, 0.5)].iloc[0]; win = q[(q.tmax >= 0.3) & (q.tmax <= 0.5)]
    s = st[st.L == L].iloc[0]
    ours.append(dict(L=L, gap=r5.gap, gap_err=r5.gap_err, gap_lo=win.gap.min(), gap_hi=win.gap.max(),
                     centroid=2 * g * s.X / s.S0, centroid_err=2 * g * s.X / s.S0 * np.hypot(s.dS0 / s.S0, s.dX / s.X),
                     E=s.E, dE=s.dE, var=s["var"], X=s.X, ZZ=s.ZZ, S0=s.S0, dS0=s.dS0, U=s.U, P=s.P))
ours = pd.DataFrame(ours)
lit["centroid"] = 2 * g * lit.X / lit.S0
m = ours.merge(lit, on="L", how="outer", suffixes=("", "_lit")).sort_values("L")
m.to_csv("tfim_summary.csv", index=False)

fig, ax = plt.subplots(2, 3, figsize=(15, 8.6)); ax = ax.ravel()
co, cl = "#1f6fb4", "#d1495b"
# (a) energy
x = np.linspace(4, 26, 100)
both = m.dropna(subset=["E", "E_lit"])
ax[0].bar(both.L, (both.E - both.E_lit) * 1e5, width=1.6, color=co, yerr=both.dE * 1e5, capsize=3)
for _, r in both.iterrows():
    ax[0].text(r.L, (r.E - r.E_lit) * 1e5 - 0.4, f"{(r.E - r.E_lit) * 1e5:.1f}", ha="center", va="top", fontsize=9)
ax[0].axhline(0, c="k", lw=0.8)
ax[0].set(xlabel="L", ylabel=r"$(E/N)_{\rm ours} - (E/N)_{\rm lit}$  [$10^{-5}$]", xticks=list(both.L),
          title="(a) energy vs CNN (negative = our state lower)")
ax[0].set_ylim(min(-7, ((both.E - both.E_lit) * 1e5).min() - 1.5), 1)
# (b) variance
ax[1].semilogy(ours.L, ours["var"], "o-", c=co, label="PP-NQS RBM"); ax[1].semilogy(lit.L, lit["var"], "s--", c=cl, label="CNN (lit.)")
ax[1].set(xlabel="L", ylabel="var(E)/N", title="(b) energy variance per site (→ 0 for an eigenstate)"); ax[1].legend(fontsize=8)
# (c) S(0)
ax[2].errorbar(ours.L, ours.S0, ours.dS0, fmt="o-", c=co, label="PP-NQS RBM (L = 20: retrained state)")
ax[2].plot(lit.L, lit.S0, "s--", c=cl, label="CNN (lit., largest filter)")
A = ours[ours.L <= 12].eval("S0").values / ours[ours.L <= 12].L.values ** (1 - eta)
ax[2].plot(x, A.mean() * x ** (1 - eta), ":", c="gray", label=r"$A\,L^{1-\eta}$ (fit L ≤ 12, η = 0.036)")
ax[2].set(xlabel="L", ylabel=r"$S^{zz}(\Gamma)=\sum_r\langle Z_0Z_r\rangle$", title="(c) critical correlations"); ax[2].legend(fontsize=8)
# (d) gap
ax[3].plot(lit.L, lit.gap * lit.L, "s--", c=cl, label="lit. gap Δ (CNN, t ≤ 20)")
ax[3].errorbar(ours.L, ours.gap * ours.L, ours.gap_err * ours.L, fmt="o-", c=co, label="PP-NQS Δ, rank 1, t ≤ 0.5")
ax[3].fill_between(ours.L, ours.gap_lo * ours.L, ours.gap_hi * ours.L, color=co, alpha=0.15, label="PP-NQS, t ≤ 0.3–0.5 spread")
ax[3].errorbar(ours.L, ours.centroid * ours.L, ours.centroid_err * ours.L, fmt="^:", c="k", mfc="none",
               label=r"sum rule $\langle\omega\rangle=2g\langle X\rangle/S(0)$ (ours) ≥ Δ")
ax[3].plot(lit.L, lit.centroid * lit.L, "v:", c=cl, mfc="none", label="sum rule (lit. state)")
ax[3].plot([4], [1.0968 * 4], "k*", ms=11, label="exact 4×4 (ED)")
zl = (lit.gap * lit.L)[lit.L <= 12].mean(); ax[3].axhline(zl, c=cl, lw=0.8, ls="-.", label=f"lit. L ≤ 12 mean ΔL = {zl:.2f} (z = 1)")
ax[3].set(xlabel="L", ylabel=r"$\Delta(\Gamma)\cdot L$", title="(d) Γ gap × L (z = 1 ⇒ flat)"); ax[3].legend(fontsize=7)
# (e) |S(Γ,t)|
sets = {"24×24 (8 chunks)": "../PP-NQS-TFIM-update-2026-11-07/PP-NQS-TFIM-t1/tfim_24x24_g3.044/results/nqs_corr_*_t1_s*.csv",
        "20×20 first state (3 chunks)": "../PP-NQS-TFIM-t1__tfim_20x20_g3.044/completed_raw_csv/*_s*.csv",
        "20×20 retrained, w6 (24 chunks)": f"{R20}/tfim_20x20_g3.044/results/nqs_corr_*_w6_a4_t1_s*.csv",
        "20×20 retrained, w8 (8 chunks)": f"{R20}/tfim_20x20_g3.044/results/nqs_corr_*_w8_a4_t1_s*.csv",
        "16×16 (4 chunks)": "../PP-NQS-TFIM-update-2026-11-07/PP-NQS-TFIM-small-2026-11-06/tfim_16x16_g3.044/results/nqs_corr_*_t1_s*.csv",
        "8×8 (4 chunks)": "../PP-NQS-TFIM-update-2026-11-07/PP-NQS-TFIM-small-2026-11-06/tfim_8x8_g3.044/results/nqs_corr_*_t1_s*.csv"}
for k, gl in sets.items():
    S = []
    for f in sorted(glob.glob(gl)):
        d = pd.read_csv(f); d["time"] = d.time.round(6); S.append(d.groupby("time")[["Re", "Im"]].sum())
    mm = sum(S) / len(S); a = np.abs(mm.Re + 1j * mm.Im)
    ax[4].plot(mm.index, a / a.iloc[0], label=k, lw=2.2 if "retrained" in k else 1.2, ls="--" if "w8" in k else "-")
ax[4].axvline(0.5, c="gray", ls=":"); ax[4].axhline(1, c="gray", lw=0.5)
ax[4].set(xlabel="t (1/J)", ylabel=r"$|S(\Gamma,t)|/S(\Gamma,0)$", title="(e) |S(Γ,t)|/S(0): truncation check (cutoff 1e-6; w ≤ 6 unless noted)", ylim=(0, 1.1))
ax[4].legend(fontsize=8)
# (f) text table
ax[5].axis("off")
t = ["L   Δ_ours(t≤0.5)   Δ_lit    ⟨ω⟩_ours  ⟨ω⟩_lit   S0_ours  S0_lit"]
for _, r in m.iterrows():
    f = lambda v, fm: (fm % v) if np.isfinite(v) else "   –  "
    t.append(f"{int(r.L):<3d} {f(r.gap,'%.3f')}±{f(r.gap_err,'%.3f')}   {f(r.gap_lit,'%.4f')}  {f(r.centroid,'%.3f')}    "
             f"{f(r.centroid_lit,'%.3f')}    {f(r.S0,'%5.2f')}   {f(r.S0_lit,'%5.2f')}")
ax[5].text(0, 1, "\n".join(t), family="monospace", fontsize=8.5, va="top")
fig.suptitle("2D TFIM at g = 3.044: PP-NQS vs Mendes-Santos, Schmitt & Heyl, PRL 131, 046501 (2023)", fontsize=12)
fig.tight_layout(); fig.savefig("fig_tfim_compare.png", dpi=150)
print(m.to_string())
