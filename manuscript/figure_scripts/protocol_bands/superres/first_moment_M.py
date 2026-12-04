#!/usr/bin/env python3
"""first_moment_M.py -- appendix figure (user 2026-11-23): the first moment of the spectrum at M, <w>_M = -Im C(M,dt) / [dt C(M,0)]
(in J: /4 for the Pauli normalisation), next to the rank-2 lowest pole at M, against 1/N, for the soft-mode systems:
  (a) Shastry-Sutherland J'/J = 0.72 and 0.80: exact 16 sites (exact state, exact dynamics), PP-NQS 6x6, 8x8
  (b) J1-J2, J2 = 0.5: exact 16 sites, PP-NQS 6x6 (exact Lanczos lowest level 0.50 J, Ferrari & Becca 2018), 10x10
  (c) the sum rule: <w>_M S(M), which depends only on equal-time bond correlations, against 1/N
For the exact ground state <w>_M is an upper bound on the lowest level with weight at M; it is not that level when weight sits higher.
Errors: bootstrap over contraction tasks (xx and zz resampled independently), 300 replicas; 10x10 J1-J2 uses the pooled replicas.
Poles: rank-2 PSD-Prony, lowest pole with >= 20 % of the weight at w > -0.5 J (soft modes included), t <= 0.30 (10x10 J1-J2: t <= 0.40,
as in Fig. 3f).
    python3 superres/first_moment_M.py -> figures/appendix/fig_first_moment_M.{pdf,png}, superres/exact4/first_moment_M.csv
"""
import os, sys, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P); os.chdir(P)
import protocol_bands as pb, paper_style as ps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
PI, DT, NB = np.pi, 0.05, 300
XT, XL = [0, 1 / 100, 1 / 64, 1 / 36, 1 / 16], ["0", r"$\frac{1}{100}$", r"$\frac{1}{64}$", r"$\frac{1}{36}$", r"$\frac{1}{16}$"]
rng = np.random.default_rng(23)
EX4 = os.path.join(H, "exact4")
SS4 = "/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/shastry_sutherland/bands"
SS10 = "/Users/arnab/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261116_tushar/pp_nqs_10x10_SS_results/ss-projected"

def first(c): return -np.imag(c[1]) / (DT * np.real(c[0])) / 4

def pole_fit(rows, tag, tmax):
    sig = f"_fmM_{tag}_signals.csv"
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, sig), index=False)
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                   env=dict(os.environ, SIG=sig, OTAG=f"_fmM_{tag}", TMAX=str(tmax)), stdout=subprocess.DEVNULL)
    Q = pd.read_csv(os.path.join(pb.OUT, "poles", f"_fmM_{tag}_boot_r2.csv"))
    v = Q.groupby("real").apply(pb.lowest_soft, include_groups=False)
    return v.get(0, np.nan), np.nanstd(v[v.index > 0])

def from_tasks(tag, res, wfile, L, tmax=0.30):
    W = pd.read_csv(wfile); N = W.site.max()
    g = W[(W.m % L == L // 2) & (W.n % L == L // 2)].sort_values("site"); w = (g.wre + 1j * g.wim).values
    pb.TMAX = tmax; ts, X = pb.load_tasks(res, "xtx", N); _, Z = pb.load_tasks(res, "ztz", N); sx, sz = X @ w, Z @ w
    rows, fm, sm = [], [], []
    for r in range(NB + 1):
        ix = np.arange(len(sx)) if r == 0 else rng.integers(0, len(sx), len(sx)); iz = np.arange(len(sz)) if r == 0 else rng.integers(0, len(sz), len(sz))
        s = (2 * sx[ix].mean(0) + sz[iz].mean(0)) / 3; fm.append(first(s)); sm.append(s[0].real)
        rows += [(L, PI, PI, r, t, v.real, v.imag) for t, v in zip(ts, s)]
    p, pe = pole_fit(rows, tag, tmax); fm, sm = np.array(fm), np.array(sm)
    print(f"{tag}: {len(sx)} xx / {len(sz)} zz tasks; S(M) {sm[0]:.2f}, <w> {fm[0]:.3f}({fm[1:].std()*1000:.0f}), pole {p:+.3f}({pe*1000:.0f})")
    return dict(N=L * L, S=sm[0], fm=fm[0], fm_e=fm[1:].std(), F=fm[0] * sm[0], F_e=(fm * sm)[1:].std(), pole=p, pole_e=pe)

def main():
    rows = []
    # ---- Shastry-Sutherland
    for jp in ("0.72", "0.80"):
        S = pd.read_csv(f"{SS4}/jp{jp}/compare_ss_exact_series.csv"); S = S[(S.m == 2) & (S.n == 2)].sort_values("time")
        c = (S.exact_re + 1j * S.exact_im).values
        r4 = [(4, PI, PI, 0, t, v.real, v.imag) for t, v in zip(S.time, c)]
        line, _ = pole_fit(r4, f"ss4_{jp}", 1.0)
        rows.append(dict(sys=f"ss_{jp}", kind="exact", N=16, S=c[0].real, fm=first(c), fm_e=0, F=first(c) * c[0].real, F_e=0, pole=line, pole_e=0))
        for L in (6, 8):
            d = from_tasks(f"ss{L}_{jp}", pb.SYS[f"ss_{L}_{jp}"]["res"], f"w/ss_{L}_{jp}.csv", L); rows.append(dict(sys=f"ss_{jp}", kind="ppnqs", **d))
        # user 2026-11-23: 10x10 S-S left out (16 tasks, alpha-4 state)
        # d = from_tasks(f"ss10_{jp}", f"{SS10}/ss_10x10_jp{jp}/c4l4/dyn_cut2e-6_w8/results", f"w/ss_10_{jp}.csv", 10); rows.append(dict(sys=f"ss_{jp}", kind="ppnqs", **d))
    # ---- J1-J2, J2 = 0.5
    E = pd.read_csv(os.path.join(EX4, "j1j2_05_exact_signals.csv")); E = E[np.isclose(E.kx, PI) & np.isclose(E.ky, PI)].sort_values("t")
    c = (E.Re + 1j * E.Im).values; ex = pd.read_csv(os.path.join(EX4, "win_exact_lines.csv"))
    line4 = ex[np.isclose(ex.J2, 0.5) & np.isclose(ex.kx, PI) & np.isclose(ex.ky, PI)].omega_low.iloc[0]
    rows.append(dict(sys="j1j2_0.5", kind="exact", N=16, S=c[0].real, fm=first(c), fm_e=0, F=first(c) * c[0].real, F_e=0, pole=line4, pole_e=0))
    d = from_tasks("j6_05", pb.SYS["j1j2_05_6"]["res"], "w/j1j2_6.csv", 6); rows.append(dict(sys="j1j2_0.5", kind="ppnqs", **d))
    S10 = pd.read_csv(os.path.join(pb.OUT, os.environ.get("J10POOL", "pool_nov23b") + "_T030", "j1j2_05_10c_iso_signals.csv"))
    S10 = S10[np.isclose(S10.kx % (2 * PI), PI) & np.isclose(S10.ky % (2 * PI), PI)]
    o = np.array([(first(c_), c_[0].real) for _, h in S10.groupby("real") for c_ in [(h.sort_values("t").Re + 1j * h.sort_values("t").Im).values]])
    P10 = pd.read_csv(os.path.join(pb.OUT, os.environ.get("J10POOL", "pool_nov23b") + "_T040", "j1j2_05_10c_iso_t0.40_boot_r2.csv"))
    P10 = P10[np.isclose(P10.kx % (2 * PI), PI) & np.isclose(P10.ky % (2 * PI), PI)]
    v = P10.groupby("real").apply(pb.lowest_soft, include_groups=False)
    rows.append(dict(sys="j1j2_0.5", kind="ppnqs", N=100, S=o[0, 1], fm=o[0, 0], fm_e=o[1:, 0].std(), F=o[0, 0] * o[0, 1], F_e=(o[1:, 0] * o[1:, 1]).std(),
                     pole=v.get(0), pole_e=np.nanstd(v[v.index > 0])))
    print(f"j10_05: S(M) {o[0,1]:.2f}, <w> {o[0,0]:.3f}({o[1:,0].std()*1000:.0f}), pole {v.get(0):+.3f}({np.nanstd(v[v.index > 0])*1000:.0f}) (t <= 0.40)")
    D = pd.DataFrame(rows); D.to_csv(os.path.join(EX4, "first_moment_M.csv"), index=False)

    # ---- figure
    ps.apply()
    fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.45), gridspec_kw=dict(wspace=0.34))
    col = {"ss_0.72": ps.OURS, "ss_0.80": ps.ALT, "j1j2_0.5": ps.OURS}
    def draw(a, key, dx=0.0):
        d = D[D.sys == key].sort_values("N"); x = 1 / d.N.values + dx; e = d.kind.values == "exact"; cc = col[key]
        a.plot(x, d.fm, "-", color=cc, lw=0.9, alpha=0.7, zorder=2)
        a.errorbar(x[~e], d.fm[~e], d.fm_e[~e], fmt="v", color=cc, ms=4.6, lw=0, elinewidth=0.8, capsize=1.4, mec="white", mew=0.4, zorder=4)
        a.errorbar(x[~e], d.pole[~e], d.pole_e[~e], fmt="o", color=cc, ms=3.6, lw=0, elinewidth=0.8, capsize=1.4, mec="white", mew=0.4, zorder=4)
        a.plot(x[e], d.fm[e], "v", ms=5, mfc="none", mec=ps.ON_REF, mew=1.0, zorder=5)
        a.plot(x[e], d.pole[e], ps.MK["ref"], ms=4.6, mfc="none", mec=ps.ON_REF, mew=1.0, zorder=5)
    draw(ax[0], "ss_0.72", -0.0012); draw(ax[0], "ss_0.80", 0.0012); draw(ax[1], "j1j2_0.5")
    ax[1].plot([1 / 36], [0.50], ps.MK["ref"], ms=4.6, mfc="none", mec=ps.ON_REF, mew=1.0, zorder=5)    # exact Lanczos 6x6 (F&B 2018)
    CH = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/literature/chen_heyl_2024_gap_M_J2_0.5.csv", comment="#")
    ax[1].plot(1 / CH.N, CH.Delta, color=ps.ON_REF, lw=0.7, ls=":", zorder=3)   # S = 1 gap at M, L = 6-20 (Chen & Heyl 2024, Zenodo data of Fig. 3)
    ax[1].errorbar(1 / CH.N, CH.Delta, CH.u_Delta, fmt="*", ms=6.5, mfc="white", mec=ps.ON_REF, ecolor=ps.ON_REF, mew=1.0, elinewidth=0.7, capsize=1.2, lw=0, zorder=6)
    for a, t in zip(ax[:2], (r"$\bf(a)$ Shastry–Sutherland, M", r"$\bf(b)$ $J_1$–$J_2$, $J_2=0.5$, M")):
        a.axhline(0, color=ps.INK2, lw=0.6, zorder=1); a.set_xlim(0, 0.068); a.set_ylim(-0.35, 1.0); a.set_title(t, loc="left", fontsize=7.8)
        a.set_xlabel(r"$1/N$"); a.set_xticks(XT); a.set_xticklabels(XL, fontsize=6.2); a.grid(False)
    ax[0].set_ylabel(r"$\omega\,/\,J$ at M")
    for key, dx in (("ss_0.72", -0.0012), ("ss_0.80", 0.0012), ("j1j2_0.5", 0.0)):
        d = D[D.sys == key].sort_values("N"); x = 1 / d.N.values + dx; e = d.kind.values == "exact"
        ax[2].plot(x, d.F, color=col[key], lw=0.9, alpha=0.7, ls="--" if key == "j1j2_0.5" else "-")
        ax[2].errorbar(x[~e], d.F[~e], d.F_e[~e], fmt="v" if key != "j1j2_0.5" else "s", color=col[key], ms=4.4, lw=0, elinewidth=0.8, capsize=1.4, mec="white", mew=0.4)
        ax[2].plot(x[e], d.F[e], "v" if key != "j1j2_0.5" else "s", ms=5, mfc="none", mec=ps.ON_REF, mew=1.0)
    ax[2].set_xlim(0, 0.068); ax[2].set_ylim(0, 4.2); ax[2].set_xticks(XT); ax[2].set_xticklabels(XL, fontsize=6.2); ax[2].grid(False)
    ax[2].set_xlabel(r"$1/N$"); ax[2].set_ylabel(r"$\langle\omega\rangle_{\rm M}\,S(\mathrm{M})\,/\,J$")
    ax[2].set_title(r"$\bf(c)$ sum rule", loc="left", fontsize=7.8)
    hl = [Line2D([], [], color=ps.INK, marker="v", ls="none", ms=4.6, label=r"first moment $\langle\omega\rangle_{\rm M}$ (upper bound)"),
          Line2D([], [], color=ps.INK, marker="o", ls="none", ms=3.6, label="lowest pole (rank 2)"),
          Line2D([], [], color="none", marker=ps.MK["ref"], mfc="none", mec=ps.ON_REF, ms=4.6, label="exact lowest level"),
          Line2D([], [], color="none", marker="v", mfc="none", mec=ps.ON_REF, ms=5, label="exact, 16 sites (open)"),
          Line2D([], [], color=ps.ON_REF, ls=":", lw=0.7, marker="*", mfc="white", mec=ps.ON_REF, ms=6.5, label=r"$S=1$ gap at M, $L=6$–20 (b) [C&H 2024]"),
          Line2D([], [], color=ps.OURS, lw=1.2, label=r"S–S $J'/J=0.72$; $J_1$–$J_2$ in (b)"),
          Line2D([], [], color=ps.ALT, lw=1.2, label=r"S–S $J'/J=0.80$"),
          Line2D([], [], color=ps.OURS, lw=0.9, ls="--", marker="s", ms=3.8, label=r"$J_1$–$J_2$, $J_2=0.5$ in (c)")]
    fig.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 0.98), ncol=4, fontsize=6.2, frameon=False)
    out = os.path.join(ps.FIGROOT, "appendix"); os.makedirs(out, exist_ok=True)
    for ext in ("pdf", "png"): fig.savefig(os.path.join(out, f"fig_first_moment_M.{ext}"), dpi=220, bbox_inches="tight")
    print("wrote", os.path.join(out, "fig_first_moment_M.png")); print(D.round(3).to_string())

if __name__ == "__main__":
    main()
