# Full edit list: overleaf_dec1.tex → overleaf_v2.tex

Generated from a line-by-line comparison of the two files, so it is complete. Line numbers are those of **overleaf_dec1.tex**. Apply the items from the **bottom up** (highest line first) so earlier line numbers stay valid.

Simplest route: replace the Overleaf `.tex` with `overleaf_v2.tex` as a whole. This list is for applying the changes by hand.

Also needed: the 10 figures in `overleaf_upload/upload_figures_new/` and the `FerrariBecca2020` entry in `theory_refs.bib` (item at the end).

**103 changes:** 22 comment out, 77 replace, 4 insert.

## 1. COMMENT OUT — L214

Put `%` at the start of lines 214 (1 line), starting with:
```latex
Results for the Shastry--Sutherland model, whose ground states are not yet free of spin contamination at the f
```

## 2. COMMENT OUT — L452

Put `%` at the start of lines 452 (1 line), starting with:
```latex
Contracting it with an exact ground state, when one is known, removes variational-state and sampling errors an
```

## 3. COMMENT OUT — L670

Put `%` at the start of lines 670 (1 line), starting with:
```latex
The Shastry--Sutherland model, benchmarked without sampling against an exact dimer-product state, is treated i
```

## 4. REPLACE — L697

FIND
```latex
A rank-1 fit, which over a short window approximates the weight-averaged frequency of the low-energy line and the higher-energy spectral weight, lies higher, by a median of $0.12$--$0.35\,J$ (\cref{fig:extract,tab:app-methods}), whereas allowing damped poles lowers the frequency by $0.4$--$0.9\,J$, because damping and frequency cannot be separated reliably over the short window
```
REPLACE WITH
```latex
A rank-1 fit, which over a short window approximates the weight-averaged frequency of the low-energy line and the higher-energy spectral weight, lies higher, by a median of $0.12$--$0.27\,J$ (\cref{tab:app-methods}), whereas allowing damped poles lowers the frequency by $0.4$--$0.9\,J$, because damping and frequency cannot be separated reliably over the short window
```

## 5. REPLACE — L745–747

FIND
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.50(2)$ & $0.50$; $0.470$ & Lanczos \cite{FerrariBecca2018}; NQS \cite{ChenHeyl2024} \\
 & & $\omega(2\pi/3,\pi/3)$ & $1.47(8)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
 & & $\omega(\pi,0)$ & $0.89(8)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```
REPLACE WITH
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.48(1)$ & $0.50$; $0.470$ & Lanczos \cite{FerrariBecca2018}; NQS \cite{ChenHeyl2024} \\
 & & $\omega(2\pi/3,\pi/3)$ & $1.50(3)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
 & & $\omega(\pi,0)$ & $0.93(3)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```

## 6. REPLACE — L751

FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$ & NQS, $S=1$ gap \cite{ChenHeyl2024} \\
```
REPLACE WITH
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$; $0.216(3)^{g}$ & NQS \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020}, $S=1$ gap \\
```

## 7. REPLACE — L755

FIND
```latex
\caption{Comparison of PP-NQS with published results. Frequencies are in units of $J$ (or $J_1$ for the $J_1$--$J_2$ model), obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer, $t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$; values give upper bounds where a momentum is window-limited, see \cref{sec:res-extraction}).
```
REPLACE WITH
```latex
\caption{Comparison of PP-NQS with published results. Frequencies are in units of $J$ (or $J_1$ for the $J_1$--$J_2$ model), obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$, $t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$; values give upper bounds where a momentum is window-limited, see \cref{sec:res-extraction}).
```

## 8. INSERT — after L757

REPLACE WITH
```latex
QMC with stochastic analytic continuation is digitized from Fig.~5 ($48\times48$, $\pm0.025\,J$) and Fig.~7(a) ($10\times10$ at $(\pi,0)$, $2.22\,J$) of Ref.~\cite{Shao2017} and from Fig.~3 of Ref.~\cite{Lohofer2015} (better than $0.01\,J$).
```

## 9. REPLACE — L761

FIND
```latex
$^{d}$Not a direct benchmark at $J_2/J_1=0.5$, as no large-lattice spectrum has been published at this coupling; values in parentheses show $22\times22$ VMC results at the neighboring couplings $J_2/J_1=0.45$ (N\'eel) and $0.55$ (gapless spin liquid), straddling the transition at $J_2/J_1\approx0.48$ \cite{FerrariBecca2018}, for reference only.
```
REPLACE WITH
```latex
$^{d}$Not a direct benchmark at $J_2/J_1=0.5$, since the coupling or the lattice differs; values in parentheses show $22\times22$ VMC results at the neighboring couplings $J_2/J_1=0.45$ (N\'eel) and $0.55$ (gapless spin liquid), straddling the transition at $J_2/J_1\approx0.48$ \cite{FerrariBecca2018}, for reference only.
```

## 10. INSERT — after L763

REPLACE WITH
```latex
$^{g}$Lowest $S=1$ excitation at M on the same lattice and coupling from Gutzwiller-projected fermionic wave functions, read from Fig.~4 of Ref.~\cite{FerrariBecca2020}.
```

## 11. REPLACE — L771

FIND
```latex
For $S(\mathbf k)\ge0.5$, the PP-NQS excitation energy is within $0.1\,J$ of the reference in all but one case, the Goldstone-like line $(\pi,\pi,\pi)$ of the bilayer ($0.10\,J$, of which $0.08\,J$ is operator truncation; \cref{tab:app-bilayer16}), with typical deviations of about $0.02\,J$ across energies ranging from the $1\,J$ critical TFIM gap to its $10\,J$ zone-boundary excitation.
```
REPLACE WITH
```latex
For $S(\mathbf k)\ge0.5$, the PP-NQS excitation energy is within $0.1\,J$ of the reference in all but one case, the Goldstone-like line $(\pi,\pi,\pi)$ of the bilayer ($0.10\,J$, of which $0.08\,J$ is operator truncation; \cref{app:sys-bilayer}), with typical deviations of about $0.02\,J$ across energies ranging from the $1\,J$ critical TFIM gap to its $10\,J$ zone-boundary excitation.
```

## 12. COMMENT OUT — L781

Put `%` at the start of lines 781 (1 line), starting with:
```latex
When Markov chains are too short, a state whose training samples look converged can still hide weight in a hig
```

## 13. REPLACE — L831

FIND
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_signfree_strips.pdf}
```
REPLACE WITH
```latex
\includegraphics[width=\linewidth]{main/fig_bands_signfree_strips.pdf}
```

## 14. REPLACE — L863

FIND
```latex
The PP-NQS bands show the zone-boundary dip emerging with system size (\cref{fig:square-sizes}).
```
REPLACE WITH
```latex
The PP-NQS bands show the zone-boundary dip emerging with system size (\cref{tab:app-square}).
```

## 15. REPLACE — L874

FIND
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_j1j2_dec01_strips.pdf}
```
REPLACE WITH
```latex
\includegraphics[width=\linewidth]{main/fig_bands_j1j2_strips.pdf}
```

## 16. REPLACE — L892

FIND
```latex
All momenta but two lie within $0.24\,J$ of the larger-lattice QMC line. At $(\pi/5,0,0)$, next to $\Gamma$ in the $k_z=0$ channel, $S(\mathbf k)$ is small and the line changes with the set of pooled samples, so this momentum is sampling-limited. At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution; the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```
REPLACE WITH
```latex
All momenta but two lie within $0.24\,J$ of the larger-lattice QMC line. At $(\pi/5,0,0)$, next to $\Gamma$ in the $k_z=0$ channel, $S(\mathbf k)$ is small and the line changes with the set of pooled samples, so this momentum is sampling-limited. At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution: the lower one, which we show, carries only $24\,\%$ of $S(\mathbf k)$, most of the weight lies in a second pole near $1.9\,J$, and the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```

## 17. REPLACE — L935

FIND
```latex
Between $\Gamma$ and $X'$, $(0,\pi/2)$ is window-limited and $(0,\pi/4)$ is not resolved; at $M$ the weight lies in a near-zero pole. Next to \(\Gamma\), where the weight is small, the \((\pi/4,\pi/4)\) PP-NQS line lies \(0.19(10)\,J\) below the corresponding \(22\times22\) VMC value (\cref{fig:bands-frustrated}b); the difference in lattice size may contribute to this offset. 
```
REPLACE WITH
```latex
Between $\Gamma$ and $X'$, $(0,\pi/2)$ is window-limited and $(0,\pi/4)$ is not resolved; at $M$ the weight lies in a near-zero pole, and between $\Gamma$ and $X'$ a second line at $2.3$--$2.7\,J$ carries $37$--$57\,\%$ of the weight. Next to \(\Gamma\), where the weight is small, the \((\pi/4,\pi/4)\) PP-NQS line lies \(0.19(10)\,J\) below the corresponding \(22\times22\) VMC value (\cref{fig:bands-frustrated}b); the difference in lattice size may contribute to this offset. 
```

## 18. REPLACE — L939–940

FIND
```latex
On the $6\times6$ lattice, the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.
```
REPLACE WITH
```latex
On the $6\times6$ lattice ($t\le0.35$), the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
Along the zone boundary the lines lie $0.1$--$0.2\,J$ above the lowest exact level; at $X$, two exact eigenstates ($0.78$ and $1.33\,J$) lie closer than the frequency resolution of the window.
The exact spectrum, fitted in the same way on the same window, gives the same lines: PP-NQS agrees with it within $0.04\,J$ at every momentum with $S(\mathbf k)>0.5$, so the remaining offset reflects the window, not the state.
The PP-NQS lines also lie closer to the exact levels than the VMC results of Ref.~\cite{FerrariBecca2018} at seven of nine momenta (median deviation $0.10$ against $0.16\,J$).
```

## 19. REPLACE — L948

FIND
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(5)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```
REPLACE WITH
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(5)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$ from neural-network states~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```

## 20. COMMENT OUT — L974

Put `%` at the start of lines 974 (1 line), starting with:
```latex
On the Shastry--Sutherland lattice, near the plaquette and proposed spin-liquid phases, it develops a hidden h
```

## 21. REPLACE — L1033

FIND
```latex
We then describe how translation, point-group and spin-parity symmetries are imposed, and introduce the pair-product factor used for the frustrated $J_1$--$J_2$ model and the exact dimer state of the Shastry--Sutherland model.
```
REPLACE WITH
```latex
We then describe how translation, point-group and spin-parity symmetries are imposed, and introduce the pair-product factor used for the frustrated $J_1$--$J_2$ model.
```

## 22. COMMENT OUT — L1067

Put `%` at the start of lines 1067 (1 line), starting with:
```latex
For the Shastry--Sutherland model at $J'/J=0.72$ and $0.80$, the Marshall sign of the underlying square lattic
```

## 23. COMMENT OUT — L1128

Put `%` at the start of lines 1128 (1 line), starting with:
```latex
For the Shastry--Sutherland lattice, $G$ consists of the four point operations and four glides of $p4g$, again
```

## 24. REPLACE — L1149–1150

FIND
```latex
All production states lie in the trivial representation $A_1$, except the Shastry--Sutherland dimer product, for which a $C_4$ rotation reverses the orientation of $N/4$ singlets, so that $\chi(C_4)=(-1)^{N/4}$, i.e.\ $-1$ on 36 and 100 sites.
The representation is chosen before the optimization and kept fixed, $A_1$ by default and the representation of the exact product when the optimization starts from the dimer product.
```
REPLACE WITH
```latex
All production states lie in the trivial representation $A_1$.
The representation is chosen before the optimization and kept fixed.
```

## 25. COMMENT OUT — L1229–1235

Put `%` at the start of lines 1229–1235 (7 lines), starting with:
```latex
\subsection{Exact dimer state}
```

## 26. COMMENT OUT — L1268–1273

Put `%` at the start of lines 1268–1273 (6 lines), starting with:
```latex
\subsubsection{Bond moves}
```

## 27. REPLACE — L1350

FIND
```latex
With $\lambda=4$ and $\alpha\ge8$ the penalty does not cost energy, and $\langle S^2\rangle$ falls to 0.003--0.09 for the square, $2\times8\times8$ bilayer and $J_1$--$J_2$ states (\cref{tab:app-nqs}); the Shastry--Sutherland states are discussed in \cref{app:ss}.
```
REPLACE WITH
```latex
With $\lambda=4$ and $\alpha\ge8$ the penalty does not cost energy, and $\langle S^2\rangle$ falls to 0.003--0.09 for the square, $2\times8\times8$ bilayer and $J_1$--$J_2$ states (\cref{tab:app-nqs}).
```

## 28. COMMENT OUT — L1428–1429

Put `%` at the start of lines 1428–1429 (2 lines), starting with:
```latex
\subsubsection{Projection on frustrated lattices}
```

## 29. COMMENT OUT — L1450–1455

Put `%` at the start of lines 1450–1455 (6 lines), starting with:
```latex
\section{Reference ground state: the exact dimer product}
```

## 30. COMMENT OUT — L1458–1464

Put `%` at the start of lines 1458–1464 (7 lines), starting with:
```latex
For the dimer product $\ket D=\bigotimes_{\rm dimers}\ket{\rm singlet}$, the expectation value $\bra DP\ket D$
```

## 31. REPLACE — L1535

FIND
```latex
The truncation error is therefore measured directly, by comparing weight caps $w=6$, 8 and 10 at fixed cutoff and, where available, by an exact contraction (\cref{sec:dimer}).
```
REPLACE WITH
```latex
The truncation error is therefore measured directly, by comparing weight caps $w=6$, 8 and 10 at fixed cutoff.
```

## 32. REPLACE — L1543

FIND
```latex
It is then read by any number of contraction tasks and by every ground state, whether NQS, MPS or dimer product.
```
REPLACE WITH
```latex
It is then read by any number of contraction tasks and by every ground state, whether NQS or MPS.
```

## 33. COMMENT OUT — L1572–1575

Put `%` at the start of lines 1572–1575 (4 lines), starting with:
```latex
\multicolumn{5}{@{}l}{Shastry--Sutherland (\cref{app:ss})} \\
```

## 34. REPLACE — L1754

FIND
```latex
On lattices with $m$ sites per unit cell, such as the bilayer ($m=2$) and the Shastry--Sutherland lattice ($m=4$), the physical structure factor is an average over the $m$ sources $s$ of a cell.
```
REPLACE WITH
```latex
On lattices with $m$ sites per unit cell, such as the bilayer ($m=2$), the physical structure factor is an average over the $m$ sources $s$ of a cell.
```

## 35. INSERT — after L1826

REPLACE WITH
```latex


```

## 36. REPLACE — L1834

FIND
```latex
The same comparison over every resolved momentum of the $J_1$--$J_2$ and Shastry--Sutherland lattices at $t\le0.30$ gives a consistent picture.
```
REPLACE WITH
```latex
The same comparison over every resolved momentum of the $J_1$--$J_2$ lattices at $t\le0.30$ gives a consistent picture.
```

## 37. INSERT — after L1928

REPLACE WITH
```latex
The lowest line is the lowest pole that carries at least 20\,\% of the weight (\cref{eq:band-selection}); lowering this threshold to 10\,\% selects a noise pole at X on the 8$\times$8 $J_1$--$J_2$ lattice at $J_2/J_1=0.2$.
```

## 38. REPLACE — L1930–1934

FIND
```latex
\subsubsection{Lowest line}
Lowering the weight threshold of \cref{eq:band-selection} from 20 to 10\,\% selects a noise pole at X on the 8$\times$8 $J_1$--$J_2$ lattice at $J_2/J_1=0.2$.

\subsubsection{Window}
Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
```
REPLACE WITH
```latex
Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, fitted to $t\le0.35$ (retained norm XX\,\%); and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
```

## 39. REPLACE — L1939

FIND
```latex
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$); the Shastry--Sutherland operators keep at least 0.9987 on $6\times6$ and $8\times8$.
```
REPLACE WITH
```latex
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$).
```

## 40. REPLACE — L1941–1942

FIND
```latex
\subsubsection{Rank and window against exact dynamics}
On the 4$\times$4 $J_1$--$J_2$ lattice, we compare exact and PP-NQS signals on the same window grid and record the median error of the lowest line over all momenta.
```
REPLACE WITH
```latex
Exact dynamics on the 4$\times$4 $J_1$--$J_2$ lattice tests rank and window together: exact and PP-NQS signals are fitted on the same window grid, and we record the median error of the lowest line over all momenta.
```

## 41. REPLACE — L1949–1953

FIND
```latex
\subsubsection{Comparison with an exact spectrum on 36 sites}
For the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$, the exact Lanczos spectrum is known~\cite{FerrariBecca2018}.
Fitted on $t\le0.30$, the rank-2 lowest line agrees with the exact lowest line at M (0.50\,$J$) and at $(2\pi/3,\pi/3)$ (1.45\,$J$) within 0.02\,$J$.
At X the exact spectrum has two lines, near 0.78 and 1.33\,$J$, and rank 2 returns about 0.89\,$J$, between them and closer to the lower one.
Rank 1 lies 0.1--0.5\,$J$ above rank 2 at every momentum.
```
REPLACE WITH
```latex
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$, where the exact Lanczos spectrum is known~\cite{FerrariBecca2018}, the rank-2 lowest line on $t\le0.35$ agrees with the exact lowest level at M (0.48 against 0.50\,$J$) and at $(2\pi/3,\pi/3)$ (1.50 against 1.45\,$J$).
At X the exact spectrum has two lines, near 0.78 and 1.33\,$J$, and rank 2 returns 0.93\,$J$, between them; the exact spectrum fitted in the same way gives the same value (\cref{app:sys-j1j2-05}).
```

## 42. REPLACE — L1955–1956

FIND
```latex
\subsubsection{Damping}
Fitting decaying poles ($\gamma\ge0$) to the same data moves the line down by 0.4--0.9\,$J$, because within less than one oscillation period (at $t\le0.30$ the zone-boundary line advances by $\omega t\approx2.9$\,rad) a width and a frequency cannot be separated.
```
REPLACE WITH
```latex
Allowing decaying poles ($\gamma\ge0$) moves the line down by 0.4--0.9\,$J$, because within less than one oscillation period (at $t\le0.30$ the zone-boundary line advances by $\omega t\approx2.9$\,rad) a width and a frequency cannot be separated.
```

## 43. REPLACE — L1959–1961

FIND
```latex
\subsubsection{Other methods}
Rank 3, the symmetric matrix pencil and windowed filter diagonalization (\cref{sec:pencil}), applied to the same bootstrap replicas, agree with rank 2 where one line carries most of the weight.
Where two lines share the weight, as near X on the 8$\times$8 Shastry--Sutherland lattice and between M and X in the $J_1$--$J_2$ model, they spread by up to 0.5\,$J$, and the momentum is reported as window-limited.
```
REPLACE WITH
```latex
Rank 3 and the symmetric matrix pencil (\cref{sec:pencil}), applied to the same bootstrap replicas, agree with rank 2 where one line carries most of the weight.
Where two lines share the weight, as between M and X in the $J_1$--$J_2$ model, they spread by up to 0.5\,$J$, and the momentum is reported as window-limited.
```

## 44. REPLACE — L2212

FIND
```latex
propagation & $\delta t$, cutoff $\varepsilon$, weight cap $w$ & $w=8\to10$, $\varepsilon$ sweep; exact dimer contraction \\
```
REPLACE WITH
```latex
propagation & $\delta t$, cutoff $\varepsilon$, weight cap $w$ & $w=8\to10$, $\varepsilon$ sweep; exact 4$\times$4 evolution \\
```

## 45. REPLACE — L2305–2306

FIND
```latex
\subsubsection{Time window}
The number of strings $|W(t)|$ grows rapidly with time.
```
REPLACE WITH
```latex
The time window is limited because the number of strings $|W(t)|$ grows rapidly with time.
```

## 46. REPLACE — L2310

FIND
```latex
Examples are the second Lanczos peaks at $J_2/J_1=0.5$ and the momenta of the Shastry--Sutherland model with several lines.
```
REPLACE WITH
```latex
An example is the second Lanczos peak at X at $J_2/J_1=0.5$.
```

## 47. REPLACE — L2312–2313

FIND
```latex
\subsubsection{Truncation bias}
The truncation can mimic a physical feature.
```
REPLACE WITH
```latex
The truncation can also mimic a physical feature.
```

## 48. REPLACE — L2317–2318

FIND
```latex
\subsubsection{Statistics and cost at large $N$}
The relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).
```
REPLACE WITH
```latex
At large $N$, the relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).
```

## 49. REPLACE — L2338

FIND
```latex
The outcome is summarized in \cref{sec:res-protocol}; the numbers are given here (\cref{fig:app-rank}).
```
REPLACE WITH
```latex
The outcome is summarized in \cref{sec:res-protocol}; the numbers are given here.
A one-pole fit follows the weight-averaged frequency of the lowest line and the higher-energy weight, so it lies above the lowest line at every momentum with continuum weight: over all systems the median shift rank 1 $-$ rank 2 is 0.12--0.27\,$J$ (\cref{tab:app-methods}).
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ ($t\le0.35$), rank 1 lies 0.09--0.50\,$J$ above rank 2; at X it returns 1.21\,$J$ against the exact lowest level of 0.78\,$J$, whereas rank 2 gives 0.93\,$J$ (\cref{tab:app-j1j2-05}).
```

## 50. REPLACE — L2340–2355

FIND
```latex

\begin{figure*}[t]
\centering
\includegraphics[width=0.9\linewidth]{appendix/fig_extraction.pdf}
\caption{Why rank 2. (a) $J_1$--$J_2$, 6$\times$6, $J_2=0.5$, PP-NQS data fitted on $t\le0.30$: the effective rank-1 frequency (triangles) and the rank-2 lowest line (circles), bootstrap errors over tasks; open diamonds: exact Lanczos peaks of the same 36-site
lattice \cite{FerrariBecca2018}. (b) 4$\times$4 $J_1$--$J_2$, where exact dynamics is available: median error over all momenta of the
lowest line against the exact one, as a function of the fit window $t_{\max}$, for rank 2 (solid colours) and rank 1 (faint), on the
exact signals (diamonds) and on the PP-NQS signals of the trained states (circles); solid $J_2=0.5$, dashed $J_2=0.2$.}
\label{fig:app-rank}\label{fig:extract}
\end{figure*}

Rank 1 lies above the lowest line at every momentum with continuum weight (\cref{fig:app-rank}a).
Over all systems the median shift rank 1 $-$ rank 2 is 0.12--0.35\,$J$ (\cref{tab:app-methods}).
At X of 6$\times$6 $J_2=0.5$ it returns 1.22\,$J$ against the exact
0.78\,$J$, whereas rank 2 gives 0.84--0.89\,$J$.
On 4$\times$4 (\cref{fig:app-rank}b) the rank-1 error decreases only slowly with the window (0.17\,$J$ at $t\le0.30$ for $J_2=0.5$), because a one-pole model follows the combined spectral weight rather than the lowest line.
```
REPLACE WITH
```latex
On 4$\times$4, where exact dynamics is available, the rank-1 error decreases only slowly with the window (0.17\,$J$ at $t\le0.30$ for $J_2=0.5$).
```

## 51. REPLACE — L2366

FIND
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil.pdf}
```
REPLACE WITH
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil_v2.pdf}
```

## 52. COMMENT OUT — L2383–2388

Put `%` at the start of lines 2383–2388 (6 lines), starting with:
```latex
S--S 0.63, 6$\times$6 & 7 & 0.005 & 0.002 & $+0.35$ & 1.00 \\
```

## 53. REPLACE — L2393

FIND
```latex
$n_{\mathbf k}$: resolved momenta. S--S: Shastry--Sutherland.}
```
REPLACE WITH
```latex
$n_{\mathbf k}$: resolved momenta.}
```

## 54. REPLACE — L2397–2398

FIND
```latex
The two extraction methods agree to a median 0.005--0.031\,$J$ at $t\le0.30$, within the bootstrap error at 75--100\,\% of the momenta (\cref{fig:app-pencil},\cref{tab:app-methods}), whereas at $t\le0.25$ the medians are 0.006--0.055\,$J$.
The outliers in \cref{fig:app-pencil}a are momenta with small $S(\mathbf k)$ or two lines of similar weight within $\pi/t_{\max}$ (8$\times$8 Shastry--Sutherland near X, $J_1$--$J_2$ between M and X), which are reported as sampling- or window-limited.
```
REPLACE WITH
```latex
The two extraction methods agree to a median 0.008--0.025\,$J$ at $t\le0.30$, within the bootstrap error at 90--92\,\% of the momenta (\cref{fig:app-pencil},\cref{tab:app-methods}), whereas at $t\le0.25$ the medians are 0.012--0.021\,$J$.
The outliers in \cref{fig:app-pencil}a are momenta with small $S(\mathbf k)$ or two lines of similar weight within $\pi/t_{\max}$ ($J_1$--$J_2$ between M and X), which are reported as sampling- or window-limited.
```

## 55. REPLACE — L2407

FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_window_norm.pdf}
```
REPLACE WITH
```latex
\includegraphics[width=\linewidth]{appendix/fig_window_norm_v2.pdf}
```

## 56. REPLACE — L2433

FIND
```latex
The largest spreads are the 8$\times$8 Shastry--Sutherland model at $J'/J=0.80$ and $J_1$--$J_2$ at $J_2=0.2$, where several momenta carry two lines.
```
REPLACE WITH
```latex
The largest spread is $J_1$--$J_2$ at $J_2=0.2$, where several momenta carry two lines.
```

## 57. COMMENT OUT — L2460–2464

Put `%` at the start of lines 2460–2464 (5 lines), starting with:
```latex
\midrule
```

## 58. REPLACE — L2479

FIND
```latex
(a)~PP-NQS against reference lines for the TFIM at $g_c$, the 2D Heisenberg model, the Heisenberg bilayer at $J_\perp=J$ (operator $10^{-6}+w_{10}$, \cref{tab:app-bilayer16}) and the $J_1$--$J_2$ model at $J_2/J_1=0.2$, $0.3$ and $0.5$, with bootstrap errors. The shaded band marks deviations below $0.1\,J$; the inset shows the full range, including the TFIM lines up to $10\,J$.
```
REPLACE WITH
```latex
(a)~PP-NQS against reference lines for the TFIM at $g_c$, the 2D Heisenberg model, the Heisenberg bilayer at $J_\perp=J$ (operator $10^{-6}+w_{10}$, \cref{app:sys-bilayer}) and the $J_1$--$J_2$ model at $J_2/J_1=0.2$, $0.3$ and $0.5$, with bootstrap errors. The shaded band marks deviations below $0.1\,J$; the inset shows the full range, including the TFIM lines up to $10\,J$.
```

## 59. REPLACE — L2490

FIND
```latex
Our ground states lie below the CNN energies at $L=8$--24 with 6.5--8.6 times smaller variance (\cref{fig:tfim-bench}a, b).
```
REPLACE WITH
```latex
Our ground states lie below the CNN energies at $L=8$--24 with 6.5--8.6 times smaller variance.
```

## 60. REPLACE — L2503

FIND
```latex
The energy per site lies $(2.5$--$5.1)\times10^{-5}$ below the CNN at every size where both exist, and the variance per site is $4\times10^{-5}$--$10^{-4}$ against $(2.6$--$7.4)\times10^{-4}$ (\cref{fig:tfim-bench}a,b).
```
REPLACE WITH
```latex
The energy per site lies $(2.5$--$5.1)\times10^{-5}$ below the CNN at every size where both exist, and the variance per site is $4\times10^{-5}$--$10^{-4}$ against $(2.6$--$7.4)\times10^{-4}$.
```

## 61. REPLACE — L2505

FIND
```latex
$|S(\Gamma,t)|/S(\Gamma,0)$, constant in the exact dynamics apart from the slow gap phase, stays within 4\,\% of 1 to $t=0.5$ at every size (\cref{fig:tfim-bench}c): the truncated operator keeps the uniform mode. With weight cap 6 instead of 8, on the same samples, the 20$\times$20 band moves by at most 0.01\,$J$ (\cref{app:tfim-trunc}).
```
REPLACE WITH
```latex
$|S(\Gamma,t)|/S(\Gamma,0)$, constant in the exact dynamics apart from the slow gap phase, stays within 4\,\% of 1 to $t=0.5$ at every size: the truncated operator keeps the uniform mode. With weight cap 6 instead of 8, on the same samples, the 20$\times$20 band moves by at most 0.01\,$J$ (\cref{app:tfim-trunc}).
```

## 62. COMMENT OUT — L2508–2515

Put `%` at the start of lines 2508–2515 (8 lines), starting with:
```latex
\begin{figure*}[t]
```

## 63. REPLACE — L2539–2540

FIND
```latex
\includegraphics[width=0.9\linewidth]{TFIM/fig_tfim_checks.pdf}
\caption{TFIM checks at $g_c$. (a, b) 4$\times$4 against exact dynamics of the exact ground state: ${\rm Re}\,C_j(t)$ at the source, a nearest and a next-nearest neighbor (points: PP-NQS; lines: exact), and the dominant line along $\Gamma$--X--M--$\Gamma$ from $t\le0.5$ (exact signal, rank 3; PP-NQS, ranks 1 and 2; dotted: exact gap). (c) $\Gamma$ gap on 30$\times$30 against the fit window, ranks 1--3, jackknife errors over 24 tasks. (d) $\Delta(\Gamma)\cdot L$ (rank 1) for $L=8$--30; dashed: CNN on $L\le12$ \cite{MendesSantos2023}. (e, f) Weight cap on 20$\times$20: the same 8 tasks contracted with $W(t)$ at $w\le6$ and $w\le8$ ($10^{-6}$ cutoff), band (rank 1, $t\le0.5$) and paired difference $\omega_{w6}-\omega_{w8}$, jackknife errors.}
```
REPLACE WITH
```latex
\includegraphics[width=0.9\linewidth]{TFIM/fig_tfim_checks_v2.pdf}
\caption{TFIM at $g_c$ on 4$\times$4 against exact dynamics of the exact ground state. (a) ${\rm Re}\,C_j(t)$ at the source, a nearest and a next-nearest neighbor (points: PP-NQS; lines: exact). (b) The dominant line along $\Gamma$--X--M--$\Gamma$ from $t\le0.5$ (exact signal, rank 3; PP-NQS, ranks 1 and 2; dotted: exact gap).}
```

## 64. REPLACE — L2550–2551

FIND
```latex
On 30$\times$30 ranks 1--3 agree within the jackknife errors at every window from $t\le0.20$ to 0.50 (0.173--0.185\,$J$, \cref{fig:app-tfim-checks}c); at $t\le0.5$ the errors are smallest, and rank 1 gives 0.183(5)\,$J$.
$\Delta\cdot L$ is flat in the window within errors for every size (\cref{fig:app-tfim-checks}d), at 4.6--5.1 for $L=8$--24 at $t\le0.5$ against 4.37 for the CNN on $L\le12$; at 30$\times$30 it is 5.5, an upper bound (\cref{fig:tfim}).
```
REPLACE WITH
```latex
On 30$\times$30 ranks 1--3 agree within the jackknife errors at every window from $t\le0.20$ to 0.50 (0.173--0.185\,$J$); at $t\le0.5$ the errors are smallest, and rank 1 gives 0.183(5)\,$J$.
$\Delta\cdot L$ is flat in the window within errors for every size, at 4.6--5.1 for $L=8$--24 at $t\le0.5$ against 4.37 for the CNN on $L\le12$; at 30$\times$30 it is 5.5, an upper bound (\cref{fig:tfim}).
```

## 65. REPLACE — L2559

FIND
```latex
band of width 9.5\,$J$, with a systematic $+0.005\,J$ near the zone boundary (\cref{fig:app-tfim-checks}e, f); the $\Gamma$ gap changes by
```
REPLACE WITH
```latex
band of width 9.5\,$J$, with a systematic $+0.005\,J$ near the zone boundary; the $\Gamma$ gap changes by
```

## 66. REPLACE — L2564

FIND
```latex
\paragraph{Training.} The TFIM states (RBM, $\alpha=4$, translation symmetry, no spin penalty, so no $\langle S^2\rangle$) converge in 200--400 iterations at every size; from $L=8$ on the energy ends below the CNN and the variance several times lower (\cref{fig:tfim-bench}a, b).
```
REPLACE WITH
```latex
\paragraph{Training.} The TFIM states (RBM, $\alpha=4$, translation symmetry, no spin penalty, so no $\langle S^2\rangle$) converge in 200--400 iterations at every size; from $L=8$ on the energy ends below the CNN and the variance several times lower.
```

## 67. REPLACE — L2594–2595

FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_fullbz_all.pdf}
\caption{Lowest line on every momentum of the lattice, all $L^2$ momenta fitted independently by rank-2 PSD-Prony: (a) square, 10$\times$10 (106\,000 samples, $t\le0.35$); (b, c) bilayer, $2\times8\times8$, $k_z=0$ and $\pi$ ($t\le0.35$); (d) $J_1$--$J_2$, 8$\times$8, $J_2=0.2$ ($t\le0.30$); (e--g) Shastry--Sutherland, 10$\times$10, $J'/J=0.63$ (exact dimer state, no sampling), 0.72 and 0.80 ($t\le0.30$); (h) TFIM, 30$\times$30, $g_c$ (dominant line, $t\le0.5$). Hatched: bootstrap error above 0.3\,$J$; open circle at $\Gamma$: $\omega=0$ with zero weight for a singlet, not fitted; dashed: the path $\Gamma$--X--M--$\Gamma$ of the band figures.}
```
REPLACE WITH
```latex
\includegraphics[width=\linewidth]{appendix/fig_fullbz_all_v2.pdf}
\caption{Lowest line on every momentum of the lattice, all $L^2$ momenta fitted independently by rank-2 PSD-Prony: (a) TFIM, 30$\times$30, $g_c$ (dominant line, $t\le0.5$); (b) square, 10$\times$10 (106\,000 samples, $t\le0.35$); (c, d) bilayer, $2\times10\times10$, $k_z=0$ and $\pi$ ($t\le0.35$, 21 $xx$ and 21 $zz$ tasks, as in \cref{fig:bands-signfree}); (e) $J_1$--$J_2$, 8$\times$8, $J_2=0.2$ ($t\le0.30$); (f) $J_1$--$J_2$, 10$\times$10, $J_2=0.5$ ($t\le0.40$, same tasks as \cref{fig:bands-frustrated}d). Hatched: bootstrap error above 0.3\,$J$; open circle at $\Gamma$: $\omega=0$ with zero weight for a singlet, not fitted; dashed: the path $\Gamma$--X--M--$\Gamma$ of the band figures.}
```

## 68. REPLACE — L2613

FIND
```latex
The corresponding band, obtained from $190\,000$ samples, is shown in \cref{fig:square-sizes}c, with the extracted lines reported in \cref{tab:app-square}.
```
REPLACE WITH
```latex
The extracted lines, from $190\,000$ samples, are reported in \cref{tab:app-square}.
```

## 69. REPLACE — L2634

FIND
```latex
The $10\times10$ state was contracted with $106\,000$ samples through $t\le0.35$ (\cref{fig:square-sizes}d). Its spectrum closely follows that of the $8\times8$ lattice, with a low-energy tower-of-states line at M and a weakly dispersive zone boundary near $2.4$--$2.6\,J$. The M-point energy decreases from $0.168(1)\,J$ on $8\times8$ to $0.109(3)\,J$ on $10\times10$, consistent with the expected Anderson-tower scaling; a simple $1/N$ extrapolation from $8\times8$ gives $0.108\,J$.
```
REPLACE WITH
```latex
The $10\times10$ state was contracted with $106\,000$ samples through $t\le0.35$. Its spectrum closely follows that of the $8\times8$ lattice, with a low-energy tower-of-states line at M and a weakly dispersive zone boundary near $2.4$--$2.6\,J$. The M-point energy decreases from $0.168(1)\,J$ on $8\times8$ to $0.109(3)\,J$ on $10\times10$, consistent with the expected Anderson-tower scaling; a simple $1/N$ extrapolation from $8\times8$ gives $0.108\,J$.
```

## 70. REPLACE — L2636

FIND
```latex
The equal-time structure factor remains close to QMC (\cref{fig:square-fss}a). We obtain $S(\pi,\pi)/N=0.0538(3)$ at $L=10$, compared with the QMC value $0.0531$, an excess of $1.3\,\%$; at $L=8$, the corresponding values are $0.0606(3)$ and $0.0593$, an excess of $2.2\,\%$~\cite{Sandvik1997}. The zone-boundary dip observed on $8\times8$ also persists on $10\times10$, although $(\pi/2,\pi/2)$ is not an allowed momentum. At $t\le0.35$, the extracted line rises from $2.42(5)\,J$ at X and $2.43(2)\,J$ at $(4\pi/5,\pi/5)$ to $2.56(1)\,J$ at $(3\pi/5,2\pi/5)$, giving a dip of $0.13(5)\,J$. At the same window, the $8\times8$ difference between X and $(\pi/2,\pi/2)$ is $0.17(1)\,J$.
```
REPLACE WITH
```latex
The equal-time structure factor remains close to QMC (\cref{fig:fss}b). We obtain $S(\pi,\pi)/N=0.0538(3)$ at $L=10$, compared with the QMC value $0.0531$, an excess of $1.3\,\%$; at $L=8$, the corresponding values are $0.0606(3)$ and $0.0593$, an excess of $2.2\,\%$~\cite{Sandvik1997}. The zone-boundary dip observed on $8\times8$ also persists on $10\times10$, although $(\pi/2,\pi/2)$ is not an allowed momentum. At $t\le0.35$, the extracted line rises from $2.42(5)\,J$ at X and $2.43(2)\,J$ at $(4\pi/5,\pi/5)$ to $2.56(1)\,J$ at $(3\pi/5,2\pi/5)$, giving a dip of $0.13(5)\,J$. At the same window, the $8\times8$ difference between X and $(\pi/2,\pi/2)$ is $0.17(1)\,J$.
```

## 71. REPLACE — L2638–2648

FIND
```latex
\Cref{fig:square-sizes} summarizes the evolution from $4\times4$ to $10\times10$. On $4\times4$, every extracted line lies within $0.03\,J$ of the exact Lanczos result. With increasing size, the M-point tower line falls from $0.57\,J$ on $4\times4$ to $0.27$, $0.17$, and $0.11\,J$ on $6\times6$, $8\times8$, and $10\times10$, respectively, while the X-point energy approaches the zone-boundary scale, decreasing from $2.72\,J$ to $2.50$, $2.42$, and $2.42\,J$. QMC references extend to substantially larger lattices: ground-state energies and order parameters are available up to $L=96$~\cite{Sandvik1997,Sandvik2026}, and stochastic analytic continuation has been used to obtain the dynamical structure factor up to $L=48$~\cite{Shao2017}.
\begin{figure*}[t]
\centering
\includegraphics[width=0.95\linewidth]{Heisenberg/fig_square_heatmaps_sizes.pdf}
\caption{Square Heisenberg model on four lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony
poles ($C_{\rm iso}=(2C^{xx}+C^{zz})/3$, Gaussian broadening $\sigma=0.1\,J$, log scale) with the PP-NQS lowest line (circles; bars:
bootstrap over tasks; open circles at $\Gamma$: $\omega=0$ with zero weight for a singlet, not fitted). (a) 4$\times$4, $C_{4v}$-projected complex RBM
($\alpha=8$), 16\,000 samples, $t\le0.30$ (the record ends at $t=0.30$); diamonds: exact Lanczos lines (ours). (b) 6$\times$6, real RBM
($\alpha=8$), 240\,000 samples. (c) 8$\times$8, $C_{4v}$-projected complex RBM ($\alpha=8$), 190\,000 samples. (d) 10$\times$10, $C_{4v}$-projected
complex RBM ($\alpha=8$), 106\,000 samples. (b--d) $t\le0.35$. Cutoff $10^{-6}$ ($2\times10^{-6}$ for 10$\times$10), weight cap 8.}
\label{fig:square-sizes}
```
REPLACE WITH
```latex
\Cref{tab:app-square} summarizes the evolution from $4\times4$ to $10\times10$. On $4\times4$, every extracted line lies within $0.03\,J$ of the exact Lanczos result. With increasing size, the M-point tower line falls from $0.57\,J$ on $4\times4$ to $0.27$, $0.17$, and $0.11\,J$ on $6\times6$, $8\times8$, and $10\times10$, respectively, while the X-point energy approaches the zone-boundary scale, decreasing from $2.72\,J$ to $2.50$, $2.42$, and $2.42\,J$. QMC references extend to substantially larger lattices: ground-state energies and order parameters are available up to $L=96$~\cite{Sandvik1997,Sandvik2026}, and stochastic analytic continuation has been used to obtain the dynamical structure factor up to $L=48$~\cite{Shao2017}.
% \begin{figure*}[t]
% \centering
% \includegraphics[width=0.95\linewidth]{Heisenberg/fig_square_heatmaps_sizes.pdf}
% \caption{Square Heisenberg model on four lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony
% poles ($C_{\rm iso}=(2C^{xx}+C^{zz})/3$, Gaussian broadening $\sigma=0.1\,J$, log scale) with the PP-NQS lowest line (circles; bars:
% bootstrap over tasks; open circles at $\Gamma$: $\omega=0$ with zero weight for a singlet, not fitted). (a) 4$\times$4, $C_{4v}$-projected complex RBM
% ($\alpha=8$), 16\,000 samples, $t\le0.30$ (the record ends at $t=0.30$); diamonds: exact Lanczos lines (ours). (b) 6$\times$6, real RBM
% ($\alpha=8$), 240\,000 samples. (c) 8$\times$8, $C_{4v}$-projected complex RBM ($\alpha=8$), 190\,000 samples. (d) 10$\times$10, $C_{4v}$-projected
% complex RBM ($\alpha=8$), 106\,000 samples. (b--d) $t\le0.35$. Cutoff $10^{-6}$ ($2\times10^{-6}$ for 10$\times$10), weight cap 8.}
% \label{fig:square-sizes}
% 
% \end{figure*}
```

## 72. REPLACE — L2650–2656

FIND
```latex
\end{figure*}
\begin{figure}[t]
\centering
\includegraphics[width=0.8\linewidth]{Heisenberg/fig_square_fss.pdf}
\caption{Square Heisenberg model, size dependence, PP-NQS on 8$\times$8 (190\,000 samples) and 10$\times$10 (106\,000 samples). (a) $S(\pi,\pi)/N$ against $1/L$: QMC for $L=6$--16 \cite{Sandvik1997} and PP-NQS. (b) Zone-boundary lines against $1/L$, $(\pi,0)$ (circles) and $(\pi/2,\pi/2)$ (triangles; not a momentum of 10$\times$10): PP-NQS (rank 2, $t\le0.35$), QMC magnon energies for $L=8$--32 (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b) and, at $1/L=0$, the series expansion \cite{ZhengOitmaaHamer2005}.}
\label{fig:square-fss}
\end{figure}
```
REPLACE WITH
```latex
% \begin{figure}[t]
% \centering
% \includegraphics[width=0.8\linewidth]{Heisenberg/fig_square_fss.pdf}
% \caption{Square Heisenberg model, size dependence, PP-NQS on 8$\times$8 (190\,000 samples) and 10$\times$10 (106\,000 samples). (a) $S(\pi,\pi)/N$ against $1/L$: QMC for $L=6$--16 \cite{Sandvik1997} and PP-NQS. (b) Zone-boundary lines against $1/L$, $(\pi,0)$ (circles) and $(\pi/2,\pi/2)$ (triangles; not a momentum of 10$\times$10): PP-NQS (rank 2, $t\le0.35$), QMC magnon energies for $L=8$--32 (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b) and, at $1/L=0$, the series expansion \cite{ZhengOitmaaHamer2005}.}
% \label{fig:square-fss}
% \end{figure}
```

## 73. REPLACE — L2665

FIND
```latex
\begin{tabular}{@{}lccc@{}}
```
REPLACE WITH
```latex
\begin{tabular}{@{}lcccccc@{}}
```

## 74. REPLACE — L2667

FIND
```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ \\
```
REPLACE WITH
```latex
 & \multicolumn{3}{c}{$8\times8$} & $4\times4$ & $6\times6$ & $10\times10$ \\
\cmidrule(lr){2-4}
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & $t\le0.30$ & $t\le0.35$ & $t\le0.35$ \\
```

## 75. REPLACE — L2669–2680

FIND
```latex
$(\pi/2,\pi/2)$ & 0.67 & 2.55(2) & 2.58(1) \\
$(3\pi/4,\pi/4)$ & 0.67 & 2.48(2) & 2.50(1) \\
$(\pi,0)$ & 0.67 & 2.39(4) & 2.41(2) \\
$(\pi,\pi/4)$ & 0.78 & 2.37(3) & 2.42(1) \\
$(\pi,\pi/2)$ & 1.15 & 2.21(1) & 2.221(4) \\
$(\pi,3\pi/4)$ & 2.09 & 1.407(5) & 1.378(4) \\
$(\pi,\pi)$ & 15.51 & 0.13(1) & 0.163(3) \\
$(3\pi/4,3\pi/4)$ & 1.53 & 1.865(5) & 1.860(4) \\
$(\pi/4,\pi/4)$ & 0.26 & 1.49(11) & 1.68(3) \\
$(0,\pi/4)$ & 0.18 & 1.20(5) & 1.25(3) \\
$(0,\pi/2)$ & 0.37 & 2.08(5) & 2.11(2) \\
$(0,3\pi/4)$ & 0.57 & 2.47(2) & 2.44(1) \\
```
REPLACE WITH
```latex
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

## 76. REPLACE — L2684

FIND
```latex
\caption{Square lattice, 8$\times$8: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS on $t\le0.25$ and $t\le0.30$; bootstrap errors in the last digits; $S(\mathbf k)=C(\mathbf k,0)$.}
```
REPLACE WITH
```latex
\caption{Square lattice: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS, bootstrap errors in the last digits. $8\times8$ (190\,000 samples) on $t\le0.25$ and $t\le0.30$, with $S(\mathbf k)=C(\mathbf k,0)$; for the other sizes the lines at X, M and, where it exists, $(\pi/2,\pi/2)$: $4\times4$ (16\,000 samples, within $0.03\,J$ of exact Lanczos at every momentum), $6\times6$ (240\,000) and $10\times10$ (106\,000); --: not a momentum of the lattice.
$^{a}$Zone-boundary dip, the line at the zone-boundary partner minus $\omega(\pi,0)$: $(\pi/2,\pi/2)$ on $4\times4$ and $8\times8$, $(2\pi/3,\pi/3)$ on $6\times6$ (2.590(4)\,$J$) and $(3\pi/5,2\pi/5)$ on $10\times10$ (2.56(1)\,$J$); QMC on $8\times8$ gives $0.167\,J$~\cite{SandvikSingh2001}.}
```

## 77. REPLACE — L2698

FIND
```latex
\paragraph{Acoustic and optical bands.} On $2\times8\times8$ the production window is $t\le0.30$ (retained norm $98.3\,\%$). The signals also exist to $t=0.35$, where the operator retains about $96\,\%$ of its norm; the $2\times8\times8$ figures (\cref{fig:bilayer,fig:bilayer-sizes}, \cref{fig:fullbz-all}b, c) show this longer record as a
```
REPLACE WITH
```latex
\paragraph{Acoustic and optical bands.} On $2\times8\times8$ the production window is $t\le0.30$ (retained norm $98.3\,\%$). The signals also exist to $t=0.35$, where the operator retains about $96\,\%$ of its norm; the $2\times8\times8$ figures (\cref{fig:bilayer-sizes}b, e) show this longer record as a
```

## 78. REPLACE — L2709–2710

FIND
```latex
On $2\times10\times10$ the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$). All momenta but two lie within $0.24\,J$ of QMC on $2\times20\times20$ sites \cite{Lohofer2015}, and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$. At $(\pi/5,0,0)$, where $S(\mathbf k)=0.21$, the line is $0.57(34)\,J$ against $1.10\,J$. It depends on which tasks are pooled (between about $0.4$ and $1.0\,J$ at the same window), and the bootstrap replicas fall into two groups near $0.3$ and $1.0\,J$, so the quoted error understates the uncertainty. At $(4\pi/5,4\pi/5,\pi)$ the line is $0.88(37)\,J$ against $1.52\,J$; a second line at $1.90\,J$ carries $76\,\%$ of the weight, and the two lie within one frequency resolution ($\pi/t_{\max}\approx2.2\,J$).
\paragraph{Truncation test on 16 sites.} On the 16-site bilayer (two tilted $\sqrt8\times\sqrt8$ layers, $J_\perp=J$) the exact dynamics is available, so the truncation can be tested on its own by contracting the truncated operator with the exact ground state (\cref{tab:app-bilayer16}). With the production truncation, $10^{-6}+w_8$, five of the seven lines agree with the exact ones within $0.04\,J$, but the two slowest and weakest lines are shifted: $(0,0,\pi)$ by $0.37\,J$ and the Goldstone-like line at $(\pi,\pi,\pi)$ by $0.25\,J$, although the operator still retains $99.25\,\%$ of its norm at $t=0.30$ (\cref{tab:norm}). Raising the weight cap to 10 (norm $99.86\,\%$) reduces these shifts to $0.06$ and $0.08\,J$ and keeps the other lines within $0.02\,J$; we therefore use $10^{-6}+w_{10}$ for the 16-site bilayer in \cref{fig:accuracy}.
```
REPLACE WITH
```latex
On $2\times10\times10$ ($10\,500$ samples per channel, $(2C_{xx}+C_{zz})/3$) the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$). All momenta but two lie within $0.24\,J$ of QMC on $2\times20\times20$ sites \cite{Lohofer2015}, and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$, against $0.04\,J$ from QMC. At $(\pi/5,0,0)$, where $S(\mathbf k)=0.21$, the line is $0.57(34)\,J$ against $1.10\,J$. It depends on which tasks are pooled (between about $0.4$ and $1.0\,J$ at the same window), and the bootstrap replicas fall into two groups near $0.3$ and $1.0\,J$, so the quoted error understates the uncertainty. At $(4\pi/5,4\pi/5,\pi)$ the line is $0.88(37)\,J$ against $1.52\,J$; a second line at $1.90\,J$ carries $76\,\%$ of the weight, and the two lie within one frequency resolution ($\pi/t_{\max}\approx2.2\,J$).
\paragraph{Truncation test on 16 sites.} On the 16-site bilayer (two tilted $\sqrt8\times\sqrt8$ layers, $J_\perp=J$) the exact dynamics is available, so the truncation can be tested on its own by contracting the truncated operator with the exact ground state. With the production truncation, $10^{-6}+w_8$, five of the seven lines agree with the exact ones within $0.04\,J$, but the two slowest and weakest lines are shifted: $(0,0,\pi)$ by $0.37\,J$ and the Goldstone-like line at $(\pi,\pi,\pi)$ by $0.25\,J$, although the operator still retains $99.25\,\%$ of its norm at $t=0.30$ (\cref{tab:norm}). Raising the weight cap to 10 (norm $99.86\,\%$) reduces these shifts to $0.06$ and $0.08\,J$ and keeps the other lines within $0.02\,J$; we therefore use $10^{-6}+w_{10}$ for the 16-site bilayer in \cref{fig:accuracy}.
```

## 79. COMMENT OUT — L2712–2730

Put `%` at the start of lines 2712–2730 (19 lines), starting with:
```latex
\begin{table}[t]
```

## 80. REPLACE — L2732

FIND
```latex
\paragraph{Static structure factor.} \Cref{fig:bilayer} compares the $2\times8\times8$ lines and static structure factor with QMC on the larger $2\times20\times20$ lattice \cite{Lohofer2015}, so part of every difference is the difference in lattice size.
```
REPLACE WITH
```latex
\paragraph{Static structure factor.} \Cref{fig:bilayer} compares the $2\times8\times8$ static structure factor with QMC on the larger $2\times20\times20$ lattice \cite{Lohofer2015}, so part of every difference is the difference in lattice size.
```

## 81. REPLACE — L2739–2743

FIND
```latex
\includegraphics[width=0.9\linewidth]{bilayer-heis/fig_bilayer_8x8.pdf}
\caption{Square bilayer, $2\times8\times8$, $J_\perp=J$. (a, b) Lowest line along $\Gamma$--X--M--$\Gamma$ in the optical ($k_z=0$) and acoustic ($k_z=\pi$)
channels: PP-NQS (circles, rank-2 PSD-Prony on the exploratory extension to $t\le0.35$, bootstrap errors over tasks; open circles at $\Gamma$ of the $k_z=0$
channel: $\omega=0$ with zero weight for a singlet, not fitted) against QMC with stochastic analytic continuation on $2\times20\times20$ sites (diamonds)
\cite{Lohofer2015}; dashed: linear spin waves. (c, d) Static structure factor relative to $S(\pi,\pi,0)$ ($k_z=0$) and $S(0,0,\pi)$ ($k_z=\pi$), normalized as in Ref.~\cite{Lohofer2015}; the N\'eel peak at $(\pi,\pi,\pi)$ lies above the axis range.}
```
REPLACE WITH
```latex
\includegraphics[width=0.9\linewidth]{bilayer-heis/fig_bilayer_8x8_sk.pdf}
\caption{Square bilayer, $2\times8\times8$, $J_\perp=J$: static structure factor along $\Gamma$--X--M--$\Gamma$ relative to (a) $S(\pi,\pi,0)$ in the $k_z=0$ channel and (b) $S(0,0,\pi)$ in the $k_z=\pi$ channel, normalized as in Ref.~\cite{Lohofer2015}: PP-NQS (circles, bootstrap errors over tasks) against QMC on $2\times20\times20$ sites (diamonds) \cite{Lohofer2015}; the N\'eel peak at $(\pi,\pi,\pi)$ lies above the axis range. The lines of the same lattice are shown in \cref{fig:bilayer-sizes}.}
```

## 82. COMMENT OUT — L2791–2874

Put `%` at the start of lines 2791–2874 (84 lines), starting with:
```latex
\subsection{Shastry--Sutherland model}
```

## 83. REPLACE — L2923

FIND
```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil & \multicolumn{4}{l}{exact Lanczos \cite{FerrariBecca2018}} \\
```
REPLACE WITH
```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.30$ & $t\le0.35$ & pencil & exact, same fit & Lanczos & VMC & \\
```

## 84. REPLACE — L2925–2933

FIND
```latex
$(2\pi/3,\pi/3)$ & 0.69 & 1.39(16) & 1.47(8) & 1.44 & \multicolumn{4}{l}{1.45, 2.10} \\
$(\pi,0)$ & 0.80 & 0.84(14) & 0.89(8) & 0.89 & \multicolumn{4}{l}{0.78, 1.33} \\
$(\pi,\pi/3)$ & 1.29 & 1.01(6) & 1.00(3) & 0.99 & \multicolumn{4}{l}{--} \\
$(\pi,2\pi/3)$ & 2.43 & 0.91(2) & 0.89(2) & 0.89 & \multicolumn{4}{l}{--} \\
$(\pi,\pi)$ & 4.88 & 0.49(4) & 0.50(2) & 0.50 & \multicolumn{4}{l}{0.50} \\
$(2\pi/3,2\pi/3)$ & 1.35 & 1.42(8) & 1.44(3) & 1.43 & \multicolumn{4}{l}{--} \\
$(\pi/3,\pi/3)$ & 0.34 & 1.31(29) & 1.38(31) & 1.95 & \multicolumn{4}{l}{--} \\
$(0,\pi/3)$ & 0.17 & 1.69(18) & 1.58(17) & 1.64 & \multicolumn{4}{l}{--} \\
$(0,2\pi/3)$ & 0.41 & 1.41(27) & 1.42(27) & 1.45 & \multicolumn{4}{l}{--} \\
```
REPLACE WITH
```latex
$(2\pi/3,\pi/3)$ & 0.70 & 1.48(5) & 1.50(3) & 1.50 & 1.50(3) & 1.45, 2.10 & 1.66 & \\
$(\pi,0)$ & 0.80 & 0.94(4) & 0.93(3) & 0.92 & 0.93(4) & 0.78, 1.33 & 0.96 & \\
$(\pi,\pi/3)$ & 1.31 & 0.99(2) & 0.96(2) & 0.96 & 0.94(2) & -- & 0.99 & \\
$(\pi,2\pi/3)$ & 2.42 & 0.90(1) & 0.89(1) & 0.89 & 0.89(1) & -- & 0.95 & \\
$(\pi,\pi)$ & 4.95 & 0.49(1) & 0.48(1) & 0.48 & 0.52(1) & 0.50 & 0.51 & \\
$(2\pi/3,2\pi/3)$ & 1.34 & 1.45(2) & 1.44(1) & 1.44 & 1.41(2) & -- & 1.55 & \\
$(\pi/3,\pi/3)$ & 0.33 & 1.32(23) & 1.40(14) & 1.54 & 1.56(9) & -- & 1.45 & \\
$(0,\pi/3)$ & 0.15 & 1.52(9) & 1.48(8) & 1.53 & 1.36(13) & -- & 1.35 & \\
$(0,2\pi/3)$ & 0.41 & 1.29(15) & 1.38(10) & 1.63 & 1.41(9) & -- & 1.47 & \\
```

## 85. REPLACE — L2957

FIND
```latex
\caption{$J_1$--$J_2$ model: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and from the symmetric matrix pencil on $t\le0.30$. Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole; for $0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (production). Middle: $J_2/J_1=0.5$ on $6\times6$, with the exact Lanczos peaks of the same lattice \cite{FerrariBecca2018}. Bottom: $J_2/J_1=0.5$ on $10\times10$ along the same path, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.5\,\%$), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ and $0.55$ \cite{FerrariBecca2018} where it is digitized; the $S=1$ gap at M on the same lattice is $0.221(1)\,J$ \cite{ChenHeyl2024}; at M the near-zero pole, $X'=(0,\pi)$ equals X.}
```
REPLACE WITH
```latex
\caption{$J_1$--$J_2$ model: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and from the symmetric matrix pencil on $t\le0.30$. Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole; for $0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (production). Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}. Bottom: $J_2/J_1=0.5$ on $10\times10$ along the same path, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.5\,\%$), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ and $0.55$ \cite{FerrariBecca2018} where it is digitized; the $S=1$ gap at M on the same lattice is $0.221(1)\,J$ \cite{ChenHeyl2024}; at M the near-zero pole, $X'=(0,\pi)$ equals X.}
```

## 86. REPLACE — L2971

FIND
```latex
The size dependence is pronounced at $X$: the line falls from $1.72(11)\,J$ on $4\times4$, in agreement with the exact value $1.69\,J$, to $1.39(6)\,J$ on $6\times6$ and $1.13(7)\,J$ on $8\times8$ (\cref{fig:app-j1j2-03-sizes}). At $M$, it softens from $0.64\,J$ on $4\times4$ to $0.32\,J$ on $6\times6$. On $8\times8$, the weight lies in a near-zero pole that the available time window cannot resolve, consistent with finite-size tower-of-states behavior associated with N\'eel order.
```
REPLACE WITH
```latex
The size dependence is pronounced at $X$: the line falls from $1.72(11)\,J$ on $4\times4$, in agreement with the exact value $1.69\,J$, to $1.39(6)\,J$ on $6\times6$ and $1.13(7)\,J$ on $8\times8$ (\cref{fig:j1j2}d--f). At $M$, it softens from $0.64\,J$ on $4\times4$ to $0.32\,J$ on $6\times6$. On $8\times8$, the weight lies in a near-zero pole that the available time window cannot resolve, consistent with finite-size tower-of-states behavior associated with N\'eel order.
```

## 87. COMMENT OUT — L2974–2980

Put `%` at the start of lines 2974–2980 (7 lines), starting with:
```latex
\begin{figure*}[t]
```

## 88. REPLACE — L2994–2995

FIND
```latex
is the reference (\cref{fig:j1j2}e): M 0.49(4) / 0.50(2)\,$J$ (exact 0.50), X 0.84(14) / 0.89(8)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.39(16) / 1.47(8)\,$J$ (exact 1.45) at $t\le0.25$ / 0.30; no weight at $\omega<0$. The spin-contaminated $\alpha=4$ state
```
REPLACE WITH
```latex
is the reference (\cref{fig:j1j2}h): M 0.49(1) / 0.48(1)\,$J$ (exact 0.50), X 0.94(4) / 0.93(3)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.48(5) / 1.50(3)\,$J$ (exact 1.45) at $t\le0.30$ / 0.35 (58 $xx$ and 58 $zz$ tasks, 116\,000 samples per channel); no weight at $\omega<0$. The spin-contaminated $\alpha=4$ state
```

## 89. REPLACE — L2997

FIND
```latex
The flat part of the zone boundary, $(\pi,\pi/3)$ 1.00(3) and $(\pi,2\pi/3)$ 0.89(2)\,$J$, lies 0.5--1.0\,$J$ below the same momenta at $J_2=0.2$.
```
REPLACE WITH
```latex
The flat part of the zone boundary, $(\pi,\pi/3)$ 0.96(2) and $(\pi,2\pi/3)$ 0.89(1)\,$J$, lies 0.5--1.0\,$J$ below the same momenta at $J_2=0.2$.
```

## 90. REPLACE — L3004–3005

FIND
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes.pdf}
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Top, $J_2=0.2$: (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; bottom, $J_2=0.5$: (d) 4$\times$4, (e) 6$\times$6, (f) 10$\times$10. Windows $t\le0.30$, and $t\le0.40$ for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 53\,650 $xx$ and 83\,200 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c) and at $J_2=0.45$ and 0.55 in (f) \cite{FerrariBecca2018}; star in (f): $S=1$ gap at M on the same lattice \cite{ChenHeyl2024}.}
```
REPLACE WITH
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes_all.pdf}
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Rows: $J_2=0.2$, (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; $J_2=0.3$, (d) 4$\times$4, (e) 6$\times$6, (f) 8$\times$8; $J_2=0.5$, (g) 4$\times$4, (h) 6$\times$6, (i) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 8$\times$8 at $J_2=0.3$ and for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 53\,650 $xx$ and 83\,200 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c), at the same coupling in (e, f), and at $J_2=0.45$ and 0.55 in (i) \cite{FerrariBecca2018}; star and square in (i): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, drawn slightly apart for visibility.}
```

## 91. REPLACE — L3015–3018

FIND
```latex
within 0.08\,$J$ and the pencil within 0.03\,$J$.
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within error, and X, 0.89(8)\,$J$, lies 0.11\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), within 1.4 standard deviations. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.2--0.3\,$J$, as expected from their weight, and are shown with these errors.
```
REPLACE WITH
```latex
within 0.07\,$J$ and the pencil within 0.01\,$J$.
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within two standard deviations, and X, 0.93(3)\,$J$, lies 0.15\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), which the window cannot separate; the exact spectrum fitted on the same window gives 0.93(4)\,$J$. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.08--0.14\,$J$, as expected from their weight, and are shown with these errors.
```

## 92. REPLACE — L3027–3029

FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_training.pdf}
\caption{Training of the production ground states (stochastic reconfiguration, point-group projected complex RBM, $\alpha=8$; $\alpha=4$
for Shastry--Sutherland). Top: relative energy error against the reference named in \cref{tab:app-nqs} (bilayer and Shastry--Sutherland, no reference: $E/N$); middle: total spin $\langle S^2\rangle$; bottom: energy variance per site. Faint: every iteration; solid: running
```
REPLACE WITH
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_training_v2.pdf}
\caption{Training of the production ground states (stochastic reconfiguration, point-group projected complex RBM, $\alpha=8$). Top: relative energy error against the reference named in \cref{tab:app-nqs} (bilayer, no reference: $E/N$); middle: total spin $\langle S^2\rangle$; bottom: energy variance per site. Faint: every iteration; solid: running
```

## 93. REPLACE — L3035

FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy.pdf}
```
REPLACE WITH
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy_v2.pdf}
```

## 94. REPLACE — L3039

FIND
```latex
(b) V-score of every production ground state of this work (one color and marker per model), median of the last 100 iterations (open: $2\times10\times10$ bilayer, from its independent check); bar: 16--84\,\% range over those iterations; open diamonds: Ref.~\cite{NomuraImada2021} on the same lattices (VarBench). All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset. The wide bar of the $6\times6$ Shastry--Sutherland state at $J'/J=0.72$ comes from variance spikes during training (\cref{app:ss}).}
```
REPLACE WITH
```latex
(b) V-score of every production ground state of this work (one color and marker per model), median of the last 100 iterations (open: $2\times10\times10$ bilayer, from its independent check); bar: 16--84\,\% range over those iterations; open diamonds: Ref.~\cite{NomuraImada2021} on the same lattices (VarBench). All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```

## 95. COMMENT OUT — L3050

Put `%` at the start of lines 3050 (1 line), starting with:
```latex
Shastry--Sutherland $8\times8$, $J'/J=0.80$ & 64 & -- & -- & -- & 0.143 & 0.045 & 0.10 \\
```

## 96. REPLACE — L3071

FIND
```latex
The square, bilayer and $J_1$--$J_2$ states at $J_2/J_1=0.2$ and 0.3 have $V=0.005$--$0.022$. At $J_2/J_1=0.5$, the pair-product prior reduces the V-score to $0.004$ on $6\times6$, the lowest among the Heisenberg states, and $0.0085$ on $10\times10$. By contrast, the Shastry--Sutherland states have $V=0.03$--$0.07$, corresponding under the same empirical calibration to energy errors of approximately $0.3$--$3\,\%$. For these states, ground-state quality is therefore the dominant limitation on the extracted bands and the principal target for improvement with larger variational ansätze.
```
REPLACE WITH
```latex
The square, bilayer and $J_1$--$J_2$ states at $J_2/J_1=0.2$ and 0.3 have $V=0.005$--$0.022$. At $J_2/J_1=0.5$, the pair-product prior reduces the V-score to $0.004$ on $6\times6$, the lowest among the Heisenberg states, and $0.0085$ on $10\times10$.
```

## 97. REPLACE — L3109–3116

FIND
```latex
 & $\alpha$ & $\Delta E/|E|$ & $\Var E/N$ & $\langle S^2\rangle$ & M & X & $(\pi/2,\pi)$ \\
\midrule
$J_1$--$J_2$ & 2 & $+2.62\,\%$ & 1.86 & 0.16 & 0.920(11) & 1.38(8) & 1.10(8) \\
4$\times$4, & 4 & $+0.17\,\%$ & 0.080 & 0.007 & 0.882(7) & 1.24(4) & 1.04(18) \\
$J_2=0.5$ & 8 & $+0.10\,\%$ & 0.018 & 0.003 & 0.898(8) & 1.33(13) & 1.13(9) \\
 & exact & 0 & 0 & 0 & 0.873 & 1.225 & 1.158 \\
\midrule
 & & & & & M & X & $(2\pi/3,\pi)$ \\
```
REPLACE WITH
```latex
 & $\alpha$ & $\Delta E/|E|$ & $\Var E/N$ & $\langle S^2\rangle$ & M & X & $(2\pi/3,\pi)$ \\
```

## 98. REPLACE — L3124–3127

FIND
```latex
\caption{Bands against state quality. Energies, variances (Pauli units) and $\langle S^2\rangle$ from the independent check (20\,000
samples) against the exact energies (4$\times$4: exact diagonalization; 6$\times$6: \cite{SchulzZimanPoilblanc1996}); lowest
line (rank-2 PSD-Prony, $t\le0.30$, $zz$ channel) in units of $J$, with the standard deviation over 100 parametric-bootstrap
replicas of the four tasks. 4$\times$4 reference: exact evolution of the exact ground state, same fit.}
```
REPLACE WITH
```latex
\caption{Bands against state quality on the 6$\times$6 square lattice. Energies, variances (Pauli units) and $\langle S^2\rangle$ from the independent check (20\,000
samples) against the exact energy \cite{SchulzZimanPoilblanc1996}; lowest line (rank-2 PSD-Prony, $t\le0.30$, $zz$ channel) in units of $J$, with the standard deviation over 100 parametric-bootstrap
replicas of the four tasks. The 4$\times$4 states at $J_2/J_1=0.5$ are compared with exact dynamics in the text.}
```

## 99. COMMENT OUT — L3166–3168

Put `%` at the start of lines 3166–3168 (3 lines), starting with:
```latex
S--S 4$\times$4, $J'=0.72$ & $\alpha=4$, C$_{2v}$ & $+0.15\,\%$ & -- & -- & -- & -- \\
```

## 100. REPLACE — L3184

FIND
```latex
exact evaluation on the full $2^{16}$ basis; other rows (and $\langle s\rangle_M$ on 6$\times$6, 40\,000 samples): independent sampled checks (Shastry--Sutherland on 16 sites,
```
REPLACE WITH
```latex
exact evaluation on the full $2^{16}$ basis; other rows (and $\langle s\rangle_M$ on 6$\times$6, 40\,000 samples): independent sampled checks (
```

## 101. COMMENT OUT — L3263–3273

Put `%` at the start of lines 3263–3273 (11 lines), starting with:
```latex
\begin{figure*}[t]
```

## 102. REPLACE — L3279–3280

FIND
```latex
\item \emph{Cost per sample.} On 4$\times$4, where $D=256$ is exact, the MPS route already costs more per sample than the NQS route
(\cref{fig:app-mps}a): 3.3 times at $t=0.05$, 2.2--2.4 at $t=0.10$--0.15, 1.9 at $t=0.20$--0.25 and 1.2 at $t=0.30$. Both grow with
```
REPLACE WITH
```latex
\item \emph{Cost per sample.} On 4$\times$4, where $D=256$ is exact, the MPS route already costs more per sample than the NQS route:
3.3 times at $t=0.05$, 2.2--2.4 at $t=0.10$--0.15, 1.9 at $t=0.20$--0.25 and 1.2 at $t=0.30$. Both grow with
```

## 103. REPLACE — L3293

FIND
```latex
needs $2\tau_{\rm int}$ times more samples (\cref{fig:app-mps}b). Measured with the production sampler, $2\tau_{\rm int}\approx1$ for the
```
REPLACE WITH
```latex
needs $2\tau_{\rm int}$ times more samples. Measured with the production sampler, $2\tau_{\rm int}\approx1$ for the
```

## Bibliography: add to `theory_refs.bib`

```bibtex
@article{FerrariBecca2020,
  author  = {Ferrari, Francesco and Becca, Federico},
  title   = {Gapless spin liquid and valence-bond solid in the {$J_1$--$J_2$} {Heisenberg} model on the square lattice: Insights from singlet and triplet excitations},
  journal = {Phys. Rev. B}, volume = {102}, pages = {014417}, year = {2020}, doi = {10.1103/PhysRevB.102.014417}}
```

## Figures to upload (from `overleaf_upload/upload_figures_new/`, same subfolders under `figures/`)

- `main/fig_bands_signfree_strips.pdf`, `main/fig_bands_j1j2_strips.pdf`
- `appendix/fig_fullbz_all_v2.pdf`, `appendix/fig_training_v2.pdf`, `appendix/fig_var_energy_v2.pdf`, `appendix/fig_psd_vs_pencil_v2.pdf`, `appendix/fig_window_norm_v2.pdf`
- `TFIM/fig_tfim_checks_v2.pdf`, `J1J2/fig_j1j2_sizes_all.pdf`, `bilayer-heis/fig_bilayer_8x8_sk.pdf`
