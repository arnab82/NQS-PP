"""2x10x10 bilayer, t <= 0.35 pool (user 2026-11-30): how much do the weak k_z = pi lines depend on WHICH zz tasks are pooled?
All xx tasks (30) + NSUB random zz tasks out of the 75 that reach 0.35, K random subsets (no inner task bootstrap: central signal
of each subset), rank-2 PSD-Prony at t <= 0.35, lowest line (pb.lowest). Momenta: Gamma, (4pi/5,4pi/5), (pi/5,pi/5), plus X as a control.
    BIL10_RES=... NSUB=30 K=200 python3 bil10_zz_subset_boot.py -> ../protocol_bands/out/poles/bil10sub{NSUB}_Cminus_t0.35_boot_r2.csv, bil10_zz_subset_{NSUB}.csv"""
import os, sys, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "protocol_bands"))
import protocol_bands as pb
src = open(os.path.join(H, "bilayer_10_iso035.py")).read().split("X, IX = load")[0]; exec(src)   # same loader / geometry
X, IX = load("xtx"); Z, IZ = load("ztz"); NSUB = int(os.environ.get("NSUB", 30)); K = int(os.environ.get("K", 200)); rng = np.random.default_rng(7)
PTS = [(0.0, 0.0), (4 * PI / 5, 4 * PI / 5), (PI / 5, PI / 5), (PI, 0.0)]; s = np.where(lay == 1, 1.0, -1.0)
subs = [np.arange(len(Z))] + [rng.choice(len(Z), NSUB, replace=False) for _ in range(K)]   # real = 0: all 75 zz
rows = []
for b, sel in enumerate(subs):
    C = (2 * X.mean(0) + Z[sel].mean(0)) / 3
    rows += [(L, kx, ky, b, t, v.real, v.imag) for kx, ky in PTS for t, v in zip(ts, C @ (s * np.exp(1j * (kx * x + ky * y))))]
tag = f"bil10sub{NSUB}"; sig = f"{tag}_Cminus_signals.csv"; pd.DataFrame(rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, sig), index=False)
subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
               env=dict(os.environ, SIG=sig, OTAG=f"{tag}_Cminus_t0.35", TMAX="0.35"), stdout=subprocess.DEVNULL)
P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{tag}_Cminus_t0.35_boot_r2.csv")); out = []
for (kx, ky), g in P.groupby([P.kx.round(6), P.ky.round(6)]):
    for b, h in g.groupby("real"): out.append(dict(kx=kx, ky=ky, sub=b, nzz=len(Z) if b == 0 else NSUB, omega=pb.lowest(h)))
pd.DataFrame(out).to_csv(os.path.join(H, f"bil10_zz_subset_{NSUB}.csv"), index=False)
