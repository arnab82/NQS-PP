"""Square bilayer J_perp = J: 8x8x2 against 10x10x2 (16 tasks x 500 samples per channel), both on t <= 0.30 (rank 2), with QMC on
2x20x20 (Lohofer et al. 2015, digitized). python3 bilayer_fss_8_10.py -> fig_bilayer_8_vs_10.png, bilayer_8_vs_10.csv"""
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
rows = []
for L in (8, 10):
    D = os.path.join(H, f"c8l4_{L}x{L}")
    for ch in ("Cplus", "Cminus"):
        BT = pd.read_csv(os.path.join(D, "poles_t030", f"bilayer_{L}_{ch}_boot_r2.csv")); SG = pd.read_csv(os.path.join(D, f"bilayer_{L}_{ch}_signals.csv"))
        S0 = SG[np.isclose(SG.t, 0) & (SG.real == 0)]
        for (kx, ky) in set(zip(BT.kx.round(6), BT.ky.round(6))):
            x = pos(kx, ky)
            if x is None or (ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0)): continue
            g = BT[np.isclose(BT.kx, kx, atol=1e-5) & np.isclose(BT.ky, ky, atol=1e-5)]
            reps = np.array([pb.lowest(h) for _, h in g[g.real > 0].groupby("real")])
            s = S0[np.isclose(S0.kx, kx, atol=1e-5) & np.isclose(S0.ky, ky, atol=1e-5)].Re
            om = pb.lowest(g[g.real == 0])
            if ch == "Cminus" and np.isclose(kx, PI) and np.isclose(ky, PI):   # Goldstone mode: dominant pole (may lie below the 0.05 J cut)
                dom = lambda h: abs(h[h.weight > 0].sort_values("weight").omega.iloc[-1])
                om = dom(g[g.real == 0]); reps = np.array([dom(h) for _, h in g[g.real > 0].groupby("real")])
            rows.append(dict(L=L, ch=ch, x=round(x, 3), kx=kx, ky=ky, omega=om, sd=np.nanstd(reps), S=s.iloc[0] if len(s) else np.nan))
R = pd.DataFrame(rows).drop_duplicates(["L", "ch", "x"]).sort_values(["ch", "L", "x"]); R.to_csv(os.path.join(H, "bilayer_8_vs_10.csv"), index=False)
ps.apply(); fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.6), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, (ch, kz, lab) in zip(ax, (("Cplus", 0.0, r"$k_z=0$"), ("Cminus", PI, r"$k_z=\pi$"))):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    a.plot(q.i, q.value, "D-", color=ps.REF, mfc="white", ms=3.5, lw=0.9, label=r"QMC $2\times20\times20$ (Lohöfer et al. 2015)")
    for L, col, mk, off in ((8, ps.INK2, "s", -0.12), (10, ps.OURS, "o", 0.12)):
        r = R[(R.L == L) & (R.ch == ch)].sort_values("x")
        a.plot(r.x + off, r.omega, "-", color=col, lw=0.9)
        a.errorbar(r.x + off, r.omega, yerr=r.sd.fillna(0), fmt=mk, color=col, ms=3.8, mec="white", mew=0.3, elinewidth=0.8, capsize=1.5,
                   label=rf"PP-NQS ${L}\times{L}\times2$, $t\leq0.30$")
    a.set_xticks([0, 10, 20, 30]); a.set_xticklabels(["Γ", "X", "M", "Γ"]); a.set_xlim(0, 30); a.set_ylim(0, 3.6); a.set_title(lab, fontsize=8.5)
ax[0].set_ylabel(r"lowest line $\omega/J$"); ax[1].legend(fontsize=6.3, loc="lower center")
fig.savefig(os.path.join(H, "fig_bilayer_8_vs_10.png"), dpi=220, bbox_inches="tight")
# deviation from QMC (QMC interpolated along the digitized path index), per size and channel
for ch, kz in (("Cplus", 0.0), ("Cminus", PI)):
    q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i")
    for L in (8, 10):
        r = R[(R.L == L) & (R.ch == ch)].copy(); r["qmc"] = np.interp(r.x, q.i, q.value); r["d"] = r.omega - r.qmc
        ok = r.sd < 0.3
        print(f"{ch} L={L}: n={len(r)} resolved(sd<0.3)={ok.sum()}  median (PP-QMC) {r.d[ok].median():+.3f}  median|d| {r.d[ok].abs().median():.3f}  median sd {r.sd.median():.3f}")
print(R[R.x.isin([10.0, 20.0, 0.0])].round(3).to_string(index=False))
