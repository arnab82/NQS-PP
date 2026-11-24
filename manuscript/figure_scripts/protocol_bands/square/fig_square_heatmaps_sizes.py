#!/usr/bin/env python3
"""fig_square_heatmaps_sizes.py -- square Heisenberg S(k, ω) along Γ–X–M–Γ for 4x4, 6x6, 8x8 and 10x10 (PP-NQS, C_iso = (2xx + zz)/3,
rank-2 PSD-Prony, task bootstrap, lowest pole >= 20 % weight at w > 0.05 J), main-figure style (paper_figures_main).
  4x4  : C4v-projected complex RBM alpha 8, 1e-6 + w8, 8 tasks x 2000 samples, t <= 0.30 (the record ends at 0.30)
         benchmarks/mps_pp/cmp4_big (x-fast site order, geometry file); reference: our exact Lanczos lines (superres/exact4)
  6x6  : real RBM alpha 8, 1e-6 + w8, 24 tasks x 10k samples, t <= 0.35; heis6-stats/real_w8_ns10k (SNAKE site order:
         rows alternate direction; verified from the Marshall sign of C(r, 0) on all 36 sites)
  8x8  : C4v RBM alpha 8, 1e-6 + w8, 190k samples, t <= 0.35 (heisenberg_sizes/ppqmc8_t040/poles/nqs_T0.35); reference: PP-QMC, same W(t)
  10x10: C4v RBM alpha 8, 2e-6 + w8, 106k samples, t <= 0.35 (out/poles/sq10k_t0.35)
    python3 fig_square_heatmaps_sizes.py -> figures/Heisenberg/fig_square_heatmaps_sizes.{pdf,png}
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import paper_style as ps, protocol_bands as pb, paper_figures as pf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
PI = np.pi; NB = 200
D4 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/benchmarks/mps_pp/cmp4_big")
D6 = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261118/heis6-stats/real_w8_ns10k/6x6/results")
P8 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/manuscript/figure_scripts/heisenberg_sizes/ppqmc8_t040")

def coords(L, order, geo=None):
    if geo is not None:
        g = pd.read_csv(geo).set_index("site"); return {s: (g.loc[s, "x"], g.loc[s, "y"]) for s in g.index}
    out = {}
    for j in range(L * L):
        y, x = j // L, j % L
        out[j + 1] = ((x if y % 2 == 0 else L - 1 - x), y) if order == "snake" else (x, y)
    return out

def tasks(d, ch, L, tmax):
    ts = np.round(np.arange(0, tmax + 1e-9, 0.05), 4); A, n = [], []
    for f in sorted(glob.glob(os.path.join(d, f"nqs_corr_{ch}_*_t1_s*.csv"))):
        q = pd.read_csv(f); q["time"] = q.time.round(4); q = q[q.time <= tmax + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.time.max() < tmax - 1e-9: continue
        p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
        A.append(p.reindex(index=ts, columns=range(1, L * L + 1)).values); n.append(float(q.n_samples.iloc[-1]))
    return ts, np.array(A), np.array(n)

def poles_from_raw(name, d, L, tmax, xy):
    """C_iso signals on the Γ–X–M–Γ momenta, task bootstrap, rank-2 PSD-Prony -> out/poles/<name>_boot_r2.csv"""
    ts, X, nx = tasks(d, "xtx", L, tmax); _, Z, nz = tasks(d, "ztz", L, tmax)
    print(f"{name}: {len(X)} xx / {len(Z)} zz tasks ({int(nx.sum())} / {int(nz.sum())} samples) to t = {tmax}")
    pts = sorted(set(pb.path_points(L, pb.GXM)[0])); x0, y0 = xy[1]
    ph = {mn: np.exp(1j * np.array([2 * PI / L * (mn[0] * (xy[s][0] - x0) + mn[1] * (xy[s][1] - y0)) for s in range(1, L * L + 1)])) for mn in pts}
    wavg = lambda A, w, i: np.tensordot(w[i], A[i], 1) / w[i].sum(); rng = np.random.default_rng(11); rows = []
    for b in range(NB + 1):
        ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        C = (2 * wavg(X, nx, ix) + wavg(Z, nz, iz)) / 3
        for mn in pts:
            s = C @ ph[mn]; k = 2 * PI * np.array(mn) / L; rows += [(L, k[0], k[1], b, t, v.real, v.imag) for t, v in zip(ts, s)]
    sig = f"{name}_signals.csv"; pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, sig), index=False)
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                   env=dict(os.environ, SIG=sig, OTAG=name, TMAX=f"{tmax:.2f}"), stdout=subprocess.DEVNULL)
    return pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_boot_r2.csv"))

def sd_line(P, L):
    """bootstrap σ of the lowest line at each path momentum"""
    pts = pb.path_points(L, pb.GXM)[0]; out = []
    for m, n in pts:
        if (m % L, n % L) == (0, 0): out.append(np.nan); continue
        kx, ky = (2 * PI * m / L) % (2 * PI), (2 * PI * n / L) % (2 * PI)
        g = P[[pf.key(a, b) == pf.key(kx, ky) for a, b in zip(P.kx, P.ky)]]
        b = np.array([pb.lowest(q) for _, q in g[g.real > 0].groupby("real")]); b = b[np.isfinite(b)]
        out.append(b.std() if len(b) > 5 else np.nan)
    return np.array(out)

def main():
    redo = "--redo" in sys.argv
    f4, f6 = os.path.join(pb.OUT, "poles", "sq4s_t0.30_boot_r2.csv"), os.path.join(pb.OUT, "poles", "sq6s_t0.35_boot_r2.csv")
    P4 = pd.read_csv(f4) if os.path.isfile(f4) and not redo else poles_from_raw("sq4s_t0.30", D4, 4, 0.30, coords(4, None, os.path.join(D4, "geometry_xtx_square.csv")))
    P6 = pd.read_csv(f6) if os.path.isfile(f6) and not redo else poles_from_raw("sq6s_t0.35", D6, 6, 0.35, coords(6, "snake"))
    P8n = pd.read_csv(os.path.join(P8, "poles", "nqs_T0.35_boot_r2.csv")); P10 = pd.read_csv(os.path.join(pb.OUT, "poles", "sq10k_t0.35_boot_r2.csv"))
    e4 = pd.read_csv(os.path.join(P, "superres", "exact4", "win_exact_lines.csv")); e4 = e4[np.isclose(e4.J2, 0.0)]
    q8 = pd.read_csv(os.path.join(P8, "bands_compare.csv")); q8 = q8[(q8.method == "qmc") & np.isclose(q8["T"].astype(float), 0.35)]
    ps.apply(); fig, ax = plt.subplots(1, 4, figsize=(ps.WIDTH_2COL, 2.3), sharey=True, gridspec_kw=dict(wspace=0.08))
    PAN = ((4, P4, "t ≤ 0.30", r"$4\times4$, 16k samples", e4, "exact Lanczos (ours)"),
           (6, P6, "t ≤ 0.35", r"$6\times6$, 240k samples", None, None),
           (8, P8n, "t ≤ 0.35", r"$8\times8$, 190k samples", None, None),
           (10, P10, "t ≤ 0.35", r"$10\times10$, 106k samples", None, None))
    rows = []
    for a, (L, Pp, win, lab, ref, rlab), lt in zip(ax, PAN, "abcd"):
        im, xs, ticks, low = pf.heat_poles(a, Pp, L, pb.GXM, 3.2); sd = sd_line(Pp, L)
        pts = pb.path_points(L, pb.GXM)[0]; isg = np.array([(m % L, n % L) == (0, 0) for m, n in pts])
        pf.connect(a, xs, np.where(isg, 0.0, low))
        a.errorbar(xs[~isg], low[~isg], np.where(np.isfinite(sd), sd, 0)[~isg], fmt=ps.MK["ours"], ms=3.6, color=ps.ON_OURS, mec="white", mew=0.4,
                   elinewidth=0.7, capsize=1.2, zorder=4)
        a.plot(xs[isg], np.zeros(isg.sum()), ps.MK["ours"], ms=3.8, mfc="white", mec=ps.ON_OURS, zorder=5, clip_on=False)
        if ref is not None:
            om = "omega_low" if "omega_low" in ref else "omega"; kr = lambda x_, y_: tuple(round(v, 3) for v in pf.key(x_, y_)); lk = {kr(r.kx, r.ky): getattr(r, om) for r in ref.itertuples()}
            qv = np.array([np.nan if g_ else lk.get(kr(2 * PI * m / L, 2 * PI * n / L), np.nan) for (m, n), g_ in zip(pts, isg)])
            if "sd" in ref:
                ls_ = {kr(r.kx, r.ky): r.sd for r in ref.itertuples()}
                qs = np.array([np.nan if g_ else ls_.get(kr(2 * PI * m / L, 2 * PI * n / L), np.nan) for (m, n), g_ in zip(pts, isg)])
                a.errorbar(xs, qv, np.where(np.isfinite(qs), qs, 0), fmt=ps.MK["ref"], ms=4.2, mfc="none", mec=ps.ON_REF, mew=1.0, ecolor=ps.ON_REF,
                           elinewidth=0.7, capsize=1.2, zorder=6)
            else:
                a.plot(xs, qv, ps.MK["ref"], ms=4.2, mfc="none", mec=ps.ON_REF, mew=1.0, zorder=6)
        ps.kpath(a, ticks, pb.GXML); a.set_ylim(0, 3.2); a.grid(False); a.tick_params(labelsize=6.6)
        a.text(0.0, 1.03, rf"$\bf{{({lt})}}$ " + lab, transform=a.transAxes, ha="left", va="bottom", fontsize=7.3)
        a.text(0.95, 0.96, win, transform=a.transAxes, ha="right", va="top", fontsize=6.2, color=ps.INK2)
        a.yaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 5, 10]))
        rows += [(L, win, f"({2 * m / L:.2f},{2 * n / L:.2f})π", round(w, 3), round(s, 3)) for (m, n), w, s, g_ in zip(pts, low, sd, isg) if not g_]
    ax[0].set_ylabel(r"$\omega\,/\,J$")
    hl = [Line2D([], [], color=ps.ON_OURS, marker=ps.MK["ours"], ms=4, mec="white", label="PP-NQS, lowest line"),
          Line2D([], [], color="none", marker=ps.MK["ours"], ms=4.5, mfc="white", mec=ps.ON_OURS, label="Goldstone mode"),
          Line2D([], [], color=ps.ON_REF, marker=ps.MK["ref"], ms=4, mfc="white", ls="none", label="exact Lanczos, 4×4 (ours)")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.46, 0.99), ncol=3, fontsize=6.6, frameon=False)
    cb = fig.colorbar(im, ax=list(ax), pad=0.012, fraction=0.018); cb.set_label(r"$S(\mathbf{k},\omega)$ (arb. units)", fontsize=7); cb.ax.tick_params(labelsize=6)
    out = os.path.join(ps.FIGROOT, "Heisenberg"); os.makedirs(out, exist_ok=True)
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"fig_square_heatmaps_sizes.{ext}"), dpi=220, bbox_inches="tight")
    pd.DataFrame(rows, columns=["L", "window", "k", "omega", "sd"]).to_csv(os.path.join(H, "square_heatmaps_sizes_lines.csv"), index=False)
    print(pd.DataFrame(rows, columns=["L", "window", "k", "omega", "sd"]).pivot_table(index="k", columns="L", values="omega").round(2).to_string())

if __name__ == "__main__":
    main()
