#!/usr/bin/env python3
"""nqs_cost.py -- NQS training cost to a target energy accuracy, square Heisenberg torus, L = 4, 6, 8, 10.

Core-hours = cumulative (seconds per iteration x threads) / 3600; the energy error is the running median over 15 iterations of the
sampled E/N against the reference (4x4, 6x6: exact; 8x8, 10x10: QMC, Sandvik 1997). First iteration where it falls below each target.
Sources: 4x4 complex projected alpha = 8 (local, 4 threads); 6x6 alpha = 2, 4, 8, 16 (local, 8 threads); 8x8 complex alpha = 8 with
spin penalty (Quartz, 32 threads; two log files: start + resume); 10x10 real symmetric alpha = 4 (Quartz, 32 threads; spin-contaminated
state, used for the cost only).    -> nqs_cost.csv
"""
import os, re, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H)
R8 = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results")
REF = {4: -0.701777, 6: -0.678872, 8: -0.673487, 10: -0.671549}   # S.S per site
TARGETS = [0.02, 0.01, 0.005, 0.0025, 0.001]

def local(f):   # "   590  E/N = -2.715060 ± ... 8.0s"
    it, e, s = [], [], []
    for l in open(f):
        m = re.match(r"^\s*(\d+)\s+E/N = (-?[\d.]+) .*\s([\d.]+)s\s*$", l)
        if m: it.append(int(m.group(1))); e.append(float(m.group(2)) / 4); s.append(float(m.group(3)))
    return pd.DataFrame(dict(iter=it, e=e, sec=s)).drop_duplicates("iter", keep="last")

def cluster(files):   # "   990    -2.681974   0.000274  -0.670494 ...   2.7"
    rows = {}
    for f in files:
        for l in open(f):
            m = re.match(r"^\s+(\d+)\s+(-?[\d.]+)\s+[\d.]+\s+(-?[\d.]+)\s.*\s([\d.]+)\s*$", l)
            if m: rows[int(m.group(1))] = (float(m.group(3)), float(m.group(4)))
    d = pd.DataFrame([(k, v[0], v[1]) for k, v in sorted(rows.items())], columns=["iter", "e", "sec"])
    full = pd.DataFrame(dict(iter=range(1, d.iter.max() + 1))).merge(d, on="iter", how="left")   # logs print every 10th iteration
    full["sec"] = full.sec.interpolate().bfill(); full["e"] = full.e.interpolate().bfill(); return full

def cost(d, L, threads):
    d = d.sort_values("iter").copy(); d["ch"] = (d.sec * threads).cumsum() / 3600
    d["rel"] = ((d.e - REF[L]) / abs(REF[L])).rolling(15, min_periods=1, center=True).median()
    out = {}
    for tg in TARGETS:
        hit = d[d.rel <= tg]; out[tg] = hit.ch.iloc[0] if len(hit) else np.nan
    return out, d.rel.iloc[-100:].median(), d.ch.iloc[-1]

if __name__ == "__main__":
    runs = [(4, "α=8 c", local(f"{B}/mps_pp/nqs/train_sq4.log"), 4)]
    runs += [(6, f"α={a} c", local(f"{B}/nqs_conv/states/square6_a{a}.train.log"), 8) for a in (2, 4, 8, 16)]
    runs += [(8, "α=8 c", cluster([f"{R8}/heis8-singlet/train/8x8/logs/train_{j}.out" for j in (12713825, 12720201)]), 32)]
    runs += [(10, "α=4 r", cluster([f"{R8}/10x10/logs/train_12410301.out"]), 32)]
    rows = []
    for L, lab, d, th in runs:
        c, fin, tot = cost(d, L, th)
        rows.append(dict(L=L, state=lab, threads=th, final_rel=fin, total_ch=tot, **{f"ch_{tg}": c[tg] for tg in TARGETS}))
    D = pd.DataFrame(rows); D.to_csv(os.path.join(H, "nqs_cost.csv"), index=False)
    pd.set_option("display.width", 200); print(D.round(4).to_string(index=False))
