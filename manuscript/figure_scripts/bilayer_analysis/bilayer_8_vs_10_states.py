"""bilayer_8_vs_10_states.py -- square bilayer J_perp = J: 2x8x8 against both 2x10x10 states (18 Nov, 21 Nov; 16 tasks x 500 samples
per channel each), t <= 0.30, rank 2, against QMC on 2x20x20 (Lohofer et al. 2015, digitized; literature only).
    python3 bilayer_8_vs_10_states.py -> fig_bilayer_8_vs_10_states.png, bilayer_8_vs_10_states.csv"""
import os, sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "protocol_bands"))
import paper_style as ps, protocol_bands as pb
PI = np.pi
Q = pd.read_csv(os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
def pos(kx, ky):
    a_, b_ = sorted([abs(kx if kx <= PI + 1e-9 else 2 * PI - kx), abs(ky if ky <= PI + 1e-9 else 2 * PI - ky)], reverse=True)
    if np.isclose(b_, 0): return 10 * a_ / PI
    if np.isclose(a_, PI): return 10 + 10 * b_ / PI
    if np.isclose(a_, b_): return 20 + 10 * (1 - a_ / PI)
    return None
SETS = [("8x8", 8, "c8l4_8x8", "poles_t035"), ("10x10, 18 Nov", 10, "c8l4_10x10_old18task", "poles_t030"), ("10x10, 21 Nov", 10, "c8l4_10x10_it1210", "poles_t030")]   # 8x8x2: the paper production fit t <= 0.35
rows = []
for nm, L, D, PD in SETS:
    for ch in ("Cplus", "Cminus"):
        BT = pd.read_csv(os.path.join(H, D, PD, f"bilayer_{L}_{ch}_boot_r2.csv")); SG = pd.read_csv(os.path.join(H, D, f"bilayer_{L}_{ch}_signals.csv"))
        S0 = SG[np.isclose(SG.t, 0) & (SG.real == 0)]
        for (kx, ky) in set(zip(BT.kx.round(6), BT.ky.round(6))):
            x = pos(kx, ky)
            if x is None or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            g = BT[np.isclose(BT.kx, kx, atol=1e-5) & np.isclose(BT.ky, ky, atol=1e-5)]
            reps = np.array([pb.lowest(h) for _, h in g[g.real > 0].groupby("real")]); om = pb.lowest(g[g.real == 0])
            if ch == "Cminus" and np.isclose(kx, PI) and np.isclose(ky, PI):
                dom = lambda h: abs(h[h.weight > 0].sort_values("weight").omega.iloc[-1])
                om = dom(g[g.real == 0]); reps = np.array([dom(h) for _, h in g[g.real > 0].groupby("real")])
            s = S0[np.isclose(S0.kx, kx, atol=1e-5) & np.isclose(S0.ky, ky, atol=1e-5)].Re
            rows.append(dict(set=nm, L=L, ch=ch, x=round(x, 3), omega=om, sd=np.nanstd(reps), S=s.iloc[0] if len(s) else np.nan))
R = pd.DataFrame(rows).drop_duplicates(["set", "ch", "x"]).sort_values(["ch", "set", "x"])
for ch, kz in (("Cplus", 0.0), ("Cminus", PI)):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i"); m = R.ch == ch; R.loc[m, "qmc"] = np.interp(R.x[m], q.i, q.value)
R.to_csv(os.path.join(H, "bilayer_8_vs_10_states.csv"), index=False)
ps.apply(); fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.7), sharey=True, gridspec_kw=dict(wspace=0.08))
ST = {"8x8": (ps.INK2, "^", -0.25, r"$2\times8\times8$, 6500 samples, $t\leq0.35$ (paper)"), "10x10, 18 Nov": (ps.ALT, "s", 0.0, r"$2\times10\times10$, 18 Nov state, 8000 samples, $t\leq0.30$"),
      "10x10, 21 Nov": (ps.OURS, "o", 0.25, r"$2\times10\times10$, 21 Nov state, 8000 samples, $t\leq0.30$")}
for a, (ch, kz, lab) in zip(ax, (("Cplus", 0.0, r"$k_z=0$"), ("Cminus", PI, r"$k_z=\pi$"))):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    a.plot(q.i, q.value, "D-", color=ps.INK, mfc="white", ms=3.5, lw=0.9, label=r"QMC $2\times20\times20$ (Lohöfer et al. 2015)")
    for nm, (col, mk, off, txt) in ST.items():
        r = R[(R.set == nm) & (R.ch == ch)].sort_values("x")
        a.plot(r.x + off, r.omega, "-", color=col, lw=0.8, alpha=0.8)
        a.errorbar(r.x + off, r.omega, yerr=r.sd.fillna(0), fmt=mk, color=col, ms=3.6, mec="white", mew=0.3, elinewidth=0.8, capsize=1.5,
                   label=f"PP-NQS {txt}")
    a.set_xticks([0, 10, 20, 30]); a.set_xticklabels(["Γ", "X", "M", "Γ"]); a.set_xlim(-0.7, 30.7); a.set_ylim(0, 3.6)
    a.set_title(lab, fontsize=8.5); [a.axvline(v, color=ps.GRID, lw=0.6, zorder=0) for v in (10, 20)]
ax[0].set_ylabel(r"lowest line $\omega/J$")
ax[0].text(0.02, 0.03, r"rank-2 PSD-Prony, task bootstrap", transform=ax[0].transAxes, fontsize=6.3, color=ps.INK2)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, fontsize=6.4, bbox_to_anchor=(0.5, 0.0), frameon=False)
fig.savefig(os.path.join(H, "fig_bilayer_8_vs_10_states.png"), dpi=220, bbox_inches="tight")
pd.set_option("display.width", 200)
for ch in ("Cplus", "Cminus"):
    w = R[R.ch == ch].pivot_table(index="x", columns="set", values=["omega", "sd"]).round(2); w["qmc"] = R[R.ch == ch].groupby("x").qmc.first().round(2)
    print(f"\n{ch}:"); print(w.to_string())
    for nm in ST:
        r = R[(R.set == nm) & (R.ch == ch)]; ok = r.sd < 0.3; d = r.omega - r.qmc
        print(f"  {nm}: resolved {ok.sum()}/{len(r)}, median Δ vs QMC {d[ok].median():+.3f}, median σ {r.sd.median():.3f}")
