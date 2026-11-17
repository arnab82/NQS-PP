#!/usr/bin/env python3
"""fullbz.py -- lowest line and S(k) on the full Brillouin zone (all L^2 site-grid momenta) for the largest cluster of every system.

Same protocol as the path figures: C_iso = (2 C^xx + C^zz)/3, rank-2 PSD-Prony on the fit window, lowest line = lowest pole with
>= 20 % of the weight at omega > 0.05 J; a pole with >= 20 % of the weight at -0.5 < omega <= 0.05 J is a soft mode and is set to 0.
Replicas: task bootstrap where per-task files exist, parametric bootstrap from per-site errors otherwise (NB replicas).
Systems (largest cluster with data):
  square 10x10 (t <= 0.30), bilayer 8x8x2 (both k_z channels, t <= 0.35), J1-J2 8x8 J2 = 0.2 (t <= 0.30),
  Shastry-Sutherland 10x10 at 0.72, 0.80 (PP-NQS) and 0.63 (exact dimer state, no sampling) (t <= 0.30),
  TFIM 30x30 (all momenta already fitted: dominant line of the rank-2 poles, t <= 0.5).
    python3 fullbz.py build      -> out/fullbz/<tag>_signals.csv, poles/<tag>_boot_r2.csv
    python3 fullbz.py lines      -> out/fullbz/fullbz_lines.csv  (tag, kx, ky, S, omega, sd)
"""
import os, sys, glob, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import protocol_bands as pb
PI = np.pi; NB = int(os.environ.get("NB", "50")); FO = os.path.join(pb.OUT, "fullbz"); os.makedirs(os.path.join(FO, "poles"), exist_ok=True)
CR = pb.CR; rng = np.random.default_rng(11)
PSD = os.path.join(pb.OUT, "psd_rank2_boot.jl")

def write(tag, rows):
    pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(FO, f"{tag}_signals.csv"), index=False)

def fit(tag, tmax):
    env = dict(os.environ, SIG=os.path.join(FO, f"{tag}_signals.csv"), OTAG=f"fullbz_{tag}", TMAX=str(tmax))
    subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", PSD], env=env, check=True, cwd=pb.OUT, stdout=subprocess.DEVNULL)
    os.replace(os.path.join(pb.OUT, "poles", f"fullbz_{tag}_boot_r2.csv"), os.path.join(FO, "poles", f"{tag}_boot_r2.csv"))

def from_sys(name, tag):
    """task bootstrap over array tasks, all momenta of the system's weight file (handles multi-site cells)"""
    c = pb.SYS[name]; W = pd.read_csv(os.path.join(H, c["w"])); N = W.site.max(); L = c["L"]
    ts, X = pb.load_tasks(c["res"], "xtx", N); _, Z = pb.load_tasks(c["res"], "ztz", N)
    Wm = {mn: g.sort_values("site") for mn, g in W.groupby(["m", "n"])}; rows = []
    for b in range(NB + 1):
        ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        Cb = (2 * X[ix].mean(0) + Z[iz].mean(0)) / 3
        for mn, g in Wm.items():
            s = Cb @ (g.wre + 1j * g.wim).values; rows += [(L, g.kx.iloc[0], g.ky.iloc[0], b, t, v.real, v.imag) for t, v in zip(ts, s)]
    write(tag, rows); print(tag, len(X), "xtx", len(Z), "ztz tasks")

def square10():
    R = f"{CR}/incoming_20261116_tushar/square_10x10_cut2e-6_w8_results/dyn_cut2e-6_w8/results"; L = 10
    geo = pd.read_csv(f"{R}/geometry_xtx_square_10x10_cut2e-6_w8_a8.csv").set_index("site")
    def load(ch):
        d = pd.read_csv(f"{R}/nqs_corr_{ch}_square_10x10_cut2e-6_w8_a8_combined.csv"); d["time"] = d.time.round(4); d = d[d.time <= 0.30 + 1e-9]
        f = lambda col: d.pivot(index="time", columns="site", values=col).sort_index()
        return f("Re").values + 1j * f("Im").values, f("err_Re").values + 1j * f("err_Im").values, f("Re").index.values, f("Re").columns.values
    Cx, Ex, ts, sites = load("xtx"); Cz, Ez, _, _ = load("ztz"); x = geo.loc[sites, "x"].values; y = geo.loc[sites, "y"].values
    reps = [(2 * Cx + Cz) / 3]
    for _ in range(NB):
        cx = Cx + Ex.real * rng.standard_normal(Cx.shape) + 1j * Ex.imag * rng.standard_normal(Cx.shape)
        cz = Cz + Ez.real * rng.standard_normal(Cz.shape) + 1j * Ez.imag * rng.standard_normal(Cz.shape); reps.append((2 * cx + cz) / 3)
    rows = []
    for b, C in enumerate(reps):
        for m in range(L):
            for n in range(L):
                kx, ky = 2 * PI * m / L, 2 * PI * n / L; s = C @ np.exp(1j * (kx * (x - x[0]) + ky * (y - y[0])))
                rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, s)]
    write("square_10", rows)

def bilayer8():
    R = f"{CR}/incoming_20261114/bilayer_8x8_Jp1/c8l4/dyn_cut1e-6_w8/results"; L = 8
    geo = pd.read_csv(glob.glob(f"{R}/geometry_xtx_*.csv")[0]).set_index("site"); N = len(geo)
    pb_TMAX = pb.TMAX; pb.TMAX = 0.35
    ts, X = pb.load_tasks(R, "xtx", N); _, Z = pb.load_tasks(R, "ztz", N); pb.TMAX = pb_TMAX
    x = geo.loc[range(1, N + 1), "x"].values; y = geo.loc[range(1, N + 1), "y"].values; lay = geo.loc[range(1, N + 1), "basis"].values
    for ch, sg in (("Cminus", np.where(lay == 1, 1.0, -1.0)), ("Cplus", np.ones(N))):
        rows = []; r2 = np.random.default_rng(3)
        for b in range(NB + 1):
            ix = np.arange(len(X)) if b == 0 else r2.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else r2.integers(0, len(Z), len(Z))
            C = (2 * X[ix].mean(0) + Z[iz].mean(0)) / 3
            for m in range(L):
                for n in range(L):
                    kx, ky = 2 * PI * m / L, 2 * PI * n / L; s = C @ (sg * np.exp(1j * (kx * x + ky * y)))
                    rows += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, s)]
        write(f"bilayer_8_{ch}", rows)
    print("bilayer", len(X), "xtx", len(Z), "ztz tasks to t =", ts[-1])

def ss10_exact():
    s = pd.read_csv(f"{CR}/ShastrySutherland/analysis/ss10_jp0.63_exact_sq.csv"); s["t"] = s.t.round(4); W = pd.read_csv(os.path.join(H, "w/ss_10_0.63.csv"))
    kof = {mn: (g.kx.iloc[0], g.ky.iloc[0]) for mn, g in W.groupby(["m", "n"])}; rows = []
    for (m, n), g in s.groupby(["m", "n"]):
        g = g.sort_values("t"); kx, ky = kof[(m % 10, n % 10)]; rows += [(10, kx, ky, 0, t, re, im) for t, re, im in zip(g.t, g.Re, g.Im)]
    write("ss_10_0.63_exact", rows)

JOBS = {"square_10": 0.30, "bilayer_8_Cplus": 0.35, "bilayer_8_Cminus": 0.35, "j1j2_02_8": 0.30,
        "ss_10_0.72": 0.30, "ss_10_0.80": 0.30, "ss_10_0.63_exact": 0.30}

def low_soft(g):
    g = g[g.weight > 0]
    if g.empty: return np.nan
    f = g.weight / g.weight.sum()
    if ((f >= pb.WMIN) & (g.omega <= 0.05) & (g.omega > -0.5)).any(): return 0.0
    return pb.lowest(g)

def lines():
    rows = []
    for tag in JOBS:
        P = pd.read_csv(os.path.join(FO, "poles", f"{tag}_boot_r2.csv")); S = pd.read_csv(os.path.join(FO, f"{tag}_signals.csv"))
        S0 = S[(S.real == 0) & (S.t == 0)]
        for (kx, ky), g in P.groupby([P.kx.round(5), P.ky.round(5)]):
            s0 = S0[np.isclose(S0.kx, kx, atol=1e-4) & np.isclose(S0.ky, ky, atol=1e-4)].Re
            reps = [low_soft(h) for _, h in g[g.real > 0].groupby("real")]
            rows.append(dict(tag=tag, kx=kx, ky=ky, S=s0.iloc[0] if len(s0) else np.nan, omega=low_soft(g[g.real == 0]),
                             sd=np.nanstd(reps) if reps else np.nan))
    # TFIM 30x30: all momenta already fitted (rank-2 poles, t <= 0.5); dominant line, as in the path figure
    po = pd.read_csv(f"{CR}/TFIM/PP-NQS-TFIM-rerun__tfim_30x30_g3.044/completed_raw_csv/tfim_30x30_g3.044_poles.csv")
    po = po[po["rank"] == 2]
    for (kx, ky), p in po.groupby([po.kx.round(5), po.ky.round(5)]):
        p = p[(p.weight > 1e-3 * p.weight.sum()) & (p.omega > -1) & (p.omega < 14)]
        rows.append(dict(tag="tfim_30", kx=kx, ky=ky, S=p.weight.sum(), omega=p.omega.values[np.argmax(p.weight.values)] if len(p) else np.nan, sd=np.nan))
    D = pd.DataFrame(rows); D.to_csv(os.path.join(FO, "fullbz_lines.csv"), index=False); print(D.groupby("tag").omega.describe().round(2))

if __name__ == "__main__":
    if sys.argv[1] == "build":
        which = sys.argv[2:] or list(JOBS)
        if "square_10" in which: square10()
        if "bilayer_8_Cplus" in which: bilayer8()
        if "j1j2_02_8" in which: from_sys("j1j2_02_8", "j1j2_02_8")
        for jp in ("0.72", "0.80"):
            if f"ss_10_{jp}" in which: from_sys(f"ss_10_{jp}", f"ss_10_{jp}")
        if "ss_10_0.63_exact" in which: ss10_exact()
        for tag in which: fit(tag, JOBS[tag]); print("fitted", tag)
    else:
        lines()
