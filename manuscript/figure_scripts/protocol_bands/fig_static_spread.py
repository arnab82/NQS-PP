#!/usr/bin/env python3
"""fig_static_spread.py -- appendix figure with what the other figures do not show (user 2026-11-24): the static structure
factor S(k) on the full Brillouin zone and the real-space spreading of the correlation from the source site, for the
2D Heisenberg model and the J1-J2 model at J2/J1 = 0.5, both 10x10, C_iso = (2 C^xx + C^zz)/3 (layout idea: CAMPS-PP Fig. 6,
Kemper et al., arXiv:2607.24924). Data loaders from square/sq10/fig_square10_overview.py.
    python3 fig_static_spread.py -> figures/appendix/fig_static_spread.{pdf,png}
"""
import os, sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "square", "sq10"))
import paper_style as ps, fig_square10_overview as O
L, PI = 10, np.pi
rows = [(O.square(), r"2D Heisenberg, $10\times10$"), (O.j1j2(), r"$J_1$–$J_2$, $J_2/J_1=0.5$, $10\times10$")]
ps.apply()
fig = plt.figure(figsize=(ps.WIDTH_2COL, 4.4)); gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.9], wspace=0.25, hspace=0.38)
vmaxS = max(max((s["C"][0] @ np.exp(1j * (kx * (s["xy"] - s["xy"][0])[:, 0] + ky * (s["xy"] - s["xy"][0])[:, 1]))).real
               for kx in 2 * PI * np.arange(L) / L for ky in 2 * PI * np.arange(L) / L) for s, _ in rows)
for i, (s, tag) in enumerate(rows):
    C, ts, xy = s["C"], s["ts"], s["xy"]; r = xy - xy[0]
    ks = 2 * PI * np.arange(L) / L - PI + 2 * PI / L
    Sk = np.array([[(C[0] @ np.exp(1j * (kx * r[:, 0] + ky * r[:, 1]))).real for kx in ks] for ky in ks])
    a = fig.add_subplot(gs[i, 0])
    im = a.imshow(np.clip(Sk, 0.05, None), origin="lower", extent=[ks[0] - PI / L, ks[-1] + PI / L] * 2, cmap="Greens",
                  aspect="equal", norm=LogNorm(vmin=0.05, vmax=vmaxS))
    a.grid(False); tk = [-PI / 2, 0, PI / 2, PI]; tl = [r"$-\frac{\pi}{2}$", "0", r"$\frac{\pi}{2}$", r"$\pi$"]
    a.set_xticks(tk); a.set_yticks(tk); a.set_xticklabels(tl); a.set_yticklabels(tl); a.set_xlabel(r"$k_x$"); a.set_ylabel(r"$k_y$")
    a.set_title(rf"$\bf({'ac'[i]})$ $S(\mathbf{{k}})$, {tag}", loc="left", fontsize=7.2)
    cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.03); cb.ax.tick_params(labelsize=6)
    sub = gs[i, 1].subgridspec(1, 4, wspace=0.06, width_ratios=[1, 1, 1, 0.07])
    vmax = np.nanmax(np.abs(C[np.searchsorted(ts, 0.30)] - C[0]))
    for j, tt in enumerate((0.10, 0.20, 0.30)):
        b = fig.add_subplot(sub[0, j]); d = np.abs(C[np.searchsorted(ts, tt)] - C[0]); g = np.zeros((L, L))
        for (rx, ry), v in zip(r, d): g[int(round(ry)) % L, int(round(rx)) % L] = v
        g = np.roll(np.roll(g, L // 2, 0), L // 2, 1)
        imb = b.imshow(g, origin="lower", cmap="Purples", vmin=0, vmax=vmax); b.set_xticks([]); b.set_yticks([]); b.grid(False)
        b.set_xlabel(rf"$t={tt:.2f}$", fontsize=6.8)
        if j == 0: b.set_title(rf"$\bf({'bd'[i]})$ $|C(\mathbf{{r}},t)-C(\mathbf{{r}},0)|$, source at the centre", loc="left", fontsize=7.2)
    cb2 = fig.colorbar(imb, cax=fig.add_subplot(sub[0, 3])); cb2.ax.tick_params(labelsize=6)
for ax in fig.axes: ax.tick_params(labelsize=6.6)
out = os.path.join(ps.FIGROOT, "appendix", "fig_static_spread"); os.makedirs(os.path.dirname(out), exist_ok=True)
for e in ("pdf", "png"): fig.savefig(f"{out}.{e}", dpi=220, bbox_inches="tight")
print("wrote", out + ".pdf")
