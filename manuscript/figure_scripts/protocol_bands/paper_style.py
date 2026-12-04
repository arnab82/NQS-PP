"""paper_style.py -- one visual style for every PP-NQS paper figure.

Colour roles (categorical, fixed order, validated with the dataviz validator: all-pairs CVD ΔE ≥ 9.2, normal-vision ΔE ≥ 24
on white; aqua sits below 3:1 contrast, so every series also has its own marker and a legend entry):
    OURS  violet  #6250d6  PP-NQS (this work), circles
    REF   green   #008300  reference: exact, QMC, PP-QMC, Lanczos, literature QMC, exact dimer; diamonds/squares
    ALT   magenta #e87ba4  a third series (another size, another window, VMC), triangles
    LIT   grey   #52514e  infinite-lattice / series values, dashed or dotted lines
Current choice (user, 2026-11-16, second request): white background, heatmaps white → green (log), PP-NQS violet dots with a
white rim, references black open markers / black lines; line plots violet = PP-NQS, green = reference, magenta = third
series (magenta < 3:1 on white: own marker + legend). Correlation maps: PRGn (purple–white–green). The earlier magma style is
kept in paper_style_magma.py.
Text is always in ink colours, never in a series colour.
Frames: every panel is boxed (all four spines, ticks inward on all sides; user, 2026-11-17).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OURS, REF, ALT, LIT = "#6250d6", "#008300", "#e87ba4", "#52514e"      # violet / green / magenta (validated, all pairs)
import os as _os
if _os.environ.get("REFK") == "1": REF = "#0b0b0b"   # user 2026-12-02: references black (paper style); opt-in so older figures regenerate unchanged
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
MK = {"ours": "o", "ref": "D", "ref2": "s", "alt": "^"}
SEQ = LinearSegmentedColormap.from_list("paper_green", ["#ffffff", "#e5f5e0", "#a1d99b", "#41ab5d", "#006d2c", "#00441b"])
DIV = "PRGn"; ON_OURS, ON_REF = OURS, "#0b0b0b"; SURFACE = "#ffffff"; HEAT_BG = "#ffffff"

# one colour per Hamiltonian, for figures that compare models (user 2026-11-26; validated categorical palette, violet first,
# green stays reserved for references). J1-J2 couplings: shades of the J1-J2 orange.
MODEL = {"square": "#6250d6", "bilayer": "#1baf7a", "j1j2": "#eb6834", "ss": "#eda100", "tfim": "#e87ba4"}
MODEL_MK = {"square": "o", "bilayer": "s", "j1j2": "^", "ss": "v", "tfim": "p"}
J1J2_SHADE = {"0.2": "#f5a46e", "0.3": "#eb6834", "0.5": "#b5410f"}
WIDTH_1COL, WIDTH_2COL = 3.4, 7.0          # inches (two-column journal)

def apply():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.5, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 7.5,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": True, "axes.spines.right": True,
        "axes.linewidth": 0.8, "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
        "xtick.major.size": 3, "ytick.major.size": 3, "xtick.minor.size": 1.6, "ytick.minor.size": 1.6,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "lines.linewidth": 1.4, "lines.markersize": 5,
        "errorbar.capsize": 2, "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight", "pdf.fonttype": 42,
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE})

def panel(ax, letter):
    ax.text(-0.02, 1.02, f"({letter})", transform=ax.transAxes, fontweight="bold", fontsize=9.5, ha="right", va="bottom", color=INK)

def kpath(ax, ticks, labels, vlines=True):
    ax.set_xticks(ticks); ax.set_xticklabels(labels); ax.set_xlim(ticks[0], ticks[-1]); ax.grid(axis="x", visible=False)
    if vlines:
        for t in ticks[1:-1]: ax.axvline(t, color=GRID, lw=0.8, zorder=0)

FIGROOT = __import__("os").path.expanduser("~/arnab/workspace/NQS-PP-study/manuscript/figures")
FOLDER = {"fig_square_8x8": "Heisenberg", "fig_bilayer_8x8": "bilayer-heis", "fig_bilayer_8x8_sk": "bilayer-heis", "fig_j1j2_6x6": "J1J2", "fig_j1j2_8x8_J2_0.2": "J1J2",
          "fig_tfim": "TFIM", "fig_ss_8x8": "Shastry-Sutherland", "fig_ss_fss": "Shastry-Sutherland", "fig_extraction": "appendix",
          "fig_psd_vs_pencil": "appendix", "fig_psd_vs_pencil_v2": "appendix", "fig_psd_vs_pencil_v3": "appendix", "table_psd_vs_pencil_v3": "appendix", "fig_window_norm": "appendix", "fig_tdvp_vs_ppnqs": "appendix", "fig_tdvp_dt_4x4": "appendix", "fig_mps_vs_nqs": "appendix",
          "table_psd_vs_pencil": "appendix", "fig_square_heatmaps": "Heisenberg", "fig_bilayer_8x8_heatmaps": "bilayer-heis",
          "fig_training": "appendix", "fig_var_energy": "appendix", "table_var_energy": "appendix", "fig_square_fss": "Heisenberg",
          "fig_square_correlations": "Heisenberg", "fig_bilayer_correlations": "bilayer-heis", "fig_ss_correlations": "Shastry-Sutherland",
          "fig_j1j2_correlations": "J1J2", "fig_tfim_correlations": "TFIM", "fig_tfim_benchmark": "TFIM",
          "fig_tfim_truncation": "appendix", "fig_tfim_4x4": "appendix", "fig_tfim_realspace": "TFIM",
          "fig_tfim_window": "appendix", "fig_tfim_training": "appendix", "fig_square_fullbz": "Heisenberg",
          "fig_bilayer_fullbz": "bilayer-heis", "fig_j1j2_fullbz": "J1J2", "fig_ss_fullbz": "Shastry-Sutherland", "fig_tfim_fullbz": "TFIM", "fig_tfim_heatmaps": "TFIM", "fig_tfim_spectrum": "TFIM", "fig_cost_8x8": "appendix", "fig_cost_8x8_v2": "appendix", "fig_training_v3": "appendix", "fig_var_energy_v3": "appendix", "table_var_energy_v3": "appendix", "fig_correlations_main_v3": "main", "fig_fss_noss_v2": "main",
          "fig_correlations_all": "appendix", "fig_fullbz_all": "appendix", "fig_tfim_checks": "TFIM", "fig_tfim_gs": "TFIM",
          "fig_bilayer_sizes": "bilayer-heis", "fig_j1j2_sizes": "J1J2"}
def outpath(name):
    """figures/<system folder>/<name> (folders as in the Overleaf project: Heisenberg, bilayer-heis, J1J2, TFIM, Shastry-Sutherland, appendix)"""
    import os; d = os.path.join(FIGROOT, FOLDER.get(name, FOLDER.get(__import__("re").sub(r"_v\d+$", "", name), "other"))); os.makedirs(d, exist_ok=True); return os.path.join(d, name)
def save(fig, path_noext):
    import os; nm = os.path.basename(path_noext)
    # RENAME="old=new,old2=new2": new file names for regenerated figures (Overleaf files are never overwritten)
    ren = dict(x.split("=") for x in os.environ.get("RENAME", "").split(",") if "=" in x); nm = ren.get(nm, nm)
    p = outpath(nm)
    fig.savefig(p + ".pdf"); fig.savefig(p + ".png", dpi=200)
