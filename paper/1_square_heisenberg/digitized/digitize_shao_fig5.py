#!/usr/bin/env python3
"""digitize_shao_fig5.py -- magnon pole of Shao, Qin, Capponi, Chesi, Meng, Sandvik, PRX 7, 041072 (2017), arXiv:1708.03232, Fig. 5
(2D Heisenberg, QMC + stochastic analytic continuation, L = 48). Path (π/2,π/2)-(π,0)-(π,π)-(π/2,π/2)-(0,0)-(π,0), 85 columns
in steps of 2π/48 (12 + 24 + 12 + 12 + 24). The heat map is vector graphics: each cell is a stroked segment on a 0.05 J grid;
the magnon pole (lower) and the 95 % upper bound are white cells. Values are read at the cell centres (±0.025 J).
Calibration check: ω(π/2,π/2) = 2.40 J, ω(π,0) = 2.10 J. No points at (π,π) and (0,0) in the figure.
    pdftocairo -f 9 -l 9 -svg ../pdfs/Shao2017_1708.03232.pdf p9.svg; python3 digitize_shao_fig5.py p9.svg -> shao_2017_fig5_L48.csv
"""
import re, sys, os, numpy as np, pandas as pd
s = open(sys.argv[1] if len(sys.argv) > 1 else "p9.svg").read(); PI = np.pi
pat = re.compile(r'<path fill="none" stroke-width="([\d.]+)"[^>]*stroke="rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)"[^>]*d="M ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) "\s*transform="matrix\(0.0780922, 0, 0, -0.0234277, 58.903, 178.974\)"')
H = pat.findall(s)
xcols = sorted(set(round(float(r[4]), 2) for r in H if r[0] == "34.125")); assert len(xcols) == 85
Y0, DY = 379.2164, 32.514          # centre of the ω = 0 row, row spacing (0.05 J)
W = {}
for r in H:
    if r[1:4] == ("100", "100", "100") and r[0] != "325" and round(float(r[4]), 2) in xcols:
        W.setdefault(xcols.index(round(float(r[4]), 2)), []).append(round((float(r[5]) - Y0) / DY * 0.05, 3))
def k_of(i):
    if i <= 12: return (PI / 2 + i * PI / 24, PI / 2 - i * PI / 24)
    if i <= 36: return (PI, (i - 12) * PI / 24)
    if i <= 60: return ((60 - i) * PI / 24 + 0 * i, (60 - i) * PI / 24) if i >= 36 else None
    return ((i - 60) * PI / 24, 0.0)
rows = [dict(i=i, kx=k_of(i)[0], ky=k_of(i)[1], omega=min(W[i]), omega_upper95=max(W[i])) for i in sorted(W)]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shao_2017_fig5_L48.csv")
pd.DataFrame(rows).to_csv(out, index=False); print("wrote", out, len(rows), "points")
