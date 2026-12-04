# Bilayer figure to S(k) only; J2 = 0.3 sizes figure merged into fig:j1j2

Upload `bilayer-heis/fig_bilayer_8x8_sk.pdf` and `J1J2/fig_j1j2_sizes_all.pdf`. Comment out the J2 = 0.3 figure block (fig:app-j1j2-03-sizes).

FIND
```latex
\includegraphics[width=0.9\linewidth]{bilayer-heis/fig_bilayer_8x8.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{bilayer-heis/fig_bilayer_8x8_sk.pdf}
```

FIND
```latex
\caption{Square bilayer, $2\times8\times8$, $J_\perp=J$. (a, b) Lowest line along $\Gamma$--X--M--$\Gamma$ in the optical ($k_z=0$) and acoustic ($k_z=\pi$)
channels: PP-NQS (circles, rank-2 PSD-Prony on the exploratory extension to $t\le0.35$, bootstrap errors over tasks; open circles at $\Gamma$ of the $k_z=0$
channel: $\omega=0$ with zero weight for a singlet, not fitted) against QMC with stochastic analytic continuation on $2\times20\times20$ sites (diamonds)
\cite{Lohofer2015}; dashed: linear spin waves. (c, d) Static structure factor relative to $S(\pi,\pi,0)$ ($k_z=0$) and $S(0,0,\pi)$ ($k_z=\pi$), normalized as in Ref.~\cite{Lohofer2015}; the N\'eel peak at $(\pi,\pi,\pi)$ lies above the axis range.}
```
REPLACE
```latex
\caption{Square bilayer, $2\times8\times8$, $J_\perp=J$: static structure factor along $\Gamma$--X--M--$\Gamma$ relative to (a) $S(\pi,\pi,0)$ in the $k_z=0$ channel and (b) $S(0,0,\pi)$ in the $k_z=\pi$ channel, normalized as in Ref.~\cite{Lohofer2015}: PP-NQS (circles, bootstrap errors over tasks) against QMC on $2\times20\times20$ sites (diamonds) \cite{Lohofer2015}; the N\'eel peak at $(\pi,\pi,\pi)$ lies above the axis range. The lines of the same lattice are shown in \cref{fig:bilayer-sizes}.}
```

FIND
```latex
(\cref{fig:bilayer,fig:bilayer-sizes}, \cref{fig:fullbz-all}b, c)
```
REPLACE
```latex
(\cref{fig:bilayer-sizes}b, e)
```

FIND
```latex
\Cref{fig:bilayer} compares the $2\times8\times8$ lines and static structure factor with QMC
```
REPLACE
```latex
\Cref{fig:bilayer} compares the $2\times8\times8$ static structure factor with QMC
```

FIND
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes_all.pdf}
```

FIND
```latex
Top, $J_2=0.2$: (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; bottom, $J_2=0.5$: (d) 4$\times$4, (e) 6$\times$6, (f) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 10$\times$10
```
REPLACE
```latex
Rows: $J_2=0.2$, (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; $J_2=0.3$, (d) 4$\times$4, (e) 6$\times$6, (f) 8$\times$8; $J_2=0.5$, (g) 4$\times$4, (h) 6$\times$6, (i) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 8$\times$8 at $J_2=0.3$ and for 10$\times$10
```

FIND
```latex
(4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c) and at $J_2=0.45$ and 0.55 in (f) \cite{FerrariBecca2018}; star and square in (f):
```
REPLACE
```latex
(4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c), at the same coupling in (e, f), and at $J_2=0.45$ and 0.55 in (i) \cite{FerrariBecca2018}; star and square in (i):
```

FIND
```latex
(\cref{fig:app-j1j2-03-sizes}
```
REPLACE
```latex
(\cref{fig:j1j2}d--f
```

FIND
```latex
is the reference (\cref{fig:j1j2}e
```
REPLACE
```latex
is the reference (\cref{fig:j1j2}h
```
