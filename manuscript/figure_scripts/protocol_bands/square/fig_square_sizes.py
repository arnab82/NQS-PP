#!/usr/bin/env python3
"""fig_square_sizes.py -- square Heisenberg, PP-NQS lowest line for 8x8, 10x10 and 16x16 on Γ–X–M–Γ, one window (t <= 0.30), protocol
C_iso = (2 C_xx + C_zz)/3, rank-2 PSD-Prony, lowest pole >= 20 % weight at w > 0.05 J, task-bootstrap errors.
  8x8   : C4v RBM alpha 8, 1e-6 + w8, 190k samples      (heisenberg_sizes/ppqmc8_t040/bands_compare.csv, method nqs, T 0.30)
  10x10 : C4v RBM alpha 8, 2e-6 + w8, 106k samples      (square/sq10/sq10_100k_lines.csv, w0.30)
  16x16 : C4v RBM alpha 8, 2e-6 + w8, 6000 samples, PREVIEW: training unfinished, <S^2> = 0.36 (square/sq16/sq16_lines.csv, w0.30)
QMC magnon energies for finite L (Sandvik & Singh, PRL 86, 528 (2001), Fig. 2b, QMC + analytic continuation, small staggered field;
read from the figure, +-0.005 J) and series for L = inf (Zheng, Oitmaa & Hamer 2005).
(a) lowest line along Γ–X–M–Γ; Γ drawn at w = 0 (Goldstone mode, S(Γ) = 0, not fitted). (b) w(π,0) and w(π/2,π/2) against 1/L.
    python3 fig_square_sizes.py -> square/fig_square_sizes.png
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import paper_style as ps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PI = np.pi
TW = os.environ.get("TW", "0.35")                             # one window for all sizes (10x10 resolved at t <= 0.35)
QMC = pd.DataFrame(dict(L=[8, 12, 16, 20, 24, 32], X=[2.273, 2.196, 2.182, 2.170, 2.168, 2.163], D=[2.440, 2.414, 2.411, 2.402, 2.399, 2.403]))
SERIES = dict(X=2.18, D=2.385)

def fold(kx, ky):
    a, b = abs((kx + PI) % (2 * PI) - PI), abs((ky + PI) % (2 * PI) - PI); return max(a, b), min(a, b)
def arc(kx, ky):
    a, b = fold(kx, ky)
    if abs(b) < 1e-3: return a
    if abs(a - PI) < 1e-3: return PI + b
    if abs(a - b) < 1e-3: return 2 * PI + np.sqrt(2) * (PI - a)
    return None

def data():
    rows = []
    b8 = pd.read_csv(os.path.join(P, "..", "heisenberg_sizes", "ppqmc8_t040", "bands_compare.csv"))
    b8 = b8[(b8.method == "nqs") & np.isclose(b8["T"].astype(float), float(TW))]
    rows += [(8, r.kx, r.ky, r.omega, r.sd) for r in b8.itertuples()]
    s10 = pd.read_csv(os.path.join(H, "sq10", "sq10_100k_lines.csv")); rows += [(10, r.kx, r.ky, getattr(r, "_" + str(list(s10.columns).index("w" + TW) + 1)), getattr(r, "_" + str(list(s10.columns).index("sd" + TW) + 1))) for r in s10.itertuples()]
    s16 = pd.read_csv(os.path.join(H, "sq16", "sq16_lines.csv")); rows += [(16, r.kx, r.ky, getattr(r, "_" + str(list(s16.columns).index("w" + TW) + 1)), getattr(r, "_" + str(list(s16.columns).index("sd" + TW) + 1))) for r in s16.itertuples()]
    D = pd.DataFrame(rows, columns=["L", "kx", "ky", "omega", "sd"])
    D["x"] = [arc(a, b) for a, b in zip(D.kx, D.ky)]; D = D.dropna(subset=["x", "omega"]); D["x"] = D.x.round(6)
    D["k"] = [fold(a, b) for a, b in zip(D.kx, D.ky)]
    return D.drop_duplicates(["L", "x"]).sort_values(["L", "x"])

def main():
    D = data(); D.to_csv(os.path.join(H, "square_sizes_lines.csv"), index=False)
    ps.apply(); fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.9), gridspec_kw={"width_ratios": [2.1, 1], "wspace": 0.28})
    ticks = [0, PI, 2 * PI, 2 * PI + np.sqrt(2) * PI]
    ST = {8: dict(c="#b3a9ee", m="^", lab="PP-NQS 8×8 (190k samples)", mfc=None),
          10: dict(c=ps.OURS, m="o", lab="PP-NQS 10×10 (106k samples)", mfc=None),
          16: dict(c="#2e1f8f", m="s", lab="PP-NQS 16×16 (6000 samples; preview: unfinished state, ⟨S²⟩ = 0.36)", mfc="white")}
    for L, s in ST.items():
        d = D[D.L == L]
        a.errorbar(d.x, d.omega, d.sd, fmt=s["m"] + "-", color=s["c"], ms=4.5, lw=1.1, capsize=1.5, elinewidth=0.8,
                   mfc=s["mfc"] or s["c"], mec=s["c"] if s["mfc"] else "white", mew=0.9 if s["mfc"] else 0.4, label=s["lab"], zorder=3)
        for xg, xn, wn in ((ticks[0], d.x.iloc[0], d.omega.iloc[0]), (ticks[-1], d.x.iloc[-1], d.omega.iloc[-1])):
            a.plot([xg, xn], [0, wn], ls=(0, (1, 1.5)), color=s["c"], lw=0.9, zorder=2)
    a.plot([ticks[0], ticks[-1]], [0, 0], "o", ms=5.5, mfc="none", mec=ps.INK2, mew=1.0, clip_on=False, zorder=5,
           label="Γ: Goldstone mode, S(Γ) = 0, not fitted")
    xd = 2 * PI + np.sqrt(2) * PI / 2                                             # (π/2, π/2) on M–Γ
    for L, mk in ((8, "*"), (16, "P")):
        q = QMC[QMC.L == L].iloc[0]
        a.plot([PI, xd], [q.X, q.D], mk, ms=9 if mk == "*" else 7, mfc="white", mec=ps.INK, mew=1.1, zorder=6, ls="none",
               label=f"QMC magnon, L = {L} (Sandvik & Singh 2001)")
    ps.kpath(a, ticks, ["Γ", "X", "M", "Γ"]); a.set_ylim(-0.05, 3.2); a.set_ylabel("lowest line ω / J"); ps.panel(a, "a")
    a.text(0.99, 0.97, "PSD-Prony rank 2, t ≤ " + TW + ", (2xx + zz)/3", transform=a.transAxes, fontsize=6.8, color=ps.INK2, ha="right", va="top")
    # (b) zone boundary against 1/L
    for key, lab, mk in (("X", "(π, 0)", "o"), ("D", "(π/2, π/2)", "^")):
        k = (PI, 0.0) if key == "X" else (PI / 2, PI / 2)
        b.plot(1 / QMC.L, QMC[key], mk + "-", color=ps.INK, mfc="white", ms=4.5, lw=0.9, zorder=3)
        b.plot([0], [SERIES[key]], mk, color=ps.INK, ms=5, clip_on=False, zorder=4)
        for L, s in ST.items():
            d = D[(D.L == L) & [np.allclose(kk, fold(*k), atol=1e-3) for kk in D.k]]
            if d.empty: continue
            b.errorbar([1 / L + (-0.0018 if key == "X" else 0.0018)], d.omega, d.sd, fmt=mk, color=s["c"], ms=5, capsize=1.5, mfc=s["mfc"] or s["c"], mec=s["c"] if s["mfc"] else "white",
                       mew=0.9 if s["mfc"] else 0.4, zorder=5)
        b.text(0.003, SERIES[key] + (-0.05 if key == "X" else 0.04), lab, fontsize=7, va="center")
    b.plot([], [], "o-", color=ps.INK, mfc="white", ms=4.5, lw=0.9, label="QMC, L = 8–32\n(Sandvik & Singh 2001)")
    b.plot([], [], "o", color=ps.INK, ms=5, label="series, L = ∞\n(Zheng, Oitmaa & Hamer 2005)")
    b.set_xlim(0, 0.135); b.set_ylim(2.0, 2.95); b.set_xlabel("1/L"); b.set_ylabel("zone-boundary line, ω / J"); ps.panel(b, "b")
    b.set_xticks([0, 1 / 16, 1 / 10, 1 / 8]); b.set_xticklabels(["0", "1/16", "1/10", "1/8"])
    b.legend(fontsize=6.2, loc="upper left", frameon=False)
    b.text(0.97, 0.03, "circles (π, 0), triangles (π/2, π/2)", transform=b.transAxes, fontsize=6.2, color=ps.INK2, ha="right")
    h, l = a.get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, fontsize=6.6, bbox_to_anchor=(0.5, 0.0), frameon=False)
    fig.savefig(os.path.join(H, "fig_square_sizes.png"), dpi=200, bbox_inches="tight"); plt.close(fig)
    pd.set_option("display.width", 160)
    print(D.pivot_table(index="k", columns="L", values="omega").round(2).to_string())

if __name__ == "__main__":
    main()
