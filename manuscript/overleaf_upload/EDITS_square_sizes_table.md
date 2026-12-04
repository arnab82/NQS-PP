# Square size dependence: expand the existing table tab:app-square (no new table)

1. Comment out Fig. 17 (fig:square-sizes), as before.
2. In `tab:app-square`, replace the tabular body with:
```latex
\begin{tabular}{@{}lcccccc@{}}
\toprule
 & \multicolumn{3}{c}{$8\times8$} & $4\times4$ & $6\times6$ & $10\times10$ \\
\cmidrule(lr){2-4}
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & $t\le0.30$ & $t\le0.35$ & $t\le0.35$ \\
\midrule
$(\pi/2,\pi/2)$ & 0.67 & 2.55(2) & 2.58(1) & 2.73(1) & -- & -- \\
$(3\pi/4,\pi/4)$ & 0.67 & 2.48(2) & 2.50(1) & & & \\
$(\pi,0)$ & 0.67 & 2.39(4) & 2.41(2) & 2.72(2) & 2.50(1) & 2.43(5) \\
$(\pi,\pi/4)$ & 0.78 & 2.37(3) & 2.42(1) & & & \\
$(\pi,\pi/2)$ & 1.15 & 2.21(1) & 2.221(4) & & & \\
$(\pi,3\pi/4)$ & 2.09 & 1.407(5) & 1.378(4) & & & \\
$(\pi,\pi)$ & 15.51 & 0.13(1) & 0.163(3) & 0.575(5) & 0.273(1) & 0.109(3) \\
$(3\pi/4,3\pi/4)$ & 1.53 & 1.865(5) & 1.860(4) & & & \\
$(\pi/4,\pi/4)$ & 0.26 & 1.49(11) & 1.68(3) & & & \\
$(0,\pi/4)$ & 0.18 & 1.20(5) & 1.25(3) & & & \\
$(0,\pi/2)$ & 0.37 & 2.08(5) & 2.11(2) & & & \\
$(0,3\pi/4)$ & 0.57 & 2.47(2) & 2.44(1) & & & \\
\midrule
dip$^{a}$ & & & 0.17(2) & 0.00(2) & 0.09(1) & 0.13(6) \\
```
and the caption with:
```latex
\caption{Square lattice: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS, bootstrap errors in the last digits. $8\times8$ (190\,000 samples) on $t\le0.25$ and $t\le0.30$, with $S(\mathbf k)=C(\mathbf k,0)$; for the other sizes the lines at X, M and, where it exists, $(\pi/2,\pi/2)$: $4\times4$ (16\,000 samples, within $0.03\,J$ of exact Lanczos at every momentum), $6\times6$ (240\,000) and $10\times10$ (106\,000); --: not a momentum of the lattice.
$^{a}$Zone-boundary dip, the line at the zone-boundary partner minus $\omega(\pi,0)$: $(\pi/2,\pi/2)$ on $4\times4$ and $8\times8$, $(2\pi/3,\pi/3)$ on $6\times6$ (2.590(4)\,$J$) and $(3\pi/5,2\pi/5)$ on $10\times10$ (2.56(1)\,$J$); QMC on $8\times8$ gives $0.167\,J$~\cite{SandvikSingh2001}.}
```
3. Citations of the figure: \cref{fig:square-sizes} → \cref{tab:app-square} (main text L865 and appendix L2620); drop it in L2595/L2616 (see v2).
