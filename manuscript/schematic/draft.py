"""Fixed version of schematic option F for Fig. 1 of the PP-NQS paper.
Top row: the state. Bottom row: the contraction, starting from W_c(t)."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, FancyArrowPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans",
                     "font.size": 6.5})

BLUE, PINK, YEL = "#2b9bf4", "#e377a4", "#e8b10c"
LAV, LAVD = "#e9e5fb", "#5b47b0"
GREY, ZGREY = "#555555", "#d9d9d9"
GRP = [BLUE, PINK, YEL]

W, H = 200.0, 106.0
fig = plt.figure(figsize=(7.2, 7.2 * H / W))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")


def arrow(x0, x1, y):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=7,
                                 lw=1.2, color=GREY))


def label(x, y, letter, text):
    ax.text(x, y, r"$\bf{(" + letter + r")}$ " + text, ha="left", va="center", fontsize=6.8)


def spin_grid(x0, y0, spins, c, fs, tint=None):
    n = spins.shape[0]
    for i in range(n):
        for j in range(spins.shape[1]):
            x, y = x0 + j * c, y0 + (n - 1 - i) * c
            fc = tint[i][j] if tint is not None and tint[i][j] else LAV
            ax.add_patch(Rectangle((x + 0.06 * c, y + 0.06 * c), 0.88 * c, 0.88 * c, fc=fc, ec="none"))
            ax.text(x + c / 2, y + c / 2, "↑" if spins[i, j] > 0 else "↓",
                    ha="center", va="center", fontsize=fs, color="#222222")


rng = np.random.default_rng(3)
sigma = np.array([[-1, -1, -1, 1], [-1, 1, 1, 1], [-1, -1, -1, 1], [1, -1, -1, 1]])

# ---------------------------------------------------------------- top row: the state
ax.add_patch(FancyBboxPatch((1, 61), W - 2, 43, boxstyle="round,pad=0,rounding_size=1.5",
                            fc="#f5f3fd", ec="none"))
ax.text(3, 100, "the state: a neural network that gives the amplitude $\\psi(\\sigma)$ of every spin "
        "configuration $\\sigma$ (trained once)", fontsize=7.2, color=LAVD, weight="bold", va="center")

# (a) configuration
label(3, 93.5, "a", "configuration $\\sigma$")
spin_grid(6, 63.5, sigma, 5.6, 7.5)
arrow(31, 37, 75)

# (b) symmetry images
label(38, 93.5, "b", "8 symmetry images $g^{-1}\\sigma$, $g\\in C_{4v}$")
ops = [lambda s: s, lambda s: np.rot90(s, 1), lambda s: np.rot90(s, 2), lambda s: np.rot90(s, 3),
       lambda s: s[:, ::-1], lambda s: s[::-1, :], lambda s: s.T, lambda s: np.rot90(s, 2).T]
c = 2.55
for k, op in enumerate(ops):
    r, q = divmod(k, 4)
    spin_grid(40 + q * 11.6, 77.5 - r * 13.0, op(sigma), c, 3.6)
arrow(87, 93, 75)

# (c) RBM
label(94, 93.5, "c", "RBM with translated filters $f_\\ell$")
hx = np.linspace(100, 136, 8)
vx = np.linspace(96, 140, 14)
hy, vy = 84, 67
for i, x in enumerate(hx):
    for xv in vx:
        ax.plot([x, xv], [hy, vy], color="#dddddd", lw=0.35, zorder=1)
for i, col in [(1, BLUE), (5, PINK)]:
    for xv in vx:
        ax.plot([hx[i], xv], [hy, vy], color=col, lw=0.55, zorder=2)
for i, x in enumerate(hx):
    ax.add_patch(Circle((x, hy), 1.9, fc="white", ec=BLUE if i < 4 else PINK, lw=1.0, zorder=3))
for xv in vx:
    ax.add_patch(Circle((xv, vy), 1.3, fc="white", ec="#222222", lw=0.8, zorder=3))
ax.text(108, 88.3, "filter $f_1$", color=BLUE, ha="center", fontsize=6)
ax.text(129, 88.3, "filter $f_2$", color=PINK, ha="center", fontsize=6)
ax.text(118, 62.6, "spins $\\sigma_q$ (all $N$ sites); fields $\\theta_h(\\sigma)$ stored per sample",
        ha="center", fontsize=5.8)
ax.text(118, 79.5, "$\\alpha N$ hidden units", ha="center", fontsize=5.8, color=GREY,
        bbox=dict(fc="#f5f3fd", ec="none", pad=0.6))
arrow(143, 149, 75)

# (d) amplitude
label(150, 93.5, "d", "amplitude")
ax.text(151, 84, r"$\psi(\sigma)=\frac{1}{|G|}\sum_{g}\chi^*(g)\,\psi_{\rm RBM}(g^{-1}\sigma)$", fontsize=7.2)
ax.text(151, 76, r"$\psi_{\rm RBM}(\sigma)=s_0(\sigma)\prod_h\cosh\theta_h(\sigma)$", fontsize=7.2)
ax.text(151, 69, r"$\times$ pair product at $J_2/J_1=0.5$", fontsize=6.3, color="#7b3fa0")
ax.text(151, 64, "exact translation and $C_{4v}$ symmetry", fontsize=6.0, color=GREY)

# ---------------------------------------------------------------- bottom row: the contraction
ax.add_patch(FancyBboxPatch((1, 2), W - 2, 57, boxstyle="round,pad=0,rounding_size=1.5",
                            fc="#f2f7f1", ec="none"))
ax.text(3, 55.5, "the contraction: the stored operator $W_c(t)$ against fresh samples "
        "$\\sigma\\sim|\\psi|^2$ at every time step", fontsize=7.2, color="#2e7d32", weight="bold",
        va="center")

# (e) operator spreading
label(3, 49, "e", "operator $W_c(t)$")
n, c = 7, 2.9
x0, y0 = 6, 17
for i in range(n):
    for j in range(n):
        d = abs(i - 3) + abs(j - 3)
        a = np.exp(-d / 1.6)
        ax.add_patch(Rectangle((x0 + j * c + 0.12, y0 + i * c + 0.12), c - 0.24, c - 0.24,
                               fc=(0.36, 0.28, 0.69, 0.08 + 0.75 * a), ec="none"))
ax.add_patch(Rectangle((x0 + 3 * c + 0.12, y0 + 3 * c + 0.12), c - 0.24, c - 0.24, fc="none",
                       ec="#222222", lw=1.0))
ax.text(x0 + 3.5 * c, y0 + 3.5 * c, "$c$", ha="center", va="center", fontsize=6.5, color="white")
ax.text(x0 + 3.5 * c, 11.5, r"$e^{iHt}\sigma_c e^{-iHt}$, from $c$", ha="center", fontsize=5.8)
ax.text(x0 + 3.5 * c, 7.5, "propagated once, stored", ha="center", fontsize=5.8, color=GREY)
arrow(27.5, 32.5, 27)

# (f) Pauli strings -> (g) flip groups
label(33, 49, "f", "Pauli strings")
# group flip sets (8-site strip) and member strings; X/Y exactly on the flip set
F = [(1, 4), (2, 3), (0, 5)]
strings = [
    (0, {1: "X", 4: "X", 6: "Z"}),
    (1, {2: "X", 3: "Y"}),
    (2, {0: "X", 5: "Y", 3: "Z"}),
    (0, {1: "Y", 4: "X", 0: "Z"}),
    (1, {2: "Y", 3: "Y", 1: "Z", 6: "Z"}),
    (0, {1: "Y", 4: "Y", 3: "Z"}),
    (2, {0: "Y", 5: "X", 7: "Z"}),
]
c = 2.55
sx0, sy_top = 34, 41
rows_y = []
for r, (g, s) in enumerate(strings):
    y = sy_top - r * 3.75
    rows_y.append(y + c / 2)
    for q in range(8):
        letter = s.get(q, "")
        if letter in ("X", "Y"):
            fc, tc = GRP[g], "white"
        elif letter == "Z":
            fc, tc = ZGREY, "#333333"
        else:
            fc, tc = "white", "#333333"
        ax.add_patch(Rectangle((sx0 + q * c + 0.1, y + 0.1), c - 0.2, c - 0.2, fc=fc, ec="#bbbbbb", lw=0.3))
        if letter:
            ax.text(sx0 + q * c + c / 2, y + c / 2, letter, ha="center", va="center", fontsize=4.6,
                    color=tc, weight="bold")
ax.text(sx0 + 4 * c, 9.5, "$\\vdots$  ($2\\times10^8$ on $8\\times8$ at $t=0.4$)", ha="center", fontsize=5.6, color=GREY)

label(64.5, 49, "g", "flip groups")
gx0, c2 = 74, 2.35
gy = [36.5, 26.5, 16.5]
for g in range(3):
    ax.add_patch(FancyBboxPatch((gx0 - 1.2, gy[g] - 1.3), 8 * c2 + 2.4, c2 + 2.6,
                                boxstyle="round,pad=0,rounding_size=1.2", fc="white", ec=GRP[g], lw=1.0))
    for q in range(8):
        ax.add_patch(Rectangle((gx0 + q * c2 + 0.12, gy[g] + 0.12), c2 - 0.24, c2 - 0.24,
                               fc=GRP[g] if q in F[g] else "white", ec="#bbbbbb", lw=0.3))
    ax.text(gx0 - 3.2, gy[g] + c2 / 2, f"$F_{g + 1}$", ha="right", va="center", fontsize=6.5)
for r, (g, s) in enumerate(strings):
    xa, ya = sx0 + 8 * c + 0.3, rows_y[r]
    xb, yb = gx0 - 6.6, gy[g] + c2 / 2
    t = np.linspace(0, 1, 40)
    xs = (1 - t) ** 3 * xa + 3 * (1 - t) ** 2 * t * (xa + 4) + 3 * (1 - t) * t ** 2 * (xb - 4) + t ** 3 * xb
    ys = (1 - t) ** 3 * ya + 3 * (1 - t) ** 2 * t * ya + 3 * (1 - t) * t ** 2 * yb + t ** 3 * yb
    ax.plot(xs, ys, color=GRP[g], lw=0.6, alpha=0.9)
ax.text(gx0 + 4 * c2, 9.5, "same $X/Y$ sites", ha="center", fontsize=5.6, color=GREY)
arrow(95.5, 100.5, 27)

# (h) one ratio per group
label(101, 49, "h", "one ratio per group")
hx = np.linspace(106, 132, 6)
vx = np.linspace(103, 135, 8)
hy, vy = 39, 19
for x in hx:
    for q, xv in enumerate(vx):
        ax.plot([x, xv], [hy, vy], color="#e0e0e0", lw=0.35, zorder=1)
for x in hx:
    for q in F[0]:
        ax.plot([x, vx[q]], [hy, vy], color=BLUE, lw=0.7, zorder=2)
for x in hx:
    ax.add_patch(Circle((x, hy), 1.7, fc="white", ec="#222222", lw=0.8, zorder=3))
row = [-1, 1, 1, -1, -1, 1, -1, 1]
for q, xv in enumerate(vx):
    flipped = q in F[0]
    ax.add_patch(Rectangle((xv - 1.5, vy - 2.0), 3.0, 4.0, fc=BLUE if flipped else LAV, ec="none", zorder=3))
    ax.text(xv, vy, "↑" if row[q] > 0 else "↓", ha="center", va="center", fontsize=6.5,
            color="white" if flipped else "#222222", zorder=4)
ax.text(119, 44.0, r"$r_F=\psi(\sigma\oplus F)/\psi(\sigma)$", ha="center", fontsize=7)
ax.text(119, 13.0, "only spins in $F$ shift the stored $\\theta_h$", ha="center", fontsize=5.8)
ax.text(119, 9.0, "one ratio for all strings of $F$", ha="center", fontsize=5.8, color=GREY)
arrow(138.5, 143.5, 27)

# (i) all momenta
label(144, 49, "i", "all momenta from one source")
n, c = 8, 2.3
x0, y0 = 147, 17
kx, ky = np.meshgrid(np.arange(n) - 3.5, np.arange(n) - 3.5)
val = np.exp(-(kx ** 2 + ky ** 2) / 6.0)
cm = plt.get_cmap("Greens")
for i in range(n):
    for j in range(n):
        ax.add_patch(Rectangle((x0 + j * c + 0.1, y0 + i * c + 0.1), c - 0.2, c - 0.2,
                               fc=cm(0.15 + 0.8 * val[i, j]), ec="none"))
ax.text(x0 + 4 * c, 42.5, r"$C_{cj}(t)=\langle\sum_F g_F\, r_F\rangle_\sigma$", ha="center", fontsize=6.6)
ax.text(x0 + 4 * c, 12.0, r"$C(\mathbf{k},t)=\sum_j e^{i\mathbf{k}\cdot(\mathbf{r}_j-\mathbf{r}_c)}C_{cj}(t)$",
        ha="center", fontsize=6.0)
ax.text(x0 + 4 * c, 7.5, "every site $j$ in one pass", ha="center", fontsize=5.8, color=GREY)
arrow(168.5, 173.5, 27)
ax.text(175, 29, "PSD-Prony", fontsize=6.5, va="center")
ax.text(175, 24.5, r"$\rightarrow S(\mathbf{k},\omega)$", fontsize=6.5, va="center")

out = sys.argv[1]
fig.savefig(out + ".pdf")
fig.savefig(out + ".png", dpi=300)
print("saved", out)