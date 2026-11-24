#!/usr/bin/env python3
"""fig_schematic_novelty_sk.py -- writes fig_schematic_novelty_sk.tex: TikZ cells of a model S(k) = C(k, 0) on an 8x8 zone
(illustration, no data: linear-spin-wave Neel form), coloured with the paper heat-map scale (paper_style.SEQ, log),
M = (pi, pi) at the centre.  \\input by fig_schematic_flipgroups_novelty.tex, drawn with its lower-left corner at (\\skx, \\sky)."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import paper_style as ps
from matplotlib.colors import LogNorm, to_hex
L = 8; kk = 2 * np.pi * np.arange(1, L + 1) / L            # zone from 2pi/L to 2pi: M = (pi, pi) sits at the centre cell
gam = (np.cos(kk)[None, :] + np.cos(kk)[:, None]) / 2      # illustration, no data: linear-spin-wave form of the Neel structure factor
S = np.sqrt((1 - gam) / (1 + gam + 0.03))                 # S(k) ~ sqrt((1 - g_k)/(1 + g_k)), zero at Gamma, peaked at M (regularised)
nm = LogNorm(vmin=0.1, vmax=S.max()); out = []
for a in range(L):
    for b in range(L):
        h = to_hex(ps.SEQ(nm(max(S[a, b], 0.1)))).lstrip("#").upper()
        out.append(f"\\definecolor{{sk{a}{b}}}{{HTML}}{{{h}}}\\fill[sk{a}{b},draw=fgLine,line width=0.2pt,rounded corners=0.5pt] "
                   f"($(\\skx,\\sky)+({b}*\\skp,{a}*\\skp)$) rectangle ++(0.92*\\skp,0.92*\\skp);")
open(os.path.join(H, "fig_schematic_novelty_sk.tex"), "w").write("\n".join(out) + "\n"); print("wrote fig_schematic_novelty_sk.tex")
