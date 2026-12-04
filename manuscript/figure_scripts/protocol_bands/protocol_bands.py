#!/usr/bin/env python3
"""protocol_bands.py -- band figures under the agreed protocol (2026-11-13/14):
  lowest (first) pole only, PSD-Prony rank 2, fit window t·J ≤ 1.0 (main) checked at t·J ≤ 1.2; both windows keep ≥ 98 %
  of the operator norm (norm sweep 2026-11-14); error bars: task bootstrap (whole array tasks resampled, xx and zz
  independently); C_iso = (2 C_xx + C_zz)/3; lowest line = lowest pole with ≥ 20 % of the weight at ω > 0.05 J
  (2026-11-14: 10 % let a noise pole through at X of 8×8 J2 = 0.2 — 0.06 J with 14 % weight, in 46 % of the replicas;
  20 % changes nothing else in any system).
Per system:
  python3 protocol_bands.py signals <name>   -> out/<name>_signals.csv  (L,kx,ky,real,t,Re,Im; real 0 = pooled, 1..NB)
  (julia psd_rank2_boot.jl at TMAX 0.25 and 0.30 -> out/poles/<name>_tJ{1.0,1.2}_boot_r2.csv; done by `run`)
  python3 protocol_bands.py plot <name>      -> fig_<name>_freq_momentum.png, fig_<name>_correlations.png, out/<name>_lines.csv
  python3 protocol_bands.py run <name>       -> all three steps
Weights W[q, j] (C(q,t) = Σ_j W[q,j] C_j(t)) come from weights.jl (Shastry–Sutherland: basis sites rebuilt by symmetry).
"""
TCODE = {"1.0": "0.25", "1.2": "0.30"}   # window label → code time t
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out"); os.makedirs(os.path.join(OUT, "poles"), exist_ok=True)
CR = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results"); PI = np.pi; NB = 200; TMAX = 0.30
JENV = os.path.expanduser("~/arnab/workspace/NQS-PP")
FBN = [(PI / 2, PI / 2), (PI, 0), (PI, PI), (PI / 2, PI / 2), (0, 0), (0, PI)]           # Ferrari & Becca 2018 path
FBL = ["(π/2,π/2)", "X", "M", "(π/2,π/2)", "Γ", "(0,π)"]
GXM = [(0, 0), (PI, 0), (PI, PI), (0, 0)]; GXML = ["Γ", "X", "M", "Γ"]
LANCZOS6 = {(PI, 0): [0.78, 1.33], (PI, PI): [0.50], (2 * PI / 3, PI / 3): [1.45, 2.1]}   # Ferrari & Becca 2018 Suppl. Fig. 5, 36 sites
SSD = f"{CR}/ShastrySutherland/ss-projected"
SYS = {
    "j1j2_05_6": dict(res=os.environ.get("J205_6_RES", f"{CR}/J1-J2/projected_c8l4_pp/6x6_J20.5/c8l4_pp/dyn_cut1e-6_w10/results"), w="w/j1j2_6.csv", L=6,
                      nodes=FBN, labels=FBL, title="6×6 J1–J2, J2 = 0.5, RBM × pair product (+0.17 % vs exact), w10",
                      ref="lanczos"),
    "j1j2_02_6": dict(res=f"{CR}/J1-J2/projected_c8l4/6x6_J20.2/c8l4/dyn_cut1e-6_w8/results", w="w/j1j2_6.csv", L=6,
                      nodes=FBN, labels=FBL, title="6×6 J1–J2, J2 = 0.2, C4v-projected RBM (+0.05 % vs exact), w8", ref="vmc02"),
    "j1j2_02_8": dict(res=os.environ.get("J202_RES", f"{CR}/J1-J2/projected_c8l4/8x8_J20.2/c8l4/dyn_cut1e-6_w8/results"), w="w/j1j2_8.csv", L=8,
                      nodes=FBN, labels=FBL, title="8×8 J1–J2, J2 = 0.2, C4v-projected RBM, w8", ref="vmc02"),
    "j1j2_03_8": dict(res=os.environ.get("J203_RES", os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV23-results/pooled/j1j2_8x8_J20.3/results")), w="w/j1j2_8.csv",
                      L=8, nodes=FBN, labels=FBL, ref="vmc03",
                      title="8×8 J1–J2, J2 = 0.3, C4v-projected RBM (warm start from 0.2), w8"),
    "j1j2_03_6": dict(res=os.environ.get("J203_6_RES", os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV24-results/x/j1j2-projected/6x6_J20.3/c8l4/dyn_cut1e-6_w8/results")),
                      w="w/j1j2_6.csv", L=6, nodes=FBN, labels=FBL, ref="vmc03",
                      title="6×6 J1–J2, J2 = 0.3, C4v-projected RBM, w8"),   # 2026-11-24 snapshot (Quartz)
    "j1j2_045_8": dict(res=f"{CR}/J1-J2/projected_c8l4_pp_sp1114/8x8_J20.45/c8l4_pp_sp1114/dyn_cut1e-6_w10/results", w="w/j1j2_8.csv",
                       L=8, nodes=FBN, labels=FBL, ref="vmc045",
                       title="8×8 J1–J2, J2 = 0.45, RBM × pair product (+1.74 % vs Nomura & Imada 2021), w10"),
    "j1j2_05_8": dict(res=f"{CR}/J1-J2/projected_c8l4_pp_sp1112/8x8_J20.5/c8l4_pp_sp1112/dyn_cut1e-6_w10/results", w="w/j1j2_8.csv",
                      L=8, nodes=FBN, labels=FBL, ref="vmc05",
                      title="8×8 J1–J2, J2 = 0.5, RBM × pair product + spin parity (+1.97 % vs Nomura & Imada 2021), w10"),
}
for L in (6, 8):
    for jp in ("0.63", "0.72", "0.80"):
        SYS[f"ss_{L}_{jp}"] = dict(res=f"{SSD}/ss_{L}x{L}_jp{jp}/c4l4/dyn_cut1e-6_w8/results", w=f"w/ss_{L}_{jp}.csv", L=L,
                                   nodes=GXM, labels=GXML, ref="dimer" if jp == "0.63" else None,
                                   title=f"{L}×{L} Shastry–Sutherland, J′/J = {jp}, p4g-projected RBM, w8")

TUSH = f"{CR}/incoming_20261116_tushar/pp_nqs_10x10_SS_results/ss-projected"      # 10x10 hand-off runs (Tushar, 16 Nov)
for jp in ("0.63", "0.72", "0.80"):
    SYS[f"ss_10_{jp}"] = dict(res=f"{TUSH}/ss_10x10_jp{jp}/c4l4/dyn_cut2e-6_w8/results", w=f"w/ss_10_{jp}.csv", L=10,
                              nodes=GXM, labels=GXML, ref="dimer" if jp == "0.63" else None,
                              title=f"10×10 Shastry–Sutherland, J′/J = {jp}, p4g-projected RBM, 2e-6 + w8"
                                    + (" (state fails its check: var/N 13, ⟨S²⟩ 1.0)" if jp == "0.72" else ""))

LATDIR = {"j1j2": "j1j2", "ss": "shastry_sutherland", "bilayer": "bilayer", "square": "square"}
def figdir(name):
    """per-lattice figure folder inside protocol_bands/ (j1j2/, shastry_sutherland/, bilayer/, square/)"""
    d = os.path.join(H, LATDIR[name.split("_")[0]]); os.makedirs(d, exist_ok=True); return d

def path_points(L, nodes):
    """L×L-grid momenta on the polyline `nodes` (any periodic image), with arc length; representatives in [0, 2π)."""
    x0, ticks, pts, xs = 0.0, [0.0], [], []
    for a, b in zip(nodes[:-1], nodes[1:]):
        a, b = np.array(a, float), np.array(b, float); seg = np.linalg.norm(b - a); sel = []
        for m in range(L):
            for n in range(L):
                k = 2 * PI * np.array([m, n]) / L
                for img in (k, k - [2 * PI, 0], k - [0, 2 * PI], k - [2 * PI, 2 * PI]):
                    s = np.dot(img - a, b - a) / seg ** 2
                    if -1e-9 <= s <= 1 + 1e-9 and np.linalg.norm(a + s * (b - a) - img) < 1e-7: sel.append((round(s, 9), (m, n)))
        for s, mn in sorted(set(sel)):
            if xs and np.isclose(x0 + s * seg, xs[-1]): continue
            pts.append(mn); xs.append(x0 + s * seg)
        x0 += seg; ticks.append(x0)
    return pts, np.array(xs), ticks

def load_tasks(res, ch, N):
    out = []
    for f in sorted(glob.glob(os.path.join(res, f"nqs_corr_{ch}_*_t1_s*.csv"))):
        q = pd.read_csv(f)
        for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
        q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
        q = q[q.time <= TMAX + 1e-9].drop_duplicates(["time", "site"], keep="last")
        if q.empty or q.time.max() < TMAX - 1e-9: continue                      # only tasks that reach t·J = 1.2
        p = q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")
        out.append(p.reindex(columns=range(1, N + 1)).values)
    ts = np.round(np.arange(0, TMAX + 1e-9, 0.05), 4)
    return ts, np.array(out)

def signals(name):
    c = SYS[name]; W = pd.read_csv(os.path.join(H, c["w"])); N = W.site.max(); L = c["L"]
    ts, X = load_tasks(c["res"], "xtx", N); _, Z = load_tasks(c["res"], "ztz", N)
    print(f"{name}: {len(X)} xtx and {len(Z)} ztz tasks reach t·J = {4 * TMAX:.1f}")
    pts, xs, ticks = path_points(L, c["nodes"]); rng = np.random.default_rng(5)
    Wm = {(m, n): g.sort_values("site") for (m, n), g in W.groupby(["m", "n"])}
    wv = {mn: (Wm[mn].wre + 1j * Wm[mn].wim).values for mn in set(pts)}
    rows = []
    for b in range(NB + 1):
        ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        Cb = (2 * X[ix].mean(0) + Z[iz].mean(0)) / 3
        for mn in sorted(set(pts)):
            kx, ky = Wm[mn].kx.iloc[0], Wm[mn].ky.iloc[0]; s = Cb @ wv[mn]
            rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, s)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(OUT, f"{name}_signals.csv"), index=False)
    return len(X), len(Z)

def fits(name):
    for tm, tj in ((0.25, "1.0"), (0.30, "1.2")):
        env = dict(os.environ, SIG=f"{name}_signals.csv", OTAG=f"{name}_tJ{tj}", TMAX=str(tm))
        subprocess.run(["julia", f"--project={JENV}", "-t", "8", os.path.join(OUT, "psd_rank2_boot.jl")], env=env, check=True,
                       cwd=OUT, stdout=subprocess.DEVNULL)

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= WMIN).values & (g.omega > 0.05).values].sort_values("omega")
    return c.omega.iloc[0] if len(c) else np.nan
WMIN = 0.20

def lowest_soft(g):
    """soft mode (user 2026-11-23: plot its value, not 0): lowest pole with >= WMIN of the weight at w > -0.5 J (no 0.05 J floor)"""
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= WMIN).values & (g.omega > -0.5).values].sort_values("omega")
    return c.omega.iloc[0] if len(c) else np.nan

def ref_lines(c, kx, ky):
    k = (kx if kx <= PI + 1e-9 else kx - 2 * PI, ky if ky <= PI + 1e-9 else ky - 2 * PI)
    if c["ref"] == "lanczos":
        for kk, v in LANCZOS6.items():
            for img in ((kk[0], kk[1]), (kk[1], kk[0]), (-kk[0], kk[1]), (kk[0], -kk[1]), (-kk[1], kk[0]), (kk[1], -kk[0]), (-kk[0], -kk[1]), (-kk[1], -kk[0])):
                if np.allclose(np.mod(img, 2 * PI), np.mod(k, 2 * PI), atol=1e-6): return v
    return []

def dimer_lines(c, name, pts, kof):
    """0.63: the exact dimer-product state contracted with the same W(t) (ss_bands.jl 'exact' output *_exact_sq.csv),
    fitted exactly like the sampled data (rank 2, t·J ≤ 1.0), lowest line per path momentum."""
    f = f"{CR}/ShastrySutherland/analysis/ss{c['L']}_jp0.63_exact_sq.csv"
    if not os.path.isfile(f): return [np.nan] * len(pts)
    s = pd.read_csv(f); s["t"] = s.t.round(4); rows = []
    for mn in sorted(set(pts)):
        g = s[(s.m == mn[0]) & (s.n == mn[1])].sort_values("t"); kx, ky = kof[mn]
        rows += [(c["L"], kx, ky, 0, t, re, im) for t, re, im in zip(g.t, g.Re, g.Im)]
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(OUT, f"{name}_exact_signals.csv"), index=False)
    env = dict(os.environ, SIG=f"{name}_exact_signals.csv", OTAG=f"{name}_exact_tJ1.0", TMAX="0.25")
    subprocess.run(["julia", f"--project={JENV}", "-t", "4", os.path.join(OUT, "psd_rank2_boot.jl")], env=env, check=True, cwd=OUT, stdout=subprocess.DEVNULL)
    p = pd.read_csv(os.path.join(OUT, "poles", f"{name}_exact_tJ1.0_boot_r2.csv"))
    out = []
    for mn in pts:
        kx, ky = kof[mn]; g = p[np.isclose(p.kx, kx) & np.isclose(p.ky, ky)]
        out.append(np.nan if mn == (0, 0) or g.empty else lowest(g))
    return out

def plot(name):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LogNorm
    c = SYS[name]; L = c["L"]; pts, xs, ticks = path_points(L, c["nodes"])
    S = pd.read_csv(os.path.join(OUT, f"{name}_signals.csv")); S["t"] = S.t.round(4)
    P = {tj: pd.read_csv(os.path.join(OUT, "poles", f"{name}_tJ{tj}_boot_r2.csv")) for tj in ("1.0", "1.2")}
    W = pd.read_csv(os.path.join(H, c["w"])); kof = {(m, n): (g.kx.iloc[0], g.ky.iloc[0]) for (m, n), g in W.groupby(["m", "n"])}
    rows = []; S0 = S[(S.t == 0) & (S.real == 0)]; smax = np.abs(S0.Re).max()
    resolvable = lambda Sk, sd: abs(Sk) > max(3 * sd, 0.01 * smax)                 # S(k) above its noise: a line can be read
    for (mn, x) in zip(pts, xs):
        kx, ky = kof[mn]; s0 = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky) & (S.t == 0)]
        Sk = s0[s0.real == 0].Re.iloc[0]
        r = dict(m=mn[0], n=mn[1], kx=kx, ky=ky, x=x, S=Sk, S_sd=s0[s0.real > 0].Re.std())
        for tj, p in P.items():
            g = p[np.isclose(p.kx, kx) & np.isclose(p.ky, ky)]
            if not resolvable(Sk, r["S_sd"]) or g.empty or mn == (0, 0): r[f"w{tj}"] = r[f"sd{tj}"] = np.nan; continue   # Γ: zero for a singlet
            b = np.array([lowest(gb) for _, gb in g[g.real > 0].groupby("real")]); b = b[np.isfinite(b)]
            r[f"w{tj}"] = lowest(g[g.real == 0]); r[f"sd{tj}"] = b.std() if len(b) > 5 else np.nan
        rows.append(r)
    D = pd.DataFrame(rows); D["z"] = (D["w1.2"] - D["w1.0"]) / np.hypot(D["sd1.0"], D["sd1.2"])
    D.to_csv(os.path.join(OUT, f"{name}_lines.csv"), index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    # ---------- frequency–momentum map
    OM = np.linspace(0, 4.0 if name.startswith("j1j2") else 3.0, 300); SIG = 0.10
    Z = np.full((len(OM), len(pts)), np.nan); p0 = P["1.0"][P["1.0"].real == 0]
    for i, mn in enumerate(pts):
        kx, ky = kof[mn]; g = p0[np.isclose(p0.kx, kx) & np.isclose(p0.ky, ky)]; g = g[g.weight > 0]
        if len(g) and resolvable(D.S.iloc[i], D.S_sd.iloc[i]) and mn != (0, 0):
            Z[:, i] = sum(w * np.exp(-0.5 * ((OM - o) / SIG) ** 2) / (np.sqrt(2 * PI) * SIG) for o, w in zip(g.omega, g.weight))
    fig, (a, w_) = plt.subplots(2, 1, figsize=(9.5, 7.6), sharex=True, gridspec_kw={"height_ratios": [2.2, 1], "hspace": 0.07})
    e = np.concatenate([[xs[0] - (xs[1] - xs[0]) / 2], (xs[1:] + xs[:-1]) / 2, [xs[-1] + (xs[-1] - xs[-2]) / 2]])
    oe = np.concatenate([OM - (OM[1] - OM[0]) / 2, [OM[-1] + (OM[1] - OM[0]) / 2]])
    vmax = np.nanmax(Z); im = a.pcolormesh(e, oe, Z, cmap="magma", norm=LogNorm(vmin=vmax * 1e-3, vmax=vmax), shading="flat")
    fig.colorbar(im, ax=[a, w_], pad=0.01, fraction=0.04, label="S(k, ω), rank-2 PSD-Prony, t ≤ 0.25 (Gaussian σ = 0.1 J)")
    for tj, mk, col, off in (("1.0", "o", "#56B4E9", -0.03), ("1.2", "s", "#F0E442", 0.03)):
        a.errorbar(D.x + off, D[f"w{tj}"], yerr=D[f"sd{tj}"], fmt=mk + "-", color=col, ms=5, lw=1.3, capsize=2, mec="k", mew=0.4,
                   label=f"lowest line, t ≤ {TCODE[tj]} (task-bootstrap σ)")
    if c["ref"] == "lanczos":
        first = True
        for i, mn in enumerate(pts):
            for v in ref_lines(c, *kof[mn]):
                a.plot(xs[i], v, "D", ms=7, mfc="none", mec="#ffffff", mew=1.4, label="exact Lanczos, same 36 sites (Ferrari & Becca 2018)" if first else None); first = False
    if c["ref"] in ("vmc02", "vmc03", "vmc045", "vmc05"):
        sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis")); from fb_path import arcpos
        FB = pd.read_csv("/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/ferrari_becca_2018_fig3_peaks.csv")
        VJ = {"vmc02": (0.0, 0.3), "vmc03": (0.3,), "vmc045": (0.45,), "vmc05": (0.45, 0.55)}[c["ref"]]   # digitized J2 values available
        for j2, ls in zip(VJ, ((0, (5, 3)), (0, (1, 1.5)))):
            ap = c.get("arcpos", arcpos)   # a system on another path (e.g. Γ–X–M–Γ) passes its own k → arc-length map
            d = FB[(FB.J2 == j2) & (FB.kind == "magnon")].copy(); d["x"] = [ap(p, q) for p, q in zip(d.kx, d.ky)]
            d = d[~((d.m == 0) & (d.n == 0))].dropna(subset=["x"]).sort_values("x")   # M kept (22×22: ω(M) ≈ 0 at J2 ≥ 0.45)
            a.plot(d.x, d.omega, color="w", lw=1.2, ls=ls, label=f"VMC 22×22, J2 = {j2:g} (Ferrari & Becca 2018, digitized)")
    if c["ref"] == "dimer":
        ex = dimer_lines(c, name, pts, kof)
        a.plot(xs, ex, "D", ms=7, mfc="none", mec="#ffffff", mew=1.4, label="exact dimer state, same W(t), t·J ≤ 1.0 (no sampling)")
        D["exact"] = ex; D.to_csv(os.path.join(OUT, f"{name}_lines.csv"), index=False)
    a.set_ylim(OM[0], OM[-1]); a.set_ylabel("ω / J"); a.legend(fontsize=7.5, loc="upper right", framealpha=0.85)
    a.set_title(c["title"] + " — lowest line, fit window t ≤ 0.25", loc="left", fontsize=9.5)
    w_.errorbar(D.x, D.S, yerr=D.S_sd, fmt="o-", color="#0072B2", ms=4, lw=1.2, capsize=2); w_.set_ylabel("S(k) = C(k, 0)")
    w_.set_xticks(ticks); w_.set_xticklabels(c["labels"]); w_.grid(alpha=0.25)
    for t_ in ticks: a.axvline(t_, color="w", lw=0.4, alpha=0.5)
    fig.savefig(os.path.join(figdir(name), f"fig_{name}_freq_momentum.png"), dpi=160, bbox_inches="tight"); plt.close(fig)
    # ---------- correlation functions: data and rank-2 extension from the t·J ≤ 1.0 window
    good, seen = [], set()
    for i in range(len(pts)):
        if resolvable(D.S.iloc[i], D.S_sd.iloc[i]) and pts[i] != (0, 0) and pts[i] not in seen: good.append(i); seen.add(pts[i])
    nc = 4; nr = int(np.ceil(len(good) / nc)); fig, ax = plt.subplots(nr, nc, figsize=(3.1 * nc, 2.3 * nr), sharex=True, sharey=True, squeeze=False)
    tt = np.linspace(0, 1.0, 300)
    for a_, i in zip(ax.flat, good):
        kx, ky = kof[pts[i]]; g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
        piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
        r = piv.div(piv[0.0], axis=0); m = np.real(r.loc[0].values); sd = np.real(r.loc[1:].values).std(axis=0)
        a_.axvspan(0, 0.25, color="#ece9e1", zorder=0)
        a_.errorbar(np.array(r.columns), m, yerr=sd, fmt="o", ms=3, color="#0072B2", capsize=1.5, zorder=3, label="data (task-bootstrap σ)")
        q = p0[np.isclose(p0.kx, kx) & np.isclose(p0.ky, ky)]
        if len(q):
            ce = sum(w * np.exp(-1j * o * 4 * tt) for o, w in zip(q.omega, q.weight))   # ω in J, t code time: phase ω·4t
            a_.plot(tt[tt <= 0.32], np.real(ce / ce[0])[tt <= 0.32], color="#D55E00", lw=1.2, label="rank-2 extension (fit t ≤ 0.25)")
        a_.axhline(0, color="#bbb", lw=0.6); a_.set_title(f"k = ({kx / PI:.2f}, {ky / PI:.2f})π, ω₀ = {D[f'w1.0'].iloc[i]:.2f} J", fontsize=8)
        a_.grid(alpha=0.2)
    for a_ in ax.flat[len(good):]: a_.axis("off")
    for a_ in ax[-1]: a_.set_xlabel("t (code time; fit window t ≤ 0.25 shaded)")
    for a_ in ax[:, 0]: a_.set_ylabel("Re C(k,t)/C(k,0)")
    h, l = ax.flat[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=8)
    fig.suptitle(c["title"] + ": correlation functions (shaded: fit window)", y=1.0, fontsize=9.5)
    fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(os.path.join(figdir(name), f"fig_{name}_correlations.png"), dpi=140); plt.close(fig)
    print(f"{name}: lowest line t·J 1.0 vs 1.2: max |z| {np.nanmax(np.abs(D.z)):.1f}, rms {np.sqrt(np.nanmean(D.z ** 2)):.2f}")
    return D

if __name__ == "__main__":
    step, names = sys.argv[1], sys.argv[2:] or list(SYS)
    import shutil; src_ = os.path.join(H, "..", "j1j2_analysis", "psd_rank2_boot.jl")
    if os.path.isfile(src_): shutil.copy(src_, os.path.join(OUT, "psd_rank2_boot.jl"))   # else keep out/psd_rank2_boot.jl
    for n in names:
        if step in ("signals", "run"): signals(n)
        if step in ("fits", "run"): fits(n)
        if step in ("plot", "run"): plot(n)
