# 8×8 J1–J2, J2/J1 = 0.3 → production window t ≤ 0.40 (27 Nov 2026)

Data: tasks that reach t = 0.40 (old 101–120 + new 601–650; 58 xx / 69 zz tasks, 86 000 xx / 108 000 zz samples;
12 xx tasks were still running at the copy → numbers can move slightly after the final re-pool).
Checks: out/pool_nov27_j1j2_03_8/sens_lines.csv (windows 0.25–0.40, rank 1/2/3, symmetric pencil, 200 bootstrap replicas).
Line numbers refer to Nov26-overleaf.tex (26 Nov 19:38); search by the find text.

## Figures to upload (staged in overleaf_upload/figures/)
- main/fig_bands_j1j2.pdf — panel (b) now t ≤ 0.40
- J1J2/fig_j1j2_03_sizes.pdf — panel (c) now t ≤ 0.40
- appendix/fig_window_norm.pdf — (a) 8×8 J2 = 0.3 curve to t = 0.40; in-panel "10×10" labels removed (named in caption)

## E1 (L685, extraction rule)
find:    (exception: $10\times 10$, $J_2/J_1=0.5$ has 96.5\% norm)
replace: (exceptions: $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$, which use $t\le0.40$ with $96.5$ and $96.4\,\%$)

## E2 (L690)
find:    rank-2 PSD-Prony on $t\le0.30$, tested against $t\le0.25$, rank 3 and the symmetric matrix pencil,
replace: rank-2 PSD-Prony on $t\le0.30$ ($t\le0.40$ for the two exceptions), tested against a shorter window, rank 3 and the symmetric matrix pencil,

## E3 (L749, tab:compare) — replace the J2 = 0.3 row by two rows
$J_1$--$J_2$, $J_2/J_1=0.3$ & $8\times8$ / $22\times22$ & $\omega(\pi/2,\pi/2)$ & $1.97(5)^{b}$ & $1.93$ & VMC \cite{FerrariBecca2018} \\
 & & $\omega(\pi,0)$ & $1.08(9)^{b}$ & $1.07$ & VMC \cite{FerrariBecca2018} \\

## E4 (L760, tab:compare caption)
find:    ($t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$;
replace: ($t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$;

## E5 (L761)
find:    Where lattice sizes differ, part of the discrepancy reflects finite-size effects.
replace: Where the reference is computed on a different lattice, or is itself variational (VMC), the comparison is qualitative: it tests the band shape, and agreement within our errors does not make either value exact, since finite-size effects and the variational bias of the reference can be as large as our errors.

## E6 (L763, footnote b) — replace the whole line
$^{b}$Rank 2 on $t\le0.40$ (retained norm $96.4\,\%$); on $t\le0.35$, $1.87(14)$ and $1.13(11)\,J$.

## E7 (L845, fig:bands-frustrated caption)
find:    on $t\le0.30$ except for panel (d) ($t\le0.40$).
replace: on $t\le0.30$ except for panels (b) and (d) ($t\le0.40$).

## E8 (L846)
find:    $S(\mathbf k)=0.08$--$0.41$; there the lines are sampling-limited, and on $8\times8$ at $J_2/J_1=0.3$ a second line near $2.4\,J$ carries about half of the weight.
replace: $S(\mathbf k)=0.08$--$0.56$; there the lines are sampling- or window-limited, and on $8\times8$ at $J_2/J_1=0.3$ a second line at $2.4$--$2.6\,J$ carries $38$--$55\,\%$ of the weight.
(0.41 was already wrong: (0,3π/4) has S = 0.56 / 0.55 / 0.56 on 8×8 J2 = 0.2, 8×8 J2 = 0.3 and 10×10.)

## E9 (L848)
find:    (b) $8\times8$, $J_2/J_1=0.3$, with the VMC dispersion
replace: (b) $8\times8$, $J_2/J_1=0.3$, $t\le0.40$ (retained norm $96.4\,\%$), with the VMC dispersion

## E10 (L852, end of the same caption)
find:    and the Lanczos peaks are read from its Supplemental Fig.~5.}
replace: and the Lanczos peaks are read from its Supplemental Fig.~5. The VMC curves are variational and belong to a larger lattice: they show the expected band shape, not exact reference values.}

## E11 (L902)
find:    Here, exact diagonalization spectra on the same lattice and variational Monte Carlo (VMC) results on larger lattices serve as our benchmarks~\cite{FerrariBecca2018}.
replace: Exact diagonalization spectra on the same lattice are our exact benchmarks. Variational Monte Carlo (VMC) spectra on $22\times22$~\cite{FerrariBecca2018} are approximate and belong to a larger lattice; we use them as a qualitative guide to the band shape, not as reference values.

## E12 (L906–907) — replace both lines, from "At $J_2/J_1=0.3$, the $8\times8$ line follows" to "...is shown in \cref{fig:app-j1j2-03-sizes}."
At $J_2/J_1=0.3$ we use $t\le0.40$: on shorter windows the weak momenta are window-limited, while on $t\le0.40$ rank 3 and the symmetric matrix pencil agree with rank 2 within their errors (\cref{app:sys-j1j2-03}). The operator then retains $96.4\,\%$ of its norm, the second exception to our $98\,\%$ rule.
The line is close to the VMC band on $22\times22$ at the same coupling (\cref{fig:bands-frustrated}b): within its standard error at $\Sigma$, $1.97(5)$ against $1.93\,J$, at $X$, $1.08(9)$ against $1.07\,J$, and at $(0,3\pi/4)$, $1.29(7)$ against $1.28\,J$, and $0.07$--$0.16\,J$ above it at the other momenta of $\Sigma$--$X$--$M$--$\Sigma$, an offset comparable to the one we find against QMC on the same $8\times8$ lattice at $J_2=0$ (\cref{tab:compare}).
Because the VMC spectrum is itself variational and belongs to a larger lattice, this comparison is qualitative: it confirms the band shape, but neither set of values is exact.
Between $\Gamma$ and $X'$, where $S(\mathbf k)\le0.55$, the line at $(0,\pi/2)$ still rises with the window and is window-limited, and $(0,\pi/4)$ is not resolved. At $M$, most of the weight lies in a near-zero pole, the softened mode of the N\'eel state. The size dependence from $4\times4$ to $8\times8$ is shown in \cref{fig:app-j1j2-03-sizes}.

## E13 (L924)
find:    through $1.03(22)\,J$ at $0.3$ to at most $0.88(8)\,J$ at $0.5$ (\cref{fig:bands-frustrated}); neighboring values agree within their uncertainties,
replace: through $1.08(9)\,J$ at $0.3$ to at most $0.88(8)\,J$ at $0.5$ (\cref{fig:bands-frustrated}); neighboring values differ by less than $2\sigma$,
(1.35(18) vs 1.08(9): 1.3σ; 1.08(9) vs 0.88(8): 1.7σ — "agree within their uncertainties" no longer holds for the second pair.)

## E14 (tab:norm caption)
find:    For the \(10\times10\) operator at \(J_2/J_1=0.5\) the fraction is 0.9850 at \(t=0.35\) and 0.9651 at \(t=0.40\).
replace: For the \(10\times10\) operator at \(J_2/J_1=0.5\) the fraction is 0.9850 at \(t=0.35\) and 0.9651 at \(t=0.40\); for the \(8\times8\) operator at \(J_2/J_1=0.3\) it is 0.9875 and 0.9643.

## E15 (fig:app-window caption, panel a)
find:    (a) Retained Hilbert--Schmidt norm of every stored operator (\cref{eq:norm}), $x$ channel;
replace: (a) Retained Hilbert--Schmidt norm of the production operators (\cref{eq:norm}), $x$ channel; curves with markers: operators followed to $t=0.40$ (2D Heisenberg $10\times10$; $J_1$--$J_2$ $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$);
(If you already applied the earlier "of the production operators (\cref{eq:norm,tab:norm}; to $t=0.40$ for the two $10\times10$ operators)" edit, change "the two $10\times10$ operators" to "the two $10\times10$ operators and $8\times8$ at $J_2/J_1=0.3$".)

## E16 (L2403)
find:    The exception is $10\times10$ at $J_2/J_1=0.5$ ($t\le0.40$, norm $96.5\,\%$).
replace: The exceptions are $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$ ($t\le0.40$, norm $96.5$ and $96.4\,\%$); for $8\times8$ at $0.3$, rank 3 and the matrix pencil agree with rank 2 on $t\le0.40$ but scatter by up to $0.5\,J$ on $t\le0.35$ (\cref{app:sys-j1j2-03}).

## E17 (appendix table tab:app-j1j2-02/03/05)
Header line, find:
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil \\
replace:
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil & $S(\mathbf k)$ & $t\le0.30$ & $t\le0.35$ & $t\le0.40$ \\
Rows (left half unchanged; replace the 12 rows):
$(\pi/2,\pi/2)$ & 0.70 & 2.10(22) & 2.16(10) & 2.20 & 0.66 & 1.29(41) & 1.87(14) & 1.97(5) \\
$(3\pi/4,\pi/4)$ & 0.67 & 1.84(11) & 1.89(6) & 1.89 & 0.69 & 1.45(7) & 1.57(5) & 1.58(2) \\
$(\pi,0)$ & 0.66 & 1.09(40) & 1.35(18) & 1.26 & 0.69 & 1.04(12) & 1.13(11) & 1.08(9) \\
$(\pi,\pi/4)$ & 0.82 & 1.73(15) & 1.74(9) & 1.74 & 0.84 & 1.50(4) & 1.46(4) & 1.44(3) \\
$(\pi,\pi/2)$ & 1.23 & 1.78(6) & 1.77(4) & 1.77 & 1.32 & 1.57(2) & 1.54(2) & 1.49(1) \\
$(\pi,3\pi/4)$ & 2.24 & 1.26(1) & 1.25(1) & 1.23 & 2.33 & 1.13(1) & 1.11(1) & 1.07(1) \\
$(\pi,\pi)$ & 13.86 & 0.10(2) & 0.12(1) & 0.12 & 12.41 & 0.09(1) & 0.10(1) & 0.02(2) \\
$(3\pi/4,3\pi/4)$ & 1.62 & 1.64(2) & 1.62(1) & 1.62 & 1.67 & 1.46(1) & 1.44(1) & 1.38(1) \\
$(\pi/4,\pi/4)$ & 0.24 & 0.91(45) & 1.24(22) & 1.22 & 0.23 & 0.87(17) & 1.08(12) & 1.06(9) \\
$(0,\pi/4)$ & 0.20 & 0.51(30) & 0.61(18) & 0.57 & 0.27 & 0.11(71) & 0.28(9) & 0.17(21) \\
$(0,\pi/2)$ & 0.35 & 1.66(13) & 1.70(7) & 1.71 & 0.33 & 0.72(17) & 0.80(17) & 0.90(12) \\
$(0,3\pi/4)$ & 0.56 & 1.28(35) & 1.59(12) & 1.64 & 0.55 & 1.04(11) & 1.29(9) & 1.29(7) \\
Caption, find:
Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole.
replace:
Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole. For $J_2/J_1=0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.4\,\%$), each from the tasks that reach it; the pencil and rank 3 on $t\le0.40$ are given in \cref{app:sys-j1j2-03}.

## E18 (app:sys-j1j2-03, the "Bands and size dependence" paragraph) — replace the whole paragraph
\paragraph{Bands and size dependence.} On $8\times8$ we use $t\le0.40$ (retained norm $96.4\,\%$, \cref{tab:norm}), from the tasks that reach $t=0.40$ ($86\,000$ $xx$ and $108\,000$ $zz$ samples). Shorter windows leave the weak momenta window-limited: $\Sigma$ moves from $1.29(41)$ to $1.87(14)$ and $1.97(5)\,J$ as the window grows from $t\le0.30$ to $0.35$ and $0.40$, and $(0,3\pi/4)$ from $1.04(11)$ to $1.29(9)$ and $1.29(7)\,J$ (\cref{tab:app-j1j2-03}). On $t\le0.40$, rank 3 and the symmetric matrix pencil agree with rank 2 within their errors at every momentum, e.g.\ $\Sigma$ 1.97, 1.98 and X 0.99, 0.97\,$J$; on $t\le0.35$ they scatter by up to $0.5\,J$. All 200 bootstrap replicas give a line at every momentum. The strong zone-boundary lines shift down by $0.04$--$0.06\,J$ between $t\le0.35$ and $0.40$, more than their bootstrap errors, so their values carry a window uncertainty of this size: $(\pi,\pi/2)$ 1.49(1), $(\pi,3\pi/4)$ 1.07(1) and $(3\pi/4,3\pi/4)$ 1.38(1)\,$J$. Between $\Gamma$ and $X'$, $(0,\pi/2)$ still rises with the window, $0.72(17)$, $0.80(17)$, $0.90(12)\,J$, with a second line at $2.4\,J$ carrying $55\,\%$ of the weight, so it is window-limited; $(0,\pi/4)$, with $S(\mathbf k)=0.27$, is not resolved. Compared with VMC on $22\times22$ at the same coupling \cite{FerrariBecca2018}, the $8\times8$ line agrees within its errors at $\Sigma$, X and $(0,3\pi/4)$ and lies $0.07$--$0.16\,J$ above it at the other momenta of $\Sigma$--X--M--$\Sigma$; since the reference is variational and on a larger lattice, this is a qualitative check of the band shape. Across lattice sizes (\cref{fig:app-j1j2-03-sizes}) the line at X is 1.72(11)\,$J$ on $4\times4$ (exact 1.69\,$J$), 1.39(6)\,$J$ on $6\times6$ and 1.08(9)\,$J$ on $8\times8$, and the line at M softens from 0.64 to 0.32\,$J$ on $4\times4$ and $6\times6$; on $8\times8$ its weight lies in a near-zero pole that the window does not resolve, $0.02(2)\,J$ on $t\le0.40$ and $0.10(1)\,J$ on $t\le0.35$, as expected for the tower of states of the N\'eel state.

## E19 (fig:app-j1j2-03-sizes caption)
find:    lattices, rank-2 PSD-Prony on $t\le0.30$, with the PP-NQS lowest line and task-bootstrap errors. Momenta with $S(\mathbf k)\lesssim0.7$ are sampling-limited.
replace: lattices, rank-2 PSD-Prony on $t\le0.30$ ((c): $t\le0.40$, retained norm $96.4\,\%$), with the PP-NQS lowest line and task-bootstrap errors. Momenta with $S(\mathbf k)\lesssim0.7$ carry larger errors; on $8\times8$, $(0,\pi/2)$ is window-limited and $(0,\pi/4)$ is not resolved.
and find:  dotted in (b, c): VMC on $22\times22$ at the same coupling \cite{FerrariBecca2018}.}
replace:   dotted in (b, c): VMC on $22\times22$ at the same coupling \cite{FerrariBecca2018}, a qualitative guide (variational, larger lattice).}
