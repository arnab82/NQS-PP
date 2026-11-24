#!/usr/bin/env python3
"""j1j2_10.py -- bands of the 10x10 J1-J2 model at J2 = 0.5 (state c8l4_pp1118, 2e-6 + w10) under the standard protocol
(protocol_bands.py): C_iso = (2 C_xx + C_zz)/3, rank-2 PSD-Prony, lowest pole with >= 20 % of the weight at w > 0.05 J,
windows t <= 0.25 and 0.30, error bars from the TASK bootstrap (whole tasks resampled, xx and zz independently).
Replaces the parametric-bootstrap preview (j1j2_10_preview.py) now that >= 5 tasks per channel reach t = 0.30
(Mac 9101-9103 + second machine 9501-9504, 2026-11-19). Only tasks reaching t = 0.30 enter (protocol rule).
    python3 j1j2/j1j2_10.py -> out/j1j2_05_10t_{signals,lines}.csv, poles, j1j2/fig_j1j2_05_10t_{freq_momentum,correlations}.png
"""
import os, sys, glob, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb
RES = os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS-PP-results/j1j2-10x10-J20.5/c8l4_pp1118/dyn_cut2e-6_w10/results")
NAME = "j1j2_05_10t"

def counts():
    out = {}
    for ch in ("xtx", "ztz"):
        n = 0; k = 0
        for f in glob.glob(os.path.join(RES, f"nqs_corr_{ch}_*_t1_s*.csv")):
            q = pd.read_csv(f)
            if q.time.max() >= pb.TMAX - 1e-9: n += int(q.n_samples.iloc[-1]); k += 1
        out[ch] = (k, n)
    return out

if __name__ == "__main__":
    c = counts()
    pb.SYS[NAME] = dict(res=RES, w="w/j1j2_10.csv", L=10, nodes=pb.FBN, labels=pb.FBL, ref="vmc05",
                        title=(f"10×10 J1–J2, J2 = 0.5, RBM × pair product (+0.24 % vs Nomura & Imada 2021), 2e-6 + w10 — "
                               f"{c['xtx'][0]} xx / {c['ztz'][0]} zz tasks to t = 0.30 ({c['xtx'][1]} / {c['ztz'][1]} samples), task bootstrap"))
    print(c); pb.signals(NAME); pb.fits(NAME); pb.plot(NAME)
