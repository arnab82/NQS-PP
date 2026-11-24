"""bilayer_10_states_compare.py -- square bilayer J_perp = J, 2x10x10: two independent states of the same quality
(18 Nov c8l4: +0.099 %, <S^2> 0.20; 21 Nov c8l4_it1210: +0.101 %, 0.19 vs our SSE QMC), 16 tasks x 500 samples per channel each,
t <= 0.30, rank 2, task bootstrap; against QMC 2x20x20 (Lohofer et al. 2015, digitized). Prints both lines, their difference in
units of the combined error, and the deviation from QMC.   python3 bilayer_10_states_compare.py -> bilayer_10_states.csv"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "protocol_bands")); import protocol_bands as pb
PI = np.pi
Q = pd.read_csv(os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
def pos(kx, ky):
    a_, b_ = sorted([abs(kx if kx <= PI + 1e-9 else 2 * PI - kx), abs(ky if ky <= PI + 1e-9 else 2 * PI - ky)], reverse=True)
    if np.isclose(b_, 0): return 10 * a_ / PI
    if np.isclose(a_, PI): return 10 + 10 * b_ / PI
    if np.isclose(a_, b_): return 20 + 10 * (1 - a_ / PI)
    return None
rows = []
for tag in ("old18task", "it1210"):
    for ch in ("Cplus", "Cminus"):
        BT = pd.read_csv(os.path.join(H, f"c8l4_10x10_{tag}", "poles_t030", f"bilayer_10_{ch}_boot_r2.csv"))
        SG = pd.read_csv(os.path.join(H, f"c8l4_10x10_{tag}", f"bilayer_10_{ch}_signals.csv")); S0 = SG[np.isclose(SG.t, 0) & (SG.real == 0)]
        for (kx, ky) in set(zip(BT.kx.round(6), BT.ky.round(6))):
            x = pos(kx, ky)
            if x is None or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            g = BT[np.isclose(BT.kx, kx, atol=1e-5) & np.isclose(BT.ky, ky, atol=1e-5)]
            reps = np.array([pb.lowest(h) for _, h in g[g.real > 0].groupby("real")]); om = pb.lowest(g[g.real == 0])
            if ch == "Cminus" and np.isclose(kx, PI) and np.isclose(ky, PI):
                dom = lambda h: abs(h[h.weight > 0].sort_values("weight").omega.iloc[-1])
                om = dom(g[g.real == 0]); reps = np.array([dom(h) for _, h in g[g.real > 0].groupby("real")])
            s = S0[np.isclose(S0.kx, kx, atol=1e-5) & np.isclose(S0.ky, ky, atol=1e-5)].Re
            rows.append(dict(tag=tag, ch=ch, x=round(x, 3), kx=kx, ky=ky, omega=om, sd=np.nanstd(reps), S=s.iloc[0] if len(s) else np.nan))
R = pd.DataFrame(rows).drop_duplicates(["tag", "ch", "x"])
W = R.pivot_table(index=["ch", "x"], columns="tag", values=["omega", "sd", "S"]).reset_index()
W.columns = ["_".join(c).strip("_") for c in W.columns]
for ch, kz in (("Cplus", 0.0), ("Cminus", PI)):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i"); m = W.ch == ch
    W.loc[m, "qmc"] = np.interp(W.x[m], q.i, q.value)
W["z_state"] = (W.omega_it1210 - W.omega_old18task) / np.hypot(W.sd_it1210, W.sd_old18task)
W.to_csv(os.path.join(H, "bilayer_10_states.csv"), index=False)
lab = lambda x: {0: "Γ", 10: "X", 20: "M", 30: "Γ"}.get(x, f"{x:g}")
for ch in ("Cplus", "Cminus"):
    w = W[W.ch == ch].sort_values("x"); print(f"\n{ch} ({'k_z = 0' if ch == 'Cplus' else 'k_z = π'}): path pos | S | 18 Nov | 21 Nov | z(21−18) | QMC 2x20x20")
    for r in w.itertuples():
        print(f"  {lab(r.x):>5} {r.S_it1210:5.2f} | {r.omega_old18task:5.2f}({r.sd_old18task*100:3.0f}) | {r.omega_it1210:5.2f}({r.sd_it1210*100:3.0f}) | {r.z_state:+5.1f} | {r.qmc:5.2f}")
    for t in ("old18task", "it1210"):
        ok = w[f"sd_{t}"] < 0.3; d = w[f"omega_{t}"] - w.qmc
        print(f"  {t}: resolved (σ < 0.3 J) {ok.sum()}/{len(w)}, median Δ vs QMC {d[ok].median():+.3f}, median |Δ| {d[ok].abs().median():.3f}, median σ {w[f'sd_{t}'].median():.3f}")
    print(f"  state-to-state: rms z {np.sqrt(np.nanmean(w.z_state**2)):.2f}, |z| > 2 at {int((w.z_state.abs() > 2).sum())} of {len(w)}")

# figure: both states against QMC, one panel per channel
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; import paper_style as ps
ps.apply(); fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.7), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, (ch, kz, lab) in zip(ax, (("Cplus", 0.0, r"$k_z=0$"), ("Cminus", PI, r"$k_z=\pi$"))):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    a.plot(q.i, q.value, "D-", color=ps.INK, mfc="white", ms=3.5, lw=0.9, label=r"QMC $2\times20\times20$ (Lohöfer et al. 2015)")
    for t, col, mk, off, txt in (("old18task", ps.ALT, "s", -0.15, "18 Nov state"), ("it1210", ps.OURS, "o", 0.15, "21 Nov state")):
        r = W[W.ch == ch].sort_values("x")
        a.plot(r.x + off, r[f"omega_{t}"], "-", color=col, lw=0.9, alpha=0.8)
        a.errorbar(r.x + off, r[f"omega_{t}"], yerr=r[f"sd_{t}"].fillna(0), fmt=mk, color=col, ms=3.8, mec="white", mew=0.3, elinewidth=0.8,
                   capsize=1.5, label=rf"PP-NQS $2\times10\times10$, {txt} (8000 samples)")
    a.set_xticks([0, 10, 20, 30]); a.set_xticklabels(["Γ", "X", "M", "Γ"]); a.set_xlim(-0.5, 30.5); a.set_ylim(0, 3.6)
    a.set_title(lab, fontsize=8.5); [a.axvline(v, color=ps.GRID, lw=0.6, zorder=0) for v in (10, 20)]
ax[0].set_ylabel(r"lowest line $\omega/J$")
ax[0].text(0.02, 0.03, r"rank-2 PSD-Prony, $t\leq0.30$, task bootstrap", transform=ax[0].transAxes, fontsize=6.3, color=ps.INK2)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=3, fontsize=6.4, bbox_to_anchor=(0.5, 0.0), frameon=False)
fig.savefig(os.path.join(H, "fig_bilayer_10_two_states.png"), dpi=220, bbox_inches="tight"); print("wrote fig_bilayer_10_two_states.png")
