#!/usr/bin/env python3
"""square10_100k.py -- square Heisenberg 10×10 (C4v-projected complex α = 8, 2e-6 + w8) with the extra samples of 19 Nov:
tasks 1-24 × 250 (first run) + tasks 25-124 × 1000 (Quartz 12938314/15, Big Red 9087811/12) = 106 000 samples per channel, t ≤ 0.40.
Band protocol (C_iso = (2 C_xx + C_zz)/3, rank-2 PSD-Prony, lowest line ≥ 20 % weight at ω > 0.05 J) with a TASK bootstrap
(whole tasks resampled, xx and zz independently, each task weighted by its sample count). Windows t ≤ 0.25 (main), 0.30, 0.35, 0.40.
    python3 square10_100k.py -> sq10_100k_lines.csv, fig_square_10x10_bands_100k.png
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); import protocol_bands as pb
D0 = os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/Nov19-results/square_10x10_c8l4_cut2e-6_w8")
L, NB, PI, TM = 10, 200, np.pi, 0.40
geo = pd.read_csv(f"{D0}/results/geometry_xtx_square_10x10_cut2e-6_w8_a8.csv"); x = dict(zip(geo.site, geo.x)); y = dict(zip(geo.site, geo.y))
sites = sorted(geo.site); ts = np.round(np.arange(0, TM + 1e-9, 0.05), 4)

def tasks(ch):
    A, n = [], []
    for f in sorted(glob.glob(f"{D0}/results*/nqs_corr_{ch}_*_t1_s*.csv")):
        q = pd.read_csv(f); q["time"] = q.time.round(4); q = q[q.time <= TM + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.time.max() < TM - 1e-9: continue
        p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
        A.append(p.reindex(index=ts, columns=sites).values); n.append(int(q.n_samples.iloc[-1]))
    return np.array(A), np.array(n, float)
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
pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, "sq10k_signals.csv"), index=False)
WIN = (("0.25", "0.25"), ("0.30", "0.30"), ("0.35", "0.35"), ("0.40", "0.40"))
for tag, tm in WIN:
    env = dict(os.environ, SIG="sq10k_signals.csv", OTAG=f"sq10k_t{tag}", TMAX=tm)
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], env=env, check=True,
                   cwd=pb.OUT, stdout=subprocess.DEVNULL)
S = pd.read_csv(os.path.join(pb.OUT, "sq10k_signals.csv")); S = S[S.t == 0]
out = []
for i, mn in enumerate(pts):
    k = 2 * PI * np.array(mn) / L; s0 = S[np.isclose(S.kx, k[0]) & np.isclose(S.ky, k[1])]
    r = dict(m=mn[0], n=mn[1], kx=k[0], ky=k[1], x=xs[i], S=s0[s0.real == 0].Re.iloc[0], S_sd=s0[s0.real > 0].Re.std())
    for tag, _ in WIN:
        p = pd.read_csv(os.path.join(pb.OUT, "poles", f"sq10k_t{tag}_boot_r2.csv")); g = p[np.isclose(p.kx, k[0]) & np.isclose(p.ky, k[1])]
        if mn == (0, 0) or g.empty or abs(r["S"]) < 3 * r["S_sd"]: r[f"w{tag}"] = r[f"sd{tag}"] = np.nan; continue
        r[f"w{tag}"] = pb.lowest(g[g.real == 0]); b = np.array([pb.lowest(q) for _, q in g[g.real > 0].groupby("real")])
        r[f"sd{tag}"] = np.nanstd(b)
    out.append(r)
Dn = pd.DataFrame(out); Dn.to_csv(os.path.join(H, "sq10_100k_lines.csv"), index=False)
Do = pd.read_csv(os.path.join(H, "sq10_lines.csv"))[["m", "n", "w1.0", "sd1.0"]].rename(columns={"w1.0": "w_6000", "sd1.0": "sd_6000"})
T = Dn.merge(Do, on=["m", "n"], how="left")
print(T[["m", "n", "S", "S_sd", "w0.25", "sd0.25", "w0.30", "sd0.30", "w0.35", "sd0.35", "w0.40", "sd0.40", "w_6000", "sd_6000"]].round(3).to_string(index=False))

# figure: lowest line along the Ferrari–Becca path, 106k (all windows) vs the 6000-sample run
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(7.2, 4.4))
ok = np.isfinite(T.sd_6000)
ax.errorbar(T.x[ok] - 0.06, T.w_6000[ok], T.sd_6000[ok], fmt="s", ms=4, color="#9e9e9e", capsize=2, lw=0, elinewidth=1, label="6000 samples, t ≤ 0.25 (parametric σ)")
for (tag, _), c, dx in zip(WIN, ("#1b5e20", "#43a047", "#7b1fa2", "#d81b60"), (0.0, 0.04, 0.08, 0.12)):
    ok = np.isfinite(T[f"sd{tag}"])
    ax.errorbar(T.x[ok] + dx, T[f"w{tag}"][ok], T[f"sd{tag}"][ok], fmt="o-", ms=3.5, color=c, capsize=2, lw=1, elinewidth=1,
                label=f"106k samples, t ≤ {tag} (task bootstrap)")
ax.axhline(2.385, color="k", ls="--", lw=0.8, label="series, L = ∞: ω(π/2,π/2) = 2.385 J")
ax.axhline(2.18, color="k", ls=":", lw=1, label="series, L = ∞: ω(π,0) = 2.18 J")
ax.set_xticks(ticks); ax.set_xticklabels(pb.FBL); [ax.axvline(t_, color="#ddd", lw=0.6, zorder=0) for t_ in ticks]
ax.set_ylim(0, 3.2); ax.set_ylabel("lowest line ω / J")
ax.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.1))
ax.set_title("Square Heisenberg 10×10, PP-NQS (2e-6 + w8): 106k samples per channel vs 6000", fontsize=9.5, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(H, "fig_square_10x10_bands_100k.png"), dpi=170); print("wrote fig_square_10x10_bands_100k.png")
