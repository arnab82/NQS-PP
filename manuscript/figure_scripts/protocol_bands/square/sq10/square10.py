#!/usr/bin/env python3
"""square10.py -- square Heisenberg 10×10 (Tushar's hand-off run, 16 Nov: C4v-projected complex α = 8, +0.063 % vs Sandvik 1997,
2e-6 + w8, 24 chunks × 250 = 6000 samples per channel, combined files only) under the band protocol: C_iso, PSD-Prony rank 2,
lowest line (≥ 20 % weight, ω > 0.05 J), t ≤ 0.25 with the 0.30 check. Only combined files exist, so the replicas are a
parametric bootstrap from the per-site errors (independent sites: underestimates the error at large S(k)).
Compared with 8×8 (same protocol, task bootstrap; heisenberg_sizes/ppqmc8/bands_compare.csv) and the infinite-lattice series.
    python3 square10.py  -> sq10_lines.csv, fig_square_10x10_bands.png, fig_square_zb_sizes.png
"""
import os, sys, subprocess, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); import protocol_bands as pb                     # path_points, lowest, FBN/FBL, psd script
R = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261116_tushar/"
                       "square_10x10_cut2e-6_w8_results/dyn_cut2e-6_w8/results")
L, NB, PI = 10, 200, np.pi
geo = pd.read_csv(f"{R}/geometry_xtx_square_10x10_cut2e-6_w8_a8.csv"); x = dict(zip(geo.site, geo.x)); y = dict(zip(geo.site, geo.y))
pts, xs, ticks = pb.path_points(L, pb.FBN)
def load(ch):
    d = pd.read_csv(f"{R}/nqs_corr_{ch}_square_10x10_cut2e-6_w8_a8_combined.csv"); d["time"] = d.time.round(4)
    return d[d.time <= 0.40 + 1e-9]
dx, dz = load("xtx"), load("ztz"); ts = sorted(dx.time.unique()); sites = sorted(dx.site.unique())
rng = np.random.default_rng(7); rows = []
def arr(d, col): return np.array([[d[(d.time == t)].set_index("site").loc[s, col] for s in sites] for t in ts])
Cx, Cz = arr(dx, "Re") + 1j * arr(dx, "Im"), arr(dz, "Re") + 1j * arr(dz, "Im")
Ex, Ez = arr(dx, "err_Re") + 1j * arr(dx, "err_Im"), arr(dz, "err_Re") + 1j * arr(dz, "err_Im")
for mn in sorted(set(pts)):
    k = 2 * PI * np.array(mn) / L; ph = np.exp(1j * np.array([k[0] * (x[s] - x[1]) + k[1] * (y[s] - y[1]) for s in sites]))
    for rep in range(NB + 1):
        if rep == 0: cx, cz = Cx, Cz
        else:
            cx = Cx + Ex.real * rng.standard_normal(Cx.shape) + 1j * Ex.imag * rng.standard_normal(Cx.shape)
            cz = Cz + Ez.real * rng.standard_normal(Cz.shape) + 1j * Ez.imag * rng.standard_normal(Cz.shape)
        ci = (2 * cx + cz) / 3 @ ph
        rows += [(L, k[0], k[1], rep, t, c.real, c.imag) for t, c in zip(ts, ci)]
pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, "sq10_signals.csv"), index=False)
for tag, tm in (("1.0", "0.25"), ("1.2", "0.30"), ("1.6", "0.40")):
    env = dict(os.environ, SIG="sq10_signals.csv", OTAG=f"sq10_tJ{tag}", TMAX=tm)
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "4", os.path.join(pb.OUT, "psd_rank2_boot.jl")], env=env, check=True,
                   cwd=pb.OUT, stdout=subprocess.DEVNULL)
S0 = pd.read_csv(os.path.join(pb.OUT, "sq10_signals.csv")); S0 = S0[(S0.real == 0) & (S0.t == 0)]
out = []
for i, mn in enumerate(pts):
    k = 2 * PI * np.array(mn) / L; r = dict(m=mn[0], n=mn[1], kx=k[0], ky=k[1], x=xs[i])
    r["S"] = S0[np.isclose(S0.kx, k[0]) & np.isclose(S0.ky, k[1])].Re.iloc[0]
    for tag in ("1.0", "1.2", "1.6"):
        p = pd.read_csv(os.path.join(pb.OUT, "poles", f"sq10_tJ{tag}_boot_r2.csv")); g = p[np.isclose(p.kx, k[0]) & np.isclose(p.ky, k[1])]
        if mn == (0, 0) or g.empty: r[f"w{tag}"] = r[f"sd{tag}"] = np.nan; continue
        r[f"w{tag}"] = pb.lowest(g[g.real == 0]); b = np.array([pb.lowest(q) for _, q in g[g.real > 0].groupby("real")])
        r[f"sd{tag}"] = np.nanstd(b)
    out.append(r)
D = pd.DataFrame(out); D.to_csv(os.path.join(H, "sq10_lines.csv"), index=False)
print(D[["m", "n", "S", "w1.0", "sd1.0", "w1.2", "sd1.2", "w1.6", "sd1.6"]].round(3).to_string(index=False))
# Plot on Γ → X → M → Γ (Γ at both ends). The fitted momenta lie on the Ferrari–Becca path; every point of Γ–X–M–Γ is
# C4v-equivalent to one of them, so lines are looked up by the symmetric key (|kx|, |ky|) sorted. At Γ the magnon energy
# goes to 0 (Goldstone mode); Γ itself is not measured (C(Γ,t) = 0 for a singlet), the band is drawn to ω = 0 there.
B8 = pd.read_csv(os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/ppqmc8/bands_compare.csv"))
def key(m, n, Lg): a, b = min(m % Lg, Lg - m % Lg), min(n % Lg, Lg - n % Lg); return tuple(sorted((a, b)))
def lines_on_gxm(Lg, lookup):
    pts_, xs_, ticks_ = pb.path_points(Lg, pb.GXM); v, e = [], []
    for m, n in pts_:
        if (m % Lg, n % Lg) == (0, 0): v.append(0.0); e.append(np.nan); continue
        w = lookup.get(key(m, n, Lg), (np.nan, np.nan)); v.append(w[0]); e.append(w[1])
    return np.array(xs_), np.array(v), np.array(e), ticks_
look10 = {key(r.m, r.n, 10): (r["w1.0"], r["sd1.0"]) for _, r in D.iterrows()}
def look8(method):
    q = B8[(B8.method == method) & (B8.tJ == 1.0)]
    return {key(int(round(r.kx * 8 / (2 * PI))), int(round(r.ky * 8 / (2 * PI))), 8): (r.omega, r.sd) for _, r in q.iterrows()}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for nm, Lg, lk, col, mk, lw in (("8×8 PP-QMC, same W(t)", 8, look8("qmc"), "#7f7f7f", "s", 1.0),
                                ("8×8 PP-NQS (19 tasks × 10⁴ samples)", 8, look8("nqs"), "#1f77b4", "o", 1.0),
                                ("10×10 PP-NQS (Tushar; 6000 samples)", 10, look10, "#d62728", "D", 1.4)):
    xx, v, e, tk = lines_on_gxm(Lg, lk)
    ax.plot(xx, v, "-", color=col, lw=lw, zorder=2)
    ok = np.isfinite(e); ax.errorbar(xx[ok], v[ok], e[ok], fmt=mk, ms=4.5, color=col, capsize=2, lw=0, elinewidth=1, label=nm, zorder=3)
    ax.plot(xx[~ok], v[~ok], mk, ms=5, mfc="white", mec=col, zorder=4, clip_on=False)
ax.axhline(2.385, color="#2ca02c", ls="--", lw=0.8, label="series, L = ∞: ω(π/2,π/2) = 2.385 J")
ax.axhline(2.18, color="#2ca02c", ls=":", lw=1, label="series, L = ∞: ω(π,0) = 2.18 J")
ax.set_xticks(tk); ax.set_xticklabels(pb.GXML); [ax.axvline(t_, color="#ddd", lw=0.6, zorder=0) for t_ in tk]
ax.set_xlim(tk[0], tk[-1]); ax.set_ylim(0, 3.0)
ax.set_ylabel("lowest line ω / J"); ax.legend(frameon=False, fontsize=8, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.1))
ax.set_title("Square Heisenberg magnon band, t ≤ 0.25 (open: Γ, ω → 0, not measured)", fontsize=9.5, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(H, "fig_square_10x10_bands.png"), dpi=160); print("wrote fig_square_10x10_bands.png")
