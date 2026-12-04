#!/usr/bin/env python3
"""compare4_v3.py -- TDVP-NQS against PP-NQS on 4x4 (J2 = 0 and 0.5), like for like (2026-11-19):
  * the SAME ground state: TDVP-NQS's own NetKet state (C4v RBM, alpha = 4), trained once and cached (tdvp_corr.py GS_CACHE);
  * the SAME time step: TDVP RK4 at dt = 0.005; PP = the untruncated Strang product at dt = 0.005 (trotterW_nqs.py; no truncation,
    retained norm 1); PP at dt = 0.05 (the production Trotter step) shown for the Trotter error;
  * the SAME samples: 4 independent runs x 2000 samples per time for both (TDVP: EVO_SEED 1-4; PP: 4 tasks), and exact sums;
  * reference: exact dynamics exp(-iHt) of the exact ground state (superres/exact4_window.py); window t <= 0.40.
Errors: bootstrap over the 4 runs.  Lines: rank-2 PSD-Prony on t <= 0.40, lowest pole with w > 0.05 J and >= 20 % weight.
    python3 compare4_v3.py -> compare4_v3_err.csv, compare4_v3_lines.csv, manuscript/figures/appendix/fig_tdvp_vs_ppnqs.{pdf,png}
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H); STUDY = os.path.dirname(B)
SR = os.path.join(STUDY, "manuscript", "figure_scripts", "protocol_bands", "superres")
sys.path.insert(0, os.path.join(STUDY, "manuscript", "figure_scripts", "protocol_bands")); import paper_style as ps
import matplotlib.pyplot as plt
ps.apply(); L = 4; TMAX = 0.40; NB = 100; rng = np.random.default_rng(11)
T4 = os.path.join(B, "tdvp"); EW = os.path.join(H, "exactW"); WORK = os.path.join(H, "v3_work"); os.makedirs(WORK, exist_ok=True)
tag = lambda j2: f"{int(round(10 * j2)):02d}"

def exact_sites(j2):
    d = pd.read_csv(os.path.join(SR, "exact4", f"win_j1j2_{tag(j2)}_exact_sites.csv")); d["t"] = d.t.round(2)
    return d[d.t <= TMAX + 1e-9].assign(C=lambda q: q.re + 1j * q.im)[["t", "dx", "dy", "C"]]

def tdvp_runs(j2, ns, drv):
    out = []
    for e in (1, 2, 3, 4):
        f = os.path.join(T4, f"out_L4_J2{j2}_dt0.005_ns{ns}_{drv}_e{e}_{'mccorr' if ns else 'corr'}.csv")
        g = f.replace("_mccorr", "_geometry").replace("_corr", "_geometry")
        if not (os.path.isfile(f) and os.path.isfile(g)): continue
        d = pd.read_csv(f); G = pd.read_csv(g).set_index("site"); x0, y0 = G.loc[1, "x"], G.loc[1, "y"]
        d["t"] = d.t.round(2); d["dx"] = ((d.site.map(G.x) - x0).round().astype(int)) % L; d["dy"] = ((d.site.map(G.y) - y0).round().astype(int)) % L
        d["C"] = d.re + 1j * d.im; out.append(d[d.t <= TMAX + 1e-9][["t", "dx", "dy", "C"]])
        if not ns: break
    return out or None

def pp_runs(j2, dt, state, mode):
    f = os.path.join(EW, f"trotterW_J2{tag(j2)}_dt{dt}_{state}.csv")
    if not os.path.isfile(f): return None
    d = pd.read_csv(f); d["t"] = d.t.round(2); d = d[d.t <= TMAX + 1e-9]; d["C"] = d.Re + 1j * d.Im
    if mode == "exact": return [d[d["mode"] == "exact_sums"][["t", "dx", "dy", "C"]]]
    return [g[["t", "dx", "dy", "C"]] for _, g in d[d["mode"].str.startswith("task")].groupby("mode")] or None

def mean_runs(runs, idx=None):
    rs = runs if idx is None else [runs[i] for i in idx]
    return pd.concat(rs).groupby(["t", "dx", "dy"]).C.mean().reset_index()

METH = {  # name: (loader, colour, marker, linestyle, filled)
    "TDVP-NQS, 4×2000 samples": (lambda j2: tdvp_runs(j2, 2000, "tdvp"), ps.ALT, "D", "-", True),
    "TDVP-NQS (SNR), 4×2000 samples": (lambda j2: tdvp_runs(j2, 2000, "schmitt"), ps.INK2, "v", "-", True),
    "PP-NQS, 4×2000 samples": (lambda j2: pp_runs(j2, 0.005, "tdvp_gs", "tasks"), ps.OURS, "o", "-", True),
    "TDVP-NQS, exact sums": (lambda j2: tdvp_runs(j2, 0, "tdvp"), ps.ALT, "D", ":", False),
    "PP-NQS, exact sums": (lambda j2: pp_runs(j2, 0.005, "tdvp_gs", "exact"), ps.OURS, "o", ":", False),
    "PP-NQS, exact sums, δt = 0.05": (lambda j2: pp_runs(j2, 0.05, "tdvp_gs", "exact"), ps.OURS, "s", "--", False),
}
DATA = {(j2, m): v[0](j2) for j2 in (0.0, 0.5) for m, v in METH.items()}

# ---------------------------------------------------------------- 1. C_j(t) error against the exact dynamics (bootstrap over runs)
rows = []
for j2 in (0.0, 0.5):
    ex = exact_sites(j2)
    for m in METH:
        runs = DATA[(j2, m)]
        if runs is None: continue
        reps = [mean_runs(runs)] + ([mean_runs(runs, rng.integers(0, len(runs), len(runs))) for _ in range(NB)] if len(runs) > 1 else [])
        errs = []
        for r in reps:
            q = r.merge(ex, on=["t", "dx", "dy"], suffixes=("", "_ex"))
            errs.append(q.groupby("t").apply(lambda g: np.sqrt(np.mean(np.abs(g.C - g.C_ex) ** 2)), include_groups=False))
        E = pd.concat(errs, axis=1)
        for t in E.index: rows.append(dict(J2=j2, method=m, t=t, err=E.loc[t, 0], sd=E.loc[t, 1:].std() if E.shape[1] > 1 else np.nan, nruns=len(runs)))
ERR = pd.DataFrame(rows); ERR.to_csv(os.path.join(H, "compare4_v3_err.csv"), index=False)
print(ERR.pivot_table(index="t", columns=["J2", "method"], values="err").round(4).to_string())

# ---------------------------------------------------------------- 2. lowest lines (rank 2, t <= 0.40), bootstrap over runs
KS = [(nx, ny) for nx in range(L) for ny in range(L)]
def momentum(d):
    out = []
    for nx, ny in KS:
        kx, ky = 2 * np.pi * nx / L, 2 * np.pi * ny / L
        s = d.assign(z=d.C * np.exp(1j * (kx * d.dx + ky * d.dy))).groupby("t").z.sum()
        out += [(kx, ky, t, v) for t, v in s.items()]
    return out
fold = lambda v: np.minimum(np.mod(v, 2 * np.pi), 2 * np.pi - np.mod(v, 2 * np.pi))
def fit(key, reps):
    f = os.path.join(WORK, f"sig_{key}.csv"); o = os.path.join(WORK, f"psd_{key}.csv")
    with open(f, "w") as fh:
        fh.write("L,kx,ky,real,t,Re,Im\n")
        for r, d in enumerate(reps):
            for kx, ky, t, v in momentum(d): fh.write(f"{L},{kx:.6f},{ky:.6f},{r},{t:.2f},{v.real:.10e},{v.imag:.10e}\n")
    subprocess.run(["julia", "-t", "4", os.path.join(SR, "psd_ranks_damp.jl")], check=True, capture_output=True,
                   env=dict(os.environ, SIG=f, OUT=o, TMAX=f"{TMAX:.2f}", RANKS="2", ETAS="0"))
    P = pd.read_csv(o); res = []
    for (kx, ky, r), g in P.groupby(["kx", "ky", "real"]):
        S_ = g.weight.sum()
        if S_ < 1e-6: continue
        k = g[(g.omega > 0.05) & (g.weight >= 0.2 * S_)].sort_values("omega")
        if len(k): res.append(dict(kx=fold(kx), ky=fold(ky), real=r, omega=k.omega.iloc[0]))
    R = pd.DataFrame(res); R["a"] = R[["kx", "ky"]].min(1).round(3); R["b"] = R[["kx", "ky"]].max(1).round(3)
    R = R.groupby(["a", "b", "real"]).omega.mean().reset_index().rename(columns={"a": "kx", "b": "ky"})
    c = R[R.real == 0].set_index(["kx", "ky"]).omega; s = R[R.real > 0].groupby(["kx", "ky"]).omega.std()
    return pd.DataFrame(dict(omega=c, sd=s)).reset_index()
EXL = pd.read_csv(os.path.join(SR, "exact4", "win_exact_lines.csv")); EXL["kx"] = EXL.kx.round(3); EXL["ky"] = EXL.ky.round(3)
X4R = pd.read_csv(os.path.join(SR, "exact4", "win_rank_lines.csv")); X4R = X4R[(X4R["rank"] == 2) & np.isclose(X4R["T"], TMAX)]
LINES = []
for j2 in (0.0, 0.5):
    for m in ("TDVP-NQS, 4×2000 samples", "TDVP-NQS (SNR), 4×2000 samples", "PP-NQS, 4×2000 samples", "TDVP-NQS, exact sums", "PP-NQS, exact sums"):
        runs = DATA[(j2, m)]
        if runs is None: continue
        reps = [mean_runs(runs)] + ([mean_runs(runs, rng.integers(0, len(runs), len(runs))) for _ in range(NB)] if len(runs) > 1 else [])
        F = fit(f"{tag(j2)}_{abs(hash(m)) % 10 ** 8}", reps); F["J2"] = j2; F["method"] = m; LINES.append(F)
LN = pd.concat(LINES).merge(EXL[["J2", "kx", "ky", "omega_low"]], on=["J2", "kx", "ky"])
LN = LN.merge(X4R[["J2", "kx", "ky", "omega"]].rename(columns={"omega": "omega_exsig"}), on=["J2", "kx", "ky"])
LN["dev_sig"] = LN.omega - LN.omega_exsig; LN.to_csv(os.path.join(H, "compare4_v3_lines.csv"), index=False)
print(LN.pivot_table(index=["J2", "kx", "ky"], columns="method", values="dev_sig").round(3).to_string())
print(LN.groupby(["J2", "method"]).dev_sig.apply(lambda v: f"median |dev| {np.median(np.abs(v)):.3f}  max {np.max(np.abs(v)):.3f}").to_string())

# ---------------------------------------------------------------- 3. figure
fig = plt.figure(figsize=(ps.WIDTH_2COL, 5.2)); G = fig.add_gridspec(2, 3, hspace=0.6, wspace=0.5)
ax = [fig.add_subplot(G[0, k]) for k in range(3)] + [fig.add_subplot(G[1, k]) for k in range(2)]
for k, j2 in enumerate((0.0, 0.5)):
    a = ax[k]
    for m, (_, col, mk, ls, fill) in METH.items():
        q = ERR[(ERR.J2 == j2) & (ERR.method == m)].sort_values("t")
        if not len(q): continue
        if q.sd.notna().any(): a.errorbar(q.t, q.err, q.sd, fmt=mk + ls, color=col, ms=3.6, lw=1.1, capsize=2, mfc=col if fill else "white", label=m)
        else: a.plot(q.t, q.err, mk + ls, color=col, ms=3.6, lw=1.1, mfc=col if fill else "white", label=m)
    a.set_xlabel(r"$t$"); a.set_ylabel(r"rms$_j\,|C^{zz}_j-C^{zz}_{j,\rm exact}|$" if k == 0 else ""); a.set_ylim(0, None)
    a.set_title(rf"$4\times4$, $J_2={j2:g}$: $C^{{zz}}_j(t)$ error", loc="left", fontsize=8.5); ps.panel(a, "ab"[k])
a = ax[2]
CONV2 = os.environ.get("CONV2") == "1"   # user 2026-12-03: (c) follows the caption -- filled/solid = sampled, open/dotted = exact sums; legend off the data
for j2, col in ((0.0, ps.INK2), (0.5, ps.ALT)):
    s = pd.read_csv(os.path.join(T4, f"out_L4_J2{j2}_dt0.005_ns0_tdvp_e1_steps.csv"))
    if CONV2: a.plot(s.t, 1 - s.fidelity_vs_exact, "o:", color=col, ms=3.4, lw=1.0, mfc="white", label=rf"$J_2={j2:g}$, exact sums")
    else: a.plot(s.t, 1 - s.fidelity_vs_exact, "o-", color=col, ms=3.4, lw=1.1, label=rf"$J_2={j2:g}$, exact sums")
    fs = [pd.read_csv(f) for f in sorted(glob.glob(os.path.join(T4, f"out_L4_J2{j2}_dt0.005_ns2000_tdvp_e*_steps.csv")))]
    if fs:
        q = pd.concat(fs).groupby("t").fidelity_vs_exact.agg(["mean", "std"]).reset_index()
        if CONV2: a.errorbar(q.t, 1 - q["mean"], q["std"], fmt="o-", color=col, ms=3.4, lw=1.1, capsize=2, label=rf"$J_2={j2:g}$, 4×2000 samples")
        else: a.errorbar(q.t, 1 - q["mean"], q["std"], fmt="o:", color=col, ms=3.4, lw=1.0, mfc="white", capsize=2, label=rf"$J_2={j2:g}$, 4×2000 samples")
a.set_xlabel(r"$t$"); a.set_ylabel(r"$1-F$, TDVP state vs exact")
if CONV2: a.legend(loc="upper left", fontsize=5.6, frameon=False, handlelength=1.6, borderaxespad=0.2)
else: a.legend(loc="upper left", fontsize=6.0)
a.set_title(r"TDVP infidelity ($\delta t=0.005$)", loc="left", fontsize=8.5); ps.panel(a, "c")
PATH = [(0.0, 1.571), (0.0, 3.142), (1.571, 3.142), (3.142, 3.142), (1.571, 1.571)]; PL = [r"$(\frac{\pi}{2},0)$", "X", r"$(\pi,\frac{\pi}{2})$", "M", r"$(\frac{\pi}{2},\frac{\pi}{2})$"]
LSTY = {"TDVP-NQS, 4×2000 samples": (ps.ALT, "D", True), "TDVP-NQS (SNR), 4×2000 samples": (ps.INK2, "v", True), "PP-NQS, 4×2000 samples": (ps.OURS, "o", True)}
for k, j2 in enumerate((0.0, 0.5)):
    a = ax[3 + k]; xs = np.arange(len(PATH)); ex = EXL[EXL.J2 == j2].set_index(["kx", "ky"]); xr = X4R[X4R.J2 == j2].set_index(["kx", "ky"]).omega
    a.plot(xs, [ex.loc[p, "omega_low"] for p in PATH], "D", color=ps.REF, ms=7, mfc="none", mew=1.2, label="exact spectrum (Lanczos)")
    a.plot(xs, [xr.get(p, np.nan) for p in PATH], "_", color="black", ms=11, mew=1.6, label="exact signal, same fit")
    for i_, (m, (col, mk, fill)) in enumerate(LSTY.items()):
        q = LN[(LN.J2 == j2) & (LN.method == m)].set_index(["kx", "ky"])
        if not len(q): continue
        a.errorbar(xs + (i_ - 1) * 0.12, [q.omega.get(p, np.nan) for p in PATH], [q.sd.get(p, np.nan) for p in PATH], fmt=mk, color=col, ms=4,
                   mfc=col if fill else "white", lw=0.9, capsize=2, label=m)
    a.set_xticks(xs); a.set_xticklabels(PL); a.set_ylabel(r"lowest line $\omega/J$ ($t\leq 0.40$)" if k == 0 else "")
    a.set_title(rf"$4\times4$, $J_2={j2:g}$: lowest line", loc="left", fontsize=8.5); ps.panel(a, "de"[k])
h0, l0 = ax[1].get_legend_handles_labels(); h1, l1 = ax[4].get_legend_handles_labels()
seen, HH, LL = set(), [], []
for h_, l_ in list(zip(h1, l1)) + list(zip(h0, l0)):
    if l_ in seen: continue
    seen.add(l_); HH.append(h_); LL.append(l_)
ax[4].legend(HH, LL, loc="upper left", bbox_to_anchor=(1.06, 1.08), fontsize=6.0, frameon=False)
ps.save(fig, os.path.join(ps.FIGROOT, "appendix", "fig_tdvp_vs_ppnqs")); print("wrote fig_tdvp_vs_ppnqs")
