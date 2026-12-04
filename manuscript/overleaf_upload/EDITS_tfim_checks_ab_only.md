# TFIM checks figure: keep only panels (a, b), the 4×4 exact test

Upload `TFIM/fig_tfim_checks_v2.pdf` to `figures/TFIM/` in Overleaf.

FIND
```latex
\includegraphics[width=0.9\linewidth]{TFIM/fig_tfim_checks.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{TFIM/fig_tfim_checks_v2.pdf}
```

FIND
```latex
\caption{TFIM checks at $g_c$. (a, b) 4$\times$4 against exact dynamics of the exact ground state: ${\rm Re}\,C_j(t)$ at the source, a nearest and a next-nearest neighbor (points: PP-NQS; lines: exact), and the dominant line along $\Gamma$--X--M--$\Gamma$ from $t\le0.5$ (exact signal, rank 3; PP-NQS, ranks 1 and 2; dotted: exact gap). (c) $\Gamma$ gap on 30$\times$30 against the fit window, ranks 1--3, jackknife errors over 24 tasks. (d) $\Delta(\Gamma)\cdot L$ (rank 1) for $L=8$--30; dashed: CNN on $L\le12$ \cite{MendesSantos2023}. (e, f) Weight cap on 20$\times$20: the same 8 tasks contracted with $W(t)$ at $w\le6$ and $w\le8$ ($10^{-6}$ cutoff), band (rank 1, $t\le0.5$) and paired difference $\omega_{w6}-\omega_{w8}$, jackknife errors.}
```
REPLACE
```latex
\caption{TFIM at $g_c$ on 4$\times$4 against exact dynamics of the exact ground state. (a) ${\rm Re}\,C_j(t)$ at the source, a nearest and a next-nearest neighbor (points: PP-NQS; lines: exact). (b) The dominant line along $\Gamma$--X--M--$\Gamma$ from $t\le0.5$ (exact signal, rank 3; PP-NQS, ranks 1 and 2; dotted: exact gap).}
```

FIND
```latex
(0.173--0.185\,$J$, \cref{fig:app-tfim-checks}c)
```
REPLACE
```latex
(0.173--0.185\,$J$)
```

FIND
```latex
 (\cref{fig:app-tfim-checks}d)
```
REPLACE
```latex

```

FIND
```latex
 (\cref{fig:app-tfim-checks}e, f)
```
REPLACE
```latex

```
