#!/usr/bin/env python3
"""tdvp_vs_pp.py -- 8×8 square Heisenberg (Pauli units, J2 = 0): TDVP-NQS (NetKet, Quartz 12935722 `tdvp` and 12935723
`schmitt`, one seed, 4096 samples, RK4 dt = 0.005) against PP-NQS (same alpha = 8 C4v RBM class, stored W(t) 1e-6 + w8,
19 chunks x 10k samples) and PP-QMC (same W(t), VB projector QMC, 40 tasks x 5000 samples). TDVP measured C^zz only, so all
three are compared on the zz channel alone, C_j(t) = <Z_j(t) Z_1>, source site 1, t = 0, 0.05, ..., 0.30.

    python3 tdvp_vs_pp.py            -> analysis/{site_compare.csv, *_signals.csv, poles/*, bands.csv, summary.txt},
                                        fig_tdvp_vs_pp_8x8.{png,pdf}
Error bars: chunk/task bootstrap (200 replicas) for PP-NQS and PP-QMC; TDVP is a single trajectory (no error bar).
Lines: rank-2 PSD-Prony on t <= 0.30 (psd_rank2_boot.jl), lowest pole carrying >= 20 % of the weight (protocol).
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "analysis"); os.makedirs(os.path.join(A, "poles"), exist_ok=True)
FS = os.path.expanduser("~/arnab/workspace/NQS-PP-study/manuscript/figure_scripts")
sys.path.insert(0, os.path.join(FS, "j1j2_analysis")); sys.path.insert(0, os.path.join(FS, "protocol_bands"))
from fb_path import fb_path
import paper_style as ps
L, N, TMAX, NB = 8, 64, 0.30, 200
NQSD = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/s2_test")
QMCD = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261114/square_8x8_qmc/qmc_results")
GEO_PP = os.path.join(H, "analysis", "pp_geometry.csv")            # PP-NQS / PP-QMC site order (x-major), copied from the 8x8 runs
JL = os.path.join(FS, "heisenberg_sizes", "ppqmc8", "psd_rank2_boot.jl")
TAG = "out_L8_J20.0_dt0.005_ns4096"

def load_pp(f):
    q = pd.read_csv(f)
    for c in ("time", "site", "Re", "Im"): q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q.dropna(subset=["time", "site", "Re", "Im"]); q["time"] = q.time.round(4); q["site"] = q.site.astype(int)
    q = q[q.time <= TMAX + 1e-9].drop_duplicates(["time", "site"], keep="last")
    return q.pivot(index="time", columns="site", values="Re") + 1j * q.pivot(index="time", columns="site", values="Im")

def tasks(files):
    ps_ = [load_pp(f) for f in files]; ps_ = [p for p in ps_ if len(p) and p.index.max() >= TMAX - 1e-9]
    ts = ps_[0].index.values; return ts, np.array([p.loc[ts, range(1, N + 1)].values for p in ps_])

def load_tdvp(drv):
    q = pd.read_csv(os.path.join(H, f"{TAG}_{drv}_corr.csv")); q["t"] = q.t.round(4)
    C = q.pivot(index="t", columns="site", values="re") + 1j * q.pivot(index="t", columns="site", values="im")
    g = pd.read_csv(os.path.join(H, f"{TAG}_{drv}_geometry.csv")).set_index("site")
    return C.index.values, C[range(1, N + 1)].values, g.loc[range(1, N + 1), "x"].values, g.loc[range(1, N + 1), "y"].values

def disp_key(x, y):
    """displacement (dx, dy) from the source, folded to the minimal image"""
    f = lambda d: int(round(d)) % L if int(round(d)) % L <= L // 2 else int(round(d)) % L - L
    return (f(x), f(y))

def signals():
    gp = pd.read_csv(GEO_PP).set_index("site"); xp, yp = gp.loc[range(1, N + 1), "x"].values, gp.loc[range(1, N + 1), "y"].values
    pts = list(dict.fromkeys(fb_path(L)[0])); rng = np.random.default_rng(5); site = {}
    src = {"ppnqs": sorted(glob.glob(os.path.join(NQSD, "L8w8_t0.4_c*", "ztz.csv"))),
           "ppqmc": sorted(glob.glob(os.path.join(QMCD, "nqs_corr_ztz_*_vbqmc_t1_s*.csv")))}
    out = {}
    for m, fs in src.items():
        ts, Z = tasks(fs); print(f"{m}: {len(Z)} ztz tasks, t <= {ts[-1]}")
        reps = [Z.mean(0)] + [Z[rng.integers(0, len(Z), len(Z))].mean(0) for _ in range(NB)]
        out[m] = (ts, reps, xp, yp, len(Z))
    for drv in ("tdvp", "schmitt"):
        ts, C, x, y = load_tdvp(drv); out[drv] = (ts, [C], x, y, 1)
    # momentum signals on the Ferrari-Becca path
    for m, (ts, reps, x, y, _) in out.items():
        rows = []
        for b, Cb in enumerate(reps):
            for kx, ky in pts:
                c = Cb @ np.exp(1j * (kx * x + ky * y)); rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, c)]
        pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(A, f"{m}_signals.csv"), index=False)
    # real space, matched by displacement from the source
    rows = []
    for m, (ts, reps, x, y, n) in out.items():
        C0 = reps[0]; sd = np.std(np.real(reps[1:]), axis=0) if len(reps) > 1 else np.full(C0.shape, np.nan)
        sdi = np.std(np.imag(reps[1:]), axis=0) if len(reps) > 1 else np.full(C0.shape, np.nan)
        for i, t in enumerate(ts):
            for j in range(N):
                dx, dy = disp_key(x[j], y[j]); rows.append((m, t, dx, dy, C0[i, j].real, sd[i, j], C0[i, j].imag, sdi[i, j]))
    S = pd.DataFrame(rows, columns=["method", "t", "dx", "dy", "re", "sd", "im", "sd_im"]); S.to_csv(os.path.join(A, "site_compare.csv"), index=False)
    for m in out:
        subprocess.run(["julia", "-t", "6", JL], env={**os.environ, "SIG": os.path.join(A, f"{m}_signals.csv"),
                       "OTAG": os.path.join(A, "poles", m), "TMAX": f"{TMAX}"}, check=True, stdout=subprocess.DEVNULL)

def lowest(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum(); c = g[(f >= 0.20).values & (g.omega > 0.05).values].sort_values("omega")
    return c.omega.iloc[0] if len(c) else np.nan

KEY = lambda kx, ky: tuple(sorted((round(min(kx % (2 * np.pi), 2 * np.pi - kx % (2 * np.pi)), 6), round(min(ky % (2 * np.pi), 2 * np.pi - ky % (2 * np.pi)), 6))))
METH = ("ppqmc", "ppnqs", "tdvp", "schmitt")

def bands():
    pts = [k for k in dict.fromkeys(fb_path(L)[0]) if not (np.isclose(k[0], 0) and np.isclose(k[1], 0))]; rows = []
    for m in METH:
        p = pd.read_csv(os.path.join(A, "poles", f"{m}_boot_r2.csv")); s = pd.read_csv(os.path.join(A, f"{m}_signals.csv")); s0 = s[s.t == 0]
        for kx, ky in pts:
            g = p[np.isclose(p.kx, kx, atol=1e-5) & np.isclose(p.ky, ky, atol=1e-5)]
            b = np.array([lowest(gb) for _, gb in g[g.real > 0].groupby("real")]); b = b[np.isfinite(b)]
            sk = s0[np.isclose(s0.kx, kx, atol=1e-5) & np.isclose(s0.ky, ky, atol=1e-5)]
            rows.append(dict(method=m, kx=kx, ky=ky, key=KEY(kx, ky), omega=lowest(g[g.real == 0]), sd=b.std() if len(b) else np.nan,
                             S=sk[sk.real == 0].Re.iloc[0]))
    B = pd.DataFrame(rows).drop_duplicates(["method", "key"]); B.to_csv(os.path.join(A, "bands.csv"), index=False); return B

def plot(B, C):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    import protocol_bands as pb
    ps.apply(); S = pd.read_csv(os.path.join(A, "site_compare.csv"))
    COL = {"ppqmc": ps.REF, "ppnqs": ps.OURS, "tdvp": ps.ALT, "schmitt": ps.INK2}
    MK = {"ppqmc": "D", "ppnqs": "o", "tdvp": "^", "schmitt": "v"}
    LB = {"ppqmc": "PP-QMC (200k samples)", "ppnqs": "PP-NQS (190k samples)", "tdvp": "TDVP-NQS (4096 samples)",
          "schmitt": "TDVP-NQS, SNR-regularised (4096)"}
    fig = plt.figure(figsize=(ps.WIDTH_2COL, 5.0)); gs = fig.add_gridspec(2, 3, hspace=0.5, wspace=0.45)
    # (a) Re C^zz(k, t) / S_PP-QMC(k) at three momenta
    a = fig.add_subplot(gs[0, 0]); KS = [((np.pi, np.pi), "M", "-"), ((np.pi, 0.0), "X", "--"), ((np.pi / 2, np.pi / 2), r"$(\frac{\pi}{2},\frac{\pi}{2})$", ":")]
    sig = {m: pd.read_csv(os.path.join(A, f"{m}_signals.csv")) for m in METH}
    def ck(m, k):
        q = sig[m]; q = q[np.isclose(q.kx % (2 * np.pi), k[0] % (2 * np.pi), atol=1e-5) & np.isclose(q.ky % (2 * np.pi), k[1] % (2 * np.pi), atol=1e-5)]
        if q.empty: q = sig[m]; q = q[np.isclose(q.kx % (2 * np.pi), k[1] % (2 * np.pi), atol=1e-5) & np.isclose(q.ky % (2 * np.pi), k[0] % (2 * np.pi), atol=1e-5)]
        c0 = q[q.real == 0].set_index("t").Re; e = q[q.real > 0].groupby("t").Re.std() if (q.real > 0).any() else None
        return c0, e
    for k, lab, ls in KS:
        s0 = ck("ppqmc", k)[0].iloc[0]
        for m in METH:
            c0, e = ck(m, k)
            a.errorbar(c0.index, c0.values / s0, yerr=None if e is None else e.values / s0, fmt=ls, marker=MK[m], ms=3, lw=0.9, elinewidth=0.7, color=COL[m])
        a.plot([], [], ls, color=ps.INK2, lw=0.9, label=lab)
    a.set_xlabel(r"$t$"); a.set_ylabel(r"Re $C^{zz}(k,t)\,/\,S^{zz}_{\rm PP\text{-}QMC}(k)$"); a.set_xlim(0, 0.31); ps.panel(a, "a")
    a.legend(fontsize=6.0, loc="lower left", handlelength=2.2, frameon=True, framealpha=0.9, borderaxespad=0.3)
    # (b) deviation from PP-QMC, rms over the 64 sites, against PP-QMC's own error
    b = fig.add_subplot(gs[0, 1]); ref = S[S.method == "ppqmc"].set_index(["t", "dx", "dy"])
    for m in ("ppnqs", "tdvp", "schmitt"):
        q = S[S.method == m].set_index(["t", "dx", "dy"]); d = (q.re - ref.re).groupby("t").apply(lambda v: np.sqrt((v ** 2).mean()))
        b.semilogy(d.index, d.values, "-", marker=MK[m], ms=3.5, color=COL[m], label=LB[m])
    e = np.sqrt((ref.sd ** 2 + S[S.method == "ppnqs"].set_index(["t", "dx", "dy"]).sd ** 2).groupby("t").mean())
    b.semilogy(e.index, e.values, ":", color=ps.INK2, lw=1.0)
    b.text(0.15, e.values.min() * 0.6, "stat. error, PP-NQS ⊕ PP-QMC", fontsize=6.2, ha="center", va="top", color=ps.INK2); b.set_ylim(8e-4, 0.07)
    b.set_xlabel(r"$t$"); b.set_ylabel(r"rms$_j\,|C^{zz}_j - C^{zz}_{j,\rm PP\text{-}QMC}|$"); ps.panel(b, "b")
    # (c) energy of the evolving state (should be constant)
    c = fig.add_subplot(gs[0, 2])
    for m in ("tdvp", "schmitt"):
        st = pd.read_csv(os.path.join(H, f"{TAG}_{m}_steps.csv")); c.plot(st.t, 100 * (st.E_per_site / st.E_per_site.iloc[0] - 1), "-", marker=MK[m], ms=3.5, color=COL[m])
    c.axhline(0, color=ps.INK2, lw=0.8); c.set_xlabel(r"$t$"); c.set_ylabel(r"TDVP energy drift $\langle H\rangle_t/\langle H\rangle_0-1$ (%)", fontsize=7.5); ps.panel(c, "c")
    # (d) lowest line along Γ-X-M-Γ
    sub = gs[1, :].subgridspec(1, 3, width_ratios=[1.75, 1, 0.62], wspace=0.5)
    d_ = fig.add_subplot(sub[0]); gp, gx, gt = pb.path_points(L, pb.GXM)
    for m, off in zip(METH, (-0.045, -0.015, 0.015, 0.045)):
        lk = {r.key: r for _, r in B[B.method == m].iterrows()}; om, sd = [], []
        for mm, nn in gp:
            kx, ky = 2 * np.pi * mm / L, 2 * np.pi * nn / L
            if (mm % L, nn % L) == (0, 0): om.append(np.nan); sd.append(np.nan); continue
            r = lk.get(KEY(kx, ky)); om.append(r.omega if r is not None else np.nan); sd.append(r.sd if r is not None else np.nan)
        om, sd = np.array(om), np.array(sd); x = np.array(gx) + off
        d_.plot(x, om, "-", lw=1.0, color=COL[m]); d_.errorbar(x, om, yerr=np.where(np.isfinite(sd), sd, 0), fmt=MK[m], ms=3.8, capsize=1.5,
                                                              elinewidth=0.8, color=COL[m], mec="white", mew=0.3, label=LB[m])
    d_.set_xticks(gt); d_.set_xticklabels(pb.GXML); d_.set_xlim(gt[0], gt[-1]); d_.set_ylim(0, 3.2); d_.set_ylabel(r"lowest line $\omega/J$ (t ≤ 0.30)")
    ps.panel(d_, "d"); h_, l_ = d_.get_legend_handles_labels()
    fig.legend(h_, l_, loc="upper center", ncol=4, fontsize=7, frameon=False, bbox_to_anchor=(0.5, 1.0))
    # (e) cumulative core-hours of the dynamics to t. TDVP with 190k samples is an estimate: per step the sample-dependent work
    # (sampling, local energies, building the QGT, O(N_s N_p^2)) scales with N_s, the solve, O(N_p^3), does not. At N_s = 4096 and
    # N_p = 4736 the two are comparable, so the 190k cost lies between 0.5 + 0.5 r (half the 4096 run fixed) and r (all of it
    # scaling), r = 190000/4096 = 46.4.
    e_ = fig.add_subplot(sub[1]); r = 190000 / 4096
    st = pd.read_csv(os.path.join(H, f"{TAG}_tdvp_steps.csv")); st = st[st.t > 0]; ch = st.wall_s.values * 64 / 3600
    e_.fill_between(st.t, ch * (0.5 + 0.5 * r), ch * r, color=COL["tdvp"], alpha=0.35, lw=0.8, ls="--", edgecolor=COL["tdvp"], label="TDVP, 190k samples (estimate)")
    e_.semilogy(st.t, ch, "-", marker=MK["tdvp"], ms=3.5, color=COL["tdvp"], label="TDVP, 4096 samples")
    st2 = pd.read_csv(os.path.join(H, f"{TAG}_schmitt_steps.csv")); st2 = st2[st2.t > 0]
    e_.semilogy(st2.t, st2.wall_s * 64 / 3600, "-", marker=MK["schmitt"], ms=3.5, color=COL["schmitt"], label="TDVP SNR, 4096 samples")
    cum = C["_cum"]
    e_.semilogy(cum.index, cum.values * 190000 / 3600, "-", marker=MK["ppnqs"], ms=3.5, color=COL["ppnqs"], label="PP-NQS, 190k samples")
    e_.semilogy(cum.index, cum.values * 4096 / 3600, "--", marker=MK["ppnqs"], ms=3.5, mfc="white", color=COL["ppnqs"], label="PP-NQS, 4096 samples")
    e_.set_xlabel(r"$t$"); e_.set_ylabel(r"core-hours, $C^{zz}$ up to $t$"); e_.set_ylim(0.1, 1e5); e_.set_xlim(0.04, 0.31)
    lx = fig.add_subplot(sub[2]); lx.axis("off"); h_, l_ = e_.get_legend_handles_labels()
    lx.legend(h_, l_, loc="center left", fontsize=6.0, handlelength=1.8, frameon=False, title="(e) cost", title_fontsize=6.4); ps.panel(e_, "e")
    print(f"TDVP 190k estimate to t=0.30: {ch[-1] * (0.5 + 0.5 * r):.0f}-{ch[-1] * r:.0f} core-h; PP-NQS 190k {cum.values[-1] * 190000 / 3600:.0f} core-h")
    for ext in ("png", "pdf"): fig.savefig(os.path.join(H, f"fig_tdvp_vs_pp_8x8.{ext}"), dpi=220, bbox_inches="tight")

def cost():
    """core-hours for C^zz(t <= 0.30) from one source: TDVP (64 cores allocated x evolution wall) and PP-NQS contraction
    (measured core-s per sample per step, zz channel only, summed to t = 0.30) at 4096 and 190k samples"""
    sys.path.insert(0, os.path.join(FS, "protocol_bands")); import paper_figures_extra as pe
    T = pd.concat([pd.read_csv(f) for f in glob.glob(f"{pe.H8}/cutoff/8x8/results/timing_ztz_8x8_cut1e-6_w8_a8_s*.csv") if os.path.getsize(f) > 50])
    T["t"] = T.t.round(3); T = T[(T.t > 0) & (T.t <= TMAX + 1e-9)].drop_duplicates(["t", "samples", "contract_s"])
    pt = T.groupby("t")[["contract_s", "threads", "samples"]].apply(lambda q: (q.contract_s * q.threads / q.samples).median()); per = pt.sum()
    return {"_cum": pt.cumsum(), "TDVP (64 cores)": 43807.4 * 64 / 3600, "TDVP SNR (64 cores)": 39067.3 * 64 / 3600,
            "PP-NQS, 4096 samples": per * 4096 / 3600, "PP-NQS, 190k samples": per * 190000 / 3600, "_per": per}

if __name__ == "__main__":
    if not os.path.isfile(os.path.join(A, "poles", "schmitt_boot_r2.csv")) or "--redo" in sys.argv: signals()
    B = bands(); C = cost(); plot(B, C); per = C.pop("_per"); C.pop("_cum")
    with open(os.path.join(A, "summary.txt"), "w") as f:
        S = pd.read_csv(os.path.join(A, "site_compare.csv")); ref = S[S.method == "ppqmc"].set_index(["t", "dx", "dy"])
        f.write(f"PP-NQS zz contraction: {per:.1f} core-s per sample summed to t = {TMAX}\n")
        for k, v in C.items(): f.write(f"cost {k}: {v:.1f} core-h\n")
        for m in ("ppnqs", "tdvp", "schmitt"):
            q = S[S.method == m].set_index(["t", "dx", "dy"]); dd = (q.re - ref.re); z = dd / np.sqrt(ref.sd ** 2 + q.sd.fillna(0) ** 2)
            for t, g in dd.groupby("t"):
                if t == 0: continue
                zz = z.loc[t]; f.write(f"{m:8s} t={t:.2f}: rms|Δ| {np.sqrt((g ** 2).mean()):.4f} max|Δ| {g.abs().max():.4f} rms z {np.sqrt((zz ** 2).mean()):.2f}\n")
        P = B.pivot_table(index="key", columns="method", values="omega"); Sd = B.pivot_table(index="key", columns="method", values="sd")
        f.write("\nlowest line (J), t <= 0.30, zz only\n" + pd.concat([P[list(METH)].round(3), Sd[["ppqmc", "ppnqs"]].round(3).add_suffix("_sd")], axis=1).to_string() + "\n")
        for m in ("ppnqs", "tdvp", "schmitt"):
            dd = (P[m] - P.ppqmc).abs(); f.write(f"{m}: |ω - ω_PP-QMC| median {dd.median():.3f} max {dd.max():.3f} J\n")
    print(open(os.path.join(A, "summary.txt")).read())
