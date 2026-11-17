#!/usr/bin/env python3
"""square10_checks.py -- the three checks on the 10×10 square band (user, 2026-11-16): (1) window sensitivity, t_max = 0.25,
0.30, 0.35, 0.40 (the data end at 0.40); (2) super-resolution sensitivity, PSD-Prony rank 2 vs rank 3 vs symmetric matrix
pencil on the same replicas; (3) the retained operator norm per window (needs propagate_*.csv / w_norm of Tushar's W).
Input: out/sq10_signals.csv from square10.py (C_iso, parametric bootstrap from per-site errors; only combined files exist).
    python3 square10_checks.py -> sq10_checks.csv, fig_square_10x10_checks.png
"""
import os, sys, subprocess, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); PB = os.path.abspath(os.path.join(H, "..", ".."))
sys.path.insert(0, PB); sys.path.insert(0, os.path.join(PB, "..", "j1j2_analysis"))
import protocol_bands as pb
from j1j2_05_methods import smp
PI, L = np.pi, 10; WINS = [0.25, 0.30, 0.35, 0.40]
SIG = os.path.join(pb.OUT, "sq10_signals.csv"); S = pd.read_csv(SIG); S["t"] = S.t.round(4)
psdf = os.path.join(H, "sq10_psd23.csv")
if not os.path.isfile(psdf):
    parts = []
    for tm in WINS:
        f = os.path.join(H, f"_sq10_psd_{tm:.2f}.csv")
        env = dict(os.environ, SIG=SIG, OUT=f, TMAX=str(tm), RANKS="2 3", ETAS="0")
        subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(PB, "superres", "psd_ranks_damp.jl")], env=env, check=True,
                       stdout=subprocess.DEVNULL)
        parts.append(pd.read_csv(f))
    pd.concat(parts).to_csv(psdf, index=False)
PS = pd.read_csv(psdf); PS["tmax"] = PS.tmax.round(2)
def low(om, w):
    om, w = np.asarray(om, float), np.abs(np.asarray(w)); f = w / max(w.sum(), 1e-300)
    c = sorted(o for o, ff in zip(om, f) if ff >= 0.2 and o > 0.05); return c[0] if c else np.nan
pts, xs, ticks = pb.path_points(L, pb.GXM); rows = []
EXTRA = [(4, 1), (3, 2)]                  # zone-boundary points X -> (π/2,π/2), not on Γ–X–M–Γ
for mn, x in list(zip(pts, xs)) + [(e, np.nan) for e in EXTRA]:
    if (mn[0] % L, mn[1] % L) == (0, 0): continue
    # look up the C4v-equivalent momentum present in the signals
    cand = [(a, b) for a in (mn[0], L - mn[0]) for b in (mn[1], L - mn[1])] + [(b, a) for a in (mn[0], L - mn[0]) for b in (mn[1], L - mn[1])]
    g = None
    for a, b in cand:
        kx, ky = 2 * PI * (a % L) / L, 2 * PI * (b % L) / L
        q = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
        if len(q): g = q; break
    if g is None: continue
    piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
    for tm in WINS:
        cols = [t for t in piv.columns if t <= tm + 1e-9]
        ps = PS[np.isclose(PS.kx, kx) & np.isclose(PS.ky, ky) & np.isclose(PS.tmax, tm)]
        res = {"psd2": [], "psd3": [], "smp": []}
        for b in piv.index:
            q = ps[ps.real == b]
            for r in (2, 3):
                qr = q[q["rank"] == r]; res[f"psd{r}"].append(low(qr.omega, qr.weight) if len(qr) else np.nan)
            try: om, w = smp(piv.loc[b, cols].values); res["smp"].append(low(om, w))
            except Exception: res["smp"].append(np.nan)
        for m, v in res.items():
            v = np.array(v, float); vb = v[1:][np.isfinite(v[1:])]
            rows.append(dict(m=mn[0], n=mn[1], x=x, tmax=tm, method=m, omega=v[0], sd=np.std(vb) if len(vb) > 10 else np.nan))
D = pd.DataFrame(rows); D.to_csv(os.path.join(H, "sq10_checks.csv"), index=False)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.35, 1]))
a = ax[0]; cols = {0.25: "#c6dbef", 0.30: "#6baed6", 0.35: "#2171b5", 0.40: "#08306b"}
for tm in WINS:
    q = D[(D.method == "psd2") & (D.tmax == tm) & np.isfinite(D.x)].sort_values("x")
    xx = np.r_[xs[0], q.x.values, xs[-1]]; vv = np.r_[0, q.omega.values, 0]
    a.plot(xx, vv, "-", color=cols[tm], lw=1.2); a.errorbar(q.x, q.omega, q.sd, fmt="o", ms=3.5, color=cols[tm], capsize=2, lw=0, elinewidth=1, label=f"t ≤ {tm:.2f}")
a.plot([xs[0], xs[-1]], [0, 0], "o", ms=5, mfc="white", mec="k", clip_on=False)
a.axhline(2.18, color="#2ca02c", ls=":", lw=1, label="series ω(π,0), L = ∞"); a.axhline(2.385, color="#2ca02c", ls="--", lw=0.8, label="series ω(π/2,π/2), L = ∞")
a.set_xticks(ticks); a.set_xticklabels(pb.GXML); [a.axvline(t_, color="#ddd", lw=0.6, zorder=0) for t_ in ticks]; a.set_xlim(ticks[0], ticks[-1]); a.set_ylim(0, 3.1)
a.set_ylabel("lowest line ω / J"); a.legend(frameon=False, fontsize=7.5, ncol=2, loc="lower center")
a.set_title("(a) window sensitivity, PSD-Prony rank 2 (open: Γ, ω → 0)", loc="left", fontsize=9.5)
b = ax[1]; keys = [((5, 0), "X = (π,0)"), ((4, 1), "(4π/5,π/5)"), ((3, 2), "(3π/5,2π/5)"), ((4, 4), "(4π/5,4π/5)")]
mk = {"psd2": ("o", "#0072B2", "rank 2"), "psd3": ("s", "#08306b", "rank 3"), "smp": ("^", "#009E73", "symmetric pencil")}
for i, (mn, lab) in enumerate(keys):
    for j, m in enumerate(("psd2", "psd3", "smp")):
        q = D[(D.method == m) & (((D.m == mn[0]) & (D.n == mn[1])) | ((D.m == mn[1]) & (D.n == mn[0])))].drop_duplicates("tmax").sort_values("tmax")
        xx = i + (np.arange(len(q)) - 1.5) * 0.17 + (j - 1) * 0.04
        b.errorbar(xx, q.omega, q.sd, fmt=mk[m][0], ms=4, color=mk[m][1], capsize=1.5, lw=0, elinewidth=0.9, label=mk[m][2] if i == 0 else None)
b.set_xticks(range(len(keys))); b.set_xticklabels([k[1] for k in keys], fontsize=8)
b.set_ylabel("lowest line ω / J"); b.legend(frameon=False, fontsize=8, loc="lower left")
b.set_title("(b) methods; within each group t ≤ 0.25 → 0.40", loc="left", fontsize=9.5)
fig.suptitle("Square Heisenberg 10×10 (Tushar, 2e-6 + w8, 6000 samples): window and super-resolution sensitivity. Norm per window: pending",
             fontsize=9.5, y=1.0)
fig.tight_layout(); fig.savefig(os.path.join(H, "fig_square_10x10_checks.png"), dpi=160)
print(D[D.apply(lambda r: (r.m, r.n) in [(5, 0), (4, 1), (3, 2), (4, 4)], axis=1)].pivot_table(index=["m", "n", "tmax"], columns="method", values="omega").round(2).to_string())
# heatmaps: S(k, ω) from the rank-2 poles of the pooled data (Gaussian σ = 0.1 J), t ≤ 0.25 and t ≤ 0.40
from matplotlib.colors import LogNorm
OMe = np.linspace(0, 3.4, 342); OM = 0.5 * (OMe[1:] + OMe[:-1]); fig, ax = plt.subplots(1, 2, figsize=(11, 4.0), sharey=True)
for a, tm in zip(ax, (0.25, 0.40)):
    img = np.zeros((len(OM), len(pts)))
    for i, mn in enumerate(pts):
        if (mn[0] % L, mn[1] % L) == (0, 0): continue
        for aa, bb in [(mn[0], mn[1]), (mn[1], mn[0]), (L - mn[0], mn[1]), (mn[0], L - mn[1]), (mn[1], L - mn[0]), (L - mn[1], mn[0])]:
            kx, ky = 2 * PI * (aa % L) / L, 2 * PI * (bb % L) / L
            q = PS[np.isclose(PS.kx, kx) & np.isclose(PS.ky, ky) & np.isclose(PS.tmax, tm) & (PS["rank"] == 2) & (PS.real == 0)]
            if len(q): break
        for o, w in zip(q.omega, q.weight): img[:, i] += w * np.exp(-0.5 * ((OM - o) / 0.1) ** 2) / (0.1 * np.sqrt(2 * PI))
    edges = np.r_[xs[0], 0.5 * (xs[1:] + xs[:-1]), xs[-1]]
    im = a.pcolormesh(edges, OMe, img + 1e-3, cmap="magma", norm=LogNorm(vmin=1e-2, vmax=max(img.max(), 1)), shading="flat")
    q = D[(D.method == "psd2") & (D.tmax == tm) & np.isfinite(D.x)].sort_values("x")
    a.errorbar(q.x, q.omega, q.sd, fmt="o", ms=3.5, color="#4dd0e1", capsize=1.5, lw=0, elinewidth=0.9, label="lowest line (rank 2)")
    a.axhline(2.18, color="#a5d6a7", ls=":", lw=1); a.axhline(2.385, color="#a5d6a7", ls="--", lw=0.9)
    a.set_xticks(ticks); a.set_xticklabels(pb.GXML); a.set_xlim(ticks[0], ticks[-1]); a.set_ylim(0, 3.4)
    a.set_title(f"t ≤ {tm:.2f}", loc="left", fontsize=9.5)
ax[0].set_ylabel("ω / J"); ax[0].legend(frameon=False, fontsize=8, labelcolor="white", loc="upper left")
fig.colorbar(im, ax=list(ax), pad=0.01, fraction=0.03, label="S(k, ω), rank-2 PSD-Prony, Gaussian σ = 0.1 J")
fig.suptitle("Square Heisenberg 10×10 (Tushar, 2e-6 + w8, 6000 samples): S(k, ω) along Γ–X–M–Γ; green: series ω(π,0), ω(π/2,π/2) at L = ∞",
             fontsize=9.5)
fig.savefig(os.path.join(H, "fig_square_10x10_heatmaps.png"), dpi=160, bbox_inches="tight"); print("wrote fig_square_10x10_heatmaps.png")
