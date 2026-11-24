#!/usr/bin/env python3
"""fig_schematic_contraction.py -- Fig. 1 alternative: the method seen through what is new in it, the flip-group contraction.
  (a) one Heisenberg operator W(t) from one source site c, a sum of Pauli strings
  (b) strings grouped by their flip set F (X/Y sites); Z and Y signs are bit operations on the sample
  (c) one RBM ratio per group from the cached hidden fields, then every target site j in one pass -> all k
  (d) the work per sample from the data: strings vs flip groups (8x8 J1-J2, J2 = 0.2, 1e-6 + w8, xx channel, pooled file)
    python3 fig_schematic_contraction.py -> figures/main/fig_schematic_contraction.{pdf,png,svg}
"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
ps.apply()
plt.rcParams.update({"svg.fonttype": "none", "pdf.fonttype": 42})
V = ps.OURS; INK = ps.INK; INK2 = ps.INK2; LIGHT = "#ecebf9"; ZC = "#dcdcdc"
OUT = os.path.join(ps.FIGROOT, "main")
SRC = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/J1-J2/projected_c8l4/8x8_J20.2/c8l4/dyn_cut1e-6_w8/results")
FW, FH = ps.WIDTH_2COL, 1.75

def drawing_axes(fig, x0, w, y0=0.0, h=0.86):
    ax = fig.add_axes([x0, y0, w, h]); ax.set_xlim(0, w * FW); ax.set_ylim(0, h * FH); ax.set_aspect("equal"); ax.axis("off")
    return ax

def title(fig, x, letter, text):
    fig.text(x, 0.975, rf"$\bf({letter})$ {text}", ha="left", va="top", fontsize=7.8, color=INK)

def cell(ax, x, y, s, op, fs=5.6):
    fc = {"X": V, "Y": V, "Z": ZC, "I": "white"}[op]; ec = "#c9c9c9" if op == "I" else "none"
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s / 2), s, s, boxstyle="round,pad=0,rounding_size=0.012", fc=fc, ec=ec, lw=0.4, zorder=3))
    if op != "I": ax.text(x, y - 0.004, op, ha="center", va="center", fontsize=fs, color="white" if op in "XY" else INK, zorder=4,
                          fontweight="bold")

def spin(ax, x, y, s, color, L=0.075, lw=1.0, ms=2.8):
    ax.plot([x, x], [y - s * L, y + s * L * 0.5], color=color, lw=lw, solid_capstyle="butt", zorder=4)
    ax.plot([x], [y + s * L * 0.6], "^" if s > 0 else "v", ms=ms, color=color, mec="none", zorder=4)

def flow_arrow(fig, x, y=0.47):
    fig.patches.append(FancyArrowPatch((x - 0.010, y), (x + 0.010, y), transform=fig.transFigure, arrowstyle="-|>,head_length=3.5,head_width=2.6",
                                       color=V, lw=1.2, zorder=5))

# ------------------------------------------------------------------ (a) one operator from one site
def p_operator(ax):
    s = 0.235; x0, y0 = 0.19, 0.17; n = 5; c = 2
    string = {(2, 2): "X", (3, 2): "Z", (2, 3): "Y", (1, 2): "Z", (3, 3): "X", (2, 1): "Z"}
    for i in range(n):
        for j in range(n):
            d = abs(i - c) + abs(j - c); a = 0.85 * np.exp(-d / 1.25)
            ax.add_patch(FancyBboxPatch((x0 + i * s - s / 2 + 0.01, y0 + j * s - s / 2 + 0.01), s - 0.02, s - 0.02,
                                        boxstyle="round,pad=0,rounding_size=0.03", fc=V, alpha=0.10 + 0.55 * a, ec="none", zorder=1))
            if (i, j) in string: cell(ax, x0 + i * s, y0 + j * s, 0.15, string[(i, j)], fs=5.4)
            else: ax.plot(x0 + i * s, y0 + j * s, "o", ms=1.6, color=INK2, zorder=2)
    ax.add_patch(FancyBboxPatch((x0 + c * s - 0.105, y0 + c * s - 0.105), 0.21, 0.21, boxstyle="round,pad=0,rounding_size=0.03", fc="none",
                                ec=INK, lw=0.9, zorder=5))
    ax.text(x0 + c * s - 0.085, y0 + c * s + 0.085, r"$c$", ha="center", va="center", fontsize=5.6, color=INK, zorder=6,
            bbox=dict(boxstyle="circle,pad=0.05", fc="white", ec="none"))

# ------------------------------------------------------------------ (b) grouping by flip set
STR = [("I X Z I Y I I Z", 0), ("Z Y I I X I Z I", 0), ("I X I Z X I I I", 0), ("I I X Z I Y I I", 1), ("Z I Y I I X I Z", 1)]
def p_groups(ax):
    s = 0.158; x0 = 0.10; ytop = 1.30; rh = 0.19; gap = 0.13
    ys, y = [], ytop
    for k, (_, g) in enumerate(STR):
        if k and g != STR[k - 1][1]: y -= gap
        ys.append(y); y -= rh
    for (st, g), y in zip(STR, ys):
        ops = st.split()
        for q, op in enumerate(ops): cell(ax, x0 + q * s, y, 0.135, op)
    ax.text(x0 + 3.5 * s, ys[-1] - 0.17, r"$\vdots$", ha="center", va="center", fontsize=7, color=INK2)
    xb = x0 + 8 * s - 0.02
    for g, F in ((0, r"$F_1$"), (1, r"$F_2$")):
        yy = [y for (st, gg), y in zip(STR, ys) if gg == g]; top, bot = max(yy) + 0.07, min(yy) - 0.07
        ax.plot([xb, xb + 0.04, xb + 0.04, xb], [top, top, bot, bot], color=INK, lw=0.7)
        ax.text(xb + 0.08, (top + bot) / 2 + 0.06, F, ha="left", va="center", fontsize=7.0, color=INK)
        ax.text(xb + 0.08, (top + bot) / 2 - 0.08, "1 ratio", ha="left", va="center", fontsize=6.4, color=V, fontweight="bold")

# ------------------------------------------------------------------ (c) one ratio per group, every site in one pass
def p_ratio(ax):
    nv, nh = 8, 5; xv = np.linspace(0.14, 1.36, nv); xh = np.linspace(0.30, 1.20, nh); yv, yh = 0.50, 1.22
    F = {1, 4}; j = 6; sig = [1, -1, 1, -1, 1, -1, -1, 1]
    for q in range(nv):
        for xx in xh:
            if q in F: ax.plot([xv[q], xx], [yv + 0.10, yh - 0.06], color=V, lw=0.75, zorder=1)
            elif q == j: ax.plot([xv[q], xx], [yv + 0.10, yh - 0.06], color=INK, lw=0.55, ls=(0, (2, 1.5)), zorder=1)
            else: ax.plot([xv[q], xx], [yv + 0.10, yh - 0.06], color="#e3e3e3", lw=0.4, zorder=0)
    for xx in xh: ax.add_patch(Circle((xx, yh), 0.06, fc="white", ec=V, lw=1.1, zorder=3))
    ax.text(0.10, yh, r"$\theta_h$", ha="center", va="center", fontsize=7.0, color=INK)
    for q in range(nv):
        s = -sig[q] if q in F else sig[q]
        spin(ax, xv[q], yv, s, V if q in F else INK)
    ax.add_patch(FancyBboxPatch((xv[j] - 0.07, yv - 0.12), 0.14, 0.24, boxstyle="round,pad=0,rounding_size=0.03", fc="none", ec=INK,
                                lw=0.6, ls=(0, (2, 1.5)), zorder=2))
    ax.text(xv[j], yv - 0.19, r"$j$", ha="center", va="center", fontsize=6.8, color=INK)
    ax.text((xv[1] + xv[4]) / 2, yv - 0.19, r"$\sigma\oplus F$", ha="center", va="center", fontsize=6.8, color=V)

# ------------------------------------------------------------------ (d) work per sample, from the data
def counts():
    f = sorted(glob.glob(os.path.join(SRC, "nqs_corr_xtx_*_combined.csv")))[0]
    q = pd.read_csv(f); g = q.groupby("time")[["n_terms", "n_groups"]].first(); return g[g.index > 0]

def p_work(fig, x0, w):
    g = counts()
    a = fig.add_axes([x0, 0.17, w, 0.64])
    a.semilogy(g.index, g.n_terms, "-o", color=INK2, ms=2.6, lw=1.0, mec="white", mew=0.3, label="strings")
    a.semilogy(g.index, g.n_groups, "-o", color=V, ms=2.6, lw=1.2, mec="white", mew=0.3, label="flip groups")
    t, n, m = g.index[-1], g.n_terms.iloc[-1], g.n_groups.iloc[-1]
    a.annotate("", xy=(t - 0.012, m * 1.25), xytext=(t - 0.012, n / 1.25), arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.7, mutation_scale=6))
    a.text(t - 0.025, np.sqrt(n * m), rf"$\div{n / m:.0f}$", ha="right", va="center", fontsize=6.6, color=INK)
    a.set_xlim(0, 0.43); a.set_ylim(3e2, 3e9); a.set_xticks([0, 0.2, 0.4]); a.set_xticklabels(["0", "0.2", "0.4"]); a.set_yticks([1e3, 1e5, 1e7, 1e9])
    a.set_xlabel(r"$t$", fontsize=7, labelpad=1); a.set_ylabel("count", fontsize=7, labelpad=1); a.tick_params(labelsize=6, pad=1.5)
    a.grid(False); a.legend(loc="upper left", fontsize=6.0, handlelength=1.4, borderaxespad=0.3, labelspacing=0.25)

def main():
    fig = plt.figure(figsize=(FW, FH))
    xa, xb, xc, xd = 0.0, 0.215, 0.505, 0.795
    p_operator(drawing_axes(fig, xa, 0.20)); p_groups(drawing_axes(fig, xb, 0.27)); p_ratio(drawing_axes(fig, xc, 0.21))
    p_work(fig, xd + 0.045, 0.155)
    title(fig, xa + 0.005, "a", r"$W(t)=\Sigma_P\,c_P P$"); title(fig, xb, "b", r"group by flip set $F$")
    title(fig, xc, "c", r"one ratio, all sites $j$"); title(fig, xd, "d", "ratios per sample")
    for x in (0.207, 0.470, 0.772): flow_arrow(fig, x)
    os.makedirs(OUT, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(os.path.join(OUT, f"fig_schematic_contraction.{ext}"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig); print("wrote", os.path.join(OUT, "fig_schematic_contraction.pdf"))

if __name__ == "__main__":
    main()
