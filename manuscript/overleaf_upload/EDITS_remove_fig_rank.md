# Remove Fig. 9 (fig_extraction, "Why rank 2") and say it in the text

## 1. Main text (L697)

FIND
```latex
by a median of $0.12$--$0.35\,J$ (\cref{fig:extract,tab:app-methods})
```
REPLACE
```latex
by a median of $0.12$--$0.27\,J$ (\cref{tab:app-methods})
```
The median rank-1 shift was 0.12–0.35 J with the Shastry–Sutherland rows; without them, the table's range is 0.12–0.27 J.

## 2. Appendix: replace the whole subsection, from `\subsection{Rank 1 versus rank 2}` up to `\subsection{PSD-Prony versus the symmetric matrix pencil}`, figure included

```latex
\subsection{Rank 1 versus rank 2}
\label{app:rank}
The outcome is summarized in \cref{sec:res-protocol}; the numbers are given here.
A one-pole fit follows the weight-averaged frequency of the lowest line and the higher-energy weight, so it lies above the lowest line at every momentum with continuum weight: over all systems the median shift rank 1 $-$ rank 2 is 0.12--0.27\,$J$ (\cref{tab:app-methods}).
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ ($t\le0.35$), rank 1 lies 0.09--0.50\,$J$ above rank 2; at X it returns 1.21\,$J$ against the exact lowest level of 0.78\,$J$, whereas rank 2 gives 0.93\,$J$ (\cref{tab:app-j1j2-05}).
Between the two production windows the rank-2 line moves by a median of 0.02--0.15\,$J$; the one-pole frequency moves less with the window but stays above the rank-2 line.
On 4$\times$4, where exact dynamics is available, the rank-1 error decreases only slowly with the window (0.17\,$J$ at $t\le0.30$ for $J_2=0.5$).
The rank-2 error on exact signals is 0.014 and 0.056\,$J$ ($J_2=0.2$, 0.5) at $t\le0.25$ and 0.012 and 0.051\,$J$ at the production time window $t\le0.30$.
On PP-NQS signals it is 0.066 and 0.124\,$J$ at $t\le0.25$, 0.037 and 0.111\,$J$ at $t\le0.30$, and 0.037 and 0.028\,$J$ at $t\le0.40$.
This indicates that the difference to the exact signals is the error of the trained state, amplified by the short window.
Rank 3 changes the rank-2 line by a median of 0.001--0.015\,$J$ (\cref{tab:app-methods}): the data do not support a third line at these windows, so we use rank 2.
```

The new 6×6 rank-1 numbers come from the t ≤ 0.35 pool (58/58, `out/j1j2_05_6_dec02_x58z58_rank1_T0.35.csv`): rank 1 − rank 2 is 0.09–0.50 J, and rank 1 gives 1.21 J at X. The 4×4 numbers are unchanged; they were in panel (b) of the figure.
