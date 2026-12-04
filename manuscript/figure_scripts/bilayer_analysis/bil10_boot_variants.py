"""2x10x10 bilayer t <= 0.35 pool, 30 xx / 30 zz (user 2026-11-30): which channel's sampling moves the weak lines, and does the matrix pencil agree?
Central: matched 30 xx + 30 zz task ids. Bootstrap modes (NB replicas each): xx = xx tasks resampled, zz fixed; zz = 30 zz drawn from all 75, xx fixed;
both = both. Fits: rank-2 PSD-Prony (psd_rank2_boot.jl) and symmetric matrix pencil (smp), windows t <= 0.30 and 0.35, lowest line (>= 20 % weight).
Writes bil10_boot_variants.csv (one row per mode, channel, momentum, window, method, replica), rewritten after every mode."""
import os, sys, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "protocol_bands"))
sys.path.insert(0, "/Users/arnab/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis")
import protocol_bands as pb
from j1j2_05_methods import smp
exec(open(os.path.join(H, "bilayer_10_iso035.py")).read().split("X, IX = load")[0])
X, IX = load("xtx"); Zall, IZ = load("ztz"); Z = Zall[np.isin(IZ, IX)]; NB = int(os.environ.get("NB", 200)); NZ = len(X)
PTS = {"Cminus": {"G": (0, 0), "(4pi/5,4pi/5)": (4 * PI / 5, 4 * PI / 5), "(pi/5,pi/5)": (PI / 5, PI / 5), "X": (PI, 0)},
       "Cplus": {"(pi/5,0)": (PI / 5, 0), "(2pi/5,0)": (2 * PI / 5, 0), "(3pi/5,0)": (3 * PI / 5, 0), "X": (PI, 0)}}
sgn = {"Cminus": np.where(lay == 1, 1.0, -1.0), "Cplus": np.ones(N)}; rows = []; OUTF = os.path.join(H, "bil10_boot_variants.csv")
def lw(om, w):
    om, w = np.asarray(om, float), np.abs(np.asarray(w, float)); f = w / max(w.sum(), 1e-300)
    c = sorted(o for o, ff in zip(om, f) if ff >= pb.WMIN and o > 0.05); return c[0] if c else np.nan
for mode in ("xx", "zz", "both"):
    rng = np.random.default_rng(11); reps = [(2 * X.mean(0) + Z.mean(0)) / 3]
    for _ in range(NB):
        xb = X[rng.integers(0, len(X), len(X))] if mode in ("xx", "both") else X
        zb = Zall[rng.integers(0, len(Zall), NZ)] if mode in ("zz", "both") else Z
        reps.append((2 * xb.mean(0) + zb.mean(0)) / 3)
    for ch, pts in PTS.items():
        sig_rows = [(L, kx, ky, b, t, v.real, v.imag) for b, Cb in enumerate(reps) for kx, ky in pts.values() for t, v in zip(ts, Cb @ (sgn[ch] * np.exp(1j * (kx * x + ky * y))))]
        S = pd.DataFrame(sig_rows, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]); tag = f"bil10var_{mode}_{ch}"; S.to_csv(os.path.join(pb.OUT, tag + "_signals.csv"), index=False)
        for tm in (0.30, 0.35):
            subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                           env=dict(os.environ, SIG=tag + "_signals.csv", OTAG=f"{tag}_t{tm:.2f}", TMAX=str(tm)), stdout=subprocess.DEVNULL)
            P = pd.read_csv(os.path.join(pb.OUT, "poles", f"{tag}_t{tm:.2f}_boot_r2.csv"))
            for name, (kx, ky) in pts.items():
                sel = lambda D: D[np.isclose(D.kx, kx, atol=1e-6) & np.isclose(D.ky, ky, atol=1e-6)]
                for b, h in sel(P).groupby("real"): rows.append(dict(mode=mode, ch=ch, k=name, tmax=tm, method="psd2", real=b, omega=pb.lowest(h)))
                g = sel(S); g = g[g.t <= tm + 1e-9]; pv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
                for b in pv.index:
                    try: om = lw(*smp(pv.loc[b].values))
                    except Exception: om = np.nan
                    rows.append(dict(mode=mode, ch=ch, k=name, tmax=tm, method="smp", real=b, omega=om))
    pd.DataFrame(rows).to_csv(OUTF, index=False); print(mode, "done", flush=True)
