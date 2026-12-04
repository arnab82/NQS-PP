#!/usr/bin/env python3
"""fig_lattices.py -- model schematics (user 2026-11-23).
  main:     figures/main/fig_lattices.{pdf,png}      (a) TFIM, (b) 2D Heisenberg, (c) Heisenberg bilayer, (d) J1-J2, (e) Brillouin zone + paths
  appendix: figures/appendix/fig_ss_lattice.{pdf,png} (a) Shastry-Sutherland lattice (as in lattices.jl), (b) phase diagram along J'/J
Couplings: J (nearest neighbour) ink; second coupling (J_perp, J2, Shastry-Sutherland dimer J) blue; transverse field magenta arrows.
    python3 fig_lattices.py
"""
import os, numpy as np
import paper_style as ps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon
INK, BLUE, FIELD = ps.INK, "#2a9df4", ps.ALT
SITE = dict(s=16, facecolor="white", edgecolor=INK, linewidths=0.9, zorder=5)

def bond(a, p, q, c=INK, lw=1.0, ls="-", z=2):
    a.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, ls=ls, zorder=z, solid_capstyle="round")

def square(a, n=4, off=(0, 0), c=INK, lw=1.0, sites=True):
    for i in range(n):
        for j in range(n):
            p = (i + off[0], j + off[1])
            if i + 1 < n: bond(a, p, (p[0] + 1, p[1]), c, lw)
            if j + 1 < n: bond(a, p, (p[0], p[1] + 1), c, lw)
    if sites:
        xs, ys = np.meshgrid(np.arange(n) + off[0], np.arange(n) + off[1]); a.scatter(xs.ravel(), ys.ravel(), **SITE)

YL = (-0.75, 4.0)   # common vertical range: all lattice panels drawn at one scale
def frame(a, title, lim=(-0.6, 3.6)):
    a.set_xlim(*lim); a.set_ylim(*YL); a.set_aspect("equal"); a.axis("off"); a.set_title(title, loc="left", fontsize=7.6)

def lab(a, x, y, s, c=INK, fs=7.2):
    a.text(x, y, s, color=c, fontsize=fs, ha="center", va="center", zorder=8,
           bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))

def stubs(a, n=4, tf=lambda x, y: (x, y), c=INK, L=0.34):
    """periodic boundaries: short faded bonds leaving every edge site"""
    for k in range(n):
        for (x0, y0), (x1, y1) in (((k, 0), (k, -L)), ((k, n - 1), (k, n - 1 + L)), ((0, k), (-L, k)), ((n - 1, k), (n - 1 + L, k))):
            p, q = tf(x0, y0), tf(x1, y1)
            a.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=0.9, alpha=0.3, zorder=1, solid_capstyle="butt")

def main_fig():
    ps.apply()
    fig, ax = plt.subplots(1, 5, figsize=(ps.WIDTH_2COL, 1.95), gridspec_kw=dict(wspace=0.3, width_ratios=[4.5, 4.5, 5.65, 4.5, 4.75]))
    LIM = (-0.75, 3.75)
    # (a) TFIM: Ising bonds J, every spin in the transverse field g (arrows = field direction, one per site)
    a = ax[0]; stubs(a); square(a, sites=False)
    a.scatter(*np.meshgrid(np.arange(4), np.arange(4)), s=7, color=INK, zorder=5)
    for i in range(4):
        for j in range(4):
            a.add_patch(FancyArrowPatch((i - 0.17, j - 0.17), (i + 0.24, j + 0.24), arrowstyle="-|>", mutation_scale=6,
                                        color=FIELD, lw=1.1, zorder=6, shrinkA=0, shrinkB=0))
    lab(a, 1.5, -0.55, r"$J$"); lab(a, 3.42, 3.62, r"$g$", FIELD)
    frame(a, r"$\bf(a)$ TFIM", LIM)
    # (b) 2D Heisenberg
    a = ax[1]; stubs(a); square(a); lab(a, 1.5, -0.55, r"$J$"); frame(a, r"$\bf(b)$ 2D Heisenberg", LIM)
    # (c) Heisenberg bilayer: two layers, oblique offset, J_perp rungs (original drawing, user 2026-11-23)
    a = ax[2]; off = np.array([0.55, 0.42]); n = 4
    square(a, n, off=tuple(off), c="#9a9a9a", lw=0.8, sites=False)
    for i in range(n):
        for j in range(n): bond(a, (i, j), (i + off[0], j + off[1]), BLUE, 1.1, z=3)
    xs, ys = np.meshgrid(np.arange(n) + off[0], np.arange(n) + off[1]); a.scatter(xs.ravel(), ys.ravel(), s=13, facecolor="white", edgecolor="#9a9a9a", linewidths=0.8, zorder=4)
    square(a, n); lab(a, 1.5, -0.55, r"$J$"); lab(a, 4.5, 1.55, r"$J_\perp$", BLUE)
    a.set_xlim(-0.75, 4.9); a.set_ylim(*YL); a.set_aspect("equal"); a.axis("off"); a.set_title(r"$\bf(c)$ Heisenberg bilayer", loc="left", fontsize=7.6)
    # (d) J1-J2
    a = ax[3]; stubs(a)
    for i in range(3):
        for j in range(3):
            bond(a, (i, j), (i + 1, j + 1), BLUE, 0.9, z=1); bond(a, (i + 1, j), (i, j + 1), BLUE, 0.9, z=1)
    square(a); lab(a, 1.5, -0.55, r"$J_1$"); lab(a, 2.5, 3.5, r"$J_2$", BLUE)
    frame(a, r"$\bf(d)$ $J_1$–$J_2$", LIM)
    # (e) momentum paths: Gamma-X-M-Gamma in the right quadrant, the J1-J2 path (mirrored kx -> -kx, equivalent by C4v) in the left
    a = ax[4]
    a.add_patch(Rectangle((-1, 0), 2, 1, fc=("white" if os.environ.get("NOGREY") == "1" else "#f5f5f3"), ec="#9a9a9a", lw=0.8, zorder=0)); a.plot([0, 0], [0, 1], color="#c9c9c9", lw=0.6, zorder=1)
    def seg(p, q, c, lw, ls):
        a.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, ls=ls, zorder=3, solid_capstyle="round")
        m = (0.56 * q[0] + 0.44 * p[0], 0.56 * q[1] + 0.44 * p[1]); d = (q[0] - p[0], q[1] - p[1])
        a.add_patch(FancyArrowPatch((m[0] - 0.02 * d[0], m[1] - 0.02 * d[1]), m, arrowstyle="-|>", mutation_scale=7, color=c, lw=0, zorder=4))
    G, X, M = (0, 0), (1, 0), (1, 1); Xl, Ml, Sl, Xp = (-1, 0), (-1, 1), (-0.5, 0.5), (0, 1)
    for p, q in ((G, X), (X, M), (M, G)): seg(p, q, ps.OURS, 1.6, "-")
    for p, q in ((Sl, Xl), (Xl, Ml), (Ml, Sl), (Sl, G), (G, Xp)): seg(p, q, FIELD, 1.2, (0, (2.6, 1.3)))
    for p, s_, dx, dy in ((G, r"$\Gamma$", 0, -0.2), (X, "X", 0.1, -0.1), (M, "M", 0.1, 0.1), (Xl, "X", -0.1, -0.1), (Ml, "M", -0.1, 0.1),
                          (Sl, r"$\Sigma$", 0, 0.16), (Xp, r"X$'$", 0, 0.14)):
        a.plot(*p, "o", ms=2.6, color=INK, zorder=6); a.text(p[0] + dx, p[1] + dy, s_, fontsize=7, ha="center", va="center")
    a.plot([-1.0, -0.78], [-0.42, -0.42], color=ps.OURS, lw=1.6); a.text(-0.72, -0.42, "TFIM, Heisenberg, bilayer", fontsize=5.7, va="center")
    a.plot([-1.0, -0.78], [-0.62, -0.62], color=FIELD, lw=1.2, ls=(0, (2.6, 1.3))); a.text(-0.72, -0.62, r"$J_1$–$J_2$", fontsize=5.7, va="center")
    a.set_xlim(-1.2, 1.2); a.set_ylim(-0.72, 1.3); a.set_aspect("equal"); a.axis("off")
    a.set_title(r"$\bf(e)$ momentum paths", loc="left", fontsize=7.6)
    # equal-aspect panels have different box heights: put all headings on one baseline above the tallest box
    fig.canvas.draw(); top = max(a_.get_position().y1 for a_ in ax)
    for a_ in ax:
        t_ = a_.get_title(loc="left"); a_.set_title("", loc="left")
        fig.text(a_.get_position().x0, top + 0.02, t_, ha="left", va="bottom", fontsize=7.6)
    out = os.path.join(ps.FIGROOT, "main"); os.makedirs(out, exist_ok=True)
    for e_ in ("pdf", "png"): fig.savefig(os.path.join(out, f"fig_lattices{os.environ.get('SFX', '')}.{e_}"), dpi=260, bbox_inches="tight")
    print("wrote", os.path.join(out, "fig_lattices.png"))

def ss_fig():
    """Shastry-Sutherland lattice exactly as lattices.jl: 2x2-site cells, basis (0,0),(1,0),(0,1),(1,1), a1 = (2,0), a2 = (0,2);
    dimers (1->4, cell 0,0) and (2->3, cell +1,-1); all nearest-neighbour bonds J'."""
    ps.apply()
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 2.35)); gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.55], wspace=0.12)
    a = fig.add_subplot(gs[0, 0]); n = 6
    for i in range(n):
        for j in range(n):
            if i + 1 < n: bond(a, (i, j), (i + 1, j), INK, 0.8)
            if j + 1 < n: bond(a, (i, j), (i, j + 1), INK, 0.8)
    for cx in range(0, n, 2):
        for cy in range(0, n, 2):
            p = (cx, cy)
            if cx + 1 < n and cy + 1 < n: bond(a, p, (cx + 1, cy + 1), BLUE, 2.0, z=3)            # dimer 1 -> 4
            q = (cx + 1, cy)
            if cx + 2 < n and cy - 1 >= 0: bond(a, q, (cx + 2, cy - 1), BLUE, 2.0, z=3)          # dimer 2 -> 3 (cell +1, -1)
    xs, ys = np.meshgrid(np.arange(n), np.arange(n)); a.scatter(xs.ravel(), ys.ravel(), **SITE)
    a.add_patch(Rectangle((1.75, 1.75), 2.0, 2.0, fill=True, fc="#f1f1f1", ec="#6b6b6b", lw=0.8, ls="--", zorder=0))   # user 2026-12-02: no grey fill
    a.plot([0.2, 0.9], [-0.75, -0.75], color=INK, lw=0.9); a.text(1.0, -0.75, r"$J'$", va="center", fontsize=7)
    a.plot([2.0, 2.7], [-0.75, -0.75], color=BLUE, lw=2.0); a.text(2.8, -0.75, r"$J$", va="center", fontsize=7)
    a.add_patch(Rectangle((3.5, -0.92), 0.35, 0.3, fc="#f1f1f1", ec="#6b6b6b", lw=0.8, ls="--")); a.text(3.95, -0.75, "unit cell", va="center", fontsize=6.6)
    a.set_xlim(-0.6, n - 0.4); a.set_ylim(-1.15, n - 0.4); a.set_aspect("equal"); a.axis("off")
    a.set_title(r"$\bf(a)$ Shastry–Sutherland lattice", loc="left", fontsize=7.6)
    # (b) ground-state phases along J'/J (thermodynamic limit, literature) and the couplings studied here
    b = fig.add_subplot(gs[0, 1]); x0, x1 = 0.55, 0.95
    regions = [(x0, 0.675, "dimer", "#e5f5e0"), (0.675, 0.765, "plaquette", "#c7e9c0"), (0.765, 0.785, "", "#f0f0f0"),
               (0.785, 0.82, "SL", "#fde0ef"), (0.82, x1, "Néel", "#dadaeb")]
    for lo, hi, name, col in regions:
        b.add_patch(Rectangle((lo, 0.0), hi - lo, 1.0, fc=col, ec="white", lw=0.6))
        if name: b.text((lo + hi) / 2, 0.5, name, ha="center", va="center", fontsize=6.0)
    for v, s_, y in ((0.675, "0.675", -0.08), (0.765, "0.765", -0.08), (0.785, "0.785", -0.34), (0.82, "0.82", -0.08)):
        b.plot([v, v], [0.0, y + 0.02], color="#999999", lw=0.5)
        b.text(v, y, s_, ha="center", va="top", fontsize=5.6, color="#555555")
    for jp in (0.63, 0.72, 0.80):
        b.annotate("", xy=(jp, 1.02), xytext=(jp, 1.42), arrowprops=dict(arrowstyle="-|>", color=ps.OURS, lw=1.1, mutation_scale=7))
        b.text(jp, 1.5, f"{jp:.2f}", ha="center", va="bottom", fontsize=6.8, color=ps.OURS)
    b.text(0.75, 2.05, r"couplings studied here ($J'/J$)", ha="center", va="bottom", fontsize=6.4, color=ps.OURS)
    b.set_xlim(x0, x1); b.set_ylim(-0.75, 2.45); b.axis("off")
    b.text(x1, -0.6, r"$J'/J$", ha="right", va="top", fontsize=7)
    b.set_title(r"$\bf(b)$ ground-state phases (infinite lattice)", loc="left", fontsize=7.6)
    out = os.path.join(ps.FIGROOT, "appendix"); os.makedirs(out, exist_ok=True)
    for e in ("pdf", "png"): fig.savefig(os.path.join(out, f"fig_ss_lattice.{e}"), dpi=260, bbox_inches="tight")
    print("wrote", os.path.join(out, "fig_ss_lattice.png"))

if __name__ == "__main__":
    main_fig(); ss_fig()
