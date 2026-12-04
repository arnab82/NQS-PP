# All pending changes to overleaf_dec1.tex

Apply in this order, roughly top to bottom of the file. Every FIND string below occurs exactly once in `overleaf_dec1.tex`.
**Figures to upload** (from `overleaf_upload/upload_figures_new/`):
- `main/fig_bands_signfree_strips.pdf`
- `main/fig_bands_j1j2_strips.pdf`
- `J1J2/fig_j1j2_sizes_v2.pdf`


---

## 1. Figure includes (L831, L874)

FIND
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_signfree_strips.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_bands_signfree_strips.pdf}
```
FIND
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_j1j2_dec01_strips.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_bands_j1j2_strips.pdf}
```

---

## 2. `tab:compare`, 10×10 M row: add the F&B 2020 VMC gap

FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$ & NQS, $S=1$ gap \cite{ChenHeyl2024} \\
```
REPLACE
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$; $0.216(3)^{g}$ & NQS \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020}, $S=1$ gap \\
```

---

## 3. `tab:compare`, 6×6 rows and window in the caption

The pool is 58 xx / 58 zz tasks at t ≤ 0.35, 116 000 samples per channel. The reference values in the table stay as they are.

FIND
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.50(2)$ &
```
REPLACE
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.48(1)$ &
```
FIND
```latex
 & & $\omega(2\pi/3,\pi/3)$ & $1.47(8)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
```
REPLACE
```latex
 & & $\omega(2\pi/3,\pi/3)$ & $1.50(3)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
```
FIND
```latex
 & & $\omega(\pi,0)$ & $0.89(8)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```
REPLACE
```latex
 & & $\omega(\pi,0)$ & $0.93(3)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```
FIND (caption)
```latex
($t\le0.35$ for the $2\times10\times10$ bilayer,
```
REPLACE
```latex
($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$,
```

---

## 4. `tab:compare` caption: digitization of the QMC references

FIND
```latex
are interpolated between $(5\pi/11,5\pi/11)$ and $(6\pi/11,6\pi/11)$ of the dispersion digitized from Ref.~\cite{FerrariBecca2018} ($\pm0.03\,J$).
```
REPLACE
```latex
are interpolated between $(5\pi/11,5\pi/11)$ and $(6\pi/11,6\pi/11)$ of the dispersion digitized from Ref.~\cite{FerrariBecca2018} ($\pm0.03\,J$).
QMC with stochastic analytic continuation is digitized from Fig.~5 ($48\times48$, $\pm0.025\,J$) and Fig.~7(a) ($10\times10$ at $(\pi,0)$, $2.22\,J$) of Ref.~\cite{Shao2017} and from Fig.~3 of Ref.~\cite{Lohofer2015} (better than $0.01\,J$).
```

---

## 5. footnote (d): drop the claim, without mentioning iPEPS

"no large-lattice spectrum has been published at this coupling" is not strictly true: iPEPS and 12×12 VMC spectra exist at J₂ = 0.5. Remove the claim instead of naming them.

FIND
```latex
as no large-lattice spectrum has been published at this coupling;
```
REPLACE
```latex
since the coupling or the lattice differs;
```
---

## 6. `tab:compare` footnotes: new footnote (g)

FIND
```latex
Over $t\le0.40$ this gap advances the phase by only $0.35$\,rad (about $6\,\%$ of a period) and the fitted pole by $0.14$\,rad, so the window does not separate them.
```
REPLACE
```latex
Over $t\le0.40$ this gap advances the phase by only $0.35$\,rad (about $6\,\%$ of a period) and the fitted pole by $0.14$\,rad, so the window does not separate them.
$^{g}$Lowest $S=1$ excitation at M on the same lattice and coupling from Gutzwiller-projected fermionic wave functions, read from Fig.~4 of Ref.~\cite{FerrariBecca2020}.
```

---

## 7. Bilayer results text: the 24 % point

Results text, L898.

FIND
```latex
At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution; the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```
REPLACE
```latex
At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution: the lower one, which we show, carries only $24\,\%$ of $S(\mathbf k)$, most of the weight lies in a second pole near $1.9\,J$, and the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```

---

## 8. 6×6 results paragraph

FIND (two lines)
```latex
On the $6\times6$ lattice, the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.
```
REPLACE
```latex
On the $6\times6$ lattice ($t\le0.35$), the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
Along the zone boundary the lines lie $0.1$--$0.2\,J$ above the lowest exact level; at $X$, two exact eigenstates ($0.78$ and $1.33\,J$) lie closer than the frequency resolution of the window.
The exact spectrum, fitted in the same way on the same window, gives the same lines: PP-NQS agrees with it within $0.04\,J$ at every momentum with $S(\mathbf k)>0.5$, so the remaining offset reflects the window, not the state.
The PP-NQS lines also lie closer to the exact levels than the VMC results of Ref.~\cite{FerrariBecca2018} at seven of nine momenta (median deviation $0.10$ against $0.16\,J$).
```

---

## 9. J₂ = 0.3 results text: the second line

FIND
```latex
at $M$ the weight lies in a near-zero pole.
```
REPLACE
```latex
at $M$ the weight lies in a near-zero pole, and between $\Gamma$ and $X'$ a second line at $2.3$--$2.7\,J$ carries $37$--$57\,\%$ of the weight.
```

---

## 10. 10×10 results text, M: both same-lattice gaps

FIND
```latex
The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} (\cref{tab:compare}), lies between these values.
```
REPLACE
```latex
The same-lattice $S=1$ gap, $0.221(1)\,J$ from neural-network states~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values.
```

---

## 11. Methods, Window: 6×6 at t ≤ 0.35

Panel (c) uses 58 xx / 58 zz tasks at t ≤ 0.35, 116 000 samples per channel. The magenta points come from the exact spectrum fitted on the same t ≤ 0.35 window.

**Before applying,** read the retained norm of the 6×6 w10 operator at t = 0.35 from the propagation log (Quartz jobs 12754731/32) and fill in `XX`. Use variant (a) if it is ≥ 98 %, variant (b) if it is below.

FIND
```latex
The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule;
```
REPLACE (a), norm ≥ 98 %
```latex
The exceptions are the $10\times10$ square-lattice Heisenberg model and the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, fitted to $t\le0.35$ within the rule;
```

FIND
```latex
fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold
```
REPLACE (b), norm < 98 % (leave the first FIND unchanged)
```latex
fitted to $t\le0.40$, and the $2\times10\times10$ bilayer and the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ (retained norm XX\,\%), fitted to $t\le0.35$, all below the norm threshold
```

The J₁–J₂ figure caption needs no change: it points to \cref{sec:res-extraction} for the windows.

---

## 12. Appendix bilayer: Goldstone QMC value

FIND
```latex
and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$.
```
REPLACE
```latex
and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$, against $0.04\,J$ from QMC.
```

---

## 13. Appendix bilayer: sample count

FIND
```latex
On $2\times10\times10$ the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$).
```
REPLACE
```latex
On $2\times10\times10$ ($10\,500$ samples per channel, $(2C_{xx}+C_{zz})/3$) the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$).
```

---

## 14. Appendix table `tab:app-j1j2-05`, 6×6 block and caption

Replace the 6×6 header row (`$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil & \multicolumn{4}{l}{exact Lanczos ...} \\`), the `\midrule` and the nine rows from `$(2\pi/3,\pi/3)$ & 0.69 ...` to `$(0,2\pi/3)$ & 0.41 ...` with:
```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.30$ & $t\le0.35$ & pencil & exact, same fit & Lanczos & VMC & \\
\midrule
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

Caption, FIND
```latex
Middle: $J_2/J_1=0.5$ on $6\times6$, with the exact Lanczos peaks of the same lattice \cite{FerrariBecca2018}.
```
REPLACE
```latex
Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}.
```

---

## 15. Appendix 6×6 paragraph

FIND
```latex
is the reference (\cref{fig:j1j2}e): M 0.49(4) / 0.50(2)\,$J$ (exact 0.50), X 0.84(14) / 0.89(8)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.39(16) / 1.47(8)\,$J$ (exact 1.45) at $t\le0.25$ / 0.30; no weight at $\omega<0$.
```
REPLACE
```latex
is the reference (\cref{fig:j1j2}e): M 0.49(1) / 0.48(1)\,$J$ (exact 0.50), X 0.94(4) / 0.93(3)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.48(5) / 1.50(3)\,$J$ (exact 1.45) at $t\le0.30$ / 0.35 (58 $xx$ and 58 $zz$ tasks, 116\,000 samples per channel); no weight at $\omega<0$.
```
FIND
```latex
The flat part of the zone boundary, $(\pi,\pi/3)$ 1.00(3) and $(\pi,2\pi/3)$ 0.89(2)\,$J$,
```
REPLACE
```latex
The flat part of the zone boundary, $(\pi,\pi/3)$ 0.96(2) and $(\pi,2\pi/3)$ 0.89(1)\,$J$,
```

---

## 16. Appendix sizes figure: include and window

FIND
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes_v2.pdf}
```
FIND
```latex
Windows $t\le0.30$, and $t\le0.40$ for 10$\times$10
```
REPLACE
```latex
Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 10$\times$10
```
This figure also has the square marker in (f) and a third legend row, so item 17 is needed too.

---

## 17. Appendix sizes figure caption: square marker in (f)

FIND
```latex
star in (f): $S=1$ gap at M on the same lattice \cite{ChenHeyl2024}
```
REPLACE
```latex
star and square in (f): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, drawn slightly apart for visibility
```

---

## 18. Appendix "What is resolved"

FIND
```latex
within 0.08\,$J$ and the pencil within 0.03\,$J$.
```
REPLACE
```latex
within 0.07\,$J$ and the pencil within 0.01\,$J$.
```
FIND
```latex
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within error, and X, 0.89(8)\,$J$, lies 0.11\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), within 1.4 standard deviations. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.2--0.3\,$J$, as expected from their weight, and are shown with these errors.
```
REPLACE
```latex
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within two standard deviations, and X, 0.93(3)\,$J$, lies 0.15\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), which the window cannot separate; the exact spectrum fitted on the same window gives 0.93(4)\,$J$. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.08--0.14\,$J$, as expected from their weight, and are shown with these errors.
```

---

## 19. Bibliography (`theory_refs.bib`): one new entry, required

```bibtex
@article{FerrariBecca2020,
  author  = {Ferrari, Francesco and Becca, Federico},
  title   = {Gapless spin liquid and valence-bond solid in the {$J_1$--$J_2$} {Heisenberg} model on the square lattice: Insights from singlet and triplet excitations},
  journal = {Phys. Rev. B}, volume = {102}, pages = {014417}, year = {2020}, doi = {10.1103/PhysRevB.102.014417}}
```
