# Protocol and its tests: plain paragraphs, no subsubsection headings

Replace the whole subsection, from `\subsection{Protocol and its tests}` to the line before the next `%=====`, with:

```latex
\subsection{Protocol and its tests}
The protocol summarized in \cref{sec:th-spectra} rests on the following choices and tests.
The lowest line is the lowest pole that carries at least 20\,\% of the weight (\cref{eq:band-selection}); lowering this threshold to 10\,\% selects a noise pole at X on the 8$\times$8 $J_1$--$J_2$ lattice at $J_2/J_1=0.2$.

Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, fitted to $t\le0.35$ (retained norm XX\,\%); and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.15\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.03\,$J$ of zero for every system, so the two windows do not differ systematically on these lattices.
On the 10$\times$10 square lattice (106\,000 samples) the zone-boundary line is stable from $t\le0.30$ on: X is 2.47(5), 2.42(5) and 2.39(4)\,$J$ at $t\le0.30$, 0.35 and 0.40, after 2.36(24)\,$J$ at $t\le0.25$, and the zone-boundary momenta move by a median of 0.02--0.04\,$J$ between successive windows.
This operator retains 0.9995, 0.9970, 0.9884 and 0.9681 of the norm at $t=0.25$, 0.30, 0.35 and 0.40, so $t\le0.35$ is the longest window inside the norm rule and is used for this lattice.
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$).

Exact dynamics on the 4$\times$4 $J_1$--$J_2$ lattice tests rank and window together: exact and PP-NQS signals are fitted on the same window grid, and we record the median error of the lowest line over all momenta.
On exact signals at $t\le0.25$, rank 2 is within 0.014\,$J$ ($J_2/J_1=0.2$) and 0.056\,$J$ ($J_2/J_1=0.5$).
On PP-NQS signals from trained 4$\times$4 states, the errors are 0.066 and 0.124\,$J$ at $t\le0.25$, falling to 0.037\,$J$ ($J_2/J_1=0.2$, $t\le0.30$) and 0.028\,$J$ ($J_2/J_1=0.5$, $t\le0.40$).
The short window therefore amplifies the small errors of the state.
At $t\le0.25$, rank 1 lies 0.08--0.18\,$J$ above the lowest line, and rank 3 is no better than rank 2.
The production window is therefore the longest one at which the operator retains its norm, $t\le0.30$ for most systems.

On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$, where the exact Lanczos spectrum is known~\cite{FerrariBecca2018}, the rank-2 lowest line on $t\le0.35$ agrees with the exact lowest level at M (0.48 against 0.50\,$J$) and at $(2\pi/3,\pi/3)$ (1.50 against 1.45\,$J$).
At X the exact spectrum has two lines, near 0.78 and 1.33\,$J$, and rank 2 returns 0.93\,$J$, between them; the exact spectrum fitted in the same way gives the same value (\cref{app:sys-j1j2-05}).

Allowing decaying poles ($\gamma\ge0$) moves the line down by 0.4--0.9\,$J$, because within less than one oscillation period (at $t\le0.30$ the zone-boundary line advances by $\omega t\approx2.9$\,rad) a width and a frequency cannot be separated.
On a finite lattice the exact signal contains only undamped lines (\cref{eq:lines}), and on the time-doubled data a damped line can enter only as a decaying--growing pair (\cref{sec:pencil}).

Rank 3 and the symmetric matrix pencil (\cref{sec:pencil}), applied to the same bootstrap replicas, agree with rank 2 where one line carries most of the weight.
Where two lines share the weight, as between M and X in the $J_1$--$J_2$ model, they spread by up to 0.5\,$J$, and the momentum is reported as window-limited.
```

- **Changes besides the headings:**
  - the 6×6 paragraph uses the t ≤ 0.35 numbers (M 0.48, (2π/3,π/3) 1.50, X 0.93);
  - the window list includes 6×6 at t ≤ 0.35; fill in XX with its retained norm at t = 0.35;
  - filter diagonalization is dropped from the last paragraph;
  - the old 6×6 sentence "Rank 1 lies 0.1–0.5 J above rank 2 at every momentum" is dropped. It was from the t ≤ 0.30 pool, and rank 1 is covered in the 4×4 paragraph.
