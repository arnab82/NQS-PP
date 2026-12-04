#!/usr/bin/env python3
"""fig_nqs_options.py -- six concept sketches for a main-text figure on the NQS state and the contraction (user 2026-11-30:
collaborator asked for an elaborate NQS figure; "architecture of NQS and elaborate process of contraction, give me 5-6 options").
Content follows the theory section of the paper: translation-tied complex RBM (filters f_l, alpha N hidden units, biases zero),
Marshall factor s0, C4v projection psi_chi = 1/|G| sum_g chi*(g) psi_RBM(g^-1 sigma), pair-product factor at J2/J1 = 0.5,
amplitude ratio from the hidden-field shift d_h = -2 sum_{q in F} W_hq sigma_q (O(alpha N |F|) vs O(alpha N^2)), flip groups,
one site per orbit of the stabilizer of the source c, Fourier sum over j -> C(k,t) at every k.
Colors as in fig_schematic_flipgroups (blue / pink / yellow flip groups, violet lattice, green C(k,t)).
Writes figures/nqs_options/opt_{A..F}.png/.pdf and a contact sheet nqs_options_sheet.png.
    python3 fig_nqs_options.py"""
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, FancyArrowPatch
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "..", "..", "figures", "nqs_options"); os.makedirs(OUT, exist_ok=True)
BLUE, PINK, YEL, VIO, VIO2, GRN, GREY, INK = "#2e9df4", "#e57ba3", "#e8b10e", "#9a8ae6", "#e9e5fb", "#2e8b3e", "#c9c9c9", "#222222"
plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})
rng = np.random.default_rng(4)
SP = np.where(rng.random((4, 4)) < 0.5, 1, -1); SP[1, 2] = 1; SP[2, 1] = -1

def canvas(w, h):
    fig = plt.figure(figsize=(w / 14.0, h / 14.0)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off"); ax.set_aspect("equal")
    return fig, ax

def lat(ax, x0, y0, sp=None, s=2.0, fc=lambda i, j: VIO2, hl=None, n=4, ec="white", arrows=True, acol=INK):
    for i in range(n):
        for j in range(n):
            X, Y = x0 + j * s, y0 + (n - 1 - i) * s
            c = (hl or {}).get((i, j), fc(i, j))
            ax.add_patch(Rectangle((X, Y), s * 0.9, s * 0.9, fc=c, ec=ec, lw=0.4))
            if sp is not None and arrows:
                d = 0.30 * s * sp[i][j]; cx, cy = X + 0.45 * s, Y + 0.45 * s
                ax.annotate("", xy=(cx, cy + d), xytext=(cx, cy - d), arrowprops=dict(arrowstyle="-|>", lw=0.6, color=acol, mutation_scale=4, shrinkA=0, shrinkB=0))

def arrow(ax, x0, y0, x1, y1, c="#555", lw=1.4, ms=9, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=ms, lw=lw, color=c, connectionstyle=f"arc3,rad={rad}"))

def box(ax, x, y, w, h, ec=BLUE, fc="white", lw=1.0, r=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))

def neuron(ax, x, y, r=0.9, fc="white", ec=INK, lw=0.8):
    ax.add_patch(Circle((x, y), r, fc=fc, ec=ec, lw=lw, zorder=3))

def title(ax, x, y, t, **k): ax.text(x, y, t, fontsize=k.pop("fs", 7.5), ha=k.pop("ha", "left"), va="bottom", **k)

def c4v(sp):
    a = np.array(sp)
    return [(r"$E$", a), (r"$C_4$", np.rot90(a, 1)), (r"$C_2$", np.rot90(a, 2)), (r"$C_4^3$", np.rot90(a, 3)),
            (r"$\sigma_x$", a[::-1]), (r"$\sigma_y$", a[:, ::-1]), (r"$\sigma_d$", a.T), (r"$\sigma_{d'}$", np.rot90(a, 2).T)]

def filt_stamp(ax, x0, y0, s, shift=(0, 0), cmap=plt.cm.PuBu, n=4):
    base = np.array([[0.2, 0.5, 0.2, 0.1], [0.5, 1.0, 0.6, 0.2], [0.2, 0.6, 0.3, 0.1], [0.1, 0.2, 0.1, 0.05]])
    f = np.roll(base, shift, axis=(0, 1))
    for i in range(n):
        for j in range(n): ax.add_patch(Rectangle((x0 + j * s, y0 + (n - 1 - i) * s), s * 0.92, s * 0.92, fc=cmap(0.15 + 0.8 * f[i, j]), ec="white", lw=0.3))

def ckt(ax, x0, y0, s=1.3, n=8):
    for i in range(n):
        for j in range(n):
            v = np.exp(-((i - 3.5) ** 2 + (j - 3.5) ** 2) / 7.0)
            ax.add_patch(Rectangle((x0 + j * s, y0 + i * s), s * 0.92, s * 0.92, fc=plt.cm.Greens(0.15 + 0.8 * v), ec="white", lw=0.3))

def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=220); fig.savefig(os.path.join(OUT, name + ".pdf")); plt.close(fig)

# ---------------------------------------------------------------- A: anatomy of the state (sigma -> C4v images -> RBM -> sum chi -> x s0 / PP)
def opt_A():
    fig, ax = canvas(150, 46)
    title(ax, 2, 41, r"$\bf (a)$ configuration $\sigma$"); lat(ax, 3, 18, SP, s=4.0)
    arrow(ax, 21, 26, 26, 26)
    title(ax, 27, 41, r"$\bf (b)$ point group: $g^{-1}\sigma$, $g\in C_{4v}$")
    for k, (lab, a) in enumerate(c4v(SP)):
        x, y = 28 + (k % 4) * 9.2, 25 if k < 4 else 12
        lat(ax, x, y, a, s=1.8); ax.text(x + 3.6, y + 7.6, lab, ha="center", fontsize=6.3)
    arrow(ax, 65, 26, 70, 26)
    title(ax, 71, 41, r"$\bf (c)$ translation-tied RBM, $\alpha N$ hidden units")
    xs = np.linspace(73, 113, 16)
    for x in xs: neuron(ax, x, 12, r=0.8)
    hx = np.linspace(75, 111, 8)
    cols = [BLUE] * 4 + [PINK] * 4
    for k, (x, c) in enumerate(zip(hx, cols)):
        for xv in xs: ax.plot([x, xv], [30, 12.8], color=c if k in (1, 6) else "#e3e3e3", lw=0.45 if k in (1, 6) else 0.3, zorder=1)
        neuron(ax, x, 30, r=1.1, ec=c, lw=1.0)
    ax.text(93, 8.2, r"visible spins $\sigma_q$ (all $N$ sites)", ha="center", fontsize=6.3)
    ax.text(83, 33.0, r"filter $f_1$", ha="center", fontsize=6.3, color=BLUE); ax.text(103, 33.0, r"filter $f_2$", ha="center", fontsize=6.3, color=PINK)
    filt_stamp(ax, 75, 35.5, 0.9); filt_stamp(ax, 80, 35.5, 0.9, (0, 1)); filt_stamp(ax, 85, 35.5, 0.9, (1, 1))
    ax.text(93.5, 36.5, r"$\mathcal{W}_{(\ell,T),q}=f_\ell(T^{-1}q)$", fontsize=6.3)
    ax.text(93, 19.5, r"$\theta_h=\sum_q\mathcal{W}_{hq}\sigma_q$", ha="center", fontsize=6.6, bbox=dict(fc="white", ec="none", pad=0.6))
    arrow(ax, 116, 26, 121, 26)
    title(ax, 122, 41, r"$\bf (d)$ projected state")
    ax.text(123, 31, r"$\psi(\sigma)=$", fontsize=8)
    ax.text(123, 25, r"$\frac{1}{|G|}\sum_g\chi^*(g)\,\psi_{\rm RBM}(g^{-1}\sigma)$", fontsize=7.4)
    ax.text(123, 19.5, r"$\psi_{\rm RBM}=s_0\prod_h\cosh\theta_h$", fontsize=7.0)
    ax.text(123, 13.5, r"$\times$ pair product ($J_2/J_1=0.5$)", fontsize=6.6, color="#7a3d8f")
    ax.text(123, 9.0, r"$s_0$: Marshall sign (else $s_0=1$)", fontsize=6.3, color="#555")
    save(fig, "opt_A")

# ---------------------------------------------------------------- B: one amplitude ratio from the stored hidden fields
def opt_B():
    fig, ax = canvas(150, 46)
    F = {(1, 2): BLUE, (2, 2): BLUE, (2, 1): BLUE}
    title(ax, 2, 41, r"$\bf (a)$ flip set $F$ of one group"); lat(ax, 3, 18, SP, s=4.0, hl=F)
    ax.text(11, 13.5, r"$\sigma\;\to\;\sigma\oplus F$", ha="center", fontsize=7)
    arrow(ax, 21, 26, 26, 26)
    title(ax, 27, 41, r"$\bf (b)$ only the columns $q\in F$ of $\mathcal{W}$ are read")
    Wm = rng.normal(size=(10, 16)); qF = [6, 9, 10]
    for h in range(10):
        for q in range(16):
            v = (Wm[h, q] + 2.5) / 5
            c = plt.cm.RdBu_r(np.clip(v, 0, 1)) if q in qF else (0.9, 0.9, 0.9, 1)
            ax.add_patch(Rectangle((28 + q * 2.0, 14 + (9 - h) * 2.3), 1.85, 2.15, fc=c, ec="white", lw=0.3))
    for q in qF: ax.add_patch(Rectangle((28 + q * 2.0 - 0.1, 13.9), 2.05, 23.1, fc="none", ec=BLUE, lw=0.9))
    ax.text(44, 10.5, r"spins $q$", ha="center", fontsize=6.3); ax.text(26.2, 25.5, r"hidden $h$", rotation=90, va="center", fontsize=6.3)
    arrow(ax, 62, 26, 67, 26)
    title(ax, 68, 41, r"$\bf (c)$ shift the stored fields")
    th = rng.normal(0.0, 0.8, 10); d = -0.35 * rng.normal(size=10)
    for h in range(10):
        y = 14 + (9 - h) * 2.3
        ax.add_patch(Rectangle((80, y + 0.3), th[h] * 6, 1.5, fc=GREY, ec="none"))
        ax.add_patch(Rectangle((80 + th[h] * 6, y + 0.3), d[h] * 6, 1.5, fc=BLUE, ec="none"))
    ax.plot([80, 80], [13.8, 37.5], color=INK, lw=0.6)
    ax.text(70, 33, r"$\theta_h$", fontsize=7, color="#777"); ax.text(70, 28.5, r"$+\,d_h$", fontsize=7, color=BLUE)
    ax.text(68.5, 9.0, r"$d_h=-2\sum_{q\in F}\mathcal{W}_{hq}\sigma_q$", fontsize=6.8)
    arrow(ax, 96, 26, 101, 26)
    title(ax, 102, 41, r"$\bf (d)$ ratio and cost")
    ax.text(102, 31, r"$\frac{\psi(\sigma\oplus F)}{\psi(\sigma)}=\frac{s_0(\sigma\oplus F)}{s_0(\sigma)}\prod_h\frac{\cosh(\theta_h+d_h)}{\cosh\theta_h}$", fontsize=6.8)
    ax.add_patch(Rectangle((104, 15), 4.4, 7.0 * 0.11, fc=BLUE)); ax.add_patch(Rectangle((112, 15), 4.4, 7.0, fc=GREY))
    ax.text(106.2, 13.0, r"$\alpha N|F|$", ha="center", fontsize=6.3, color=BLUE); ax.text(114.2, 13.0, r"$\alpha N^2$", ha="center", fontsize=6.3)
    ax.text(119, 19.5, "once per flip group\nand sample, not per\nPauli string;\n" + r"$\times|G|$ for the projection", fontsize=6.2, va="center")
    save(fig, "opt_B")

# ---------------------------------------------------------------- C: Monte Carlo contraction loop (samples x flip groups -> C_j(t) -> C(k,t))
def opt_C():
    fig, ax = canvas(150, 46)
    title(ax, 2, 41, r"$\bf (a)$ Markov chain $\sigma\sim|\psi|^2$")
    rs = [SP, np.where(rng.random((4, 4)) < 0.5, 1, -1), np.where(rng.random((4, 4)) < 0.5, 1, -1)]
    for k, s_ in enumerate(rs):
        lat(ax, 3 + k * 9.5, 22, s_, s=1.9)
        if k < 2: arrow(ax, 11 + k * 9.5, 25.8, 12.5 + k * 9.5, 25.8, lw=0.9, ms=6)
    ax.text(16, 17.5, "Metropolis: accept with\n" + r"$|\psi(\sigma\oplus F)/\psi(\sigma)|^2$", ha="center", fontsize=6.2)
    arrow(ax, 31.5, 26, 36.5, 26)
    title(ax, 37, 41, r"$\bf (b)$ per sample: one ratio per flip group")
    for k, (c, y) in enumerate(zip([BLUE, PINK, YEL], [33, 25, 17])):
        box(ax, 38, y - 2.2, 17, 4.4, ec=c); [ax.add_patch(Rectangle((39 + m * 1.9, y - 1.1), 1.6, 2.2, fc=c if m in [(1, 4), (2, 3), (0, 5)][k] else "white", ec="#ccc", lw=0.3)) for m in range(8)]
        ax.text(36.5, y, rf"$F_{k+1}$", ha="right", va="center", fontsize=6.8)
        arrow(ax, 55.5, y, 60, y, c=c, lw=0.9, ms=6)
        neuron(ax, 62, y, r=1.6, ec=c, lw=1.0); ax.text(62, y, r"$r$", ha="center", va="center", fontsize=6.4, zorder=4)
        ax.text(64.5, y, rf"$\times\,g_{{F_{k+1}}}(\sigma,t)$", va="center", fontsize=6.3)
    ax.text(48, 10.0, r"$r=\psi(\sigma\oplus F)/\psi(\sigma)$; $g_F$: summed Pauli coefficients and signs", ha="center", fontsize=6.0)
    arrow(ax, 78, 26, 83, 26)
    title(ax, 84, 41, r"$\bf (c)$ every site $j$, every time $t$")
    for k in range(4):
        lat(ax, 86 + k * 1.6, 16 + k * 1.6, None, s=2.0, fc=lambda i, j, k=k: plt.cm.Purples(0.2 + 0.6 * np.exp(-((i - 1.5) ** 2 + (j - 1.5) ** 2) / (1.2 + k))), arrows=False)
    ax.text(97, 13.0, r"$C_{cj}(t)=\langle\sum_F g_F\,r_F\rangle_\sigma$", ha="center", fontsize=6.6)
    ax.text(101.5, 34.5, r"$t$", fontsize=7); arrow(ax, 99, 30.5, 101.5, 33.5, lw=0.7, ms=5)
    arrow(ax, 110, 26, 115, 26)
    title(ax, 116, 41, r"$\bf (d)$ average, Fourier sum")
    ckt(ax, 118, 16, s=1.5); ax.text(124, 13.0, r"$C(\mathbf{k},t)$, all $\mathbf{k}$", ha="center", fontsize=6.6)
    ax.text(131.5, 30, "tasks\n" + r"$\to$ bootstrap" + "\n" + r"$\to$ PSD-Prony" + "\n" + r"$\to S(\mathbf{k},\omega)$", fontsize=6.2, va="center")
    save(fig, "opt_C")

# ---------------------------------------------------------------- D: symmetry -> fewer evaluations -> all momenta
def opt_D():
    fig, ax = canvas(150, 46)
    title(ax, 2, 41, r"$\bf (a)$ projection onto irrep $\chi$")
    chi = [1, -1, 1, -1, 1, 1, -1, -1]
    for k, ((lab, a), c) in enumerate(zip(c4v(SP), chi)):
        x, y = 3 + (k % 4) * 8.4, 24 if k < 4 else 11
        lat(ax, x, y, a, s=1.7); ax.text(x + 3.2, y + 7.2, ("+" if c > 0 else "−") + " " + lab, ha="center", fontsize=6.1, color=BLUE if c > 0 else PINK)
    ax.text(17, 6.2, r"$\psi_\chi=\frac{1}{8}\sum_g\chi^*(g)\,\psi_{\rm RBM}(g^{-1}\sigma)$", ha="center", fontsize=6.8)
    arrow(ax, 37, 26, 42, 26)
    title(ax, 43, 41, r"$\bf (b)$ translations permute hidden units")
    lat(ax, 44, 20, SP, s=2.2); lat(ax, 58, 20, np.roll(SP, 1, axis=1), s=2.2)
    arrow(ax, 53.5, 24, 57.5, 24, lw=0.9, ms=6); ax.text(55.5, 25.5, r"$T$", ha="center", fontsize=7)
    for k in range(4):
        neuron(ax, 46 + k * 2.6, 14, r=1.0, ec=BLUE); neuron(ax, 60 + k * 2.6, 14, r=1.0, ec=BLUE)
        ax.text(46 + k * 2.6, 14, str(k + 1), ha="center", va="center", fontsize=5, zorder=4); ax.text(60 + k * 2.6, 14, str((k + 1) % 4 + 1), ha="center", va="center", fontsize=5, zorder=4)
    ax.text(57, 8.5, r"$\psi(T\sigma)=\psi(\sigma)$ for any parameters", ha="center", fontsize=6.5)
    arrow(ax, 76, 26, 81, 26)
    title(ax, 82, 41, r"$\bf (c)$ one site per orbit around $c$")
    n6 = 6; orb = {}
    for i in range(n6):
        for j in range(n6):
            dx, dy = (j - 2) % n6, (i - 2) % n6; dx, dy = min(dx, n6 - dx), min(dy, n6 - dy); orb[(i, j)] = tuple(sorted((dx, dy)))
    keys = sorted(set(orb.values())); cm = plt.cm.tab10
    rep = {}
    for (i, j), o in sorted(orb.items()): rep.setdefault(o, (i, j))
    for i in range(n6):
        for j in range(n6):
            o = orb[(i, j)]; c = cm(keys.index(o) % 10); is_rep = rep[o] == (i, j)
            ax.add_patch(Rectangle((84 + j * 3.6, 12 + (n6 - 1 - i) * 3.6), 3.3, 3.3, fc=c if is_rep else (*c[:3], 0.25), ec="white", lw=0.4))
    ax.add_patch(Rectangle((84 + 2 * 3.6, 12 + 3 * 3.6), 3.3, 3.3, fc="none", ec=INK, lw=1.3)); ax.text(84 + 2 * 3.6 + 1.65, 12 + 3 * 3.6 + 1.65, "c", ha="center", va="center", fontsize=6.5)
    ax.text(94.8, 8.0, f"{len(keys)} of 36 sites evaluated", ha="center", fontsize=6.5)
    arrow(ax, 108, 26, 113, 26)
    title(ax, 114, 41, r"$\bf (d)$ all momenta from one source")
    ckt(ax, 116, 16, s=1.5)
    ax.text(122, 12.5, r"$C(\mathbf{k},t)=\sum_j e^{-i\mathbf{k}\cdot(\mathbf{r}_j-\mathbf{r}_c)}C_{cj}(t)$", ha="center", fontsize=6.3)
    ax.text(130, 25, "every lattice\nmomentum,\nno source\naverage", fontsize=6.2, va="center")
    save(fig, "opt_D")

# ---------------------------------------------------------------- E: sign structure: Marshall prior vs pair product
def opt_E():
    fig, ax = canvas(150, 46)
    title(ax, 2, 41, r"$\bf (a)$ Marshall sign $s_0$")
    lat(ax, 3, 16, SP, s=4.0, fc=lambda i, j: "#d9e9fb" if (i + j) % 2 == 0 else "#fbe0ea")
    ax.text(11, 11.5, r"$s_0=(-1)^{N_\uparrow^{A}}$, sublattices A/B", ha="center", fontsize=6.4)
    arrow(ax, 21, 26, 26, 26)
    title(ax, 27, 41, r"$\bf (b)$ $J_2/J_1=0.2,\,0.3$: $s_0\times$ RBM phase")
    lat(ax, 28, 16, SP, s=4.0, fc=lambda i, j: "#d9e9fb" if (i + j) % 2 == 0 else "#fbe0ea")
    for k in range(5):
        a_ = 2 * np.pi * k / 5; ax.annotate("", xy=(52 + 3.2 * np.cos(a_), 26 + 3.2 * np.sin(a_)), xytext=(52, 26), arrowprops=dict(arrowstyle="-|>", color=VIO, lw=0.8, mutation_scale=5))
    ax.add_patch(Circle((52, 26), 3.6, fc="none", ec=VIO, lw=0.6)); ax.text(52, 19.5, "complex RBM\nphases", ha="center", va="top", fontsize=6.2, color="#6b5bc4")
    arrow(ax, 59, 26, 64, 26)
    title(ax, 65, 41, r"$\bf (c)$ $J_2/J_1=0.5$: pair product")
    s = 4.0; x0, y0 = 66, 16
    lat(ax, x0, y0, SP, s=s)
    pairs = [((0, 0), (0, 1)), ((1, 0), (2, 0)), ((0, 2), (1, 3)), ((1, 1), (2, 2)), ((3, 0), (3, 1)), ((2, 3), (3, 3)), ((0, 3), (1, 2)), ((2, 1), (3, 2))]
    for (a, b) in pairs:
        p = lambda ij: (x0 + ij[1] * s + 0.45 * s, y0 + (3 - ij[0]) * s + 0.45 * s)
        (xa, ya), (xb, yb) = p(a), p(b); ax.plot([xa, xb], [ya, yb], color="#7a3d8f", lw=2.2, alpha=0.55, solid_capstyle="round", zorder=4)
    ax.text(74, 11.5, r"$\det[f(\mathbf{r}_i-\mathbf{r}_j)]$: RVB singlet pairs", ha="center", fontsize=6.3)
    arrow(ax, 84, 26, 89, 26)
    title(ax, 90, 41, r"$\bf (d)$ $d$-wave start for $f(\mathbf{r})$")
    for dx, dy, sgn in [(1, 0, 1), (-1, 0, 1), (0, 1, -1), (0, -1, -1)]:
        ax.plot([100, 100 + 6 * dx], [26, 26 + 6 * dy], color=BLUE if sgn > 0 else PINK, lw=2.2)
        ax.text(100 + 8 * dx, 26 + 8 * dy, "+" if sgn > 0 else "−", ha="center", va="center", fontsize=8, color=BLUE if sgn > 0 else PINK)
    neuron(ax, 100, 26, r=1.0, fc=INK)
    ax.text(100, 12.5, "optimized jointly\nwith the RBM", ha="center", fontsize=6.2)
    arrow(ax, 112, 26, 117, 26)
    title(ax, 118, 41, r"$\bf (e)$ ratio = product of two")
    ax.text(118, 29, r"$\frac{\psi(\sigma\oplus F)}{\psi(\sigma)}=\frac{\det(\cdot)'}{\det(\cdot)}\,\times\,\frac{\psi_\chi(\sigma\oplus F)}{\psi_\chi(\sigma)}$", fontsize=6.8)
    ax.text(118, 21, "determinant ratio from its\nstored inverse; RBM ratio\nfrom the hidden fields", fontsize=6.2, va="center")
    save(fig, "opt_E")

# ---------------------------------------------------------------- F: two-row integrated figure (state on top, contraction below)
def opt_F():
    fig, ax = canvas(150, 80)
    ax.add_patch(Rectangle((1, 41.5), 148, 37, fc="#f6f4fd", ec="none")); ax.add_patch(Rectangle((1, 2), 148, 37, fc="#f3f9f2", ec="none"))
    ax.text(3, 75.5, "the state (trained once)", fontsize=7.5, weight="bold", color="#5b4bb0"); ax.text(3, 36, "the contraction (every time step, from the same samples)", fontsize=7.5, weight="bold", color=GRN)
    lat(ax, 4, 48, SP, s=3.6); ax.text(11, 45, r"$\sigma$", ha="center")
    arrow(ax, 20, 56, 24, 56)
    for k, (lab, a) in enumerate(c4v(SP)[:4]): lat(ax, 25 + k * 7, 56, a, s=1.4)
    for k, (lab, a) in enumerate(c4v(SP)[4:]): lat(ax, 25 + k * 7, 47, a, s=1.4)
    ax.text(38, 44, r"$g^{-1}\sigma$, $g\in C_{4v}$", ha="center", fontsize=6.3)
    arrow(ax, 54, 56, 58, 56)
    xs = np.linspace(60, 92, 12)
    for x in xs: neuron(ax, x, 48, r=0.7)
    for k, x in enumerate(np.linspace(62, 90, 7)):
        c = BLUE if k < 4 else PINK
        for xv in xs: ax.plot([x, xv], [64, 48.7], color=c if k in (1, 5) else "#e3e3e3", lw=0.4, zorder=1)
        neuron(ax, x, 64, r=1.0, ec=c)
    ax.text(76, 67.5, r"$\alpha N$ hidden units, translated filters $f_\ell$", ha="center", fontsize=6.3)
    ax.text(76, 44.0, r"$\theta_h(\sigma)$ stored for the current sample", ha="center", fontsize=6.3)
    arrow(ax, 95, 56, 99, 56)
    ax.text(100, 62, r"$\psi=\frac{1}{|G|}\sum_g\chi^*(g)\,s_0\prod_h\cosh\theta_h(g^{-1}\sigma)$", fontsize=6.8)
    ax.text(100, 55, r"$[\times$ pair product at $J_2/J_1=0.5]$", fontsize=6.5, color="#7a3d8f")
    ax.text(100, 49, r"exact translation and $C_{4v}$ symmetry", fontsize=6.3, color="#555")
    # bottom row
    for k, c in enumerate([BLUE, PINK, YEL]):
        y = 29 - k * 7
        box(ax, 4, y - 2, 18, 4, ec=c); [ax.add_patch(Rectangle((5 + m * 2.0, y - 1), 1.7, 2, fc=c if m in [(1, 4), (2, 3), (0, 5)][k] else "white", ec="#ccc", lw=0.3)) for m in range(8)]
        ax.text(3, y, rf"$F_{k+1}$", ha="right", va="center", fontsize=6.5)
    ax.text(13, 8.5, r"flip groups of $W_c(t)$", ha="center", fontsize=6.3)
    arrow(ax, 24, 22, 28, 22)
    th = rng.normal(0.0, 0.8, 8); d = -0.35 * rng.normal(size=8)
    for h in range(8):
        y = 10 + h * 2.6
        ax.add_patch(Rectangle((36, y), th[h] * 5, 1.7, fc=GREY, ec="none")); ax.add_patch(Rectangle((36 + th[h] * 5, y), d[h] * 5, 1.7, fc=BLUE, ec="none"))
    ax.plot([36, 36], [9.5, 31.5], color=INK, lw=0.6)
    ax.text(36, 6.0, r"$\theta_h\to\theta_h+d_h$, only spins in $F$", ha="center", fontsize=6.3)
    arrow(ax, 47, 22, 51, 22)
    ax.text(52, 26, r"$r_F=\frac{\psi(\sigma\oplus F)}{\psi(\sigma)}$", fontsize=7); ax.text(52, 19.5, r"$O(\alpha N|F|)$ per group", fontsize=6.3, color=BLUE)
    arrow(ax, 72, 22, 76, 22)
    for k in range(4):
        lat(ax, 78 + k * 1.4, 12 + k * 1.4, None, s=2.2, fc=lambda i, j, k=k: plt.cm.Purples(0.2 + 0.6 * np.exp(-((i - 1.5) ** 2 + (j - 1.5) ** 2) / (1.2 + k))), arrows=False)
    ax.text(88, 8.5, r"$C_{cj}(t)=\langle\sum_F g_F r_F\rangle$", ha="center", fontsize=6.3)
    arrow(ax, 99, 22, 103, 22)
    ckt(ax, 105, 13, s=1.4); ax.text(110.5, 8.5, r"$C(\mathbf{k},t)$", ha="center", fontsize=6.5)
    arrow(ax, 118, 22, 122, 22)
    ax.text(123, 22, "PSD-Prony\n" + r"$\to S(\mathbf{k},\omega)$", fontsize=6.6, va="center")
    save(fig, "opt_F")

if __name__ == "__main__":
    for f in (opt_A, opt_B, opt_C, opt_D, opt_E, opt_F): f(); print("wrote", f.__name__)
    imgs = [plt.imread(os.path.join(OUT, f"opt_{c}.png")) for c in "ABCDEF"]
    fig, ax = plt.subplots(6, 1, figsize=(11, 22), gridspec_kw=dict(height_ratios=[46, 46, 46, 46, 46, 80], hspace=0.12))
    for a, im, c in zip(ax, imgs, "ABCDEF"): a.imshow(im); a.axis("off"); a.set_title(f"Option {c}", loc="left", fontsize=12, weight="bold")
    fig.savefig(os.path.join(OUT, "nqs_options_sheet.png"), dpi=110, bbox_inches="tight"); print("wrote sheet")
