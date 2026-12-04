# Fig. bands-signfree: shorter caption (1 Dec, against overleaf_dec1.tex)

The figure is the strip version (`main/fig_bands_signfree_strips.pdf`). The caption keeps only what a reader needs to read the figure:
- what each panel is;
- what the symbols, the background and the strips mean;
- which reference each panel is compared with.

Windows, sample counts, digitization accuracy and per-point remarks are already in the text, or move there with E2–E4.

## E1. Caption (overleaf_dec1.tex L832–839)

FIND: the whole `\caption{Low-energy excitation bands of the sign-problem-free models: ... in \cref{fig:tfim}.}`

REPLACE
```latex
\caption{Low-energy excitation bands of the sign-problem-free models: (a) TFIM on $30\times30$ at $g_c$, (b) 2D Heisenberg model on $10\times10$, (c, d) Heisenberg bilayer on $2\times10\times10$ in the $k_z=0$ and $k_z=\pi$ channels.
Violet: the PP-NQS lowest line (\cref{eq:band-selection}; the dominant line for the TFIM). The open marker at $\Gamma$ marks the singlet's zero weight, not a fitted line; in (d) the Goldstone mode at M is drawn at its fitted value.
Green: the weight of the drawn line, broadened by a Gaussian (logarithmic scale). The strips below give this weight (points) and the full $S(\mathbf k)$ (dotted).
Black: QMC with stochastic analytic continuation, on $48\times48$ sites in (b) \cite{Shao2017}, with the open diamond at $(\pi,0)$ on the same $10\times10$ lattice, and on $2\times20\times20$ sites in (c, d) \cite{Lohofer2015}.
Fit windows are listed in \cref{sec:res-extraction} and numerical comparisons in \cref{tab:compare}.}
```

## E2. Appendix bilayer (L2715): keep the QMC Goldstone value that leaves the caption

FIND
```latex
and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$.
```
REPLACE
```latex
and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$, against $0.04\,J$ from QMC.
```

## E3. Appendix bilayer (L2715): the sample count that leaves the caption

FIND
```latex
On $2\times10\times10$ the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$).
```
REPLACE
```latex
On $2\times10\times10$ ($10\,500$ samples per channel, $(2C_{xx}+C_{zz})/3$) the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$).
```

## E4. `tab:compare` caption (L757): the digitization accuracy that leaves the figure caption

FIND
```latex
are interpolated between $(5\pi/11,5\pi/11)$ and $(6\pi/11,6\pi/11)$ of the dispersion digitized from Ref.~\cite{FerrariBecca2018} ($\pm0.03\,J$).
```
REPLACE
```latex
are interpolated between $(5\pi/11,5\pi/11)$ and $(6\pi/11,6\pi/11)$ of the dispersion digitized from Ref.~\cite{FerrariBecca2018} ($\pm0.03\,J$).
QMC with stochastic analytic continuation is digitized from Fig.~5 ($48\times48$, $\pm0.025\,J$) and Fig.~7(a) ($10\times10$ at $(\pi,0)$, $2.22\,J$) of Ref.~\cite{Shao2017} and from Fig.~3 of Ref.~\cite{Lohofer2015} (better than $0.01\,J$).
```

## What left the caption and where it is now

| Removed from the caption | Now in |
|---|---|
| Windows (t ≤ 0.30, 0.35, 0.5) | Methods, "Window" (L1940) |
| Square-lattice sample count, 106 000 | Appendix square (L2640, L2653) |
| Bilayer sample count, 10 500 per channel | Appendix bilayer, via E3 |
| Goldstone value, 0.07(1) J against QMC 0.04 J | Appendix bilayer, via E2 |
| Shao and Lohöfer digitization accuracy; 2.22 J at (π,0) | `tab:compare` caption, via E4 |
| (π/5,0,0) sampling-limited; (4π/5,4π/5,π) two lines | Results text (L898) and appendix (L2715) |
| "Square sizes compared in fig:square-sizes"; TFIM vs CNN in fig:tfim | Results text: TFIM and square paragraphs |
| "Bootstrap errors in tab:compare" | Last sentence of the new caption |

## Note on L831

`\includegraphics{figures/main/fig_bands_signfree_strips.pdf}`: every other figure uses `main/...` because of `\graphicspath{{figures/}}`. The full path also compiles, but `main/fig_bands_signfree_strips.pdf` would match the rest. Upload the file to `figures/main/` in Overleaf.
