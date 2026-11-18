#!/usr/bin/env python3
"""fig_schematic.py -- Fig. 1 of the PP-NQS paper: overview of the method in five stages, in the layout of Fig. 1 of CAMPS-PP
(arXiv:2607.24924) and in the colours of paper_style.py.   python3 fig_schematic.py -> NQS-PP-study/manuscript/figures/main/fig_schematic.{pdf,png}"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap
ps.apply()
plt.rcParams.update({'svg.fonttype': 'none', 'pdf.fonttype': 42})
V = ps.OURS                      # violet: our method
G = "#41ab5d"; GD = "#006d2c"    # green: spectra
GREY = "#bdbdbd"; BOX = "#ececec"; INK = "#2b2b2b"
OUT = os.path.join(ps.FIGROOT, "main")

W_PANEL, GAP, H_PANEL = 1.0, 0.36, 0.78       # data units
LABELS = ["Pauli propagation", "Neural-network\nground state", "Sampled contraction", "Positivity extension", "Dynamical structure\nfactor"]

def panel_box(ax, x0):
    ax.add_patch(FancyBboxPatch((x0, 0), W_PANEL, H_PANEL, boxstyle="round,pad=0,rounding_size=0.06", fc=BOX, ec="none", zorder=0))

def connector(ax, x0):
    xa, xb, y = x0 + W_PANEL, x0 + W_PANEL + GAP, H_PANEL / 2
    ax.plot([xa, xb - 0.06], [y, y], color=BOX, lw=4.5, solid_capstyle="butt", zorder=1)
    ax.add_patch(Circle((xa + GAP * 0.38, y), 0.045, fc=V, ec=BOX, lw=2.5, zorder=3))
    ax.add_patch(FancyArrowPatch((xb - 0.13, y), (xb - 0.005, y), arrowstyle="-|>,head_length=4.5,head_width=3.2", color=V, lw=0, zorder=3))

def stage_label(ax, x0, k, text):
    ax.add_patch(Circle((x0 + 0.055, -0.13), 0.052, fc=V, ec="none", zorder=3))
    ax.text(x0 + 0.055, -0.131, str(k), ha="center", va="center", color="white", fontsize=7, fontweight="bold", zorder=4)
    if "\n" in text: ax.text(x0 + 0.13, -0.075, text, ha="left", va="top", color=INK, fontsize=7.6, linespacing=1.0, gid=f"label_{k}")
    else: ax.text(x0 + 0.13, -0.13, text, ha="left", va="center", color=INK, fontsize=7.6, gid=f"label_{k}")


def spin(ax, x, y, s, color, L=0.045, lw=1.0, ms=3.2):
    """spin arrow: a short line and a triangle tip (s = +1 up, -1 down)"""
    ax.plot([x, x], [y - s * L, y + s * L * 0.55], color=color, lw=lw, solid_capstyle="butt", zorder=4)
    ax.plot([x], [y + s * L * 0.62], "^" if s > 0 else "v", ms=ms, color=color, mec="none", zorder=4)

# ---------------------------------------------------------------- 1: Pauli propagation tree, truncated branches grey
def p_tree(ax, x0):
    pos = {0: (0.5, 0.88), 1: (0.32, 0.67), 2: (0.66, 0.67), 3: (0.22, 0.45), 4: (0.40, 0.45), 5: (0.58, 0.45), 6: (0.76, 0.45),
           7: (0.14, 0.20), 8: (0.28, 0.20), 9: (0.40, 0.20), 10: (0.54, 0.20), 11: (0.66, 0.20), 12: (0.84, 0.20)}
    edges = [(0, 1, 2.2), (0, 2, 1.6), (1, 3, 1.9), (1, 4, 1.4), (2, 5, 1.2), (2, 6, 0.6), (3, 7, 1.6), (3, 8, 1.2), (4, 9, 1.0),
             (5, 10, 0.9), (5, 11, 0.5), (6, 12, 0.5)]
    kept = {0, 1, 2, 3, 4, 5, 7, 8, 9, 10}
    for a, b, w in edges:
        on = a in kept and b in kept
        (xa, ya), (xb, yb) = pos[a], pos[b]
        ax.plot([x0 + xa, x0 + xb], [ya * H_PANEL, yb * H_PANEL], color=V if on else GREY, lw=w if on else 0.6, zorder=2)
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x0 + x, y * H_PANEL), 0.033, fc=V if n in kept else GREY, ec="none", zorder=3))

# ---------------------------------------------------------------- 2: RBM, hidden layer over the spin configuration
def p_rbm(ax, x0):
    vis = np.linspace(0.12, 0.88, 6); hid = np.linspace(0.22, 0.78, 4); yv, yh = 0.20, 0.66
    for xh in hid:
        for xv in vis: ax.plot([x0 + xh, x0 + xv], [yh * H_PANEL, yv * H_PANEL], color=V, lw=0.45, alpha=0.55, zorder=1)
    for xh in hid: ax.add_patch(Circle((x0 + xh, yh * H_PANEL), 0.045, fc="white", ec=V, lw=1.3, zorder=3))
    spins = [1, -1, 1, 1, -1, -1]
    for xv, s in zip(vis, spins):
        ax.add_patch(Circle((x0 + xv, yv * H_PANEL), 0.045, fc=INK, ec="none", zorder=3))
        spin(ax, x0 + xv, yv * H_PANEL, s, "white", L=0.028, lw=0.9, ms=2.4)
    ax.text(x0 + 0.5, 0.90 * H_PANEL, r"$\psi(\sigma)=\sum_{g}\chi(g)\,\psi_{\rm RBM}(g\sigma)$", ha="center", va="center", fontsize=5.6, color=INK)

# ---------------------------------------------------------------- 3: samples sigma ~ |psi|^2, flip set F of a string, amplitude ratio
def p_contract(ax, x0):
    rows = [[1, -1, 1, -1, -1, 1], [-1, 1, 1, -1, 1, -1], [1, -1, -1, 1, -1, 1]]
    flip = [{1, 2}, {2, 3, 4}, {0, 1}]
    xs = np.linspace(0.14, 0.62, 6); ys = [0.74, 0.50, 0.26]
    for r, (row, fl, y) in enumerate(zip(rows, flip, ys)):
        lo, hi = min(fl), max(fl)
        ax.add_patch(FancyBboxPatch((x0 + xs[lo] - 0.042, y * H_PANEL - 0.055), xs[hi] - xs[lo] + 0.084, 0.11,
                                    boxstyle="round,pad=0,rounding_size=0.02", fc=V, ec="none", alpha=0.25, zorder=1))
        for i, (x, s) in enumerate(zip(xs, row)):
            spin(ax, x0 + x, y * H_PANEL, s, V if i in fl else INK, L=0.045, lw=1.1, ms=3.0)
        ax.plot([x0 + 0.68, x0 + 0.78], [y * H_PANEL] * 2, color=INK, lw=0.8); ax.plot([x0 + 0.79], [y * H_PANEL], ">", ms=2.8, color=INK, mec="none")
        ax.text(x0 + 0.86, y * H_PANEL, r"$\frac{\psi(\sigma')}{\psi(\sigma)}$", ha="left", va="center", fontsize=6.4, color=INK)
    ax.text(x0 + 0.38, 0.93 * H_PANEL, r"$\sigma\sim|\psi|^2$", ha="center", va="center", fontsize=6.2, color=INK)

# ---------------------------------------------------------------- 4: data in the window, PSD continuation beyond it
def p_extend(ax, x0):
    t = np.linspace(0, 1, 400); tw = 0.40
    f = lambda t: 0.82 * np.cos(2 * np.pi * 2.1 * t) + 0.18 * np.cos(2 * np.pi * 4.6 * t)
    y0 = 0.5 * H_PANEL; sc = 0.36 * H_PANEL
    ax.add_patch(Rectangle((x0 + 0.06, y0 - 0.42 * H_PANEL), (tw) * 0.88, 0.84 * H_PANEL, fc="#d4d4d4", ec="none", zorder=1))
    xx = x0 + 0.06 + t * 0.88
    ax.plot([x0 + 0.06, x0 + 0.94], [y0, y0], color="white", lw=0.8, zorder=1)
    m = t <= tw
    ax.plot(xx[~m], y0 + sc * f(t[~m]), ls=(0, (2.2, 1.6)), color=V, lw=1.3, zorder=2); ax.plot(xx[m], y0 + sc * f(t[m]), color=INK, lw=0.7, zorder=2)
    td = np.linspace(0, tw, 9)
    ax.plot(x0 + 0.06 + td * 0.88, y0 + sc * f(td), "o", ms=3.0, color=INK, zorder=3)
    for xd in (x0 + 0.06, x0 + 0.06 + tw * 0.88):
        ax.plot([xd, xd], [0.06 * H_PANEL, 0.94 * H_PANEL], color="white", lw=1.0, ls=(0, (2, 2)), zorder=2)
    ax.text(x0 + 0.06 + tw * 0.44, 0.05 * H_PANEL + 0.005, r"$t\leq t_{\max}$", ha="center", va="bottom", fontsize=5.6, color=INK)

# ---------------------------------------------------------------- 5: S(k, omega) with the lowest line
def p_skw(ax, x0):
    k = np.linspace(0, 1, 13); band = 0.18 + 0.62 * np.abs(np.sin(np.pi * k * 1.0)) ** 0.9 * (1 - 0.25 * np.exp(-((k - 0.62) / 0.08) ** 2))
    band[0] = 0.02; band[-1] = 0.02
    cmap = LinearSegmentedColormap.from_list("g", ["#ffffff", "#c7e9c0", G, GD])
    X0, X1, Y0, Y1 = x0 + 0.16, x0 + 0.95, 0.12 * H_PANEL, 0.95 * H_PANEL
    om = np.linspace(0, 1, 120)
    Z = np.array([np.exp(-0.5 * ((om - b) / 0.06) ** 2) + 0.25 * np.exp(-0.5 * ((om - min(b + 0.35, 1.2)) / 0.12) ** 2) for b in band]).T
    ax.imshow(Z, extent=(X0, X1, Y0, Y1), origin="lower", aspect="auto", cmap=cmap, zorder=1, interpolation="bilinear")
    xk = X0 + k * (X1 - X0); yk = Y0 + band * (Y1 - Y0)
    ax.plot(xk, yk, "-", color=V, lw=1.1, zorder=3); ax.plot(xk[1:-1], yk[1:-1], "o", ms=2.6, color=V, mec="white", mew=0.4, zorder=4)
    ax.plot([X0, X0], [Y0, Y1], color=INK, lw=0.8); ax.plot([X0, X1], [Y0, Y0], color=INK, lw=0.8)
    ax.text(X0 - 0.05, (Y0 + Y1) / 2, r"$\omega$", ha="center", va="center", fontsize=7, color=INK)
    ax.text((X0 + X1) / 2, Y0 - 0.06, r"$\mathbf{k}$", ha="center", va="center", fontsize=7, color=INK)

def fig_schematic():
    n = 5; Wtot = n * W_PANEL + (n - 1) * GAP
    fig = plt.figure(figsize=(ps.WIDTH_2COL, ps.WIDTH_2COL * (H_PANEL + 0.40) / Wtot))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-0.02, Wtot + 0.02); ax.set_ylim(-0.33, H_PANEL + 0.05); ax.set_aspect("equal"); ax.axis("off")
    draw = [p_tree, p_rbm, p_contract, p_extend, p_skw]
    for i in range(n):
        x0 = i * (W_PANEL + GAP)
        if i < n - 1: panel_box(ax, x0)
        draw[i](ax, x0)
        if i < n - 1: connector(ax, x0)
        stage_label(ax, x0, i + 1, LABELS[i])
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, "fig_schematic.pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(OUT, "fig_schematic.svg"), bbox_inches="tight", pad_inches=0.02)   # Illustrator: live text
    fig.savefig(os.path.join(OUT, "fig_schematic.png"), dpi=300, bbox_inches="tight", pad_inches=0.02); plt.close(fig)

if __name__ == "__main__":
    fig_schematic(); print("wrote fig_schematic")
