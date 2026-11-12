#!/usr/bin/env python3
"""digitize_lohofer_fig3.py -- QMC points of Lohöfer et al., PRB 92, 245137 (2015), arXiv:1508.07816, Fig. 3, left column
(g = J⊥/J = 1, square bilayer, QMC on 2×20×20; path Γ–X–M–Γ in 10 steps of π/10 per segment):
  row 1  ω(k), k_z = 0 ("symmetric" channel = our C+)          row 3  S(k)/S((π,π,0)), k_z = 0
  row 2  ω(k), k_z = π ("antisymmetric" channel = our C−)      row 4  S(k)/S((0,0,π)), k_z = π  ((π,π,π) off scale)
The figure is vector graphics: page 6 is exported to SVG (pdftocairo -svg), the QMC markers (circles rows 1–2, diamonds
rows 3–4, 2.9 pt) are read at their exact centres, and each panel is calibrated with its own tick marks:
  rows 1–2: ticks at ω = 0, 0.5, 2 (19.5 pt per J);  row 3: 0, 0.5, 1;  row 4: 0, 2, 4, 8;
  x: ticks at X and M, 10 marker steps per segment.  Accuracy: better than 0.01 J (marker centres are exact vector data).
    pdftocairo -f 6 -l 6 -svg Lohofer2015_1508.07816.pdf p6.svg; python3 _svg_parse.py p6.svg geo.json
    python3 digitize_lohofer_fig3.py geo.json   -> lohofer_2015_fig3_g1.csv (row, kz, i, kx, ky, value)
"""
import json, sys, numpy as np, pandas as pd, os
G = json.load(open(sys.argv[1])); PI = np.pi
PANELS = {1: ((74.6, 176.1, 56.8, 119.5), "omega", 0.0, {118.38: 0.0, 79.39: 2.0}),
          2: ((74.6, 176.1, 141.2, 203.9), "omega", PI, {202.77: 0.0, 163.80: 2.0}),
          3: ((74.6, 176.1, 225.6, 288.3), "S_rel", 0.0, {277.63: 0.0, 229.02: 1.0}),
          4: ((74.6, 176.1, 310.0, 372.7), "S_rel", PI, {371.07: 0.0, 323.54: 8.0})}
def k_of(i):
    if i <= 10: return (i * PI / 10, 0.0)
    if i <= 20: return (PI, (i - 10) * PI / 10)
    return ((30 - i) * PI / 10, (30 - i) * PI / 10)
rows = []
for r, ((x0, x1, y0, y1), q, kz, yt) in PANELS.items():
    tv = sorted(set(round(t[0], 2) for t in G["tv"] if (abs(t[1] - y1) < 1.2 or abs(t[2] - y0) < 1.2) and x0 - 0.5 < t[0] < x1 + 0.5))
    xX, xM = tv[0], tv[1]; step = (xM - xX) / 10; xG = xX - 10 * step
    (ya, va), (yb, vb) = sorted(yt.items()); sc = (vb - va) / (yb - ya)
    seen = set()
    for (x, y, _) in sorted(p for p in G["mk"] if x0 - 2 < p[0] < x1 + 2 and y0 - 2 < p[1] < y1 + 2):
        i = int(round((x - xG) / step))
        if i in seen: continue
        seen.add(i); kx, ky = k_of(i)
        rows.append(dict(row=r, quantity=q, kz=kz, i=i, kx=kx, ky=ky, value=round(va + (y - ya) * sc, 4)))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lohofer_2015_fig3_g1.csv")
pd.DataFrame(rows).to_csv(out, index=False); print("wrote", out)
