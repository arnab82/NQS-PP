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
                     "font.size": 6.5, "pdf.fonttype": 42, "ps.fonttype": 42})   # TrueType embedding for the journal

BLUE, PINK, YEL = "#2b9bf4", "#e377a4", "#e8b10c"
LAV, LAVD = "#e9e5fb", "#5b47b0"
UPC = "#c4b9f2"                         # cell shade for a spin up (spin down keeps LAV), so patterns read at small size
GREY, ZGREY = "#555555", "#d9d9d9"
GRP = [BLUE, PINK, YEL]

W, H = 200.0, 108.0
Y0 = 1.5                                   # lean version: no caption lines under the bottom row, so crop below
fig = plt.figure(figsize=(7.2, 7.2 * (H - Y0) / W))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(Y0, H); ax.set_aspect("equal"); ax.axis("off")


def arrow(x0, x1, y):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=7,
                                 lw=1.2, color=GREY))


def label(x, y, letter, text):
    ax.text(x, y, r"$\bf{(" + letter + r")}$ " + text, ha="left", va="center", fontsize=8.2)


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
ax.add_patch(FancyBboxPatch((1, 57), W - 2, 49, boxstyle="round,pad=0,rounding_size=1.5",
                            fc="white", ec="#cfc6ee", lw=0.8))      # white background (paper style), thin outline
ax.text(3, 102.5, "state $\\psi_\\theta(\\sigma)$, trained once", fontsize=8.2, color=LAVD, weight="bold", va="center")

# (a) configuration
label(9.2, 96.6, "a", "configurations")
# cards behind sigma: the other configurations, which go through the same network one by one
for k, d in enumerate([3.0, 1.5]):
    ax.add_patch(FancyBboxPatch((9.2 + d, 62.9 + d), 24.0, 24.0, boxstyle="round,pad=0,rounding_size=0.8",
                                fc="#ebe8f8" if k == 0 else "#f1effa", ec="#c9c1ec", lw=0.6, zorder=1))
ax.add_patch(FancyBboxPatch((9.2, 62.9), 24.0, 24.0, boxstyle="round,pad=0,rounding_size=0.8",
                            fc="white", ec=LAVD, lw=0.9, zorder=1))
spin_grid(10, 63.7, sigma, 5.6, 7.5)
arrow(38, 51.5, 76.4)

# (b) neural network: spins of sigma in, one complex number psi(sigma) out
label(53.8, 96.6, "b", "network: $\\sigma\\rightarrow\\psi_\\theta(\\sigma)$")
# laid out left to right: input column (the 16 spins of sigma) -> hidden layer -> one output node
flat = sigma.flatten()                                   # the 16 spins of (a), row by row, top to bottom
ix, iy = 56.0, np.linspace(87.6, 65.2, 16)               # top-row centre line y = 76.4 (= amplitude table centre)               # input column
hx, hy = 76.0, np.linspace(87.5, 65.3, 24)               # hidden column: more units than spins (our states: alpha = M/N = 4-16)
ox, oy = 96.0, 76.4                                     # output
ax.add_patch(FancyBboxPatch((ix - 2.2, 64.0), 4.4, 24.8, boxstyle="round,pad=0,rounding_size=0.8",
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
ax.text(ox, oy + 3.2, r"$\psi_\theta(\sigma)$", ha="center", va="bottom", fontsize=7.6, color=LAVD)
ax.text(ix - 1.0, 62.0, "16 spins of $\\sigma$", ha="center", va="top", fontsize=7.0, color=GREY)
ax.text(hx + 4.0, 62.0, "$\\alpha N$ hidden units", ha="center", va="top", fontsize=7.0, color=GREY)
ax.text(66.0, 90.4, "weights $\\theta$", ha="center", va="bottom", fontsize=7.0, color=GREY)
ax.add_patch(FancyArrowPatch((ox + 2.8, oy), (127.0, 83.8), arrowstyle="-|>", mutation_scale=7, lw=1.1, color=LAVD))

# (c) amplitude: a complex number for every configuration; |psi|^2 drives the sampling in the bottom row
neel = np.array([[(-1) ** (i + j) for j in range(4)] for i in range(4)])
domain = np.array([[1] * 4, [1] * 4, [-1] * 4, [-1] * 4])
confs = [sigma, neel, domain]                      # all S^z = 0: sigma of (a) (highlighted), Neel, two domains
prob = [0.55, 0.82, 0.12]                         # |psi|^2 (illustrative)
phase = [0.35 + np.pi, 0.35, 0.55]                 # arg psi: Marshall sign (-1)^(up spins on A) is -, +, + for sigma, Neel, domains
label(127.6, 96.6, "c", "amplitudes")
ax.text(133.5, 90.6, "configuration", ha="center", fontsize=7.0, color=GREY)
ax.add_patch(FancyBboxPatch((127.6, 80.0), 63.4, 7.6, boxstyle="round,pad=0,rounding_size=0.8",
                            fc="none", ec=LAVD, lw=0.9))                   # the row of sigma from (a)
ax.text(156.0, 90.6, "$|\\psi(\\sigma)|^2$", ha="center", fontsize=7.2, color=GREY)
ax.text(186.0, 90.6, "phase", ha="center", fontsize=7.0, color=GREY)
for r, (cf, p, ph) in enumerate(zip(confs, prob, phase)):
    yb = 80.8 - r * 7.4
    spin_grid(129.0, yb, cf, 1.5, 3.2)
    ax.text(136.2, yb + 3.0, ["$\\sigma$", "$\\sigma'$", "$\\sigma''$"][r], ha="left", va="center", fontsize=7.4,
            color=LAVD if r == 0 else GREY)   # each row named next to its own grid
    yc = yb + 3.0
    ax.add_patch(Rectangle((140.0, yc - 1.4), 32.0, 2.8, fc="#ebe8f8", ec="none"))
    ax.add_patch(Rectangle((140.0, yc - 1.4), 32.0 * p, 2.8, fc=LAVD, ec="none"))
    ax.add_patch(Circle((186.0, yc), 2.8, fc="white", ec="#bbbbbb", lw=0.6))
    ax.add_patch(FancyArrowPatch((186.0, yc), (186.0 + 2.5 * np.cos(ph), yc + 2.5 * np.sin(ph)),
                                 arrowstyle="-|>", mutation_scale=5, lw=1.0, color=LAVD, shrinkA=0, shrinkB=0))

# ---------------------------------------------------------------- bottom row: the contraction
ax.add_patch(FancyBboxPatch((1, 3.5), W - 2, 52, boxstyle="round,pad=0,rounding_size=1.5",
                            fc="white", ec="#bcdcbc", lw=0.8))
ax.text(3, 52.5, "contraction, fresh $\\sigma\\sim|\\psi|^2$ at every time step", fontsize=8.2, color="#2e7d32", weight="bold",
        va="center")

# common layout: every block is S x S, centred on the arrow line YC; equal gaps, arrows centred in the gaps
YC, S = 20.0, 24.0
Y0B = YC - S / 2
YU = YC + 2.5                                      # (d), (e), (g) sit a little higher: the stacked frames of (f) rise to the upper right
Y0U = YU - S / 2
YA = YC + 2.2                                      # arrows at the visual centre of the stack
XC, XD, XE, XF = 8.0, 45.7, 125.4, 167.9           # left edges of (c), (d), (e), (f)

# (c) operator spreading
label(XC, 46, "d", "$W_c(t)$")
n = 7; c = S / n
x0, y0 = XC, Y0U
for i in range(n):
    for j in range(n):
        d = abs(i - 3) + abs(j - 3)
        a = np.exp(-d / 1.8)
        ax.add_patch(Rectangle((x0 + j * c + 0.12, y0 + i * c + 0.12), c - 0.24, c - 0.24,
                               fc=(0.36, 0.28, 0.69, 0.10 + 0.85 * a), ec="none"))
ax.add_patch(Rectangle((x0 + 3 * c + 0.12, y0 + 3 * c + 0.12), c - 0.24, c - 0.24, fc="none",
                       ec="#222222", lw=1.0))
ax.text(x0 + 3.5 * c, y0 + 3.5 * c, "$c$", ha="center", va="center", fontsize=7.0, color="white")
arrow(35.85, 41.85, YA)

# (d) Pauli strings -> flip groups
label(XD, 46, "e", "Pauli strings $\\rightarrow$ flip groups")
F = [(1, 4), (2, 3), (0, 5)]                       # flip sets on an 8-site strip; X/Y exactly on the flip set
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
sx0 = XD
sy_top = YU + (6 * 3.5 + c) / 2 - c                # 7 rows centred on YC
rows_y = []
for r, (g, st) in enumerate(strings):
    y = sy_top - r * 3.5
    rows_y.append(y + c / 2)
    for q in range(8):
        letter = st.get(q, "")
        if letter in ("X", "Y"):
            fc, tc = GRP[g], "white"
        elif letter == "Z":
            fc, tc = ZGREY, "#333333"
        else:
            fc, tc = "white", "#333333"
        ax.add_patch(Rectangle((sx0 + q * c + 0.1, y + 0.1), c - 0.2, c - 0.2, fc=fc, ec="#bbbbbb", lw=0.3))
        if letter:
            ax.text(sx0 + q * c + c / 2, y + c / 2, letter, ha="center", va="center", fontsize=5.2,
                    color=tc, weight="bold")
ax.text(sx0 + 4 * c, sy_top - 6 * 3.5 - 2.6, "$\\vdots$", ha="center", va="bottom", fontsize=6.5, color=GREY)

gx0, c2 = 91.7, 2.35
gy = [YU + 10 - c2 / 2, YU - c2 / 2, YU - 10 - c2 / 2]
for g in range(3):
    ax.add_patch(FancyBboxPatch((gx0 - 1.2, gy[g] - 1.3), 8 * c2 + 2.4, c2 + 2.6,
                                boxstyle="round,pad=0,rounding_size=1.2", fc="white", ec=GRP[g], lw=1.0))
    for q in range(8):
        ax.add_patch(Rectangle((gx0 + q * c2 + 0.12, gy[g] + 0.12), c2 - 0.24, c2 - 0.24,
                               fc=GRP[g] if q in F[g] else "white", ec="#bbbbbb", lw=0.3))
    ax.text(gx0 - 3.2, gy[g] + c2 / 2, f"$F_{g + 1}$", ha="right", va="center", fontsize=7.2)
for r, (g, st) in enumerate(strings):
    xa, ya = sx0 + 8 * c + 0.3, rows_y[r]
    xb, yb = gx0 - 6.6, gy[g] + c2 / 2
    t = np.linspace(0, 1, 40)
    xs = (1 - t) ** 3 * xa + 3 * (1 - t) ** 2 * t * (xa + 5) + 3 * (1 - t) * t ** 2 * (xb - 5) + t ** 3 * xb
    ys = (1 - t) ** 3 * ya + 3 * (1 - t) ** 2 * t * ya + 3 * (1 - t) * t ** 2 * yb + t ** 3 * yb
    ax.plot(xs, ys, color=GRP[g], lw=0.6, alpha=0.9)
arrow(115.55, 121.55, YA)

# (e) one ratio per group: the network evaluated for every flip group in parallel (stacked frames, front = F_1)
label(XE, 46, "f", "ratio per group")
fx0, fy0, fw, fh, off = XE, Y0B, S, S, 2.2
ax.text(fx0 + fw / 2, 39.8, r"$r_F=\psi(\sigma\oplus F)/\psi(\sigma)$", ha="center", fontsize=7.4)
for k in (2, 1):                                   # back frames: F_3 (yellow), F_2 (pink)
    ax.add_patch(FancyBboxPatch((fx0 + k * off, fy0 + k * off), fw, fh, boxstyle="round,pad=0,rounding_size=1.2",
                                fc="white", ec=GRP[k], lw=1.1, zorder=1 + (2 - k)))
    ax.text(fx0 + k * off + fw - 1.0, fy0 + k * off + fh - 1.5, f"$F_{k + 1}$", ha="right", va="center",
            fontsize=6.5, color=GRP[k], zorder=3)
ax.add_patch(FancyBboxPatch((fx0, fy0), fw, fh, boxstyle="round,pad=0,rounding_size=1.2",
                            fc="white", ec=GRP[0], lw=1.3, zorder=4))
hx = np.linspace(fx0 + 2.0, fx0 + fw - 2.0, 12)       # more hidden units than the 8 spins
vx = np.linspace(fx0 + 2.4, fx0 + fw - 2.4, 8)
hy, vy = fy0 + fh - 5.2, fy0 + 3.9
for x in hx:
    for q, xv in enumerate(vx):
        ax.plot([x, xv], [hy, vy], color="#e0e0e0", lw=0.3, zorder=5)
for x in hx:
    for q in F[0]:
        ax.plot([x, vx[q]], [hy, vy], color=BLUE, lw=0.6, zorder=6)
for x in hx:
    ax.add_patch(Circle((x, hy), 0.75, fc="white", ec="#222222", lw=0.6, zorder=7))
row = [-1, 1, 1, -1, -1, 1, -1, 1]
for q, xv in enumerate(vx):
    flipped = q in F[0]
    ax.add_patch(Rectangle((xv - 1.2, vy - 1.6), 2.4, 3.2, fc=BLUE if flipped else (UPC if row[q] > 0 else LAV), ec="none", zorder=7))
    ax.text(xv, vy, "↑" if row[q] > 0 else "↓", ha="center", va="center", fontsize=6.0,
            color="white" if flipped else "#222222", zorder=8)
ax.text(fx0 + 1.3, fy0 + fh - 2.5, "$F_1$", ha="left", va="center", fontsize=6.5, color=GRP[0], zorder=8)
arrow(157.85, 163.85, YA)

# (f) correlator at every site j
label(XF, 46, "g", "correlator")
n = 8; c = S / n
x0, y0 = XF, Y0U
kx, ky = np.meshgrid(np.arange(n) - 3.5, np.arange(n) - 3.5)
val = np.exp(-(kx ** 2 + ky ** 2) / 6.0)
cm = plt.get_cmap("Greens")
for i in range(n):
    for j in range(n):
        ax.add_patch(Rectangle((x0 + j * c + 0.1, y0 + i * c + 0.1), c - 0.2, c - 0.2,
                               fc=cm(0.15 + 0.8 * val[i, j]), ec="none"))
ax.text(x0 + S / 2, 39.8, r"$C_{cj}(t)=\langle\,\Sigma_F\, g_F(\sigma)\, r_F\, s_j\rangle_\sigma$", ha="center", fontsize=7.4)
out = sys.argv[1]
fig.savefig(out + ".pdf")
fig.savefig(out + ".png", dpi=300)
fig.savefig(out + ".svg")
print("saved", out)