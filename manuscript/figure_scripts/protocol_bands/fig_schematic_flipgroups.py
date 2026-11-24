#!/usr/bin/env python3
"""fig_schematic_flipgroups.py -- Fig. 1 (illustration only, no data): the contraction as an hourglass.
  W_c(t) from one site c  ->  its Pauli strings (unsorted)  ->  flip groups (strings with the same X/Y sites)
  ->  one NQS amplitude ratio per group  ->  every site j in one pass  ->  every momentum k.
Strings of one group share the positions of their coloured (X/Y) cells and differ only in grey Z cells.
    python3 fig_schematic_flipgroups.py -> figures/main/fig_schematic_flipgroups.{pdf,png,svg}
"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, PathPatch
from matplotlib.path import Path
ps.apply()
plt.rcParams.update({"svg.fonttype": "none", "pdf.fonttype": 42})
INK, INK2, ZC = ps.INK, ps.INK2, "#d9d9d9"
GC = ["#2a9df4", ps.ALT, "#e8b000"]                      # flip-group identity: blue, magenta, gold (CVD-checked); violet = the operator W(t); ink = the NQS and the sample; white->green = C(k,t), as in the paper's heat maps
OUT = os.path.join(ps.FIGROOT, "main")
FW, FH = ps.WIDTH_2COL, 1.95
HY = 1.84                                            # header baseline

# strings on 8 sites; group g = flip set F_g (X/Y positions)
ROWS = [("I X Z I Y I I Z", 0), ("I Z X Y I I Z I", 1), ("X I Z I I Y I I", 2), ("Z Y I I X I Z I", 0), ("Z I Y X I Z I I", 1),
        ("I X I Z X I I I", 0), ("Y Z I I Z X I I", 2), ("I I X X Z I I Z", 1), ("Z X I I Y Z I I", 0)]
FSET = {0: (1, 4), 1: (2, 3), 2: (0, 5)}

def cell(ax, x, y, s, op, color, fs=4.6, letter=True):
    fc = {"X": color, "Y": color, "Z": ZC, "I": "white"}[op]
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s / 2), s, s, boxstyle="round,pad=0,rounding_size=0.012", fc=fc,
                                ec="#cfcfcf" if op == "I" else "none", lw=0.35, zorder=3))
    if letter and op != "I":
        ax.text(x, y - 0.003, op, ha="center", va="center", fontsize=fs, fontweight="bold", color="white" if op in "XY" else INK, zorder=4)

def arrow(ax, x0, x1, y, color=INK2):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>,head_length=3.6,head_width=2.6", color=color, lw=1.2, zorder=5))

def curve(ax, p0, p1, color, lw=0.7, alpha=0.75):
    (x0, y0), (x1, y1) = p0, p1; xm = (x0 + x1) / 2
    ax.add_patch(PathPatch(Path([(x0, y0), (xm, y0), (xm, y1), (x1, y1)], [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]),
                           fc="none", ec=color, lw=lw, alpha=alpha, zorder=2))

def header(ax, x, letter, text):
    ax.text(x, HY, rf"$\bf({letter})$ {text}", ha="center", va="center", fontsize=7.6, color=INK)

def spin(ax, x, y, s, color, L=0.07, lw=1.0, ms=2.6):
    ax.plot([x, x], [y - s * L, y + s * L * 0.5], color=color, lw=lw, solid_capstyle="butt", zorder=4)
    ax.plot([x], [y + s * L * 0.6], "^" if s > 0 else "v", ms=ms, color=color, mec="none", zorder=4)

def main():
    fig = plt.figure(figsize=(FW, FH)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, FW); ax.set_ylim(0, FH); ax.set_aspect("equal"); ax.axis("off")
    yc = 0.86                                                                     # common centre line

    # (a) operator growth from the source site c
    s, n, c = 0.205, 5, 2; xa, ya = 0.20, yc - 2 * s
    for i in range(n):
        for j in range(n):
            d = abs(i - c) + abs(j - c)
            ax.add_patch(FancyBboxPatch((xa + i * s - s / 2 + 0.008, ya + j * s - s / 2 + 0.008), s - 0.016, s - 0.016,
                                        boxstyle="round,pad=0,rounding_size=0.025", fc=ps.OURS, alpha=0.08 + 0.62 * np.exp(-d / 1.1), ec="none", zorder=1))
            if d: ax.plot(xa + i * s, ya + j * s, "o", ms=1.5, color="white" if d <= 1 else INK2, zorder=2)
    ax.add_patch(FancyBboxPatch((xa + c * s - 0.09, ya + c * s - 0.09), 0.18, 0.18, boxstyle="round,pad=0,rounding_size=0.025", fc="none",
                                ec=INK, lw=0.9, zorder=5))
    ax.text(xa + c * s, ya + c * s, r"$c$", ha="center", va="center", fontsize=6.6, color="white", zorder=6)
    header(ax, xa + 2 * s, "a", r"$W_c(t)$")
    arrow(ax, 1.16, 1.34, yc)

    # (b) its Pauli strings, unsorted
    cs, cp, rp = 0.112, 0.128, 0.152; xb = 1.50; yb0 = yc + 4 * rp
    ends = []
    for r, (st, g) in enumerate(ROWS):
        y = yb0 - r * rp
        for q, op in enumerate(st.split()): cell(ax, xb + q * cp, y, cs, op, GC[g])
        ends.append((xb + 7 * cp + cs / 2 + 0.03, y, g))
    ax.text(xb + 3.5 * cp, yb0 - 9 * rp + 0.04, r"$\vdots$", ha="center", va="center", fontsize=7, color=INK2)
    header(ax, xb + 3.5 * cp, "b", "Pauli strings")

    # (c) flip groups: one box per flip set, fed by its strings
    xc, gp = 3.36, 0.40; ycs = {0: yc + gp, 1: yc, 2: yc - gp}; bc, bp = 0.085, 0.104
    for x, y, g in ends: curve(ax, (x, y), (xc - 0.07, ycs[g]), GC[g])
    for g, y in ycs.items():
        w = 7 * bp + bc + 0.08
        ax.add_patch(FancyBboxPatch((xc - 0.04, y - 0.085), w, 0.17, boxstyle="round,pad=0,rounding_size=0.04", fc="white", ec=GC[g], lw=1.0, zorder=2))
        for q in range(8):
            ax.add_patch(FancyBboxPatch((xc + q * bp, y - bc / 2), bc, bc, boxstyle="round,pad=0,rounding_size=0.01",
                                        fc=GC[g] if q in FSET[g] else "white", ec="none" if q in FSET[g] else "#cfcfcf", lw=0.35, zorder=3))
        ax.text(xc - 0.10, y + 0.13, rf"$F_{g + 1}$", ha="center", va="center", fontsize=6.6, color=INK)
    header(ax, xc + 0.42, "c", "flip groups")

    # (d) one NQS ratio per group: flipped spins touch the cached hidden fields; every site j in one pass
    xv = np.linspace(4.86, 5.86, 8); xh = np.linspace(5.02, 5.70, 5); yv, yh = yc - 0.36, yc + 0.40
    xe = xc - 0.04 + 7 * bp + bc + 0.08
    for g, y in ycs.items(): curve(ax, (xe + 0.03, y), (4.70, yc), GC[g], lw=1.0, alpha=0.9)
    arrow(ax, 4.62, 4.76, yc)
    F = FSET[0]; sig = [1, -1, 1, -1, 1, -1, -1, 1]
    # one evaluation per group: a stack of cards (back: F3, F2), the front card shows F1
    x0c, x1c, y0c, y1c = xv[0] - 0.10, xv[-1] + 0.10, yv - 0.10, yh + 0.10
    for k, g in ((2, 2), (1, 1), (0, 0)):
        off = 0.055 * k
        ax.add_patch(FancyBboxPatch((x0c + off, y0c + off), x1c - x0c, y1c - y0c, boxstyle="round,pad=0,rounding_size=0.05", fc="white",
                                    ec=GC[g], lw=1.0, zorder=-1 - k))
    for q in range(8):
        for x in xh:
            on = q in F
            ax.plot([xv[q], x], [yv + 0.09, yh - 0.055], color=GC[0] if on else "#e4e4e4", lw=0.8 if on else 0.4, zorder=1 if on else 0)
    for x in xh: ax.add_patch(Circle((x, yh), 0.055, fc="white", ec=INK, lw=1.1, zorder=3))
    for q in range(8): spin(ax, xv[q], yv, -sig[q] if q in F else sig[q], GC[0] if q in F else INK)
    ax.plot([xv[0] - 0.04, xv[0] - 0.04, xv[-1] + 0.04, xv[-1] + 0.04], [yv - 0.13, yv - 0.17, yv - 0.17, yv - 0.13], color=INK, lw=0.7)
    ax.text((xv[0] + xv[-1]) / 2, yv - 0.27, r"every $j$, one pass", ha="center", va="center", fontsize=6.4, color=INK)
    header(ax, (xv[0] + xv[-1]) / 2, "d", r"$\psi(\sigma\oplus F)/\psi(\sigma)$")
    arrow(ax, 6.10, 6.25, yc)

    # (e) every momentum from the one source: an 8x8 zone coloured by a model S(k) = C(k, 0) (illustration), paper heat-map scale
    from matplotlib.colors import LogNorm
    L = 8; kk = 2 * np.pi * np.arange(1, L + 1) / L            # zone from 2pi/L to 2pi: M = (pi, pi) sits at the centre cell
    gam = (np.cos(kk)[None, :] + np.cos(kk)[:, None]) / 2      # illustration, no data: linear-spin-wave form of the Neel structure factor
    Sk = np.sqrt((1 - gam) / (1 + gam + 0.03))                 # S(k) ~ sqrt((1 - g_k)/(1 + g_k)), zero at Gamma, peaked at M (regularised)
    kp = 0.078; xk = 6.30; yk = yc - L * kp / 2
    norm = LogNorm(vmin=0.1, vmax=Sk.max())
    for a in range(L):
        for b in range(L):
            ax.add_patch(FancyBboxPatch((xk + b * kp + 0.004, yk + a * kp + 0.004), kp - 0.008, kp - 0.008, boxstyle="round,pad=0,rounding_size=0.008",
                                        fc=ps.SEQ(norm(max(Sk[a, b], norm.vmin))), ec="#dcdcdc", lw=0.3, zorder=2))
    ax.text(xk + L * kp / 2, yk - 0.13, r"$C(\mathbf{k},t)$", ha="center", va="center", fontsize=6.6, color=INK)
    header(ax, xk + L * kp / 2, "e", r"every $\mathbf{k}$")

    os.makedirs(OUT, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(os.path.join(OUT, f"fig_schematic_flipgroups.{ext}"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig); print("wrote", os.path.join(OUT, "fig_schematic_flipgroups.pdf"))

if __name__ == "__main__":
    main()
