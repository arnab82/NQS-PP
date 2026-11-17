#!/usr/bin/env python3
"""ppqmc_vs_ppnqs_8x8.py -- square Heisenberg 8×8: the same Pauli-propagated operator W(t) (1e-6 + w8) contracted with
two ground states: PP-NQS (C4v-projected complex RBM α = 8, 19 chunks × 10k samples, s2_test/L8w8_t0.4_c*) and PP-QMC
(valence-bond projector QMC with loop updates, 40 tasks × 5000 samples per channel, 2026-11-14). Error bars: task
bootstrap (chunks / tasks resampled, xx and zz channels independently). C_iso = (2 C_xx + C_zz)/3.

    python3 ppqmc_vs_ppnqs_8x8.py signals   -> ppqmc8/{nqs,qmc}_signals.csv (Ferrari–Becca path, NB replicas),
                                                ppqmc8/site_compare.csv (per site and t: both values, σ, z)
    (julia psd_rank2_boot.jl on both signal files, TMAX = 0.25 and 0.30)
    python3 ppqmc_vs_ppnqs_8x8.py plot      -> fig_ppqmc_vs_ppnqs_8x8.png, ppqmc8/bands_compare.csv
"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "ppqmc8"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(H, "..", "j1j2_analysis")); from fb_path import fb_path
NQSD = os.path.join(H, "s2_test"); NB = 200; TMAX = 0.30; L = 8; N = 64
QMCD = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261114/square_8x8_qmc/qmc_results")
GEO = os.environ.get("GEO", "/private/tmp/claude-501/-Users-arnab-arnab-workspace/c9d6586f-cec5-458c-ac57-660bee42a8a3/scratchpad/sq8_geom.csv")

def load(f):
    q = pd.read_csv(f)
    for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
    q = q[q.time <= TMAX + 1e-9].drop_duplicates(["time", "site"], keep="last")
    return q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")

def tasks(files):
    ps = [load(f) for f in files]; ps = [p for p in ps if len(p) and p.index.max() >= TMAX - 1e-9]
    ts = ps[0].index.values; return ts, np.array([p.loc[ts, range(1, N + 1)].values for p in ps])

def signals():
    src = {"nqs": {ch: sorted(glob.glob(os.path.join(NQSD, "L8w8_t0.4_c*", f"{ch}.csv"))) for ch in ("xtx", "ztz")},
           "qmc": {ch: sorted(glob.glob(os.path.join(QMCD, f"nqs_corr_{ch}_*_vbqmc_t1_s*.csv"))) for ch in ("xtx", "ztz")}}
    geo = pd.read_csv(GEO).set_index("site"); x = geo.loc[range(1, N + 1), "x"].values; y = geo.loc[range(1, N + 1), "y"].values
    pts = list(dict.fromkeys(fb_path(L)[0])); rng = np.random.default_rng(3); site = {}
    for m, fs in src.items():
        ts, X = tasks(fs["xtx"]); _, Z = tasks(fs["ztz"])
        print(f"{m}: {len(X)} xtx and {len(Z)} ztz tasks, t ≤ {ts[-1]}")
        C0 = (2 * X.mean(0) + Z.mean(0)) / 3
        reps = [C0] + [(2 * X[rng.integers(0, len(X), len(X))].mean(0) + Z[rng.integers(0, len(Z), len(Z))].mean(0)) / 3 for _ in range(NB)]
        site[m] = (ts, C0, np.std(np.real(reps[1:]), axis=0))
        rows = []
        for b, Cb in enumerate(reps):
            for kx, ky in pts:
                c = Cb @ np.exp(1j * (kx * x + ky * y))
                rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, c)]
        pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(OUT, f"{m}_signals.csv"), index=False)
    ts, Cn, sn = site["nqs"]; _, Cq, sq = site["qmc"]
    rows = [(t, j + 1, Cn[i, j].real, sn[i, j], Cq[i, j].real, sq[i, j]) for i, t in enumerate(ts) for j in range(N)]
    S = pd.DataFrame(rows, columns=["t", "site", "nqs", "nqs_sd", "qmc", "qmc_sd"])
    S["z"] = (S.qmc - S.nqs) / np.hypot(S.nqs_sd, S.qmc_sd).replace(0, np.nan)
    S.to_csv(os.path.join(OUT, "site_compare.csv"), index=False)
    for t, g in S[S.t > 0].groupby("t"):
        z = g.z.dropna(); print(f"t·J = {4 * t:.1f}: sites {len(z)}, rms z {np.sqrt((z ** 2).mean()):.2f}, max |z| {z.abs().max():.1f}, "
                               f"max |Δ| {np.abs(g.qmc - g.nqs).max():.4f}")

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= 0.20).values & (g.omega > 0.05).values].sort_values("omega")   # protocol: ≥ 20 %
    return c.omega.iloc[0] if len(c) else np.nan

def plot():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from fb_path import NLAB
    pts = [k for k in dict.fromkeys(fb_path(L)[0]) if not (np.isclose(k[0], 0) and np.isclose(k[1], 0))]   # Γ: S = 0 (singlet)
    rows = []
    for m in ("nqs", "qmc"):
        for tj in ("1.0", "1.2"):
            p = pd.read_csv(os.path.join(OUT, "poles", f"{m}_tJ{tj}_boot_r2.csv"))
            s = pd.read_csv(os.path.join(OUT, f"{m}_signals.csv")); s0 = s[s.t == 0]
            for i, (kx, ky) in enumerate(pts):
                g = p[np.isclose(p.kx, kx) & np.isclose(p.ky, ky)]
                b = np.array([lowest(gb) for _, gb in g[g.real > 0].groupby("real")]); b = b[np.isfinite(b)]
                sk = s0[np.isclose(s0.kx, kx) & np.isclose(s0.ky, ky)]
                rows.append(dict(method=m, tJ=tj, i=i, kx=kx, ky=ky, omega=lowest(g[g.real == 0]), sd=b.std() if len(b) else np.nan,
                                 S=sk[sk.real == 0].Re.iloc[0], S_sd=sk[sk.real > 0].Re.std()))
    B = pd.DataFrame(rows); B.to_csv(os.path.join(OUT, "bands_compare.csv"), index=False)
    # x axis: Γ → X → M → Γ (arc length, Γ at both ends). The fitted momenta lie on the Ferrari–Becca path; each point of
    # Γ–X–M–Γ is C4v-equivalent to one of them (key: sorted |k| components). Γ is not measured (singlet: C(Γ,t) = 0);
    # the band is drawn to ω = 0 there (Goldstone mode).
    sys.path.insert(0, os.path.join(H, "..", "protocol_bands")); import protocol_bands as pb
    gp, gx, gt = pb.path_points(L, pb.GXM)
    key = lambda kx, ky: tuple(sorted((round(min(kx % (2 * np.pi), 2 * np.pi - kx % (2 * np.pi)), 6), round(min(ky % (2 * np.pi), 2 * np.pi - ky % (2 * np.pi)), 6))))
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(2, 1, figsize=(7, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]}, squeeze=False)
    COL = {"nqs": "#0072B2", "qmc": "#D55E00"}; LBL = {"nqs": "PP-NQS (RBM α = 8, 190k samples)", "qmc": "PP-QMC (VB projector QMC, 200k samples)"}
    TC = {"1.0": "0.25", "1.2": "0.30"}
    for j, tj in enumerate(("1.2",)):                                      # fit window t ≤ 0.30 only (user, 2026-11-16)
        a, w = ax[0, j], ax[1, j]
        for m, off in (("nqs", -0.03), ("qmc", 0.03)):
            q = B[(B.method == m) & (B.tJ == tj)]; lk = {key(r.kx, r.ky): r for _, r in q.iterrows()}
            om, sd, S, Ssd = [], [], [], []
            for mm, nn in gp:
                kx, ky = 2 * np.pi * mm / L, 2 * np.pi * nn / L
                if (mm % L, nn % L) == (0, 0): om.append(0.0); sd.append(np.nan); S.append(np.nan); Ssd.append(np.nan); continue
                r = lk.get(key(kx, ky))
                om.append(r.omega if r is not None else np.nan); sd.append(r.sd if r is not None else np.nan)
                S.append(r.S if r is not None else np.nan); Ssd.append(r.S_sd if r is not None else np.nan)
            om, sd, S, Ssd = map(np.array, (om, sd, S, Ssd)); x = np.array(gx) + off; ok = np.isfinite(sd)
            a.plot(x, om, "-", lw=1.3, color=COL[m])
            a.errorbar(x[ok], om[ok], yerr=sd[ok], fmt="o", ms=5, capsize=2, lw=0, elinewidth=1, color=COL[m], label=LBL[m])
            a.plot(x[~ok], om[~ok], "o", ms=5.5, mfc="white", mec=COL[m], clip_on=False)
            okS = np.isfinite(S); w.errorbar(x[okS], S[okS], yerr=Ssd[okS], fmt="o-", ms=4, lw=1.1, capsize=2, color=COL[m])
        a.set_title(f"lowest line, PSD-Prony rank 2, t ≤ {TC[tj]} (open: Γ, ω → 0, not measured)", loc="left", fontsize=9.5)
        a.set_ylabel("ω / J"); a.set_ylim(0, 2.9); w.set_ylabel("S(k) = C(k, 0)")
        for a_ in (a, w):
            a_.set_xticks(gt); a_.set_xticklabels(pb.GXML); a_.set_xlim(gt[0], gt[-1]); a_.grid(alpha=0.25)
    h, l = ax[0, 0].get_legend_handles_labels(); ax[1, 0].legend(h, l, frameon=False, fontsize=8.5, loc="upper left")
    fig.suptitle("Square Heisenberg 8×8: one Pauli-propagated W(t) (1e-6 + w8),\ntwo ground states — task-bootstrap σ", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(os.path.join(H, "fig_ppqmc_vs_ppnqs_8x8.png"), dpi=150)
    for tj in ("1.0", "1.2"):
        a = B[(B.method == "nqs") & (B.tJ == tj)].set_index("i"); b = B[(B.method == "qmc") & (B.tJ == tj)].set_index("i")
        z = (b.omega - a.omega) / np.hypot(a.sd, b.sd)
        print(f"t ≤ {TC[tj]}: |Δω| max {np.nanmax(np.abs(b.omega - a.omega)):.3f} J, |z| max {np.nanmax(np.abs(z)):.1f}, rms {np.sqrt(np.nanmean(z ** 2)):.2f}")
    print(B.pivot_table(index=["i", "kx", "ky"], columns=["method", "tJ"], values="omega").round(3).to_string())

{"signals": signals, "plot": plot}[sys.argv[1]]()
