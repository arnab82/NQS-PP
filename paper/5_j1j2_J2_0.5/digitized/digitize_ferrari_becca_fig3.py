#!/usr/bin/env python3
"""digitize_ferrari_becca_fig3.py -- peak positions read off Ferrari & Becca, PRB 98, 100405(R) (2018), arXiv:1805.09287,
Fig. 3 (VMC, 22×22, Gaussian σ = 0.1 J1, log colour scale 1e-3 … 1): J2/J1 = 0, 0.3, 0.45, 0.55.
The heat maps are embedded rasters (550×464 px, `pdfimages -png`): ω = 0 … 6 J1 bottom to top, 39 equal-width columns =
the 22×22 momenta along (π/2,π/2)–(π,0)–(π,π)–(π/2,π/2)–(0,0)–(0,π):
  (6,5)…(11,0) | (11,1)…(11,11) | (10,10)…(6,6) | (5,5)…(0,0) | (0,1)…(0,11)   [units of 2π/22]
Each pixel colour is mapped to log10 intensity with the panel's own colour bar (nearest colour). Per column: every
local maximum of the log-intensity profile (block centre), sub-pixel by a parabola; "magnon" = lowest maximum with
≥ 20 % of the column's peak intensity, "top" = the column's strongest maximum.
Calibration check (J2 = 0): (6,5) ≈ (π/2,π/2) and X should sit near the series values 2.385 and 2.18 J (Zheng, Oitmaa &
Hamer 2005; VMC is not exact). Accuracy ≈ ±0.03 J (pixel 0.013 J; σ = 0.1 J broadening; colour quantisation).
    python3 digitize_ferrari_becca_fig3.py <dir with img-NNN.png from pdfimages>   -> ferrari_becca_2018_fig3_peaks.csv
"""
import os, sys, numpy as np, pandas as pd
from PIL import Image
D = sys.argv[1]; PANELS = {0.0: (29, 30), 0.3: (36, 37), 0.45: (43, 44), 0.55: (50, 51)}
mn = [(6 + i, 5 - i) for i in range(6)] + [(11, n) for n in range(1, 12)] + [(m, m) for m in range(10, 5, -1)] + [(m, m) for m in range(5, -1, -1)] + [(0, n) for n in range(1, 12)]
assert len(mn) == 39
rows = []
for j2, (hm, cb) in PANELS.items():
    A = np.asarray(Image.open(os.path.join(D, f"img-{hm:03d}.png")).convert("RGB")).astype(float)
    C = np.asarray(Image.open(os.path.join(D, f"img-{cb:03d}.png")).convert("RGB")).astype(float)[:, 11]
    logI = np.linspace(0, -3, len(C)); Hh, W = A.shape[:2]
    for i, (m, n) in enumerate(mn):
        x = int(round((i + 0.5) * W / 39)); col = A[:, x, :]
        d = ((col[:, None, :] - C[None, :, :]) ** 2).sum(-1); L = logI[d.argmin(1)]; L[d.min(1) > 300] = -3.5
        L = L[::-1]                                       # row 0 = ω 0
        om = (np.arange(Hh) + 0.5) / Hh * 6.0
        pk = [r for r in range(1, Hh - 1) if L[r] >= L[r - 1] and L[r] > L[r + 1] and L[r] > -2.9]
        if not pk: continue
        def sub(r):
            a, b, c = L[r - 1], L[r], L[r + 1]; den = a - 2 * b + c
            return om[r] + (0.5 * (a - c) / den if den != 0 else 0) * (om[1] - om[0])
        top = max(pk, key=lambda r: L[r]); mag = min(r for r in pk if L[r] >= L[top] + np.log10(0.2))
        for kind, r in (("magnon", mag), ("top", top)):
            rows.append(dict(J2=j2, idx=i, m=m, n=n, kx=2 * np.pi * m / 22, ky=2 * np.pi * n / 22, kind=kind, omega=round(sub(r), 4), log10I=round(L[r], 3)))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ferrari_becca_2018_fig3_peaks.csv")
pd.DataFrame(rows).to_csv(out, index=False); print("wrote", out)
