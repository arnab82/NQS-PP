"""General version of the Fig. 1 schematic (user 2026-11-30): no symmetry-image panel, generic neural-network state
(symmetry projection and pair product only as optional notes), no PSD-Prony; the output is the real-time correlator C_cj(t).
Top row: the state. Bottom row: the contraction, starting from W_c(t).  python3 draft_general.py <outname>"""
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
UPC = "#c4b9f2"                         # cell shade for a spin up (spin down keeps LAV), so patterns read at small size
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
            fc = tint[i][j] if tint is not None and tint[i][j] else (UPC if spins[i, j] > 0 else LAV)
            ax.add_patch(Rectangle((x + 0.06 * c, y + 0.06 * c), 0.88 * c, 0.88 * c, fc=fc, ec="none"))
            ax.text(x + c / 2, y + c / 2, "↑" if spins[i, j] > 0 else "↓",
                    ha="center", va="center", fontsize=fs, color="#222222")


rng = np.random.default_rng(3)
sigma = np.array([[-1, 1, -1, 1], [1, -1, 1, 1], [-1, 1, -1, -1], [1, -1, 1, -1]])   # S^z = 0: 8 up, 8 down (Neel with one swapped pair)

# ---------------------------------------------------------------- top row: the state
ax.add_patch(FancyBboxPatch((1, 61), W - 2, 43, boxstyle="round,pad=0,rounding_size=1.5",
                            fc="#f5f3fd", ec="none"))
ax.text(3, 100, "state: a neural network that gives the amplitude $\\psi(\\sigma)$ of every spin "
        "configuration $\\sigma$ (trained once, then fixed)", fontsize=7.2, color=LAVD, weight="bold", va="center")

# (a) configuration
label(3, 93.5, "a", "configurations")
# cards behind sigma: the other configurations, which go through the same network one by one
for k, d in enumerate([3.0, 1.5]):
    ax.add_patch(FancyBboxPatch((9.2 + d, 62.7 + d), 24.0, 24.0, boxstyle="round,pad=0,rounding_size=0.8",
                                fc="#ebe8f8" if k == 0 else "#f1effa", ec="#c9c1ec", lw=0.6, zorder=1))
ax.add_patch(FancyBboxPatch((9.2, 62.7), 24.0, 24.0, boxstyle="round,pad=0,rounding_size=0.8",
                            fc="white", ec=LAVD, lw=0.9, zorder=1))
spin_grid(10, 63.5, sigma, 5.6, 7.5)
arrow(38, 51.5, 76.25)

# (b) neural network: spins of sigma in, one complex number psi(sigma) out
label(47, 93.5, "b", "network: $\\sigma\\rightarrow\\psi_\\theta(\\sigma)$")
# laid out left to right: input column (the 16 spins of sigma) -> hidden layer -> one output node
flat = sigma.flatten()                                   # the 16 spins of (a), row by row, top to bottom
ix, iy = 56.0, np.linspace(88.3, 64.8, 16)               # input column
hx, hy = 76.0, np.linspace(88.5, 65.5, 24)               # hidden column: more units than spins (our states: alpha = M/N = 4-16)
ox, oy = 96.0, 76.25                                     # output
ax.add_patch(FancyBboxPatch((ix - 2.2, 63.6), 4.4, 25.9, boxstyle="round,pad=0,rounding_size=0.8",
                            fc="none", ec=LAVD, lw=0.9, zorder=4))     # the input is the front card sigma of (a), framed alike
for y in hy:
    for yi in iy:
        ax.plot([ix + 2.2, hx], [yi, y], color="#e2ddf7", lw=0.15, zorder=1)
    ax.plot([hx, ox], [y, oy], color=LAVD, lw=0.4, zorder=1)
for q, yi in enumerate(iy):
    ax.add_patch(Rectangle((ix - 1.7, yi - 0.7), 3.4, 1.4, fc=UPC if flat[q] > 0 else LAV, ec="white", lw=0.5, zorder=2))
    ax.text(ix, yi, "↑" if flat[q] > 0 else "↓", ha="center", va="center", fontsize=3.6,
            color="#222222", zorder=3)
for y in hy:
    ax.add_patch(Circle((hx, y), 0.42, fc="white", ec=LAVD, lw=0.6, zorder=3))
ax.add_patch(Circle((ox, oy), 2.0, fc=LAVD, ec=LAVD, lw=0.9, zorder=3))
ax.text(ox, oy + 3.2, r"$\psi_\theta(\sigma)$", ha="center", va="bottom", fontsize=7.0, color=LAVD)
ax.text(ix, 63.2, "16 spins of $\\sigma$", ha="center", va="top", fontsize=5.4, color=GREY)
ax.text(hx + 2.0, 63.2, "$\\alpha N$ hidden units", ha="center", va="top", fontsize=5.4, color=GREY)
ax.text(66.0, 89.0, "weights $\\theta$", ha="center", va="bottom", fontsize=5.4, color=GREY)
ax.add_patch(FancyArrowPatch((ox + 2.8, oy), (127.0, 83.8), arrowstyle="-|>", mutation_scale=7, lw=1.1, color=LAVD))

# (c) amplitude: a complex number for every configuration; |psi|^2 drives the sampling in the bottom row
neel = np.array([[(-1) ** (i + j) for j in range(4)] for i in range(4)])
domain = np.array([[1] * 4, [1] * 4, [-1] * 4, [-1] * 4])
confs = [sigma, neel, domain]                      # all S^z = 0: sigma of (a) (highlighted), Neel, two domains
prob = [0.55, 0.82, 0.12]                         # |psi|^2 (illustrative)
phase = [0.35 + np.pi, 0.35, 0.55]                 # arg psi: Marshall sign (-1)^(up spins on A) is -, +, + for sigma, Neel, domains
ax.text(132.4, 89.0, "configuration", ha="center", fontsize=6.4, color=GREY)
ax.add_patch(FancyBboxPatch((127.6, 80.0), 63.4, 7.6, boxstyle="round,pad=0,rounding_size=0.8",
                            fc="none", ec=LAVD, lw=0.9))                   # the row of sigma from (a)
ax.text(156.0, 89.0, "$|\\psi(\\sigma)|^2$", ha="center", fontsize=6.4, color=GREY)
ax.text(186.0, 89.0, "phase", ha="center", fontsize=6.4, color=GREY)
for r, (cf, p, ph) in enumerate(zip(confs, prob, phase)):
    yb = 80.8 - r * 7.4
    spin_grid(129.0, yb, cf, 1.5, 3.2)
    ax.text(136.2, yb + 3.0, ["$\\sigma$", "$\\sigma'$", "$\\sigma''$"][r], ha="left", va="center", fontsize=6.4,
            color=LAVD if r == 0 else GREY)   # each row named next to its own grid
    yc = yb + 3.0
    ax.add_patch(Rectangle((140.0, yc - 1.4), 32.0, 2.8, fc="#ebe8f8", ec="none"))
    ax.add_patch(Rectangle((140.0, yc - 1.4), 32.0 * p, 2.8, fc=LAVD, ec="none"))
    ax.add_patch(Circle((186.0, yc), 2.8, fc="white", ec="#bbbbbb", lw=0.6))
    ax.add_patch(FancyArrowPatch((186.0, yc), (186.0 + 2.5 * np.cos(ph), yc + 2.5 * np.sin(ph)),
                                 arrowstyle="-|>", mutation_scale=5, lw=1.0, color=LAVD, shrinkA=0, shrinkB=0))
ax.text(160.0, 62.7, "same network for every $\\sigma$;  samples $\\sigma\\sim|\\psi|^2$", ha="center", fontsize=5.6)

# ---------------------------------------------------------------- bottom row: the contraction
ax.add_patch(FancyBboxPatch((1, 2), W - 2, 57, boxstyle="round,pad=0,rounding_size=1.5",
                            fc="#f2f7f1", ec="none"))
ax.text(3, 55.5, "contraction: the stored operator $W_c(t)$ against fresh samples "
        "$\\sigma\\sim|\\psi|^2$ at every time step", fontsize=7.2, color="#2e7d32", weight="bold",
        va="center")

CAP1, CAP2 = 8.9, 5.3                               # two caption baselines shared by (c)-(f)
# (e) operator spreading
label(3, 49, "c", "operator $W_c(t)$")
n, c = 7, 2.9
x0, y0 = 6, 16.85
for i in range(n):
    for j in range(n):
        d = abs(i - 3) + abs(j - 3)
        a = np.exp(-d / 1.6)
        ax.add_patch(Rectangle((x0 + j * c + 0.12, y0 + i * c + 0.12), c - 0.24, c - 0.24,
                               fc=(0.36, 0.28, 0.69, 0.08 + 0.75 * a), ec="none"))
ax.add_patch(Rectangle((x0 + 3 * c + 0.12, y0 + 3 * c + 0.12), c - 0.24, c - 0.24, fc="none",
                       ec="#222222", lw=1.0))
ax.text(x0 + 3.5 * c, y0 + 3.5 * c, "$c$", ha="center", va="center", fontsize=6.5, color="white")
ax.text(x0 + 3.5 * c, CAP1, r"$e^{iHt}\sigma_c e^{-iHt}$, from $c$", ha="center", fontsize=5.8)
ax.text(x0 + 3.5 * c, CAP2, "propagated once, stored", ha="center", fontsize=5.8, color=GREY)
arrow(27.5, 32.5, 27)

# (f) Pauli strings -> (g) flip groups
label(33, 49, "d", "Pauli strings $\\rightarrow$ flip groups")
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
sx0, sy_top = 34, 36.2
rows_y = []
for r, (g, s) in enumerate(strings):
    y = sy_top - r * 3.5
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
ax.text(sx0 + 4 * c, 12.0, "$\\vdots$", ha="center", va="bottom", fontsize=6.5, color=GREY)

gx0, c2 = 74, 2.35
gy = [35.8, 25.8, 15.8]                       # centres 37, 27, 17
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
ax.text(62, CAP1, "strings with $X$ or $Y$ on the same sites", ha="center", fontsize=5.8)
ax.text(62, CAP2, "form one flip group $F$", ha="center", fontsize=5.8)
arrow(95.5, 100.5, 27)

# (h) one ratio per group: the network evaluated for every flip group in parallel (stacked frames, front = F_1)
label(101, 49, "e", "one ratio per group")
ax.text(120, 44.0, r"$r_F=\psi(\sigma\oplus F)/\psi(\sigma)$", ha="center", fontsize=6.8)
fx0, fy0, fw, fh, off = 104.0, 16.0, 27.0, 22.0, 2.4
for k in (2, 1):                                   # back frames: F_3 (yellow), F_2 (pink)
    ax.add_patch(FancyBboxPatch((fx0 + k * off, fy0 + k * off), fw, fh, boxstyle="round,pad=0,rounding_size=1.2",
                                fc="white", ec=GRP[k], lw=1.1, zorder=1 + (2 - k)))
    ax.text(fx0 + k * off + fw - 1.2, fy0 + k * off + fh - 1.6, f"$F_{k + 1}$", ha="right", va="center",
            fontsize=5.6, color=GRP[k], zorder=3)
ax.add_patch(FancyBboxPatch((fx0, fy0), fw, fh, boxstyle="round,pad=0,rounding_size=1.2",
                            fc="white", ec=GRP[0], lw=1.3, zorder=4))
hx = np.linspace(fx0 + 2.2, fx0 + fw - 2.2, 12)       # more hidden units than the 8 spins
vx = np.linspace(fx0 + 2.6, fx0 + fw - 2.6, 8)
hy, vy = fy0 + fh - 5.0, fy0 + 4.2
for x in hx:
    for q, xv in enumerate(vx):
        ax.plot([x, xv], [hy, vy], color="#e0e0e0", lw=0.3, zorder=5)
for x in hx:
    for q in F[0]:
        ax.plot([x, vx[q]], [hy, vy], color=BLUE, lw=0.6, zorder=6)
for x in hx:
    ax.add_patch(Circle((x, hy), 0.8, fc="white", ec="#222222", lw=0.6, zorder=7))
row = [-1, 1, 1, -1, -1, 1, -1, 1]
for q, xv in enumerate(vx):
    flipped = q in F[0]
    ax.add_patch(Rectangle((xv - 1.3, vy - 1.7), 2.6, 3.4, fc=BLUE if flipped else (UPC if row[q] > 0 else LAV), ec="none", zorder=7))
    ax.text(xv, vy, "↑" if row[q] > 0 else "↓", ha="center", va="center", fontsize=5.6,
            color="white" if flipped else "#222222", zorder=8)
ax.text(fx0 + 1.4, fy0 + fh - 1.6, "$F_1$", ha="left", va="center", fontsize=5.6, color=GRP[0], zorder=8)
ax.text(119, CAP1, "one network evaluation per group,", ha="center", fontsize=5.8)
ax.text(119, CAP2, "all groups in parallel", ha="center", fontsize=5.6, color=GREY)
arrow(138.5, 143.5, 27)

# (i) all momenta
label(144, 49, "f", "correlator at every site")
n, c = 8, 2.3
x0, y0 = 160, 17.8
kx, ky = np.meshgrid(np.arange(n) - 3.5, np.arange(n) - 3.5)
val = np.exp(-(kx ** 2 + ky ** 2) / 6.0)
cm = plt.get_cmap("Greens")
for i in range(n):
    for j in range(n):
        ax.add_patch(Rectangle((x0 + j * c + 0.1, y0 + i * c + 0.1), c - 0.2, c - 0.2,
                               fc=cm(0.15 + 0.8 * val[i, j]), ec="none"))
ax.text(x0 + 4 * c, 42.6, r"$C_{cj}(t)=\langle\,\Sigma_F\, g_F(\sigma)\, r_F\, s_j\rangle_\sigma$", ha="center", fontsize=6.6)
ax.text(x0 + 4 * c, 38.6, "$s_j$: spin at $j$ ($z$), or one more flip at $j$ ($x$)", ha="center", fontsize=5.2, color=GREY)
ax.text(x0 + 4 * c, CAP1, "every site $j$ in one pass", ha="center", fontsize=5.8)
ax.text(x0 + 4 * c, CAP2, "translation invariance: $C(\\mathbf{k},t)$ by Fourier sum", ha="center", fontsize=5.4, color=GREY)
out = sys.argv[1]
fig.savefig(out + ".pdf")
fig.savefig(out + ".png", dpi=300)
print("saved", out)