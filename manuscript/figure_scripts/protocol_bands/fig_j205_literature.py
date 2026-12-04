#!/usr/bin/env python3
"""fig_j205_literature.py -- J1-J2 at J2/J1 = 0.5: PP-NQS lowest lines against every published spectrum at this coupling
(user 2026-11-30). Literature peaks from paper/5_j1j2_J2_0.5/digitized/digitize_j205_literature.py (lit_j205_peaks.csv).
  (a) 6x6, same lattice: PP-NQS (t <= 0.30, out/j1j2_05_6_lines.csv) vs exact Lanczos and VMC, Ferrari & Becca 2018 Suppl. Fig. 5
  (b) 10x10 PP-NQS (t <= 0.40, J10POOL pool, as Fig. 5d) vs VMC 12x12 (Yu et al. 2018), iPEPS D = 3 / D = 4 (Tu et al. 2024, infinite
      lattice), the S = 1 gap at M on 10x10 (Chen & Heyl 2024) and VMC 22x22 at 0.45 / 0.55 (Ferrari & Becca 2018, context)
Momenta placed on the Ferrari-Becca path by arc length (fb_path.arcpos; C4v images used when a point is stored as (ky, kx)).
Writes figures/J1J2/fig_j205_literature.{pdf,png} and prints the comparison table.
    J10POOL=pool_thu python3 fig_j205_literature.py"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis"))
import paper_style as ps
import protocol_bands as pb
import matplotlib.pyplot as plt
from fb_path import arcpos, NODES
PI = np.pi; LIT = "/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5"
GREEN, MAG = "#2e8b3e", "#c2378a"

def xpos(kx, ky):
    for a, b in ((kx, ky), (ky, kx), (-kx, ky), (kx, -ky)):
        x = arcpos(a % (2 * PI) if a < 0 else a, b % (2 * PI) if b < 0 else b)
        if x is not None: return x
    return np.nan

def ours10():
    L = 10; w = "0.40"; P = pd.read_csv(os.path.join(pb.OUT, f"{os.environ.get('J10POOL', 'pool_thu')}_T040", f"j1j2_05_10c_iso_t{w}_boot_r2.csv"))
    pts, xs, _ = pb.path_points(L, pb.FBN); out = []
    for (m, n), x in zip(pts, xs):
        if (m % L, n % L) == (0, 0): continue
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = P[np.isclose(P.kx % (2 * PI), kx, atol=1e-4) & np.isclose(P.ky % (2 * PI), ky, atol=1e-4)]
        if g.empty: continue
        g0 = g[(g.real == 0) & (g.weight > 0)]
        soft = ((g0.omega > -0.5) & (g0.omega <= 0.05) & (g0.weight / g0.weight.sum() >= 0.2)).any()
        fn = pb.lowest_soft if (soft or (m % L, n % L) == (L // 2, L // 2)) else pb.lowest   # M: soft-mode rule, as the paper's 0.09(5)
        out.append(dict(x=x, kx=kx, ky=ky, w=fn(g0), sd=np.nanstd([fn(h) for _, h in g[g.real > 0].groupby("real")])))
    return pd.DataFrame(out)

def ticks_lab(a, ymax):
    tk = [0.0]; x0 = 0.0
    for p, q in zip(NODES[:-1], NODES[1:]): x0 += np.hypot(q[0] - p[0], q[1] - p[1]); tk.append(x0)
    a.set_xticks(tk); a.set_xticklabels([r"$\Sigma$", "X", "M", r"$\Sigma$", r"$\Gamma$", r"X$'$"]); a.set_xlim(0, tk[-1]); a.set_ylim(0, ymax)
    for t in tk[1:-1]: a.axvline(t, color=ps.GRID, lw=0.6, zorder=0)

def main():
    lit = pd.read_csv(os.path.join(LIT, "digitized", "lit_j205_peaks.csv")); lit["x"] = [xpos(a, b) for a, b in zip(lit.kx, lit.ky)]
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 3.3), gridspec_kw=dict(wspace=0.16))
    # (a) 6x6, same lattice
    a = ax[0]; d6 = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_lines.csv")); d6 = d6[~((d6.m % 6 == 0) & (d6.n % 6 == 0))]
    fb = lit[lit.source.str.startswith("Ferrari") & lit.omega.notna()]
    a.plot(fb[fb.method == "Lanczos"].x, fb[fb.method == "Lanczos"].omega, "D", ms=5.2, mfc="none", mec="black", mew=1.1, zorder=4, label="exact Lanczos")
    a.plot(fb[fb.method == "VMC"].x, fb[fb.method == "VMC"].omega, "s", ms=4.8, mfc="none", mec=GREEN, mew=1.1, zorder=4, label="VMC [Ferrari & Becca 2018]")
    a.errorbar(d6.x, d6["w1.2"], d6["sd1.2"], fmt="o", color=ps.ON_OURS, ms=4.2, lw=0, elinewidth=0.9, mec="white", mew=0.5, zorder=5, label=r"PP-NQS ($t\leq0.30$)")
    a.set_title(r"$\bf (a)$ $6\times6$, $J_2/J_1=0.5$: same lattice", fontsize=7.5, loc="left"); ticks_lab(a, 2.2); a.set_ylabel(r"lowest line, $\omega/J_1$")
    a.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=False, ncol=2, columnspacing=0.8, handlelength=1.4)
    # (b) 10x10 and larger
    a = ax[1]; d10 = ours10()
    FB = pd.read_csv(os.path.join(LIT, "digitized", "ferrari_becca_2018_fig3_peaks.csv"))
    for j2, ls_ in ((0.45, "--"), (0.55, ":")):
        d = FB[(FB.J2 == j2) & (FB.kind == "magnon")].copy(); d["x"] = [arcpos(p, q) for p, q in zip(d.kx, d.ky)]
        d = d[~((d.m == 0) & (d.n == 0))].dropna(subset=["x"]).sort_values("x")
        d = pd.concat([d, pd.DataFrame({"x": [arcpos(0.0, 0.0)], "omega": [np.nan]})]).sort_values("x")
        a.plot(d.x, d.omega, color="0.55", lw=0.9, ls=ls_, zorder=1, label=rf"VMC $22\times22$, $J_2/J_1={j2:g}$")
    yu = lit[lit.source.str.startswith("Yu") & lit.omega.notna()]
    a.plot(yu.x, yu.omega, "s", ms=4.8, mfc="none", mec=GREEN, mew=1.1, zorder=4, label=r"VMC $12\times12$ [Yu et al. 2018]")
    tu = lit[lit.source.str.startswith("Tu") & ~((lit.kx.abs() < 1e-6) & (lit.ky.abs() < 1e-6))]
    a.plot(tu[tu.D == 3].x, tu[tu.D == 3].omega, "^", ms=4.4, mfc="none", mec=MAG, mew=1.0, zorder=4, label=r"iPEPS $D=3$ [Tu et al. 2024]")
    a.plot(tu[tu.D == 4].x, tu[tu.D == 4].omega, "^", ms=4.8, color=MAG, mec=MAG, zorder=4, label=r"iPEPS $D=4$")
    CH = pd.read_csv(os.path.join(LIT, "literature", "chen_heyl_2024_gap_M_J2_0.5.csv"), comment="#")
    a.plot([arcpos(PI, PI)], [CH[CH.L == 10].Delta.iloc[0]], "*", ms=8, mfc="white", mec="black", mew=1.1, zorder=6, clip_on=False, label=r"$S{=}1$ gap, $10\times10$ [Chen & Heyl 2024]")
    a.errorbar(d10.x, d10.w, d10.sd, fmt="o", color=ps.ON_OURS, ms=4.2, lw=0, elinewidth=0.9, mec="white", mew=0.5, zorder=5, label=r"PP-NQS $10\times10$ ($t\leq0.40$)")
    a.set_title(r"$\bf (b)$ $J_2/J_1=0.5$: $10\times10$ against other sizes", fontsize=7.5, loc="left"); ticks_lab(a, 2.2)
    a.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=False, ncol=2, columnspacing=0.8, handlelength=1.6, labelspacing=0.25)
    for a in ax: a.tick_params(labelsize=6.8)
    od = os.path.join(ps.FIGROOT, "J1J2"); os.makedirs(od, exist_ok=True)
    fig.savefig(os.path.join(od, "fig_j205_literature.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, "fig_j205_literature.png"), dpi=200, bbox_inches="tight")
    # comparison table
    def near(df, x, col="omega"):
        q = df[np.isclose(df.x, x, atol=1e-6)]; return q[col].iloc[0] if len(q) else np.nan
    print("6x6:  k        PP-NQS        Lanczos   VMC(F&B)")
    for _, r in d6.iterrows():
        print(f"  ({r.kx/PI:.2f},{r.ky/PI:.2f})π  {r['w1.2']:.2f}({r['sd1.2']*100:.0f})   {near(fb[fb.method=='Lanczos'], r.x):.2f}      {near(fb[fb.method=='VMC'], r.x):.2f}")
    print("10x10: k       PP-NQS        VMC12(Yu)  iPEPS D3 at nearest k (|dx|)")
    for _, r in d10.iterrows():
        j = (tu[tu.D == 3].x - r.x).abs().idxmin() if len(tu) else None
        print(f"  ({r.kx/PI:.2f},{r.ky/PI:.2f})π  {r.w:.2f}({r.sd*100:.0f})   {near(yu, r.x):.2f}       {tu.loc[j].omega:.2f} ({abs(tu.loc[j].x - r.x):.2f})")
    print("wrote", os.path.join(od, "fig_j205_literature"))

if __name__ == "__main__":
    main()
