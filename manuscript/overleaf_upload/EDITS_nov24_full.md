# Overleaf edits for overleaf-nov24.tex — full pass, 24 Nov 2026

Line numbers: `overleaf-nov24.tex` saved 15:25. Previous = your text; Proposed = paste. PENDING items wait for tonight's w10 run.

## 1. fig:accuracy caption, systems (line 690)

**Previous**
```latex
(a)~PP-NQS excitation energy against the reference value: exact time evolution of the exact ground state on $4\times4$ lattices (violet; TFIM at $g_c$, 2D Heisenberg model, and $J_1$--$J_2$ model at $J_2/J_1=0.2$, $0.3$, and $0.5$).
```
**Proposed**
```latex
(a)~PP-NQS excitation energy against the reference value: exact time evolution of the exact ground state on $4\times4$ lattices (violet; TFIM at $g_c$, 2D Heisenberg model, and $J_1$--$J_2$ model at $J_2/J_1=0.2$, $0.3$, and $0.5$) and on the 16-site Heisenberg bilayer at $J_\perp=J$.
```

## 2. fig:accuracy caption, samples (line 692)

**Previous**
```latex
The TFIM uses $C^{zz}$ ($80\,000$ samples per time step), whereas the Heisenberg models use $C_{\mathrm{iso}}$ averaged over the star of $\mathbf k$, with $16\,000$ samples per time step for the 2D Heisenberg model and the $J_1$--$J_2$ model at $J_2/J_1=0.3$, and $8\,000$ at $J_2/J_1=0.5$.
```
**Proposed**
```latex
The TFIM uses $C^{zz}$ ($80\,000$ samples per time step), whereas the Heisenberg models use $C_{\mathrm{iso}}$ averaged over the star of $\mathbf k$, with $16\,000$ samples per time step for the 2D Heisenberg model and the $J_1$--$J_2$ model at $J_2/J_1=0.3$, and $28\,000$ ($C^{xx}$) and $32\,000$ ($C^{zz}$) at $J_2/J_1=0.5$. For the 16-site bilayer, PP-NQS uses the operator truncated at $10^{-6}+w_{10}$ with $8\,000$ samples per time step and channel (\cref{tab:app-bilayer16}).
```

## 3. accuracy paragraph (line 749)

**Previous**
```latex
For the $J_1$--$J_2$ model, the median deviations at this window are $0.04\,J$ at $J_2/J_1=0.2$ and $0.01\,J$ at $J_2/J_1=0.5$ with the $\alpha=8$ pair-product state, the largest being $0.23(29)\,J$ at the weak momentum $(\pi/2,0)$ (\cref{fig:accuracy}).
```
**Proposed**
```latex
For the $J_1$--$J_2$ model, the median deviations at this window are $0.04\,J$ at $J_2/J_1=0.2$ and $0.015\,J$ at $J_2/J_1=0.5$ with the $\alpha=8$ pair-product state, the largest being $0.15(28)\,J$ at the weak momentum $(\pi/2,0)$ (\cref{fig:accuracy}).
```

## 4. accuracy paragraph, new bilayer sentence (numbers filled in when the w10 run finishes) (insert after line 749)

**Previous**
```latex
(new text)
```
**Proposed**
```latex
For the 16-site Heisenberg bilayer, with the operator truncated at $10^{-6}+w_{10}$, the median deviation is [PENDING: tonight's run]\,$J$; with the production truncation $10^{-6}+w_8$ two weak lines, $(0,0,\pi)$ and the Goldstone-like line at $(\pi,\pi,\pi)$, are shifted by $0.3\,J$ by the truncation alone (\cref{tab:app-bilayer16}).
```

## 5. weak-momenta sentence (line 756)

**Previous**
```latex
Weak momenta are less accurate, as expected from a sampling error that scales as $\sqrt{N/[N_s S(\mathbf k)]}$ (\cref{sec:variance}): the largest deviation, $0.23(29)\,J$ at $(\pi/2,0)$ on the $4\times4$ $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ where $S(\mathbf k)=0.26$, lies within its statistical uncertainty, and exact time evolution of the same variational state brings this line within $0.05\,J$ of the exact-state result (\cref{tab:4x4}).
```
**Proposed**
```latex
Weak momenta are less accurate, as expected from a sampling error that scales as $\sqrt{N/[N_s S(\mathbf k)]}$ (\cref{sec:variance}): the largest deviation, $0.15(28)\,J$ at $(\pi/2,0)$ on the $4\times4$ $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ where $S(\mathbf k)=0.26$, lies within its statistical uncertainty, and exact time evolution of the same variational state brings this line within $0.05\,J$ of the exact-state result (\cref{tab:4x4}).
```

## 6. tab:compare (line 715)

**Previous**
```latex
Heisenberg bilayer, & $2\times10\times10$ / $2\times20\times20$ & $\omega(\pi,\pi,0)$ & $2.52(10)$ & $2.34$ & QMC + SAC \cite{Lohofer2015} \\
```
**Proposed**
```latex
Heisenberg bilayer, & $2\times10\times10$ / $2\times20\times20$ & $\omega(\pi,\pi,0)$ & $2.54(10)$ & $2.34$ & QMC + SAC \cite{Lohofer2015} \\
```

## 7. tab:compare (line 716)

**Previous**
```latex
$J_\perp=J$ & & $\omega(\pi,0,\pi)$ & $2.93(17)$ & $2.87$ & QMC + SAC \cite{Lohofer2015} \\
```
**Proposed**
```latex
$J_\perp=J$ & & $\omega(\pi,0,\pi)$ & $2.89(7)$ & $2.87$ & QMC + SAC \cite{Lohofer2015} \\
```

## 8. tab:compare (line 717)

**Previous**
```latex
 & & $\omega(\pi,0,0)$ & $2.94(13)$ & $2.83$ & QMC + SAC \cite{Lohofer2015} \\
```
**Proposed**
```latex
 & & $\omega(\pi,0,0)$ & $2.97(11)$ & $2.83$ & QMC + SAC \cite{Lohofer2015} \\
```

## 9. tab:compare (line 718)

**Previous**
```latex
 & & median $\omega-\omega_{\rm QMC}$ & $0.12$ & -- & \\
```
**Proposed**
```latex
 & & median $\omega-\omega_{\rm QMC}$ & $0.11$ & -- & \\
```

## 10. tab:compare (line 720)

**Previous**
```latex
$J_1$--$J_2$, $J_2/J_1=0.2$ & $8\times8$ / -- & $\omega(\pi,0)$ & $1.26(25)$ & $2.25$; $1.07^{a}$ & VMC at 0; 0.3 \cite{FerrariBecca2018} \\
```
**Proposed**
```latex
$J_1$--$J_2$, $J_2/J_1=0.2$ & $8\times8$ / -- & $\omega(\pi,0)$ & $1.35(18)$ & $2.25$; $1.07^{a}$ & VMC at 0; 0.3 \cite{FerrariBecca2018} \\
```

## 11. tab:compare (line 721)

**Previous**
```latex
 & & $\omega(\pi/2,\pi/2)$ & $2.17(13)$ & $2.38$; $1.91^{a}$ & VMC at 0; 0.3 \cite{FerrariBecca2018} \\
```
**Proposed**
```latex
 & & $\omega(\pi/2,\pi/2)$ & $2.16(10)$ & $2.38$; $1.91^{a}$ & VMC at 0; 0.3 \cite{FerrariBecca2018} \\
```

## 12. tab:compare (line 722)

**Previous**
```latex
$J_1$--$J_2$, $J_2/J_1=0.3$ & $8\times8$ / $22\times22$ & $\omega(\pi/2,\pi/2)$ & $1.34(34)^{b}$ & $1.93$ & VMC \cite{FerrariBecca2018} \\
```
**Proposed**
```latex
$J_1$--$J_2$, $J_2/J_1=0.3$ & $8\times8$ / $22\times22$ & $\omega(\pi/2,\pi/2)$ & $2.32(35)^{b}$ & $1.93$ & VMC \cite{FerrariBecca2018} \\
```

## 13. tab:compare (line 727)

**Previous**
```latex
 & $10\times10$ / -- & $\omega(\pi,0)$ & $\le0.83(13)$ & $(0.44;\ 0.36)^{d}$ & VMC at 0.45; 0.55 \cite{FerrariBecca2018} \\
```
**Proposed**
```latex
 & $10\times10$ / -- & $\omega(\pi,0)$ & $\le0.97(9)$ & $(0.44;\ 0.36)^{d}$ & VMC at 0.45; 0.55 \cite{FerrariBecca2018} \\
```

## 14. tab:compare footnote b (line 736)

**Previous**
```latex
$^{b}$Sampling-limited: the pole carries $24\,\%$ of the spectral weight.
```
**Proposed**
```latex
$^{b}$Sampling-limited ($S(\mathbf k)=0.66$); a weaker pole below the line carries $18\,\%$ of the weight and is not stable across task subsets.
```

## 15. fig:bands-signfree caption, panel (b) (line 778)

**Previous**
```latex
Panel (b) compares with the magnon pole from QMC and stochastic analytic continuation on $48\times48$ sites \cite{Shao2017}, digitized from Fig.~5 of that reference (cell centres of the vector figure, $0.05\,J$ grid, $\pm0.025\,J$; no points at M and $\Gamma$).
```
**Proposed**
```latex
Panel (b) compares with the magnon pole from QMC and stochastic analytic continuation on $48\times48$ sites \cite{Shao2017}, digitized from Fig.~5 of that reference (cell centres of the vector figure, $0.05\,J$ grid, $\pm0.025\,J$; no points at M and $\Gamma$). The open diamond marks the QMC + SAC magnon energy at $(\pi,0)$ on the same $10\times10$ lattice, $2.22\,J$, from Fig.~7(a) of Ref.~\cite{Shao2017}.
```

## 16. fig:bands-signfree caption, panels (c, d) (line 780)

**Previous**
```latex
Panels (c) and (d) compare the symmetric ($k_z=0$) and antisymmetric ($k_z=\pi$) bilayer channels with QMC and stochastic analytic continuation on $2\times20\times20$ sites \cite{Lohofer2015}, digitized from Fig.~3 of that reference (marker centres of the vector figure, better than $0.01\,J$).
```
**Proposed**
```latex
Panels (c) and (d) compare the symmetric ($k_z=0$) and antisymmetric ($k_z=\pi$) bilayer channels with QMC and stochastic analytic continuation on $2\times20\times20$ sites \cite{Lohofer2015}, digitized from Fig.~3 of that reference (marker centres of the vector figure, better than $0.01\,J$). At $(0,0,\pi)$ and $(\pi/5,0,0)$, where $S(\mathbf k)$ is small and the $t\le0.30$ fit is unstable, the symbol shows the median of the task bootstrap on $t\le0.25$ and the bar its 16--84\,\% range; $(\pi/5,0,0)$, next to $\Gamma$, remains window-limited.
```

## 17. fig:bands-frustrated caption, panel (d) (line 820)

**Previous**
```latex
(d) $10\times10$, $J_2/J_1=0.5$, $t\le0.40$ (retained norm $96.5\,\%$; see text), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ (dashed) and $0.55$ (dotted) \cite{FerrariBecca2018}; the near-zero pole at M is drawn at its fitted value, $-0.06(14)\,J$.
```
**Proposed**
```latex
(d) $10\times10$, $J_2/J_1=0.5$, $t\le0.40$ (retained norm $96.5\,\%$; see text), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ (dashed) and $0.55$ (dotted) \cite{FerrariBecca2018}; the near-zero pole at M is drawn at its fitted value, $0.06(7)\,J$.
```

## 18. bilayer paragraph (line 832)

**Previous**
```latex
Along the path, PP-NQS lies a median $0.12\,J$ above the QMC values (\cref{tab:compare}).
```
**Proposed**
```latex
Along the path, PP-NQS lies a median $0.11\,J$ above the QMC values (\cref{tab:compare}).
```

## 19. bilayer paragraph, exceptions (line 835)

**Previous**
```latex
Nearly all momenta agree with QMC within $0.24\,J$, with only two exceptions: $(\pi,\pi/5,0)$ sits $0.25(11)\,J$ higher, and $(0,0,\pi)$ is sampling-limited with an uncertainty of $0.8\,J$ (\cref{app:sys-bilayer}).
```
**Proposed**
```latex
All momenta but one agree with QMC within $0.24\,J$. The exception, $(0,0,\pi)$, is sampling-limited: on $t\le0.30$ the bootstrap replicas split between two poles, while on $t\le0.25$ the line is $2.35\,J$ ($16$--$84\,\%$ range $2.16$--$2.53\,J$) against $2.31\,J$ from QMC (\cref{app:sys-bilayer}).
```

## 20. bilayer paragraph, X (line 842)

**Previous**
```latex
A longer window, a rank-1 fit, or the larger lattice gives a single pole consistent with QMC (\cref{app:sys-bilayer}).
```
**Proposed**
```latex
A longer window, a rank-1 fit, or the larger lattice gives a single pole consistent with QMC; on $2\times10\times10$ it is $2.97(11)\,J$ against $2.83\,J$ (\cref{app:sys-bilayer}).
```

## 21. bilayer paragraph, Goldstone sentence [OPTIONAL — your call] (line 843)

**Previous**
```latex
The Goldstone-mode gap at $(\pi,\pi,\pi)$ also decreases with lattice size. Together with the staggered structure factor approaching a finite value with increasing $L$ (\cref{fig:fss}c), these results are consistent with long-range N\'eel order at $J_\perp=J$.
```
**Proposed**
```latex
At $(\pi,\pi,\pi)$ the line lies far below the frequency resolution of the window on all three lattices, as expected for the Goldstone mode; the window does not resolve its finite-size gap. Together with the staggered structure factor approaching a finite value with increasing $L$ (\cref{fig:fss}c), these results are consistent with long-range N\'eel order at $J_\perp=J$.
```

## 22. orange note (line 846)

**Previous**
```latex
{\color{orange}re-check the 2x10x10 X value against the iso t<=0.30 pool before upload}
```
**Proposed**
```latex
(delete the line)
```

## 23. J2 = 0.3 paragraph (line 875)

**Previous**
```latex
At $J_2/J_1=0.3$, the spectrum lies above the VMC band (\cref{fig:bands-frustrated}b), consistent with the combined effects of the short-window bias and finite-size differences. It also shows a softened mode at $M$.
```
**Proposed**
```latex
At $J_2/J_1=0.3$, the $8\times8$ line follows the VMC band at $X$, $1.04(25)\,J$ against $1.07\,J$, and between $X$ and $M$ (\cref{fig:bands-frustrated}b); between $\Gamma$ and $X'$, where the weight is small, it lies below the band with large uncertainties. It also shows a softened mode at $M$.
```

## 24. J2 = 0.3 paragraph, Sigma (line 876)

**Previous**
```latex
Along the path, only $\Sigma=(\pi/2,\pi/2)$ is sampling-limited; there, the dominant mode carries one quarter of the spectral weight (\cref{tab:compare}).
```
**Proposed**
```latex
At $\Sigma=(\pi/2,\pi/2)$ the line is $2.32(35)\,J$, between the exact $4\times4$ value ($2.17\,J$) and VMC on $22\times22$ ($1.93\,J$); this momentum is sampling-limited (\cref{tab:compare}). The size dependence from $4\times4$ to $8\times8$ is shown in \cref{fig:app-j1j2-03-sizes}.
```

## 25. orange note (line 877)

**Previous**
```latex
{\color{orange}update with the pooled extra samples; add the 6x6 J2=0.3 band}
```
**Proposed**
```latex
(delete the line)
```

## 26. orange note (line 886)

**Previous**
```latex
{\color{orange}update X and S(M)/N at J2 = 0.5 after the extra samples are pooled.}
```
**Proposed**
```latex
(delete the line)
```

## 27. X across couplings (line 894)

**Previous**
```latex
The softening at $X$ is systematic across the three couplings: the line falls from $1.26(25)\,J$ at $J_2/J_1=0.2$ to at most $0.83(13)\,J$ at $J_2/J_1=0.5$ (\cref{fig:bands-frustrated}).
```
**Proposed**
```latex
The line at $X$ decreases with frustration, from $1.35(18)\,J$ at $J_2/J_1=0.2$ through $1.04(25)\,J$ at $0.3$ to at most $0.97(9)\,J$ at $0.5$ (\cref{fig:bands-frustrated}); neighbouring values agree within their uncertainties, so the trend rests on the three couplings together.
```

## 28. stray line (line 896)

**Previous**
```latex
That makes the size dependence clearer. I’d write:
```
**Proposed**
```latex
(delete the line)
```

## 29. orange note (line 898)

**Previous**
```latex
{\color{orange}update X and S(M)/N at J2 = 0.3 after the extra samples are pooled.}
```
**Proposed**
```latex
(delete the line)
```

## 30. bilayer appendix, X on 2x10x10 (line 2701)

**Previous**
```latex
The $2\times10\times10$ lattice gives a single line at the same window, 3.06(20)\,$J$, so the split is an artifact of the short 8$\times$8 record rather than a second line.
```
**Proposed**
```latex
The $2\times10\times10$ lattice gives a single line at the same window, 2.97(11)\,$J$, so the split is an artifact of the short 8$\times$8 record rather than a second line.
```

## 31. J2 = 0.2 appendix, bands (line 2885)

**Previous**
```latex
$(\pi,2\pi/3)$ 1.42(3)\,$J$, $(2\pi/3,2\pi/3)$ 1.95(3)\,$J$. 8$\times$8: $(\pi,3\pi/4)$ 1.26(2)\,$J$, $(3\pi/4,3\pi/4)$ 1.64(3)\,$J$,
```
**Proposed**
```latex
$(\pi,2\pi/3)$ 1.42(3)\,$J$, $(2\pi/3,2\pi/3)$ 1.95(3)\,$J$. 8$\times$8: $(\pi,3\pi/4)$ 1.26(1)\,$J$, $(3\pi/4,3\pi/4)$ 1.64(2)\,$J$,
```

## 32. J2 = 0.2 appendix, bands (line 2886)

**Previous**
```latex
$(\pi/2,\pi/2)$ 2.06(24) / 2.17(13)\,$J$; at X the two windows give 0.76(57) and 1.26(25)\,$J$ so the line at X is sampling-limited with the present samples.
```
**Proposed**
```latex
$(\pi/2,\pi/2)$ 2.10(22) / 2.16(10)\,$J$, X 1.09(40) / 1.35(18)\,$J$.
```

## 33. J2 = 0.2 appendix, table body (lines 2898-2909; 210 xx / 208 zz tasks)

**Previous**
```latex
$(\pi/2,\pi/2)$ & 0.70 & 2.06(24) & 2.17(13) & 2.17 \\
$(3\pi/4,\pi/4)$ & 0.66 & 1.90(10) & 1.91(5) & 1.90 \\
$(\pi,0)$ & 0.67 & 0.76(57) & 1.26(25) & 1.43 \\
$(\pi,\pi/4)$ & 0.81 & 1.77(19) & 1.75(12) & 1.73 \\
$(\pi,\pi/2)$ & 1.26 & 1.79(8) & 1.77(5) & 1.75 \\
$(\pi,3\pi/4)$ & 2.23 & 1.26(2) & 1.23(1) & 1.22 \\
$(\pi,\pi)$ & 13.82 & 0.09(18) & 0.13(2) & 0.13 \\
$(3\pi/4,3\pi/4)$ & 1.62 & 1.64(3) & 1.63(2) & 1.63 \\
$(\pi/4,\pi/4)$ & 0.25 & 1.88(50) & 0.58(55) & 0.37 \\
$(0,\pi/4)$ & 0.20 & 0.51(34) & 0.66(25) & 0.70 \\
$(0,\pi/2)$ & 0.34 & 1.68(19) & 1.72(10) & 1.69 \\
$(0,3\pi/4)$ & 0.58 & 1.59(24) & 1.67(12) & 1.61 \\
```
**Proposed**
```latex
$(\pi/2,\pi/2)$ & 0.70 & 2.10(22) & 2.16(10) & 2.20 \\
$(3\pi/4,\pi/4)$ & 0.67 & 1.84(11) & 1.89(6) & 1.89 \\
$(\pi,0)$ & 0.66 & 1.09(40) & 1.35(18) & 1.26 \\
$(\pi,\pi/4)$ & 0.82 & 1.73(15) & 1.74(9) & 1.74 \\
$(\pi,\pi/2)$ & 1.23 & 1.78(6) & 1.77(4) & 1.77 \\
$(\pi,3\pi/4)$ & 2.24 & 1.26(1) & 1.25(1) & 1.23 \\
$(\pi,\pi)$ & 13.86 & 0.10(2) & 0.12(1) & 0.12 \\
$(3\pi/4,3\pi/4)$ & 1.62 & 1.64(2) & 1.62(1) & 1.62 \\
$(\pi/4,\pi/4)$ & 0.24 & 0.91(45) & 1.24(22) & 1.22 \\
$(0,\pi/4)$ & 0.20 & 0.51(30) & 0.61(18) & 0.57 \\
$(0,\pi/2)$ & 0.35 & 1.66(13) & 1.70(7) & 1.71 \\
$(0,3\pi/4)$ & 0.56 & 1.28(35) & 1.59(12) & 1.64 \\
```

## 34. J2 = 0.2 appendix, What is resolved (lines 2915-2918)

**Previous**
```latex
\paragraph{What is resolved.} Five momenta are resolved to 0.05\,$J$ or better (\cref{tab:app-j1j2-02}): $(3\pi/4,\pi/4)$ 1.91(5),
$(\pi,\pi/2)$ 1.77(5), $(\pi,3\pi/4)$ 1.23(1), M 0.13(2) and $(3\pi/4,3\pi/4)$ 1.63(2)\,$J$, with the windows and the pencil within
0.04\,$J$. At $(\pi/2,\pi/2)$, $(\pi,\pi/4)$, $(0,\pi/2)$ and $(0,3\pi/4)$ the windows and the pencil agree within 0.11\,$J$, with errors of 0.10--0.13\,$J$.
At X the two windows give 0.76(57) and 1.26(25)\,$J$ and the pencil 1.43\,$J$, so X is sampling-limited with the present samples, as are $(\pi/4,\pi/4)$ and $(0,\pi/4)$, where $S(\mathbf k)\le0.25$.
```
**Proposed**
```latex
\paragraph{What is resolved.} Five momenta are resolved to 0.06\,$J$ or better (\cref{tab:app-j1j2-02}): $(3\pi/4,\pi/4)$ 1.89(6),
$(\pi,\pi/2)$ 1.77(4), $(\pi,3\pi/4)$ 1.25(1), M 0.12(1) and $(3\pi/4,3\pi/4)$ 1.62(1)\,$J$, with the windows and the pencil within
0.05\,$J$. At $(\pi/2,\pi/2)$, $(\pi,\pi/4)$ and $(0,\pi/2)$ the windows and the pencil agree within 0.10\,$J$, with errors of 0.07--0.10\,$J$ on $t\le0.30$.
At X the two windows give 1.09(40) and 1.35(18)\,$J$ and the pencil 1.26\,$J$, consistent within the errors of the shorter window. At $(0,3\pi/4)$ the shorter window lies 0.3\,$J$ lower, and $(\pi/4,\pi/4)$ and $(0,\pi/4)$, where $S(\mathbf k)\le0.25$, remain sampling-limited.
```

## 35. New subsection J2 = 0.3 (insert before line 2920, the J2 = 0.5 subsection)

**Previous**
```latex
(new text)
```
**Proposed**
```latex
\subsection{\texorpdfstring{$J_1$--$J_2$ model, $J_2=0.3$}{J1--J2 model, J2 = 0.3}}
\label{app:sys-j1j2-03}
\paragraph{Bands and size dependence.} On $8\times8$ the zone-boundary and diagonal lines are resolved to $0.03\,J$ or better: $(\pi,\pi/2)$ 1.61(3), $(\pi,3\pi/4)$ 1.15(1) and $(3\pi/4,3\pi/4)$ 1.46(3)\,$J$, with the windows and the pencil within $0.02\,J$ (\cref{tab:app-j1j2-03}). Momenta with $S(\mathbf k)\lesssim0.7$, including $\Sigma$ and X, carry errors of 0.13--0.35\,$J$ and differ between the windows and the pencil by up to 0.6\,$J$; they are sampling-limited. Across lattice sizes (\cref{fig:app-j1j2-03-sizes}) the line at X is 1.72(11)\,$J$ on $4\times4$ (exact 1.69\,$J$), 1.34(6)\,$J$ on $6\times6$ and 1.04(25)\,$J$ on $8\times8$, against 1.07\,$J$ from VMC on $22\times22$, and the line at M softens from 0.64 to 0.32 to 0.07\,$J$, as expected for the tower of states of the N\'eel state.

\begin{table}[t]
\centering\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lcccc@{}}
\toprule
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil, $t\le0.30$ \\
\midrule
$(\pi/2,\pi/2)$ & 0.66 & 2.26(29) & 2.32(35) & 1.88 \\
$(3\pi/4,\pi/4)$ & 0.69 & 1.11(27) & 1.43(13) & 1.73 \\
$(\pi,0)$ & 0.69 & 0.97(35) & 1.04(25) & 1.53 \\
$(\pi,\pi/4)$ & 0.84 & 1.46(12) & 1.48(8) & 1.49 \\
$(\pi,\pi/2)$ & 1.32 & 1.63(5) & 1.61(3) & 1.61 \\
$(\pi,3\pi/4)$ & 2.32 & 1.16(2) & 1.15(1) & 1.15 \\
$(\pi,\pi)$ & 12.39 & $-0.01(5)$ & 0.07(3) & 0.07 \\
$(3\pi/4,3\pi/4)$ & 1.65 & 1.46(5) & 1.46(3) & 1.47 \\
$(\pi/4,\pi/4)$ & 0.25 & 0.50(57) & 0.78(31) & 0.70 \\
$(0,\pi/4)$ & 0.28 & 0.36(45) & 0.06(66) & 1.30 \\
$(0,\pi/2)$ & 0.33 & 0.48(63) & 0.78(31) & 1.05 \\
$(0,3\pi/4)$ & 0.54 & 0.85(35) & 1.15(18) & 1.31 \\
\bottomrule
\end{tabular}
\caption{$J_1$--$J_2$ model, $J_2/J_1=0.3$, $8\times8$: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), rank 2 on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and the symmetric matrix pencil on $t\le0.30$; at M the near-zero pole.}
\label{tab:app-j1j2-03}
\end{table}

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{J1J2/fig_j1j2_03_sizes.pdf}
\caption{$J_1$--$J_2$ model at $J_2/J_1=0.3$: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ on (a) $4\times4$, (b) $6\times6$ and (c) $8\times8$ lattices, rank-2 spectral fit on $t\le0.30$, with the PP-NQS lowest line and task-bootstrap errors. Grey open symbols: $S(\mathbf k)<0.5$, sampling-limited. Diamonds in (a): exact Lanczos lines of the same lattice; dotted in (b, c): VMC on $22\times22$ at the same coupling \cite{FerrariBecca2018}.}
\label{fig:app-j1j2-03-sizes}
\end{figure*}
```

## 36. Bilayer appendix, 16-site truncation test (insert after line 2709)

**Previous**
```latex
(new text)
```
**Proposed**
```latex
\paragraph{Truncation test on 16 sites.} On the 16-site bilayer (two tilted $\sqrt8\times\sqrt8$ layers, $J_\perp=J$) the exact dynamics is available, so the truncation can be tested on its own by contracting the truncated operator with the exact ground state (\cref{tab:app-bilayer16}). With the production truncation, $10^{-6}+w_8$, five of the seven lines agree with the exact ones within $0.04\,J$, but the two slowest and weakest lines are shifted: $(0,0,\pi)$ by $0.37\,J$ and the Goldstone-like line at $(\pi,\pi,\pi)$ by $0.25\,J$. Raising the weight cap to 10 reduces these shifts to $0.06$ and $0.08\,J$ and keeps the other lines within $0.02\,J$; we therefore use $10^{-6}+w_{10}$ for the 16-site bilayer in \cref{fig:accuracy}. On $2\times10\times10$ these are the momenta we treat as sampling- or window-limited.
[TABLE tab:app-bilayer16: columns exact / 1e-6+w8 / 1e-6+w10 / PP-NQS (w10) — PP-NQS column filled in when tonight's run finishes]
```

## 37. fig:j1j2 caption (line 2945)

**Previous**
```latex
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Top, $J_2=0.2$: (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; bottom, $J_2=0.5$: (d) 4$\times$4, (e) 6$\times$6, (f) 10$\times$10. Windows $t\le0.30$, and $t\le0.35$ for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.35$: 13\,500 $xx$ and 48\,000 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 \cite{FerrariBecca2018}.}
```
**Proposed**
```latex
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Top, $J_2=0.2$: (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; bottom, $J_2=0.5$: (d) 4$\times$4, (e) 6$\times$6, (f) 10$\times$10. Windows $t\le0.30$, and $t\le0.40$ for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 36\,050 $xx$ and 67\,600 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 \cite{FerrariBecca2018}.}
```
