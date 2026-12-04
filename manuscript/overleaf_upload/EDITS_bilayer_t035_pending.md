# Bilayer 2x10x10 -> t <= 0.35: pending text edits (29 Nov)

Apply AFTER the remaining xx jobs (13100947, ~30 h from 29 Nov evening) are pooled and the t = 0.35 norm (wnorm job) is known.
Values below are from the interim pool (21 xx / 75 zz tasks reaching 0.35) and will be refreshed; XX = norm at t = 0.35.
Line numbers: Nov27-overleaf.tex (28 Nov 10:45).

Independent of the bilayer data (can be done any time):
- L722 Fig. 3 caption: add "; dashed: $\propto S(\mathbf k)^{-1/2}$, the scaling of the sampling error (\cref{sec:variance})" before the closing brace.
- L847 Fig. 5 caption: "a second line at $2.3$--$2.7\,J$ carries" -> "a second line at $2.3$--$2.7\,J$, at the top of the plotted range, carries".

Waiting for final pool + norm:
- L801 Fig. 4 caption: "$(2C_{xx}+C_{zz})/3$ on $t\le0.30$, $24\,000$ samples per channel" -> "... on $t\le0.35$, N_xx $xx$ and N_zz $zz$ samples" (interim 10 500 / 37 500).
- L803: Goldstone "0.05(2)" -> interim 0.07(1).
- L806: window-limited sentence -> only (pi/5,0,0): interim 0.39(21) vs 1.10 (S = 0.28).
- L2751 bilayer-sizes caption: "(c, f) ... 24 000 samples per channel, t<=0.30" -> new counts, t<=0.35.
- L742-745 tab:compare: (pi,pi,0) 2.54(8)/2.34; (pi,0,pi) 2.91(6)/2.87; (pi,0,0) 2.98(15)/2.83; median 0.04 (interim).
- L760: add "$t\le0.35$ for the bilayer," to the window list.
- L863: median 0.09 -> 0.04 (interim).
- L866: "all but two ... within 2 sigma" -> "all but three": (pi/5,0,0) 0.39(21) vs 1.10; (2pi/5,2pi/5,0) 2.37(28) vs 2.63 [poles 2.37 (56%), 3.41 (44%)];
  (4pi/5,4pi/5,pi) 0.98(37) vs 1.52 [poles 0.98 (27%), 1.96 (73%)]; all window-limited (interim).
- Window rule: L684, L1572 (tab:norm caption), L1937 (appendix window), L2422: bilayer t<=0.35, norm XX
  (exception if XX < 98 %, otherwise "within the rule" like the 10x10 square).

Data/scripts: bilayer_analysis/bilayer_10_iso035.py (BIL10_RES = paper/Nov26-result/bil10_pool035/results, symlinks:
co-worker 1-48 + new 101-148) -> out/poles/bil10iso035_*; paper_figures_main.py now defaults BIL10TAG=bil10iso035, BIL10WIN=0.35.
