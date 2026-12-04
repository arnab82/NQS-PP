#!/usr/bin/env python3
"""fig_j205_6x6_sameway.py -- 6x6 J1-J2, J2/J1 = 0.5 (user 2026-11-30): PP-NQS (w10, t <= 0.35) against the exact Lanczos spectrum
(Ferrari & Becca 2018 Suppl. Fig. 5) analysed the same way: the exact C(k,t) is rebuilt from the full intensity profile of each
Lanczos column (poles/synfull_t0.35_boot_r2.csv, real 0 = noise-free, 1..100 = + our measured noise) and fitted with the same rank-2
PSD-Prony on t <= 0.35. Also shown: the exact lowest peak and VMC on the same lattice. Writes figures/J1J2/fig_j205_6x6_sameway.{pdf,png}."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis"))
import paper_style as ps, protocol_bands as pb
import matplotlib.pyplot as plt
from fig_j205_literature import xpos, ticks_lab, GREEN
PI = np.pi
names = [((2*PI/3, PI/3)), (PI, 0), (PI, PI/3), (PI, 2*PI/3), (PI, PI), (2*PI/3, 2*PI/3), (PI/3, PI/3), (0, PI/3), (0, 2*PI/3)]   # synfull ids 0..8
TM = os.environ.get("TMAX", "0.35"); POOL = os.environ.get("POOL", "")   # POOL=x70z70 (user 2026-12-01): 70 xx / 70 zz pool, exact replicas with its noise
SYNT = f"synfull{POOL[1:POOL.index('z')]}" if POOL else "synfull"   # exact replicas carry the noise of the pool they are compared with
P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{SYNT}_t{TM}_boot_r2.csv")); rows = []
for b, k in enumerate(names):
    g = P[np.isclose(P.kx, b)]; fn = pb.lowest_soft if k == (PI, PI) else pb.lowest
    v = np.array([fn(h) for _, h in g[g.real > 0].groupby("real")])
    rows.append(dict(x=xpos(*k), c=fn(g[g.real == 0]), med=np.nanmedian(v), lo=np.nanpercentile(v, 16), hi=np.nanpercentile(v, 84)))
E = pd.DataFrame(rows)
E = pd.concat([E, E[np.isclose(E.x, xpos(PI, 0))].assign(x=xpos(0, PI))], ignore_index=True)   # X' = (0, pi) is X by symmetry
lit = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/lit_j205_peaks.csv")
lit = lit[lit.source.str.startswith("Ferrari") & lit.omega.notna()].copy(); lit["x"] = [xpos(a, b) for a, b in zip(lit.kx, lit.ky)]
if POOL:   # interim pools: 1 Dec 70/70, 2 Dec 151/151 tasks to t = 0.30 (pool_j1j2_05_6_t030_dec01.py, NX = NZ)
    D = pd.read_csv(os.path.join(pb.OUT, ("j1j2_05_6_dec01_" if POOL == "x70z70" else "j1j2_05_6_dec02_") + POOL + "_lines.csv")); D = D[np.isclose(D.tmax, float(TM))].copy()
elif TM == "0.30":   # production pool of the paper (t <= 0.30)
    D = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_lines.csv")).rename(columns={"w1.2": "omega", "sd1.2": "sd"}); D = D[~((D.m % 6 == 0) & (D.n % 6 == 0))].copy()
else:
    D = pd.read_csv(os.path.join(pb.OUT, "j1j2_05_6_t035_lines.csv")); D = D[(D.method == "psd2") & np.isclose(D.tmax, 0.35)].copy()
D["x"] = [xpos(a, b) for a, b in zip(D.kx, D.ky)]
fig, a = plt.subplots(figsize=(ps.WIDTH_1COL * 1.35, 2.7))
L_ = lit[lit.method == "Lanczos"]; V_ = lit[lit.method == "VMC"]
a.plot(L_.x, L_.omega, "D", ms=5.5, mfc="none", mec="0.55", mew=1.0, zorder=3, label="exact Lanczos, lowest peak")
a.errorbar(E.x - 0.03, E.c, [E.c - E.lo, E.hi - E.c], fmt="D", color="black", ms=4.6, lw=0, elinewidth=0.9, zorder=4, label=rf"exact Lanczos, same window and fit ($t\leq{TM}$, rank 2)")
a.errorbar(D.x + 0.03, D.omega, D.sd, fmt="o", color=ps.ON_OURS, ms=4.6, lw=0, elinewidth=0.9, mec="white", mew=0.5, zorder=5, label=rf"PP-NQS, $w=10$, $t\leq{TM}$" + (f" ({POOL[1:POOL.index('z')]} xx / {POOL[POOL.index('z') + 1:]} zz tasks)" if POOL else ""))
a.plot(V_.x, V_.omega, "s", ms=4.6, mfc="none", mec=GREEN, mew=1.0, zorder=2, label="VMC [Ferrari & Becca 2018]")
ticks_lab(a, 2.0); a.set_ylabel(r"lowest line, $\omega/J_1$"); a.set_title(r"$6\times6$, $J_2/J_1=0.5$, same lattice", fontsize=7.5, loc="left")
a.legend(fontsize=5.8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False); a.tick_params(labelsize=6.8)
od = os.path.join(ps.FIGROOT, "J1J2"); sfx = f"_{POOL}" if POOL else ""
fig.savefig(os.path.join(od, f"fig_j205_6x6_sameway_t{TM}{sfx}.pdf"), bbox_inches="tight"); fig.savefig(os.path.join(od, f"fig_j205_6x6_sameway_t{TM}{sfx}.png"), dpi=200, bbox_inches="tight")
d = (D.set_index(D.x.round(4)).omega - E.set_index(E.x.round(4)).c).dropna(); s = D.set_index(D.x.round(4)).sd
print("[t<=%s] PP-NQS minus exact-fitted-same-way:" % TM, {round(k, 2): f"{v:+.2f} ({abs(v)/np.hypot(s[k], (E.set_index(E.x.round(4)).hi - E.set_index(E.x.round(4)).lo)[k]/2):.1f} sigma)" for k, v in d.items()})
