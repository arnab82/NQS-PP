# J1-J2 edits, FINAL pools (25 Nov, wed2) -- for overleaf-NOv25.tex
Pools: 10x10 J2=0.5 t<=0.40: 194 xx / 184 zz tasks (46,200 / 73,600 samples); 8x8 J2=0.3: 186 / 186 tasks (93,000 per channel);
6x6 J2=0.3: 40 / 40 tasks; 8x8 J2=0.2 unchanged (210 / 208; no new data).
Figures staged: figures/main/fig_bands_j1j2.pdf (no error bars), figures/J1J2/fig_j1j2_sizes.pdf, figures/J1J2/fig_j1j2_03_sizes.pdf.
Rule (user 25 Nov): no error bars in band figures; uncertainties as value(error) in the tables.

## tab:compare
725: 2.32(35)^{b} -> 2.31(39)^{b}
730: $\le0.97(9)$ -> $\le0.94(8)$
731: within $1.3\sigma$ of -> within $1.5\sigma$ of
732: $\le0.42(4)$ -> $\le0.46(3)$
739: carries $18\,\%$ of the weight -> carries $16\,\%$ of the weight
742: the largest distance from the nearer curve is $1.3\sigma$ -> the largest distance from the nearer curve is $1.5\sigma$

## fig:bands-frustrated caption
826: drawn at its fitted value, $0.06(7)\,J$. -> drawn at its fitted value, $0.07(6)\,J$.

## results text
881: $1.04(25)\,J$ against $1.07\,J$ -> $1.03(22)\,J$ against $1.07\,J$
882: the line is $2.32(35)\,J$ -> the line is $2.31(39)\,J$
883: delete the line  {\color{orange}update with the pooled extra samples; add the 6x6 J2=0.3 band}
895: is $0.42(4)\,J$ -> is $0.46(3)\,J$
900: through $1.04(25)\,J$ at $0.3$ to at most $0.97(9)\,J$ at $0.5$ -> through $1.03(22)\,J$ at $0.3$ to at most $0.94(8)\,J$ at $0.5$
952: bounded from above by $0.97(9)\,J$ -> bounded from above by $0.94(8)\,J$ ; first moment is $0.42(4)\,J$ -> first moment is $0.46(3)\,J$

## appendix J2 = 0.3 (line 2899)
$(\pi,\pi/2)$ 1.61(3), $(\pi,3\pi/4)$ 1.15(1) and $(3\pi/4,3\pi/4)$ 1.46(3) -> $(\pi,\pi/2)$ 1.60(2), $(\pi,3\pi/4)$ 1.14(1) and $(3\pi/4,3\pi/4)$ 1.45(2)
carry errors of 0.13--0.35\,$J$ -> carry errors of 0.12--0.64\,$J$
1.34(6)\,$J$ on $6\times6$ and 1.04(25)\,$J$ on $8\times8$ -> 1.39(6)\,$J$ on $6\times6$ and 1.03(22)\,$J$ on $8\times8$
softens from 0.64 to 0.32 to 0.07\,$J$ -> softens from 0.64 to 0.32 to 0.08\,$J$
("differ between the windows and the pencil by up to 0.6 J" still holds: X 0.86 / 1.03 / 1.48)

## tab:app-j1j2-03 (lines 2908-2919), replace the 12 rows
$(\pi/2,\pi/2)$ & 0.66 & 2.30(36) & 2.31(39) & 2.00 \\
$(3\pi/4,\pi/4)$ & 0.69 & 1.16(22) & 1.45(12) & 1.73 \\
$(\pi,0)$ & 0.69 & 0.86(35) & 1.03(22) & 1.48 \\
$(\pi,\pi/4)$ & 0.84 & 1.48(11) & 1.48(7) & 1.48 \\
$(\pi,\pi/2)$ & 1.32 & 1.61(5) & 1.60(2) & 1.60 \\
$(\pi,3\pi/4)$ & 2.33 & 1.16(2) & 1.14(1) & 1.14 \\
$(\pi,\pi)$ & 12.41 & 0.00(4) & 0.08(2) & 0.08 \\
$(3\pi/4,3\pi/4)$ & 1.67 & 1.44(5) & 1.45(2) & 1.45 \\
$(\pi/4,\pi/4)$ & 0.23 & 0.77(36) & 0.84(27) & 0.74 \\
$(0,\pi/4)$ & 0.27 & 1.70(56) & 1.56(64) & 1.35 \\
$(0,\pi/2)$ & 0.33 & 0.63(48) & 0.84(21) & 0.75 \\
$(0,3\pi/4)$ & 0.55 & 0.65(41) & 1.02(17) & 1.33 \\

## fig caption, line 2958 (J1-J2 sizes)
36\,050 $xx$ and 67\,600 $zz$ samples -> 46\,200 $xx$ and 73\,600 $zz$ samples

## fig:bands-frustrated caption (line 822, after "Symbols and spectral intensities follow \cref{fig:bands-signfree}; ...not a fitted line.")
ADD: Between $\Gamma$ and $\mathrm X'$ the equal-time weight is small, $S(\mathbf k)=0.08$--$0.41$, and the lines there are sampling-limited, with bootstrap errors of $0.1$--$0.6\,J$.
(figure: all points violet, no grey markers, no error bars -- user 25 Nov)

## fig:app-j1j2-03-sizes caption (line 2929): grey points removed from the figure (user 25 Nov)
FIND:    Grey open symbols: $S(\mathbf k)<0.5$, sampling-limited.
REPLACE: Momenta with $S(\mathbf k)<0.5$ are sampling-limited.
