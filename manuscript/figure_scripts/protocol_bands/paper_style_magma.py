"""paper_style.py -- one visual style for every PP-NQS paper figure.

Colour roles (categorical, fixed order, validated with the dataviz validator: all-pairs CVD ΔE ≥ 9.2, normal-vision ΔE ≥ 24
on white; aqua sits below 3:1 contrast, so every series also has its own marker and a legend entry):
    OURS  blue   #2a78d6  PP-NQS (this work), circles
    REF   orange #eb6834  reference on the same footing: exact, QMC, PP-QMC, Lanczos, literature QMC, exact dimer; diamonds/squares
    ALT   aqua   #1baf7a  a third series (another size, another window, VMC), triangles
    LIT   grey   #52514e  infinite-lattice / series values, dashed or dotted lines
Heatmaps (user's choice, 2026-11-16, after fig_tfim30_freq_momentum): magma, log scale; on a heatmap the PP-NQS lines are
cyan dots with a white rim (ON_OURS) and references are white open markers or white dashed lines (ON_REF), because orange
vanishes into magma. Correlation maps C(k,t): RdBu_r (diverging, white at 0). Figure background off-white #fcfcfb.
Text is always in ink colours, never in a series colour.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OURS, REF, ALT, LIT = "#2a78d6", "#eb6834", "#1baf7a", "#52514e"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
MK = {"ours": "o", "ref": "D", "ref2": "s", "alt": "^"}
SEQ = "magma"; DIV = "RdBu_r"; ON_OURS, ON_REF = "#4dd0e1", "#ffffff"; SURFACE = "#fcfcfb"
WIDTH_1COL, WIDTH_2COL = 3.4, 7.0          # inches (two-column journal)

def apply():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.5, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 7.5,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "lines.linewidth": 1.4, "lines.markersize": 5,
        "errorbar.capsize": 2, "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight", "pdf.fonttype": 42,
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE})

def panel(ax, letter):
    ax.text(-0.02, 1.02, f"({letter})", transform=ax.transAxes, fontweight="bold", fontsize=9.5, ha="right", va="bottom", color=INK)

def kpath(ax, ticks, labels, vlines=True):
    ax.set_xticks(ticks); ax.set_xticklabels(labels); ax.set_xlim(ticks[0], ticks[-1]); ax.grid(axis="x", visible=False)
    if vlines:
        for t in ticks[1:-1]: ax.axvline(t, color=GRID, lw=0.8, zorder=0)

def save(fig, path_noext):
    fig.savefig(path_noext + ".pdf"); fig.savefig(path_noext + ".png", dpi=200)
