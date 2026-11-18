#!/usr/bin/env python3
"""fig_schematic_variants.py -- alternative Fig. 1 schematics for comparison with fig_schematic.py (strip, variant A).
B: two branches (operator, state) converging on the contraction; C: anatomy of the estimator; D: real-space picture.
    python3 fig_schematic_variants.py [B C D] -> NQS-PP-study/manuscript/figures/main/fig_schematic_{B,C,D}.{pdf,png,svg}"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fig_schematic as S                      # helpers and icons of variant A (also applies paper_style)
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, FancyArrowPatch
V, G, GD, GREY, BOX, INK = S.V, S.G, S.GD, S.GREY, S.BOX, S.INK
OUT = S.OUT; HP = S.H_PANEL

def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight", pad_inches=0.03, **({"dpi": 300} if ext == "png" else {}))
    plt.close(fig)

def canvas(W, Hh, xlim, ylim):
    Hh = W * (ylim[1] - ylim[0]) / (xlim[1] - xlim[0])          # exact aspect: icons and circles keep their shape
    fig = plt.figure(figsize=(W, Hh)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax

def icon(fig, ax, x, y, w, draw, box=True):
    """inset with the icon coordinates of variant A (x in [0, 1], y in [0, HP]), placed at main-axes data (x, y), width w"""
    p0 = ax.transData.transform((x, y)); p1 = ax.transData.transform((x + w, y + w * HP))
    inv = fig.transFigure.inverted(); (fx0, fy0), (fx1, fy1) = inv.transform(p0), inv.transform(p1)
    a = fig.add_axes([fx0, fy0, fx1 - fx0, fy1 - fy0]); a.set_xlim(0, 1); a.set_ylim(0, HP); a.axis("off")
    if box: a.add_patch(FancyBboxPatch((0, 0), 1, HP, boxstyle="round,pad=0,rounding_size=0.06", fc=BOX, ec="none", zorder=0))
    draw(a, 0); return a

def arrow(ax, p, q, rad=0.0, lw=1.6):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>,head_length=5,head_width=3.2", color=V, lw=lw, connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=2, shrinkB=2, zorder=5))

def title(ax, x, y, head, sub=None, ha="left"):
    ax.text(x, y, head, ha=ha, va="bottom", fontsize=7.8, fontweight="bold", color=INK)
    if sub: ax.text(x, y - 0.06, sub, ha=ha, va="top", fontsize=6.3, color=S.ps.INK2, linespacing=1.15)


# ------------------------------------------------------------------------------------------------ spectrum panel: signal + extension (top), S(k, omega) (bottom)
def p_spectrum(a, x0):
    from matplotlib.colors import LinearSegmentedColormap
    # top: data in the window, PSD continuation
    t = np.linspace(0, 1, 300); tw = 0.40; f = lambda t: 0.82 * np.cos(2 * np.pi * 2.1 * t) + 0.18 * np.cos(2 * np.pi * 4.6 * t)
    yt0, sc = 0.60 * HP, 0.13 * HP; X0, X1 = x0 + 0.08, x0 + 0.92
    a.add_patch(plt.Rectangle((X0, yt0 - 0.17 * HP), tw * (X1 - X0), 0.34 * HP, fc="#d4d4d4", ec="none", zorder=1))
    xx = X0 + t * (X1 - X0); m = t <= tw
    a.plot(xx[m], yt0 + sc * f(t[m]), color=INK, lw=0.7, zorder=2); a.plot(xx[~m], yt0 + sc * f(t[~m]), ls=(0, (2.2, 1.6)), color=V, lw=1.1, zorder=2)
    td = np.linspace(0, tw, 7); a.plot(X0 + td * (X1 - X0), yt0 + sc * f(td), "o", ms=2.2, color=INK, zorder=3)
    # bottom: S(k, omega) with the lowest line
    k = np.linspace(0, 1, 11); band = 0.15 + 0.70 * np.abs(np.sin(np.pi * k)) ** 0.9; band[0] = band[-1] = 0.03
    cmap = LinearSegmentedColormap.from_list("g", ["#ececec", "#c7e9c0", G, GD])
    B0, B1 = 0.06 * HP, 0.40 * HP; om = np.linspace(0, 1, 80)
    Z = np.array([np.exp(-0.5 * ((om - b) / 0.07) ** 2) for b in band]).T
    a.imshow(Z, extent=(X0, X1, B0, B1), origin="lower", aspect="auto", cmap=cmap, zorder=1, interpolation="bilinear")
    xk = X0 + k * (X1 - X0); yk = B0 + band * (B1 - B0)
    a.plot(xk, yk, "-", color=V, lw=0.9, zorder=3); a.plot(xk[1:-1], yk[1:-1], "o", ms=2.0, color=V, mec="white", mew=0.3, zorder=4)
    a.text(X1 - 0.01, yt0 + 0.19 * HP, r"$C(\mathbf{k},t)$", ha="right", va="center", fontsize=5.6, color=INK)
    a.text(X1 - 0.01, B1 + 0.035, r"$S(\mathbf{k},\omega)$", ha="right", va="center", fontsize=5.6, color=INK)

# ------------------------------------------------------------------------------------------------ B: two branches
def variant_B():
    fig, ax = canvas(7.0, 0, (0, 10.6), (-0.85, 4.7))
    w = 2.15; h = w * HP; ytop, ybot = 2.35, 0.05
    op, st, co, ex, sk = (0.15, ytop), (0.15, ybot), (4.225, (ytop + ybot) / 2), (8.3, ytop), (8.3, ybot)
    for (x, y), draw in ((op, S.p_tree), (st, S.p_rbm), (co, S.p_contract), (ex, S.p_extend), (sk, S.p_skw)):
        icon(fig, ax, x, y, w, draw)
    above = lambda xy, head, sub: title(ax, xy[0], xy[1] + h + 0.42, head, sub)
    below = lambda xy, head, sub: title(ax, xy[0], xy[1] - 0.24, head, sub)
    above(op, "Operator", r"$W(t)=\sum_S c_S(t)\,S$: depends on $H$ and $t$")
    below(st, "Ground state", r"$\psi(\sigma)$, projected NQS: depends on $H$ only")
    above(co, "Contraction", r"$C_j(t)=\mathbb{E}_{\sigma\sim|\psi|^2}[K_j(\sigma)]$")
    above(ex, "Positivity extension", "short window to all times")
    below(sk, "Dynamical structure factor", r"$S(\mathbf{k},\omega)$ and its lowest line")
    arrow(ax, (op[0] + w + 0.05, op[1] + h * 0.40), (co[0] - 0.05, co[1] + h * 0.72), rad=-0.12)
    arrow(ax, (st[0] + w + 0.05, st[1] + h * 0.60), (co[0] - 0.05, co[1] + h * 0.28), rad=0.12)
    arrow(ax, (co[0] + w + 0.05, co[1] + h * 0.72), (ex[0] - 0.05, ex[1] + h * 0.40), rad=-0.12)
    arrow(ax, (ex[0] + w / 2, ex[1] - 0.05), (sk[0] + w / 2, sk[1] + h + 0.05))
    save(fig, "fig_schematic_B")

# ------------------------------------------------------------------------------------------------ C: anatomy of the estimator
def brace(ax, x0, x1, y, d=0.07):
    """underbrace drawn as a bracket: end ticks, a bar and a centre tick"""
    xm = (x0 + x1) / 2
    ax.plot([x0, x0, xm - 0.04, xm, xm + 0.04, x1, x1], [y + d, y, y, y - d, y, y, y + d], color=INK, lw=0.8, solid_joinstyle="round", zorder=3)
    return xm, y - d

def variant_C():
    fig, ax = canvas(7.0, 0, (0, 10.6), (-1.0, 3.45))
    r = fig.canvas.get_renderer(); fs = 13
    pieces = [(r"$C_j(t)$", None), (r"$\;=\;\;$", None), (r"$\mathbb{E}_{\sigma\sim|\psi|^2}$", "mc"), (r"$[$", "LB"),
              (r"$\sum_S c_S(t)$", "pp"), (r"$\,\frac{\langle\sigma|\,S\,\sigma^a_j|\psi\rangle}{\psi(\sigma)}$", "nqs"), (r"$]$", "RB")]
    x = 1.0; y = 2.95; spans = {}
    for txt, key in pieces:
        t = ax.text(x, y, txt, fontsize=fs * (1.6 if key in ("LB", "RB") else 1), ha="left", va="center", color=INK, zorder=4)
        bb = t.get_window_extent(r).transformed(ax.transData.inverted())
        if key and key not in ("LB", "RB"): spans[key] = (bb.x0, bb.x1, bb.y0, bb.y1)
        x = bb.x1 + 0.03
    xend = x; ybr = min(v[2] for v in spans.values()) - 0.06
    w = 2.2; h = w * HP; gap = (10.6 - 4 * w) / 5; xs = [gap + i * (w + gap) for i in range(4)]
    PARTS = [("mc", "average", "Sampling", r"$\sigma\sim|\psi|^2$; variance $\leq1$ at every time", S.p_contract),
             ("pp", r"operator $W(t)$", "Operator", "depends on $H$ and $t$ only;\nPauli propagation, computed once", S.p_tree),
             ("nqs", r"state $\psi$", "Ground state", "depends on $H$ only;\namplitude ratios of the projected NQS", S.p_rbm)]
    for (key, blab, head, sub, draw), xi in zip(PARTS, xs[:3]):
        x0, x1, y0, y1 = spans[key]; xm, yb = brace(ax, x0, x1, ybr)
        ax.text(xm, yb - 0.06, blab, ha="center", va="top", fontsize=6.0, color=INK, zorder=4)
        ax.plot([xm, xm, xi + w / 2, xi + w / 2], [yb - 0.30, 2.05, 2.05, h + 0.04], color=S.ps.INK2, lw=0.7, zorder=2)
        icon(fig, ax, xi, 0.0, w, draw)
        ax.text(xi, -0.10, head, ha="left", va="top", fontsize=7.6, fontweight="bold", color=INK)
        ax.text(xi, -0.36, sub, ha="left", va="top", fontsize=6.2, color=S.ps.INK2, linespacing=1.1)
    icon(fig, ax, xs[3], 0.0, w, p_spectrum)
    xc = xs[3] + w / 2                                     # orthogonal connector, same style as the leaders
    ax.plot([xend + 0.08, xc, xc], [y, y, h + 0.10], color=S.ps.INK2, lw=0.7, zorder=2)
    ax.plot([xc], [h + 0.07], "v", ms=3.6, color=S.ps.INK2, mec="none", zorder=3)
    ax.text(xs[3], -0.10, "Spectrum", ha="left", va="top", fontsize=7.6, fontweight="bold", color=INK)
    ax.text(xs[3], -0.36, "PSD-Prony extension of $C(\\mathbf{k},t)$;\n" + r"$S(\mathbf{k},\omega)$ and its lowest line", ha="left", va="top", fontsize=6.2, color=S.ps.INK2, linespacing=1.1)
    save(fig, "fig_schematic_C")

# ------------------------------------------------------------------------------------------------ D: real-space picture
def lattice(a, L=7):
    xs = np.arange(L); X, Y = np.meshgrid(xs, xs); return X.ravel(), Y.ravel()

def p_lightcone(a, x0):
    L = 7; c = 3; X, Y = lattice(a, L); s = HP / (L + 0.6)
    tf = lambda x, y: (x0 + 0.5 - (L - 1) * s / 2 + x * s, 0.06 + y * s + s * 0.3)
    cx, cy = tf(c, c); R = 2.6 * s
    a.add_patch(Polygon([(cx - R, cy), (cx, cy + R), (cx + R, cy), (cx, cy - R)], closed=True, fc=V, ec=V, alpha=0.10, lw=0, zorder=1))
    a.add_patch(Polygon([(cx - R, cy), (cx, cy + R), (cx + R, cy), (cx, cy - R)], closed=True, fc="none", ec=V, lw=0.8, ls=(0, (2, 1.5)), zorder=2))
    string = {(3, 3): "Z", (4, 3): "X", (3, 4): "Y", (2, 3): "X", (4, 4): "Z", (3, 2): "Y", (5, 3): "Z"}
    for x, y in zip(X, Y):
        px, py = tf(x, y)
        if (x, y) in string:
            a.add_patch(Circle((px, py), s * 0.36, fc=V, ec="none", zorder=3))
            a.text(px, py - 0.002, string[(x, y)], ha="center", va="center", fontsize=4.6, color="white", fontweight="bold", zorder=4)
        else:
            a.add_patch(Circle((px, py), s * 0.10, fc=GREY, ec="none", zorder=2))

def p_flipset(a, x0):
    L = 7; X, Y = lattice(a, L); s = HP / (L + 0.6); rng = np.random.default_rng(3)
    tf = lambda x, y: (x0 + 0.5 - (L - 1) * s / 2 + x * s, 0.06 + y * s + s * 0.3)
    flips = {(4, 3), (3, 4), (2, 3), (3, 2)}
    for x, y in zip(X, Y):
        px, py = tf(x, y); sp = 1 if (x + y) % 2 == 0 else -1
        if rng.random() < 0.18: sp = -sp
        if (x, y) in flips: a.add_patch(Circle((px, py), s * 0.42, fc=V, ec="none", alpha=0.22, zorder=1))
        S.spin(a, px, py, sp, V if (x, y) in flips else S.INK, L=s * 0.30, lw=0.8, ms=2.0)

def variant_D():
    fig, ax = canvas(7.0, 2.55, (0, 10.6), (-0.8, 2.75))
    w = 3.0; h = w * HP
    xs = [0.2, 3.65, 7.1]
    icon(fig, ax, xs[0], 0.25, w, p_lightcone); icon(fig, ax, xs[1], 0.25, w, p_flipset)
    icon(fig, ax, xs[2], 0.25, w, p_spectrum)
    for x0 in xs[:2]: arrow(ax, (x0 + w + 0.08, 0.25 + h / 2), (x0 + w + 0.47, 0.25 + h / 2))
    def lab(x, k, head, sub):
        ax.add_patch(Circle((x + 0.1, -0.05), 0.11, fc=V, ec="none")); ax.text(x + 0.1, -0.052, str(k), ha="center", va="center", color="white", fontsize=6.6, fontweight="bold")
        ax.text(x + 0.28, -0.05, head, ha="left", va="center", fontsize=7.6, fontweight="bold", color=INK)
        ax.text(x + 0.28, -0.25, sub, ha="left", va="top", fontsize=6.2, color=S.ps.INK2, linespacing=1.1)
    lab(xs[0], 1, "Operator in real space", "Pauli strings of $W(t)$ inside the light cone;\ntruncated on coefficient and weight")
    lab(xs[1], 2, "Sampled NQS state", r"$\sigma\sim|\psi|^2$; a string flips the set $F$ and" + "\n" + r"contributes $\psi(\sigma\oplus F)/\psi(\sigma)$")
    lab(xs[2], 3, "Spectrum", "signal on $t\\leq t_{\\max}$, PSD extension,\n" + r"$S(\mathbf{k},\omega)$ and its lowest line")
    save(fig, "fig_schematic_D")

if __name__ == "__main__":
    for v in sys.argv[1:] or ["B", "C", "D"]:
        {"B": variant_B, "C": variant_C, "D": variant_D}[v](); print("wrote", v)
