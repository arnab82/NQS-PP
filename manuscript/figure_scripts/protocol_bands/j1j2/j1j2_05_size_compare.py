#!/usr/bin/env python3
"""j1j2_05_size_compare.py -- J1-J2 at J2 = 0.5: is the 10x10 band consistent with the smaller clusters? Γ–X–M–Γ, same window t <= 0.30,
same extraction (PSD-Prony rank 2, lowest pole with >= 20 % weight at w > 0.05 J), no 22x22 VMC.
  4x4  exact Lanczos lines (superres/exact4/win_exact_lines.csv, our exact diagonalisation) and rank 2 on the EXACT 4x4 signal at
       t <= 0.30 (superres/exact4/psd_j1j2_05_exact_T0.30.csv: the extraction alone, no truncation or sampling)
  6x6  exact Lanczos lines at X and M (Ferrari & Becca 2018, 36 sites) and PP-NQS w10 (out/j1j2_05_6_lines.csv, column w1.2 = t <= 0.30)
  10x10 PP-NQS (2xx + zz)/3 (out/j1j2_05_10c_iso_gxmg_windows_lines.csv, tmax TW; tasks reaching t = 0.35 only: 13.5k xx / 48k zz)
(a) lowest line along Γ–X–M–Γ for each size; (b) ω(M) and ω(X) against 1/N.
    python3 j1j2_05_size_compare.py -> j1j2/fig_j1j2_05_size_compare{,_noerr}.png, out/j1j2_05_size_compare.csv
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb, paper_style as ps
import matplotlib.pyplot as plt
PI = np.pi

def fold(kx, ky):
    a, b = abs((kx + PI) % (2 * PI) - PI), abs((ky + PI) % (2 * PI) - PI); return max(a, b), min(a, b)
def arc(kx, ky):
    a, b = fold(kx, ky)
    if abs(b) < 1e-6: return a
    if abs(a - PI) < 1e-6: return PI + b
    if abs(a - b) < 1e-6: return 2 * PI + np.sqrt(2) * (PI - a)
    return None

def main(err=True):
    rows = []
    e4 = pd.read_csv(os.path.join(P, "superres/exact4/win_exact_lines.csv")); e4 = e4[np.isclose(e4.J2, 0.5)]
    rows += [("4x4", "exact Lanczos", r.kx, r.ky, r.omega_low, np.nan) for r in e4.itertuples()]
    q = pd.read_csv(os.path.join(P, "superres/exact4/psd_j1j2_05_exact_T0.30.csv")); q = q[(q.real == 0) & (q["rank"] == 2)]
    for (kx, ky), g in q.groupby(["kx", "ky"]):
        if fold(kx, ky) == (0.0, 0.0): continue
        rows.append(("4x4", "rank 2 on exact signal", kx, ky, pb.lowest(g), np.nan))
    for (kx, ky), v in pb.LANCZOS6.items():
        if (kx, ky) in ((PI, 0), (PI, PI)):
            rows.append(("6x6", "exact Lanczos", kx, ky, v[0], np.nan))          # lowest Lanczos line only (X also has 1.33 J)
    s6 = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_lines.csv"))
    rows += [("6x6", "PP-NQS", r.kx, r.ky, r._10, r._11) for r in s6.itertuples()]          # w1.2, sd1.2 (t <= 0.30)
    KIND = os.environ.get("COMB", "iso")
    s10 = pd.read_csv(os.path.join(pb.OUT, f"j1j2_05_10c_{KIND}_gxmg_windows_lines.csv")); TW = float(os.environ.get("TW", "0.30")); s10 = s10[np.isclose(s10.tmax, TW)]
    rows += [("10x10", "PP-NQS", r.kx, r.ky, r.w, r.sd) for r in s10.itertuples()]
    D = pd.DataFrame(rows, columns=["L", "src", "kx", "ky", "omega", "err"])
    D["x"] = [arc(a, b) for a, b in zip(D.kx, D.ky)]; D = D.dropna(subset=["x", "omega"])
    D[["kx", "ky"]] = [fold(a, b) for a, b in zip(D.kx, D.ky)]; D["x"] = D.x.round(6)          # symmetry images → one point
    D = D.groupby(["L", "src", "x", "kx", "ky", D.omega.round(2)], as_index=False).agg(omega=("omega", "mean"), err=("err", "mean"))
    D.sort_values(["L", "src", "x"]).to_csv(os.path.join(pb.OUT, "j1j2_05_size_compare" + ("_iso" if os.environ.get("COMB", "iso") == "iso" else "") + ".csv"), index=False)

    ps.apply(); fig, (a, b) = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 2.9), gridspec_kw={"width_ratios": [2.1, 1], "wspace": 0.28})
    ticks = [0, PI, 2 * PI, 2 * PI + np.sqrt(2) * PI]
    st = {("10x10", "PP-NQS"): dict(c=ps.OURS, m="o", ls="-", lab="PP-NQS 10×10 (" + ("xx only" if os.environ.get("COMB", "iso") == "xx" else "(2xx + zz)/3") + ", t ≤ " + os.environ.get("TW", "0.30") + ")"),
          ("6x6", "PP-NQS"): dict(c=ps.ALT, m="^", ls="-", lab="PP-NQS 6×6 (t ≤ 0.30)"),
          ("6x6", "exact Lanczos"): dict(c=ps.INK, m="s", ls="none", lab="6×6 exact Lanczos (Ferrari & Becca 2018)"),
          ("4x4", "exact Lanczos"): dict(c=ps.INK, m="D", ls="--", lab="4×4 exact Lanczos (ours)")}
    for key, s in st.items():
        d = D[(D.L == key[0]) & (D.src == key[1])].sort_values("x")
        if d.empty: continue
        filled = key[1] == "PP-NQS"
        a.errorbar(d.x, d.omega, yerr=d.err.fillna(0) if (filled and err) else None, fmt=s["m"], ls=s["ls"], color=s["c"], ms=5 if filled else 6,
                   mfc=s["c"] if filled else "none", mec="w" if filled else s["c"], mew=0.6 if filled else 1.1, lw=1.2, label=s["lab"], zorder=3 if filled else 4)
        if filled or key == ("4x4", "exact Lanczos"):   # Γ: σ_Γ = 2 S_tot annihilates the singlet, S(Γ) = 0 and no line is fitted; drawn at ω = 0 (k → 0 limit), dotted
            for xg, xn, wn in ((ticks[0], d.x.iloc[0], d.omega.iloc[0]), (ticks[-1], d.x.iloc[-1], d.omega.iloc[-1])):
                a.plot([xg, xn], [0, wn], ls=(0, (1, 1.5)), color=s["c"], lw=1.0, zorder=2)
                a.plot([xg], [0], s["m"], ms=6, mfc="none", mec=s["c"], mew=1.1, zorder=5, clip_on=False)
    a.plot([], [], "o", ms=6, mfc="none", mec=ps.INK2, mew=1.1, label="Γ: S(Γ) = 0 for a singlet, no fit; drawn at ω = 0")
    ps.kpath(a, ticks, ["Γ", "X", "M", "Γ"]); a.set_ylim(-0.05, 2.7); a.set_ylabel("lowest line ω / J"); ps.panel(a, "a")
    hl = list(zip(*a.get_legend_handles_labels())); hl = [x for x in hl if not x[1].startswith("Γ")] + [x for x in hl if x[1].startswith("Γ")]
    fig.legend(*zip(*hl), loc="upper center", ncol=3, fontsize=6.8, bbox_to_anchor=(0.5, 0.0))
    a.text(0.99, 0.97, "PSD-Prony rank 2; 4×4, 6×6: t ≤ 0.30; 10×10: t ≤ " + os.environ.get("TW", "0.30"), transform=a.transAxes, fontsize=6.8, color=ps.INK2, ha="right", va="top")
    # (b) M and X against 1/N
    for kk, lab, mk in (((PI, PI), "M", "o"), ((PI, 0.0), "X", "^")):
        for key, s in st.items():
            d = D[(D.L == key[0]) & (D.src == key[1])]; d = d[[np.allclose(fold(p, q), fold(*kk)) for p, q in zip(d.kx, d.ky)]]
            if d.empty: continue
            n = {"4x4": 16, "6x6": 36, "8x8": 64, "10x10": 100}[key[0]]; filled = key[1] == "PP-NQS"
            b.errorbar(np.full(len(d), 1 / n), d.omega, yerr=d.err.fillna(0) if (filled and err) else None, fmt=mk, color=s["c"], ms=5,
                       mfc=s["c"] if filled else "none", mec="w" if filled else s["c"], mew=0.6 if filled else 1.1, ls="none")
        e = D[(D.L == "4x4") & (D.src == "exact Lanczos")]; e = e[[fold(p, q) == fold(*kk) for p, q in zip(e.kx, e.ky)]]
        b.annotate(lab, xy=(1 / 16, e.omega.iloc[0]),
                   xytext=(6, 0), textcoords="offset points", fontsize=8, va="center")
    m4, m6 = 0.865155, 0.50                                                     # exact ω(M): 4x4 (ours), 6x6 (Ferrari & Becca)
    xx_ = np.array([0, 1 / 16]); sl = (m4 - m6) / (1 / 16 - 1 / 36)
    b.plot(xx_, m6 + sl * (xx_ - 1 / 36), ls=(0, (1, 1.5)), color=ps.LIT, lw=1, zorder=1)
    b.text(0.0015, m6 + sl * (0 - 1 / 36) + 0.06, "M: linear in 1/N\nthrough exact 4×4, 6×6", fontsize=6.3, color=ps.INK2)
    b.set_xlim(0, 0.07); b.set_ylim(0, 2.0); b.set_xlabel("1/N"); b.set_ylabel("ω / J"); ps.panel(b, "b")
    b.set_xticks([0, 1 / 100, 1 / 36, 1 / 16]); b.set_xticklabels(["0", "1/100", "1/36", "1/16"])
    b.text(0.03, 0.96, "circles M, triangles X", transform=b.transAxes, fontsize=6.8, color=ps.INK2, va="top")
    fig.savefig(os.path.join(H, "fig_j1j2_05_size_compare" + ("_iso" if os.environ.get("COMB", "iso") == "iso" else "") + ("_t0.35" if os.environ.get("TW", "0.30") == "0.35" else "") + ("" if err else "_noerr") + ".png"), dpi=200, bbox_inches="tight"); plt.close(fig)
    pd.set_option("display.width", 160)
    print(D.sort_values(["x", "L"])[["L", "src", "kx", "ky", "omega", "err"]].round(3).to_string(index=False))

if __name__ == "__main__":
    main(err=True); main(err=False)        # with and without the task-bootstrap error bars
