#!/usr/bin/env python3
"""square16.py -- square Heisenberg 16×16, PP-NQS preview (2026-11-20 hand-off: snapshot c8l4_end of a C4v-projected complex RBM,
α = 8, λ = 4, training NOT finished: E/N −2.677333(46), +0.096 % vs QMC −2.679904 (Sandvik 1997), var/N 0.054, ⟨S²⟩ 0.36(1)).
W(t): 2e-6 + w8, δt = 0.05, t ≤ 0.40; 24 tasks × 250 = 6000 samples per channel (Quartz 1-20, Big Red 21-24).
Band protocol as square10_100k.py: C_iso = (2 C_xx + C_zz)/3, task bootstrap (xx, zz independent), rank-2 PSD-Prony,
lowest line ≥ 20 % weight at ω > 0.05 J; windows t ≤ 0.25, 0.30, 0.35, 0.40. Compared with 10×10 (106k samples) and series L = ∞.
    python3 square16.py -> sq16_lines.csv, sq16_cost.csv, fig_square_16x16_bands.png
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); import protocol_bands as pb
D0 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/Nov20-results/square_16x16_contraction_20261120/square_16x16_c8l4_cut2e-6_w8")
L, NB, PI, TM = 16, 200, np.pi, 0.40
geo = pd.read_csv(f"{D0}/results/geometry_xtx_square_16x16_cut2e-6_w8_a8.csv"); x = dict(zip(geo.site, geo.x)); y = dict(zip(geo.site, geo.y))
sites = sorted(geo.site); ts = np.round(np.arange(0, TM + 1e-9, 0.05), 4)

def tasks(ch):
    A, n = [], []
    for f in sorted(glob.glob(f"{D0}/results/nqs_corr_{ch}_*_t1_s*.csv")):
        q = pd.read_csv(f); q["time"] = q.time.round(4); q = q[q.time <= TM + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.time.max() < TM - 1e-9: continue
        p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
        A.append(p.reindex(index=ts, columns=sites).values); n.append(int(q.n_samples.iloc[-1]))
    return np.array(A), np.array(n, float)

if __name__ == "__main__":
    X, nx = tasks("xtx"); Z, nz = tasks("ztz")
    print(f"xtx {len(X)} tasks / {int(nx.sum())} samples, ztz {len(Z)} tasks / {int(nz.sum())} samples to t = {TM}")
    pts, xs, ticks = pb.path_points(L, pb.FBN); rng = np.random.default_rng(11); rows = []
    ph = {mn: np.exp(1j * np.array([2 * PI / L * (mn[0] * (x[s] - x[1]) + mn[1] * (y[s] - y[1])) for s in sites])) for mn in set(pts)}
    wavg = lambda A, w, i: np.tensordot(w[i], A[i], 1) / w[i].sum()
    for b in range(NB + 1):
        ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        C = (2 * wavg(X, nx, ix) + wavg(Z, nz, iz)) / 3
        for mn in sorted(set(pts)):
            s = C @ ph[mn]; k = 2 * PI * np.array(mn) / L
            rows += [(L, k[0], k[1], b, t, v.real, v.imag) for t, v in zip(ts, s)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, "sq16_signals.csv"), index=False)
    # xx vs zz consistency at t = 0 (singlet: equal)
    for (mn, lab) in (((8, 8), "M"), ((8, 0), "X"), ((4, 4), "(π/2,π/2)")):
        sx, sz = (X[:, 0] @ ph[mn]).real, (Z[:, 0] @ ph[mn]).real
        print(f"S_{lab}: xx {np.average(sx, weights=nx):.3f} ± {sx.std() / np.sqrt(len(sx)):.3f}   zz {np.average(sz, weights=nz):.3f} ± {sz.std() / np.sqrt(len(sz)):.3f}")
    WIN = ("0.25", "0.30", "0.35", "0.40")
    for tag in WIN:
        env = dict(os.environ, SIG="sq16_signals.csv", OTAG=f"sq16_t{tag}", TMAX=tag)
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], env=env, check=True,
                       cwd=pb.OUT, stdout=subprocess.DEVNULL)
    S = pd.read_csv(os.path.join(pb.OUT, "sq16_signals.csv")); S = S[S.t == 0]; out = []
    for i, mn in enumerate(pts):
        k = 2 * PI * np.array(mn) / L; s0 = S[np.isclose(S.kx, k[0]) & np.isclose(S.ky, k[1])]
        r = dict(m=mn[0], n=mn[1], kx=k[0], ky=k[1], x=xs[i], S=s0[s0.real == 0].Re.iloc[0], S_sd=s0[s0.real > 0].Re.std())
        for tag in WIN:
            p = pd.read_csv(os.path.join(pb.OUT, "poles", f"sq16_t{tag}_boot_r2.csv")); g = p[np.isclose(p.kx, k[0]) & np.isclose(p.ky, k[1])]
            if mn == (0, 0) or g.empty or abs(r["S"]) < 3 * r["S_sd"]: r[f"w{tag}"] = r[f"sd{tag}"] = np.nan; continue
            r[f"w{tag}"] = pb.lowest(g[g.real == 0]); b = np.array([pb.lowest(q) for _, q in g[g.real > 0].groupby("real")]); r[f"sd{tag}"] = np.nanstd(b)
        out.append(r)
    D = pd.DataFrame(out); D.to_csv(os.path.join(H, "sq16_lines.csv"), index=False)
    pd.set_option("display.width", 200)
    print(D[["m", "n", "S", "S_sd"] + [c for t in WIN for c in (f"w{t}", f"sd{t}")]].round(3).to_string(index=False))
    # cost per sample (core-s) per step and cumulative, both channels
    rows = []
    for ch in ("xtx", "ztz"):
        T = pd.concat([pd.read_csv(f) for f in glob.glob(f"{D0}/results/timing_{ch}_*.csv")]); T["t"] = T.t.round(3)
        g = T.groupby("t").apply(lambda q: pd.Series(dict(core_s_per_sample=(q.contract_s * q.threads / q.samples).median(), n_terms=q.n_terms.median(),
                                                            n_groups=q.n_groups.median(), rss_GB=q.rss_GB.max())), include_groups=False)
        g["cum_core_s"] = g.core_s_per_sample.cumsum(); g["channel"] = ch; rows.append(g.reset_index())
    Cst = pd.concat(rows); Cst.to_csv(os.path.join(H, "sq16_cost.csv"), index=False); print(Cst.round(2).to_string(index=False))
    # figure: 16×16 windows vs 10×10 (106k, t ≤ 0.25) and series
    D10 = pd.read_csv(os.path.join(H, "..", "sq10", "sq10_100k_lines.csv"))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(7.2, 4.4)); p10, x10, t10 = pb.path_points(10, pb.FBN)
    sc = ticks[-1] / t10[-1]; ok = np.isfinite(D10["sd0.25"])
    ax.errorbar(D10.x[ok] * sc - 0.05, D10["w0.25"][ok], D10["sd0.25"][ok], fmt="s", ms=4, color="#9e9e9e", capsize=2, lw=0, elinewidth=1, label="10×10, 106k samples, t ≤ 0.25")
    for tag, c, dx in zip(WIN, ("#1b5e20", "#43a047", "#7b1fa2", "#d81b60"), (0.0, 0.03, 0.06, 0.09)):
        ok = np.isfinite(D[f"sd{tag}"])
        ax.errorbar(D.x[ok] + dx, D[f"w{tag}"][ok], D[f"sd{tag}"][ok], fmt="o-", ms=3.2, color=c, capsize=2, lw=1, elinewidth=1, label=f"16×16, 6000 samples, t ≤ {tag}")
    ax.axhline(2.385, color="k", ls="--", lw=0.8, label="series, L = ∞: ω(π/2,π/2) = 2.385 J"); ax.axhline(2.18, color="k", ls=":", lw=1, label="series, L = ∞: ω(π,0) = 2.18 J")
    ax.set_xticks(ticks); ax.set_xticklabels(pb.FBL); [ax.axvline(t_, color="#ddd", lw=0.6, zorder=0) for t_ in ticks]
    ax.set_ylim(0, 3.4); ax.set_ylabel("lowest line ω / J"); ax.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.1))
    ax.set_title("Square Heisenberg 16×16, PP-NQS (2e-6 + w8), PREVIEW: unfinished state (+0.096 %, ⟨S²⟩ 0.36), 6000 samples", fontsize=8.5, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(H, "fig_square_16x16_bands.png"), dpi=170); print("wrote fig_square_16x16_bands.png")
