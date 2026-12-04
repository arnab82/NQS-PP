# Final edits for overleaf-NOv25.tex (25 Nov, today's data = final)

Every FIND string occurs exactly once in overleaf-NOv25.tex. Fully applied copy: overleaf_upload/overleaf-NOv25_proposed.tex (diff it against yours).

## line 75 — insert after \maketitle
FIND:
```latex
(no abstract)
```
REPLACE:
```latex
\begin{abstract}
We introduce PP-NQS, a method for real-time spin correlation functions on periodic two-dimensional lattices that contracts a Pauli-propagated Heisenberg-picture operator with a symmetry-projected neural-network ground state.
Because the network is invariant under the translations and point-group operations of the torus, a single propagated source operator gives the dynamical structure factor at every momentum.
The contraction uses only amplitude ratios of the ground state, grouped by the sites that each Pauli string flips; for the exact propagated operator its local estimator has variance bounded by one, and the variational state is never evolved in time.
On 16-site lattices, the lowest excitation energies agree with exact dynamics to a median deviation of 0.013--0.033\,$J$.
For sign-problem-free models---the transverse-field Ising model at its critical point on $30\times30$ sites, the square-lattice Heisenberg antiferromagnet, and the Heisenberg bilayer on $2\times10\times10$ sites---the extracted bands follow quantum Monte Carlo results, including the zone-boundary dip at $(\pi,0)$.
For the frustrated $J_1$--$J_2$ model, where quantum Monte Carlo has a sign problem, we obtain bands at $J_2/J_1=0.2$, $0.3$ and $0.5$ on lattices up to $10\times10$; at $J_2/J_1=0.5$ the excitation at $(\pi,0)$ is bounded by $0.94(8)\,J$ and the weight at $(\pi,\pi)$ lies near zero frequency, consistent with a small or vanishing gap.
\end{abstract}
```

## line 264 — remove orange
FIND:
```latex
$\sigma^a_{\mathbf\Gamma}=2S^a_{\mathrm{tot}}${\color{orange}(\cref{sec:variance})}.
```
REPLACE:
```latex
$\sigma^a_{\mathbf\Gamma}=2S^a_{\mathrm{tot}}$ (\cref{sec:variance}).
```

## line 363 — comment
FIND:
```latex
line 363: % {\color{orange}I think it is repeated here}...
```
REPLACE:
```latex
(delete line)
```

## line 691 — 16-site bilayer median
FIND:
```latex
[BILAYER]$\,J$ for the Heisenberg bilayer
```
REPLACE:
```latex
$0.024\,J$ for the Heisenberg bilayer
```

## line 718 — tab:compare bilayer
FIND:
```latex
$\omega(\pi,\pi,0)$ & $2.54(10)$
```
REPLACE:
```latex
$\omega(\pi,\pi,0)$ & $2.52(10)$
```

## line 719
FIND:
```latex
$\omega(\pi,0,\pi)$ & $2.89(7)$
```
REPLACE:
```latex
$\omega(\pi,0,\pi)$ & $2.96(7)$
```

## line 720
FIND:
```latex
$\omega(\pi,0,0)$ & $2.97(11)$
```
REPLACE:
```latex
$\omega(\pi,0,0)$ & $2.95(10)$
```

## line 721
FIND:
```latex
median $\omega-\omega_{\rm QMC}$ & $0.11$
```
REPLACE:
```latex
median $\omega-\omega_{\rm QMC}$ & $0.09$
```

## line 725 — tab:compare J2=0.3 Sigma
FIND:
```latex
$2.32(35)^{b}$
```
REPLACE:
```latex
$2.31(39)^{b}$
```

## line 730 — tab:compare 10x10 X
FIND:
```latex
$\le0.97(9)$
```
REPLACE:
```latex
$\le0.94(8)$
```

## line 731
FIND:
```latex
within $1.3\sigma$ of
```
REPLACE:
```latex
within $1.5\sigma$ of
```

## line 732 — first moment
FIND:
```latex
$\le0.42(4)$
```
REPLACE:
```latex
$\le0.46(3)$
```

## line 737 — delete the whole line
FIND:
```latex
Bilayer: \draftnote{$2\times10\times10$, $t\le0.30$, provisional until the remaining tasks are pooled}.
```
REPLACE:
```latex
(delete)
```

## line 739 — footnote b
FIND:
```latex
carries $18\,\%$ of the weight
```
REPLACE:
```latex
carries $16\,\%$ of the weight
```

## line 742 — footnote e
FIND:
```latex
the largest distance from the nearer curve is $1.3\sigma$
```
REPLACE:
```latex
the largest distance from the nearer curve is $1.5\sigma$
```

## line 750 — optional
FIND:
```latex
is within $0.1\,J$ of the reference in all but one case,
```
REPLACE:
```latex
is within $0.1\,J$ of the reference in all but one case, the Goldstone-like line $(\pi,\pi,\pi)$ of the bilayer ($0.10\,J$, of which $0.08\,J$ is operator truncation; \cref{tab:app-bilayer16}),
```

## line 776 — fig:bands-signfree, no error bars
FIND:
```latex
Violet symbols show the PP-NQS line with bootstrap errors, from
```
REPLACE:
```latex
Violet symbols show the PP-NQS line, from
```

## line 776
FIND:
```latex
the bilayer (\draftnote{$2\times10\times10$, $(2C_{xx}+C_{zz})/3$ on $t\le0.30$, provisional until the remaining tasks are pooled}), and the TFIM, whose dominant line is extracted on $t\le0.5$.
```
REPLACE:
```latex
the bilayer ($2\times10\times10$, $(2C_{xx}+C_{zz})/3$ on $t\le0.30$, $24\,000$ samples per channel), and the TFIM, whose dominant line is extracted on $t\le0.5$. Bootstrap errors are listed in \cref{tab:compare} and shown in the appendix figures.
```

## line 778
FIND:
```latex
Open markers at zero frequency are not extracted lines: at $\Gamma$ the singlet has no weight, and in the $k_z=\pi$ bilayer channel the lowest pole at $(\pi,\pi,\pi)$, the Goldstone mode, lies at $\omega\le0.05\,J$.
```
REPLACE:
```latex
Open markers at zero frequency are not extracted lines: at $\Gamma$ the singlet has no weight. In the $k_z=\pi$ bilayer channel the Goldstone mode at $(\pi,\pi,\pi)$ is drawn at its fitted value, $0.05(2)\,J$, against $0.04\,J$ from QMC on $2\times20\times20$ sites.
```

## line 781
FIND:
```latex
At $(0,0,\pi)$ and $(\pi/5,0,0)$, where $S(\mathbf k)$ is small and the $t\le0.30$ fit is unstable, the symbol shows the median of the task bootstrap on $t\le0.25$ and the bar its 16--84\,\% range; $(\pi/5,0,0)$, next to $\Gamma$, remains window-limited.
```
REPLACE:
```latex
At $(\pi/5,0,0)$ and $(3\pi/5,0,0)$, where $S(\mathbf k)$ is small ($0.28$ and $0.40$), the line is window-limited, with bootstrap errors of $0.46$ and $0.61\,J$.
```

## line 822 — fig:bands-frustrated
FIND:
```latex
the open marker at $\Gamma$ marks the singlet's zero weight, not a fitted line.
```
REPLACE:
```latex
the open marker at $\Gamma$ marks the singlet's zero weight, not a fitted line. Between $\Gamma$ and $\mathrm X'$ the equal-time weight is small, $S(\mathbf k)=0.08$--$0.41$; there the lines are sampling-limited, and on $8\times8$ at $J_2/J_1=0.3$ a second line near $2.4\,J$ carries about half of the weight.
```

## line 826
FIND:
```latex
drawn at its fitted value, $0.06(7)\,J$.
```
REPLACE:
```latex
drawn at its fitted value, $0.07(6)\,J$.
```

## line 838
FIND:
```latex
PP-NQS lies a median $0.11\,J$ above the QMC values
```
REPLACE:
```latex
PP-NQS lies a median $0.09\,J$ above the QMC values
```

## line 841
FIND:
```latex
All momenta but one agree with QMC within $0.24\,J$. The exception, $(0,0,\pi)$, is sampling-limited: on $t\le0.30$ the bootstrap replicas split between two poles, while on $t\le0.25$ the line is $2.35\,J$ ($16$--$84\,\%$ range $2.16$--$2.53\,J$) against $2.31\,J$ from QMC (\cref{app:sys-bilayer}).
```
REPLACE:
```latex
All momenta but two agree with QMC within $0.24\,J$. The exceptions lie next to $\Gamma$ in the $k_z=0$ channel, where $S(\mathbf k)$ is small and the window is short: at $(\pi/5,0,0)$ the line, $0.26(46)\,J$ against $1.10\,J$, completes only a fraction of an oscillation within $t\le0.30$, and at $(3\pi/5,0,0)$, $1.91(61)\,J$ against $2.52\,J$, two lines share the weight; both are window-limited and lie within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```

## line 852 — delete (checked: 2.95(10))
FIND:
```latex
{\color{orange}re-check the 2x10x10 X value against the iso t<=0.30 pool before upload}
```
REPLACE:
```latex
(delete)
```

## line 881
FIND:
```latex
$1.04(25)\,J$ against $1.07\,J$
```
REPLACE:
```latex
$1.03(22)\,J$ against $1.07\,J$
```

## line 882
FIND:
```latex
the line is $2.32(35)\,J$
```
REPLACE:
```latex
the line is $2.31(39)\,J$
```

## line 883 — delete
FIND:
```latex
{\color{orange}update with the pooled extra samples; add the 6x6 J2=0.3 band}
```
REPLACE:
```latex
(delete)
```

## line 892 — delete
FIND:
```latex
{\color{orange}update X and S(M)/N at J2 = 0.5 after the extra samples are pooled.}
```
REPLACE:
```latex
(delete)
```

## line 895
FIND:
```latex
is $0.42(4)\,J$ (\cref{fig:app-first-moment})
```
REPLACE:
```latex
is $0.46(3)\,J$ (\cref{fig:app-first-moment})
```

## line 900
FIND:
```latex
through $1.04(25)\,J$ at $0.3$ to at most $0.97(9)\,J$ at $0.5$
```
REPLACE:
```latex
through $1.03(22)\,J$ at $0.3$ to at most $0.94(8)\,J$ at $0.5$
```

## line 901 — S(M)/N
FIND:
```latex
to $0.0175(3)$ on $10\times10$
```
REPLACE:
```latex
to $0.0173(2)$ on $10\times10$
```

## line 903 — delete
FIND:
```latex
{\color{orange}update X and S(M)/N at J2 = 0.3 after the extra samples are pooled.}
```
REPLACE:
```latex
(delete)
```

## line 952 — conclusion
FIND:
```latex
bounded from above by $0.97(9)\,J$; at $M$, most of the spectral weight lies near zero frequency, and the fit-free first moment is $0.42(4)\,J$.
```
REPLACE:
```latex
bounded from above by $0.94(8)\,J$; at $M$, most of the spectral weight lies near zero frequency, and the fit-free first moment is $0.46(3)\,J$.
```

## line 962 — fill in
FIND:
```latex
\section{Acknowledgements}
\section{Data Availability}
```
REPLACE:
```latex
\section{Acknowledgements}
% FILL IN: funding (grant numbers), people. Computing (standard IU text, check current wording):
This research was supported in part by Lilly Endowment, Inc., through its support for the Indiana University Pervasive Technology Institute.
\section{Data Availability}
The data that support the findings of this article are available from the authors upon reasonable request.
```

## line 1689 — private, must not reach arXiv source
FIND:
```latex
lines 1689--1707: commented PP-QMC subsection (mentions VB-QMC)
```
REPLACE:
```latex
(delete lines)
```

## line 2414 — tab:4x4
FIND:
```latex
& 0.99999 & [BILAYER] \\
```
REPLACE:
```latex
& 0.99999 & 0.024 / 0.10\,$J$ \\
```

## line 2559 — private
FIND:
```latex
lines 2559--2563: commented PP-QMC paragraph
```
REPLACE:
```latex
(delete lines)
```

## line 2660
FIND:
```latex
single line at the same window, 2.97(11)\,$J$
```
REPLACE:
```latex
single line at the same window, 2.95(10)\,$J$
```

## line 2673 — tab:app-bilayer16
FIND:
```latex
& 2.711 & PENDING \\
```
REPLACE:
```latex
& 2.711 & 2.744(58) \\
```

## line 2674
FIND:
```latex
& 3.225 & PENDING \\
```
REPLACE:
```latex
& 3.225 & 3.246(40) \\
```

## line 2675
FIND:
```latex
& 3.206 & PENDING \\
```
REPLACE:
```latex
& 3.206 & 3.191(15) \\
```

## line 2676
FIND:
```latex
& 2.585 & PENDING \\
```
REPLACE:
```latex
& 2.585 & 2.573(10) \\
```

## line 2677
FIND:
```latex
& 0.618 & PENDING \\
```
REPLACE:
```latex
& 0.618 & 0.599(39) \\
```

## line 2678
FIND:
```latex
& 3.234 & PENDING \\
```
REPLACE:
```latex
& 3.234 & 3.231(43) \\
```

## line 2679
FIND:
```latex
& 3.221 & PENDING \\
```
REPLACE:
```latex
& 3.221 & 3.227(11) \\
```

## line 2721
FIND:
```latex
at $t\le0.30$ (2.97(11)\,$J$)
```
REPLACE:
```latex
at $t\le0.30$ (2.95(10)\,$J$)
```

## line 2780 — S--S draft note
FIND:
```latex
\draftnote{The 6$\times$6 and 8$\times$8 states at 0.72 and 0.80 are being retrained with persistent chains from the first iteration; all numbers for these two couplings below are provisional. The dimer-phase results at 0.63 use the exact state and are unaffected.}
```
REPLACE:
```latex
The $6\times6$ and $8\times8$ states at $J'/J=0.72$ and $0.80$ are spin-contaminated; the numbers for these two couplings are reported as they stand and will be updated with improved states. The dimer-phase results at $J'/J=0.63$ use the exact state and are unaffected.
```

## line 2839 — comment
FIND:
```latex
line 2839: % TODO(SS 8x8)...
```
REPLACE:
```latex
(delete line)
```

## line 2899 — J2=0.3 appendix
FIND:
```latex
$(\pi,\pi/2)$ 1.61(3), $(\pi,3\pi/4)$ 1.15(1) and $(3\pi/4,3\pi/4)$ 1.46(3)
```
REPLACE:
```latex
$(\pi,\pi/2)$ 1.60(2), $(\pi,3\pi/4)$ 1.14(1) and $(3\pi/4,3\pi/4)$ 1.45(2)
```

## line 2899
FIND:
```latex
carry errors of 0.13--0.35\,$J$
```
REPLACE:
```latex
carry errors of 0.12--0.64\,$J$
```

## line 2899
FIND:
```latex
1.34(6)\,$J$ on $6\times6$ and 1.04(25)\,$J$ on $8\times8$
```
REPLACE:
```latex
1.39(6)\,$J$ on $6\times6$ and 1.03(22)\,$J$ on $8\times8$
```

## line 2899
FIND:
```latex
softens from 0.64 to 0.32 to 0.07\,$J$
```
REPLACE:
```latex
softens from 0.64 to 0.32 to 0.08\,$J$
```

## line 2908 — replace the 12 rows
FIND:
```latex
tab:app-j1j2-03 row
```
REPLACE:
```latex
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
```

## line 2929 — J2=0.3 sizes caption
FIND:
```latex
Grey open symbols: $S(\mathbf k)<0.5$, sampling-limited.
```
REPLACE:
```latex
Momenta with $S(\mathbf k)<0.5$ are sampling-limited.
```

## line 2958 — J1-J2 sizes caption
FIND:
```latex
36\,050 $xx$ and 67\,600 $zz$ samples
```
REPLACE:
```latex
46\,200 $xx$ and 73\,600 $zz$ samples
```

## Not changed here, still open
- line 70: author placeholder \author[2]{NCState Folks...}: replace with the real name(s) and affiliation [2].
- Acknowledgements: add funding and people; the IU sentence is the standard Pervasive Technology Institute text, check its current wording.
- Abstract: draft, edit freely.
