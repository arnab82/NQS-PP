#!/usr/bin/env python3
"""compare4_v2.py -- appendix: TDVP-NQS against PP-NQS on 4x4, J2 = 0 and 0.5, against the EXACT dynamics (exp(-iHt) of the
exact ground state, superres/exact4_window.py) -- both at the level of C^zz_j(t) and of the lowest line at every momentum.

Inputs (zz channel, source at the origin, t = 0 ... 0.30 in steps of 0.05):
  exact     superres/exact4/win_j1j2_{00,05}_exact_sites.csv  and the exact Lanczos lines win_exact_lines.csv
  TDVP      tdvp/out_L4_J2{J2}_dt0.005_ns0[_tdvp|_schmitt]_corr.csv (exact sums), ..._ns2000*_mccorr.csv (2000 samples, overlap estimator)
  PP-NQS    J2 = 0: mps_pp/cmp4/nqs_corr_ztz_square_t1_s1.csv (alpha = 8 RBM, w8, 2000 samples);
            J2 = 0.5: mps_pp/cmp4_j1j2_pp/nqs_corr_ztz_j1j2_t1_s{1..4}.csv (alpha = 8 x pair product, w10, 4 x 2000 samples)
  PP x exact state (truncation and Trotter only): mps_pp/cmp4/ppexact_{square,j1j2}.csv
Lines: rank-2 PSD-Prony on t <= 0.30 (psd_ranks_damp.jl), lowest pole with w > 0.05 J and >= 20 % of the weight.
PP-NQS J2 = 0.5 errors: 100 bootstrap replicas over the 4 tasks.
    python3 compare4_v2.py -> compare4_v2_err.csv, compare4_v2_lines.csv, figures/appendix/fig_tdvp_vs_ppnqs.{pdf,png}
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H); STUDY = os.path.dirname(B)
SR = os.path.join(STUDY, "manuscript", "figure_scripts", "protocol_bands", "superres")
sys.path.insert(0, os.path.join(STUDY, "manuscript", "figure_scripts", "protocol_bands")); import paper_style as ps
import matplotlib.pyplot as plt
ps.apply(); L = 4; TS = np.round(np.arange(0, 0.30001, 0.05), 2); WORK = os.path.join(H, "v2_work"); os.makedirs(WORK, exist_ok=True)

def exact_sites(j2):
    d = pd.read_csv(os.path.join(SR, "exact4", f"win_j1j2_{int(round(10 * j2)):02d}_exact_sites.csv")); d["t"] = d.t.round(2)
    d = d[d.t <= 0.3001]; d["C"] = d.re + 1j * d.im; return d[["t", "dx", "dy", "C"]]

def by_disp(d, tcol, geom, sitecol="site"):
    g = geom.set_index("site"); x0, y0 = g.loc[1, "x"], g.loc[1, "y"]
    d = d.copy(); d["t"] = d[tcol].round(2)
    d["dx"] = ((d[sitecol].map(g.x) - x0).round().astype(int)) % L; d["dy"] = ((d[sitecol].map(g.y) - y0).round().astype(int)) % L
    return d

TG = pd.read_csv(os.path.join(B, "tdvp", "out_L4_J20.5_dt0.005_ns0_tdvp_geometry.csv"))      # NetKet Square(4) positions
def tdvp(f, re="re", im="im"):
    if not f or not os.path.isfile(f): return None
    d = by_disp(pd.read_csv(f), "t", TG); d["C"] = d[re] + 1j * d[im]; return [d[["t", "dx", "dy", "C"]]]

def pp(files, geomf):
    out = []
    for f in files:
        if not os.path.isfile(f): continue
        d = by_disp(pd.read_csv(f), "time", pd.read_csv(geomf)); d["C"] = d.Re + 1j * d.Im; d["e2"] = d.err_Re ** 2 + d.err_Im ** 2
        out.append(d[["t", "dx", "dy", "C", "e2"]])
    return out or None

def ppexact(f, geomf):
    if not os.path.isfile(f): return None
    d = by_disp(pd.read_csv(f), "time", pd.read_csv(geomf)); d["C"] = d.zz_re + 1j * d.zz_im; return [d[["t", "dx", "dy", "C"]]]

first = lambda pat: (sorted(glob.glob(pat)) or [None])[0]
T4 = os.path.join(B, "tdvp"); M4 = os.path.join(B, "mps_pp")
SETS = {0.0: {"TDVP-NQS, exact sums": tdvp(first(f"{T4}/out_L4_J20.0_dt0.005_ns0_corr.csv")),
              "TDVP-NQS, 2000 samples": tdvp(first(f"{T4}/out_L4_J20.0_dt0.005_ns2000_mccorr.csv")),
              "PP-NQS": pp([f"{M4}/cmp4/nqs_corr_ztz_square_t1_s1.csv"], f"{M4}/cmp4/geometry_ztz_square.csv"),
              "PP × exact state": ppexact(f"{M4}/cmp4/ppexact_square.csv", f"{M4}/cmp4/geometry_ztz_square.csv")},
        0.5: {"TDVP-NQS, exact sums": tdvp(first(f"{T4}/out_L4_J20.5_dt0.005_ns0_tdvp_corr.csv")),
              "TDVP-NQS SNR, 2000 samples": tdvp(first(f"{T4}/out_L4_J20.5_dt0.005_ns2000_schmitt_mccorr.csv")),
              "TDVP-NQS, 2000 samples": tdvp(first(f"{T4}/out_L4_J20.5_dt0.005_ns2000_tdvp_mccorr.csv")),
              "PP-NQS": pp([f"{M4}/cmp4_j1j2_pp/nqs_corr_ztz_j1j2_t1_s{k}.csv" for k in range(1, 5)], f"{M4}/cmp4_j1j2_pp/geometry_ztz_j1j2.csv"),
              "PP × exact state": ppexact(f"{M4}/cmp4/ppexact_j1j2.csv", f"{M4}/cmp4_j1j2_pp/geometry_ztz_j1j2.csv")}}

def mean_tasks(tasks): return pd.concat(tasks).groupby(["t", "dx", "dy"]).C.mean().reset_index()

# ---------------------------------------------------------------- 1. C_j(t) error against the exact dynamics
rows = []
for j2, S in SETS.items():
    ex = exact_sites(j2)
    for name, tasks in S.items():
        if tasks is None: continue
        m = mean_tasks(tasks).merge(ex, on=["t", "dx", "dy"], suffixes=("", "_ex"))
        for t, g in m.groupby("t"):
            r = dict(J2=j2, method=name, t=t, err=float(np.sqrt(np.mean(np.abs(g.C - g.C_ex) ** 2))))
            if "e2" in tasks[0]:                                  # statistical error of the task mean, rms over sites
                st = pd.concat(tasks); st = st[np.isclose(st.t, t)]
                r["noise"] = float(np.sqrt(st.e2.mean() / len(tasks)))
            rows.append(r)
E = pd.DataFrame(rows); E.to_csv(os.path.join(H, "compare4_v2_err.csv"), index=False)
print(E.pivot_table(index="t", columns=["J2", "method"], values="err").round(4).to_string())

# ---------------------------------------------------------------- 2. lines: C(k,t) -> rank-2 PSD-Prony
KS = [(nx, ny) for nx in range(L) for ny in range(L)]
def momentum(d):
    out = []
    for nx, ny in KS:
        kx, ky = 2 * np.pi * nx / L, 2 * np.pi * ny / L; ph = np.exp(1j * (kx * d.dx + ky * d.dy))
        s = (d.assign(z=d.C * ph)).groupby("t").z.sum()
        out += [(kx, ky, t, v) for t, v in s.items()]
    return out

def fit(name, j2, replicas):
    f = os.path.join(WORK, f"sig_{j2}_{name.replace(' ', '_').replace(',', '').replace('×', 'x')}.csv"); o = f.replace("sig_", "psd_")
    with open(f, "w") as fh:
        fh.write("L,kx,ky,real,t,Re,Im\n")
        for r, d in enumerate(replicas):
            for kx, ky, t, v in momentum(d): fh.write(f"{L},{kx:.6f},{ky:.6f},{r},{t:.2f},{v.real:.10e},{v.imag:.10e}\n")
    subprocess.run(["julia", "-t", "4", os.path.join(SR, "psd_ranks_damp.jl")], env=dict(os.environ, SIG=f, OUT=o, TMAX="0.30", RANKS="2", ETAS="0"),
                   check=True, capture_output=True)
    P = pd.read_csv(o); res = []
    for (kx, ky, r), g in P.groupby(["kx", "ky", "real"]):
        S_ = g.weight.sum()
        if S_ < 1e-6: continue
        k = g[(g.omega > 0.05) & (g.weight >= 0.2 * S_)].sort_values("omega")
        if len(k): res.append(dict(kx=kx, ky=ky, real=r, omega=k.omega.iloc[0]))
    R = pd.DataFrame(res); fold = lambda v: np.minimum(np.mod(v, 2 * np.pi), 2 * np.pi - np.mod(v, 2 * np.pi))
    R["a"] = fold(R.kx); R["b"] = fold(R.ky); R["kx"] = R[["a", "b"]].min(1).round(3); R["ky"] = R[["a", "b"]].max(1).round(3)
    R = R.groupby(["kx", "ky", "real"]).omega.mean().reset_index()
    c = R[R.real == 0].set_index(["kx", "ky"]).omega; s = R[R.real > 0].groupby(["kx", "ky"]).omega.std()
    return pd.DataFrame(dict(omega=c, sd=s)).reset_index()

rng = np.random.default_rng(7); LINES = []
X4R = pd.read_csv(os.path.join(SR, "exact4", "win_rank_lines.csv")); X4R = X4R[(X4R["rank"] == 2) & np.isclose(X4R["T"], 0.30)]   # rank 2 on the exact signal
EXL = pd.read_csv(os.path.join(SR, "exact4", "win_exact_lines.csv")); EXL["kx"] = EXL.kx.round(3); EXL["ky"] = EXL.ky.round(3)
for j2, S in SETS.items():
    for name, tasks in S.items():
        if tasks is None: continue
        reps = [mean_tasks(tasks)] + ([mean_tasks([tasks[i] for i in rng.integers(0, len(tasks), len(tasks))]) for _ in range(100)] if len(tasks) > 1 else [])
        F = fit(name, j2, reps); F["J2"] = j2; F["method"] = name; LINES.append(F)
LN = pd.concat(LINES).merge(EXL[["J2", "kx", "ky", "S", "omega_low"]], on=["J2", "kx", "ky"]); LN["dev"] = LN.omega - LN.omega_low
LN = LN.merge(X4R[["J2", "kx", "ky", "omega"]].rename(columns={"omega": "omega_exsig"}), on=["J2", "kx", "ky"]); LN["dev_sig"] = LN.omega - LN.omega_exsig
LN.to_csv(os.path.join(H, "compare4_v2_lines.csv"), index=False)
print(LN.pivot_table(index=["J2", "kx", "ky"], columns="method", values="dev").round(3).to_string())
print(LN.groupby(["J2", "method"]).dev.apply(lambda v: f"vs Lanczos line: median |dev| {np.median(np.abs(v)):.3f}  max {np.max(np.abs(v)):.3f}").to_string())
print(LN.groupby(["J2", "method"]).dev_sig.apply(lambda v: f"vs exact signal, same fit: median |dev| {np.median(np.abs(v)):.3f}  max {np.max(np.abs(v)):.3f}").to_string())

# ---------------------------------------------------------------- 3. figure
STY = {"TDVP-NQS, exact sums": (ps.ALT, "D", "-", None), "TDVP-NQS SNR, 2000 samples": (ps.INK2, "v", ":", "white"),
       "TDVP-NQS, 2000 samples": (ps.ALT, "D", ":", "white"), "PP-NQS": (ps.OURS, "o", "-", None), "PP × exact state": (ps.OURS, "s", ":", "white")}
LAB = {"TDVP-NQS, exact sums": "TDVP-NQS, exact sums", "TDVP-NQS SNR, 2000 samples": "TDVP-NQS (SNR), 2000 samples",
       "TDVP-NQS, 2000 samples": "TDVP-NQS, 2000 samples", "PP × exact state": "PP × exact state (truncation, Trotter)"}
NPP = {0.0: "PP-NQS", 0.5: "PP-NQS"}
fig = plt.figure(figsize=(ps.WIDTH_2COL, 5.2)); G = fig.add_gridspec(2, 3, hspace=0.6, wspace=0.5)
ax = [fig.add_subplot(G[0, k]) for k in range(3)] + [fig.add_subplot(G[1, k]) for k in range(2)]
for k, j2 in enumerate((0.0, 0.5)):
    a = ax[k]
    for m, (col, mk, ls, mfc) in STY.items():
        q = E[(E.J2 == j2) & (E.method == m)].sort_values("t")
        if not len(q): continue
        a.plot(q.t, q.err, mk + ls, color=col, ms=3.8, lw=1.2, mfc=mfc or col, label=NPP[j2] if m == "PP-NQS" else LAB[m])
        if m == "PP-NQS" and "noise" in q and q.noise.notna().any():
            a.fill_between(q.t, 0, q.noise, color=ps.OURS, alpha=0.12, lw=0, label="PP-NQS statistical error (1σ)")
    a.set_xlabel(r"$t$"); a.set_ylabel(r"rms$_j\,|C^{zz}_j-C^{zz}_{j,\rm exact}|$" if k == 0 else ""); a.set_ylim(0, None)
    a.set_title(rf"$4\times4$, $J_2={j2:g}$: $C^{{zz}}_j(t)$ error", loc="left", fontsize=8.5); ps.panel(a, "ab"[k])
a = ax[2]
for j2, f, col, mk, lab in ((0.0, "out_L4_J20.0_dt0.005_ns0_steps.csv", ps.INK2, "o", r"$J_2=0$"), (0.5, "out_L4_J20.5_dt0.005_ns0_tdvp_steps.csv", ps.ALT, "D", r"$J_2=0.5$"),
                            (0.5, "out_L4_J20.5_dt0.005_ns2000_tdvp_steps.csv", ps.ALT, "D", r"$J_2=0.5$, 2000 samples"),
                            (0.5, "out_L4_J20.5_dt0.005_ns2000_schmitt_steps.csv", ps.INK2, "v", r"$J_2=0.5$, SNR, 2000 samples")):
    p = os.path.join(T4, f)
    if os.path.isfile(p): s = pd.read_csv(p); a.plot(s.t, 1 - s.fidelity_vs_exact, mk + (":" if "samples" in lab else "-"), color=col, ms=3.8, lw=1.2, label=lab, mfc="white" if "samples" in lab else col)
a.set_xlabel(r"$t$"); a.set_ylabel(r"$1-F$, TDVP state vs exact"); a.legend(loc="upper left", fontsize=6.4)
a.set_title("TDVP state infidelity", loc="left", fontsize=8.5); ps.panel(a, "c")
PATH = [(0.0, 1.571), (0.0, 3.142), (1.571, 3.142), (3.142, 3.142), (1.571, 1.571)]; PL = [r"$(\frac{\pi}{2},0)$", "X", r"$(\pi,\frac{\pi}{2})$", "M", r"$(\frac{\pi}{2},\frac{\pi}{2})$"]
for k, j2 in enumerate((0.0, 0.5)):
    a = ax[3 + k]; xs = np.arange(len(PATH)); ex = EXL[EXL.J2 == j2].set_index(["kx", "ky"])
    a.plot(xs, [ex.loc[p, "omega_low"] for p in PATH], "D", color=ps.REF, ms=7, mfc="none", mew=1.2, label="exact spectrum (Lanczos)")
    xr = X4R[X4R.J2 == j2].set_index(["kx", "ky"]).omega
    a.plot(xs, [xr.get(p, np.nan) for p in PATH], "_", color="black", ms=11, mew=1.6, label="exact signal, same fit")
    for i_, (m, (col, mk, ls, mfc)) in enumerate(STY.items()):
        q = LN[(LN.J2 == j2) & (LN.method == m)].set_index(["kx", "ky"])
        if not len(q) or m == "PP × exact state": continue
        y = [q.omega.get(p, np.nan) for p in PATH]; e = [q.sd.get(p, np.nan) for p in PATH]; off = (i_ - 1.5) * 0.09
        a.errorbar(xs + off, y, None if np.all(np.isnan(e)) else e, fmt=mk, color=col, ms=4, mfc=mfc or col, lw=0.9, capsize=2,
                   label=NPP[j2] if m == "PP-NQS" else LAB[m])
    a.set_xticks(xs); a.set_xticklabels(PL); a.set_ylabel(r"lowest line $\omega/J$ ($t\leq 0.30$)" if k == 0 else "")
    a.set_title(rf"$4\times4$, $J_2={j2:g}$: lowest line", loc="left", fontsize=8.5); ps.panel(a, "de"[k])
h0, l0 = ax[1].get_legend_handles_labels(); h1, l1 = ax[4].get_legend_handles_labels(); seen = set(); H_, L_ = [], []
for h_, l_ in list(zip(h1, l1)) + list(zip(h0, l0)):
    key = l_.split(",")[0] if l_.startswith("PP-NQS") else l_
    if key in seen: continue
    seen.add(key); H_.append(h_); L_.append(l_)
ax[4].legend(H_, L_, loc="upper left", bbox_to_anchor=(1.06, 1.05), fontsize=6.2, frameon=False)
ps.save(fig, os.path.join(ps.FIGROOT, "appendix", "fig_tdvp_vs_ppnqs")); print("wrote fig_tdvp_vs_ppnqs")
