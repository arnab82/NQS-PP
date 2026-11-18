"""PP-QMC vs PP-NQS, square 8x8, extended to t <= 0.40 with the QMC tasks of 2026-11-17/18 (Big Red qmc_t04 + Quartz
dyn_cut1e-6_w8, only tasks reaching t = 0.40). Same estimators as ppqmc_vs_ppnqs_8x8.py, written to ppqmc8_t040/ so the
paper's t <= 0.30 files (ppqmc8/) are untouched.   python3 ppqmc8_t040.py"""
import os, sys, subprocess, numpy as np, pandas as pd
import types
pq = types.ModuleType("pq"); pq.__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ppqmc_vs_ppnqs_8x8.py")
src = open(pq.__file__).read().rsplit('{"signals": signals', 1)[0]          # module body without its command-line dispatch
exec(compile(src, pq.__file__, "exec"), pq.__dict__)
pq.NQSD = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/heisenberg_sizes/s2_test")   # PP-NQS chunks (190k samples, t <= 0.40)
sys.path.insert(0, os.path.join(pq.H, "..", "j1j2_analysis"))
pq.TMAX = 0.40; pq.OUT = os.path.join(pq.H, "ppqmc8_t040"); os.makedirs(os.path.join(pq.OUT, "poles"), exist_ok=True)
pq.QMCD = os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/incoming_20261118/square-projected/square_8x8/c8l4/pooled_qmc_t04_20261118")
pq.signals()
JL = os.path.join(pq.H, "ppqmc8", "psd_rank2_boot.jl")
for m in ("nqs", "qmc"):
    for tm in ("0.30", "0.35", "0.40"):
        subprocess.run(["julia", "-t", "8", JL], env={**os.environ, "SIG": os.path.join(pq.OUT, f"{m}_signals.csv"),
                       "OTAG": os.path.join(pq.OUT, "poles", f"{m}_T{tm}"), "TMAX": tm}, check=True, stdout=subprocess.DEVNULL)
from fb_path import fb_path
pts = [k for k in dict.fromkeys(fb_path(8)[0]) if not (np.isclose(k[0], 0) and np.isclose(k[1], 0))]; rows = []
for m in ("nqs", "qmc"):
    s = pd.read_csv(os.path.join(pq.OUT, f"{m}_signals.csv")); s0 = s[s.t == 0]
    for tm in ("0.30", "0.35", "0.40"):
        p = pd.read_csv(os.path.join(pq.OUT, "poles", f"{m}_T{tm}_boot_r2.csv"))
        for kx, ky in pts:
            g = p[np.isclose(p.kx, kx, atol=1e-5) & np.isclose(p.ky, ky, atol=1e-5)]
            b = np.array([pq.lowest(gb) for _, gb in g[g.real > 0].groupby("real")]); b = b[np.isfinite(b)]
            sk = s0[np.isclose(s0.kx, kx, atol=1e-5) & np.isclose(s0.ky, ky, atol=1e-5)]
            rows.append(dict(method=m, T=tm, kx=round(kx, 4), ky=round(ky, 4), omega=pq.lowest(g[g.real == 0]), sd=b.std() if len(b) else np.nan, S=sk[sk.real == 0].Re.iloc[0]))
B = pd.DataFrame(rows); B.to_csv(os.path.join(pq.OUT, "bands_compare.csv"), index=False)
for tm in ("0.30", "0.35", "0.40"):
    a = B[(B.method == "nqs") & (B["T"] == tm)].set_index(["kx", "ky"]); q = B[(B.method == "qmc") & (B["T"] == tm)].set_index(["kx", "ky"])
    d = q.omega - a.omega; z = d / np.hypot(a.sd, q.sd)
    print(f"t <= {tm}: |Δω| median {np.nanmedian(np.abs(d)):.3f} max {np.nanmax(np.abs(d)):.3f} J, rms z {np.sqrt(np.nanmean(z ** 2)):.2f}, max|z| {np.nanmax(np.abs(z)):.1f}")
print(B.pivot_table(index=["kx", "ky", "S"], columns=["method", "T"], values="omega").round(3).to_string())
print(B.pivot_table(index=["kx", "ky"], columns=["method", "T"], values="sd").round(3).to_string())
