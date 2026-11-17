#!/usr/bin/env python3
"""window_shift.py -- how much each extraction method's lowest line moves between the two fit windows,
t ≤ 0.25 (main) and t ≤ 0.30 (check), code time, no damping. Methods: PSD-Prony rank 1 and 2, symmetric matrix pencil,
windowed filter diagonalization (FDM). Shift Δ = ω(t ≤ 0.30) − ω(t ≤ 0.25); σ = half the 16–84 % task-bootstrap band,
combined in quadrature; z = Δ / σ.
    python3 window_shift.py   -> out/window_shift.csv (per momentum), out/window_shift_summary.csv,
                                 j1j2/fig_window_shift_j1j2.png, shastry_sutherland/fig_window_shift_ss.png
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb
PI = np.pi; METH = {"psd1": "PSD-Prony rank 1", "psd2": "PSD-Prony rank 2", "smp": "symmetric matrix pencil", "fdm": "filter diagonalization"}
COL = {"psd1": "#999999", "psd2": "#0072B2", "smp": "#009E73", "fdm": "#CC79A7"}
GROUPS = {"j1j2": ["j1j2_05_6", "j1j2_02_6", "j1j2_02_8", "j1j2_045_8", "j1j2_05_8"],
          "shastry_sutherland": ["ss_6_0.63", "ss_6_0.72", "ss_6_0.80", "ss_8_0.63", "ss_8_0.72", "ss_8_0.80"]}
rows = []
for grp, names in GROUPS.items():
    for name in names:
        f = os.path.join(H, "out", f"{name}_superres.csv")
        if not os.path.isfile(f): continue
        D = pd.read_csv(f); D = D[D.eta == 0]; D["tJ"] = D.tJ.astype(str)
        for m in METH:
            a = D[(D.method == m) & (D.tJ == "1.0")].drop_duplicates(["m", "n"]).set_index(["m", "n"]); b = D[(D.method == m) & (D.tJ == "1.2")].drop_duplicates(["m", "n"]).set_index(["m", "n"])
            for k in a.index.intersection(b.index):
                ra, rb = a.loc[k], b.loc[k]
                sa = (ra.hi - ra.lo) / 2; sb = (rb.hi - rb.lo) / 2; s = np.hypot(sa, sb)
                rows.append(dict(group=grp, system=name, method=m, m=k[0], n=k[1], x=ra.x, kx=ra.kx, ky=ra.ky,
                                 w025=ra.omega, w030=rb.omega, d=rb.omega - ra.omega, sig=s, z=(rb.omega - ra.omega) / s if s > 0 else np.nan))
R = pd.DataFrame(rows); R.to_csv(os.path.join(H, "out", "window_shift.csv"), index=False)
ok = R.dropna(subset=["d"])
S = ok.groupby(["system", "method"]).agg(n=("d", "size"), median_abs_shift=("d", lambda v: np.median(np.abs(v))),
                                         median_shift=("d", "median"), max_abs_shift=("d", lambda v: np.max(np.abs(v))),
                                         frac_within_1sigma=("z", lambda v: np.mean(np.abs(v.dropna()) <= 1)),
                                         rms_z=("z", lambda v: np.sqrt(np.nanmean(v ** 2)))).round(3)
S.to_csv(os.path.join(H, "out", "window_shift_summary.csv"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
for grp, names in GROUPS.items():
    names = [n for n in names if n in set(R.system)]; nc = 3; nr = int(np.ceil(len(names) / nc))
    fig, ax = plt.subplots(nr, nc, figsize=(4.4 * nc, 3.3 * nr), squeeze=False)
    for a, name in zip(ax.flat, names):
        c = pb.SYS[name]; _, _, ticks = pb.path_points(c["L"], c["nodes"])
        for j, m in enumerate(METH):
            q = R[(R.system == name) & (R.method == m)].sort_values("x")
            a.errorbar(q.x + (j - 1.5) * 0.03, q.d, yerr=q.sig, fmt="o-", ms=3.5, lw=1.4 if m == "psd2" else 1.0, capsize=1.5,
                       color=COL[m], label=METH[m])
        a.axhline(0, color="#444", lw=0.7); a.set_ylim(-1.0, 1.0); a.grid(alpha=0.25)
        a.set_xticks(ticks); a.set_xticklabels(c["labels"], fontsize=7.5)
        a.set_title(c["title"].split(",")[0] + ", " + c["title"].split(",")[1], fontsize=8.5, loc="left")
        a.set_ylabel("ω(t ≤ 0.30) − ω(t ≤ 0.25)  [J]")
    for a in list(ax.flat)[len(names):]: a.axis("off")
    h, l = ax.flat[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.96))
    fig.suptitle(("J1–J2" if grp == "j1j2" else "Shastry–Sutherland") + ": change of the lowest line from the t ≤ 0.25 to the t ≤ 0.30 window "
                 "(error bar: both bootstrap σ combined)", y=1.0, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.9)); od = os.path.join(H, grp); os.makedirs(od, exist_ok=True)
    fig.savefig(os.path.join(od, f"fig_window_shift_{grp if grp == 'j1j2' else 'ss'}.png"), dpi=150); plt.close(fig)
pd.set_option("display.width", 200); print(S.to_string())
