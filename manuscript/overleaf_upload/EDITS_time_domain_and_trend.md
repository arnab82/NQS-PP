# Paper edits: time-domain results and the zone-boundary trend (30 Nov)

Line numbers refer to the mirror Nov27-overleaf.tex (28 Nov). Search the FIND text if your Overleaf has moved.
Upload first (from overleaf_upload/upload_figures_nov30/):
- main/fig_correlations_main.pdf   (new main figure, real-time correlators on every production lattice)
- J1J2/fig_j205_6x6_sameway_t0.30.pdf   (new appendix figure, 6x6 J2 = 0.5 against the exact spectrum)

Numbers used below (checked against the data, t <= 0.30 production pool for 6x6, w = 10):
- signal vs exact: max |C_PP-NQS - C_exact| / C(k,0) over t <= 0.30 is 0.017-0.049 at the seven momenta with S(k) > 0.35,
  0.09 at (pi/3,pi/3) (S = 0.34) and 0.14 at (0,pi/3) (S = 0.17); chi2/dof median 1.6, up to 3 at the strongest momenta.
- lines vs exact analysed with the same window: within 1.2 sigma at all nine momenta (largest (pi,pi/3), +0.06).
- ratio omega_X / omega_(2pi/3,pi/3): 0.82(3) at J2 = 0.2, 0.74(3) at 0.3, 0.61(6) at 0.5; exact same window 0.62, exact peaks 0.52.
- exact Lanczos (Ferrari & Becca Suppl. Fig. 5, vector line cuts / map): M 0.47, X 0.74 and 1.33, (2pi/3,pi/3) 1.43.


## 1. Validation section: new paragraph on the 36-site frustrated test (insert after L715)

After the line ending "...is $0.013$--$0.033\,J$ for all six models (\cref{tab:4x4})." INSERT a new paragraph:

```latex
The 16-site lattices are small enough that a short window resolves most lines. A more demanding test is the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, the most strongly frustrated coupling studied here, whose exact spectrum is known from Lanczos diagonalization~\cite{FerrariBecca2018}. From that spectrum we construct the exact $C(\mathbf k,t)$ on our time grid (\cref{app:sys-j1j2-05}). The PP-NQS signal follows it at every momentum of the path: within $5\,\%$ of $C(\mathbf k,0)$ at the seven momenta with $S(\mathbf k)>0.35$, and within $15\,\%$ at the two weakest momenta next to $\Gamma$. Analysed with the same window and rank, the exact signal gives lines that PP-NQS reproduces within about one standard error at every momentum (\cref{fig:app-6x6-exact,tab:app-6x6-exact}). Where the exact lowest line lies lower, at X, along X--M and between $\Gamma$ and $\mathrm X'$, two lines are closer than the window can separate or the lowest one carries less than half of the weight; the exact signal fitted over the same window shows the same offset. Fitting the exact signal over longer windows recovers these lines within $0.03\,J_1$ only for $t\approx1$--$1.5$.
```

## 2. Validation section: new main figure on the real-time correlators (replaces the Fig. 3 block, L717-724)

FIND the whole block from `\begin{figure}[t]` (L717) to `\end{figure}` (L724) containing `main/fig_accuracy_row.pdf` and
MOVE it unchanged into the appendix (edit 8). In its place INSERT:

```latex
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{main/fig_correlations_main.pdf}
\caption{Real-time correlation functions $\mathrm{Re}\,C(\mathbf k,t)/C(\mathbf k,0)$ on the production lattices: (a)~TFIM, $30\times30$; (b)~2D Heisenberg model, $10\times10$; (c, d)~Heisenberg bilayer, $2\times10\times10$, $k_z=0$ and $\pi$; (e--h)~$J_1$--$J_2$ model at $J_2/J_1=0.2$ and $0.3$ ($8\times8$) and $0.5$ ($6\times6$ and $10\times10$). Points: PP-NQS data within the fit window (shaded; its length is given in each panel), with bootstrap errors over tasks. Lines: the rank-2 PSD-Prony model fitted in the window and continued to $t=1$, shown only to display the fitted frequencies.}
\label{fig:correlations}
\end{figure*}
```

and add one sentence to the paragraph at L691. FIND:
`\Cref{fig:bands-signfree,fig:bands-frustrated} summarize the resulting bands, while \cref{fig:accuracy,fig:fss} compare them with available references and examine their size dependence.`
REPLACE:
```latex
\Cref{fig:correlations} shows the real-time correlators from which the lines are extracted, \cref{fig:bands-signfree,fig:bands-frustrated} summarize the resulting bands, and \cref{fig:accuracy,fig:fss} compare them with available references and examine their size dependence.
```

## 3. tab:compare, 6x6 rows (L750-752) and footnote c (L765)

FIND     `& $\omega(\pi,\pi)$ & $0.50(2)$ & $0.50$; $0.470$ &`   (on the line that starts "$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$")
REPLACE  `& $\omega(\pi,\pi)$ & $0.50(2)$ & $0.47$ ($0.52$)$^{c}$; $0.470$ &`
FIND     `& & $\omega(2\pi/3,\pi/3)$ & $1.47(8)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\`
REPLACE  `& & $\omega(2\pi/3,\pi/3)$ & $1.47(8)$ & $1.43$ ($1.50$)$^{c}$ & Lanczos \cite{FerrariBecca2018} \\`
FIND     `& & $\omega(\pi,0)$ & $0.89(8)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\`
REPLACE  `& & $\omega(\pi,0)$ & $0.89(8)$ & $0.74$, $1.33$ ($0.93$)$^{c}$ & Lanczos \cite{FerrariBecca2018} \\`
FIND     `$^{c}$Two levels lie within $\pi/t_{\max}$.`
REPLACE  `$^{c}$Exact lowest line; in parentheses, the exact spectrum analysed with the same window and rank as PP-NQS (\cref{app:sys-j1j2-05}). At $(\pi,0)$ two levels lie within $\pi/t_{\max}$.`

## 4. Frustrated section, 6x6 paragraph (L914-915)

FIND
`On the $6\times6$ lattice, the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).`
`At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.`
REPLACE
```latex
On the $6\times6$ lattice, PP-NQS reproduces the exact Lanczos spectrum analysed with the same window at every momentum (\cref{sec:res-validation16}); at $M$ and $(2\pi/3,\pi/3)$ the extracted lines also lie close to the exact lowest lines (\cref{fig:bands-frustrated}c, \cref{tab:compare}). At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, so the extracted line, $0.89(8)\,J$, lies between them, as does the exact signal fitted in the same way.
```
(The next sentences, "Capturing these excitations requires the correct phase structure. ..." stay.)

## 5. Frustrated section, the trend (L928-929)

FIND (two sentences)
`The extracted \(X\)-point energy decreases across the studied couplings, from \(1.35(18)\,J\) at \(J_2/J_1=0.2\) and \(1.13(7)\,J\) at \(0.3\) on \(8\times8\), to at most \(0.88(8)\,J\) at \(0.5\) on \(10\times10\) (\cref{fig:bands-frustrated}).`
`The first two values differ by \(1.1\sigma\); the last is a window-limited upper bound from a different lattice size. Together, the results are consistent with softening, but they do not isolate the effects of coupling and system size.`
REPLACE
```latex
Frustration softens the line at $X$ relative to the rest of the zone boundary. Because the short window biases each line upward, we follow the ratio of the line at $X$ to the zone-boundary line at $(2\pi/3,\pi/3)$ next to $\Sigma$, on the same $6\times6$ lattice and window: it decreases from $0.82(3)$ at $J_2/J_1=0.2$ to $0.74(3)$ at $0.3$ and $0.61(6)$ at $0.5$. At $0.5$ the exact spectrum analysed with the same window gives $0.62$, whereas its lowest lines give $0.52$; the ratio carries the same window bias as the exact data, so its decrease reflects the dynamics and not the fit. The same trend appears on $8\times8$, from $\omega(\pi,0)/\omega(\pi/2,\pi/2)=0.935(7)$ at $J_2=0$, which agrees with QMC on the same lattice, to $0.63(9)$ at $J_2/J_1=0.2$.
```
Data note: 8x8 J2 = 0.2: 1.35(18) / 2.16(10) = 0.63(9). J2 = 0.3 on 8x8 is quoted at t <= 0.40 elsewhere, so it is left out
of the ratio sentence (mixed windows). 6x6 at J2 = 0 is not in the ladder yet (our 6x6 square-lattice lines + exact
from Ferrari & Becca Suppl. Fig. 4 would add it).

## 6. Scope and outlook: one sentence (after L946, "...it does not reconstruct broad continua.")

INSERT
```latex
On $6\times6$ at $J_2/J_1=0.5$, the lines that a $t\le0.30$ window misses are recovered from the exact signal only for $t\approx1$--$1.5$, which sets the propagation time a fully resolved spectrum would require.
```

## 7. Appendix, J2 = 0.5: replace the 6x6 paragraph (L2987-2990) and add the figure and table

FIND the paragraph starting `\paragraph{6$\times$6 bands against the exact spectrum.}` up to `...at $\omega<0$ ($t\le0.35$).`
REPLACE
```latex
\paragraph{6$\times$6 against the exact spectrum.} The exact Lanczos spectrum of the same 36-site lattice \cite{FerrariBecca2018}, Supplemental Fig.~5, gives the reference. We read its intensity in every frequency bin of each momentum column (log color scale, $10^{-3}$ to $10^{0.65}$; peak positions checked against the vector line cuts of the same figure to $0.004\,J$) and build the exact signal $C_{\rm ex}(\mathbf k,t)=\sum_\omega I(\omega)\,e^{-4i\omega t}/\sum_\omega I(\omega)$ on our time grid. Over $t\le0.30$, PP-NQS follows $C_{\rm ex}$ within $0.05\,C(\mathbf k,0)$ at the seven momenta with $S(\mathbf k)>0.35$ and within $0.14\,C(\mathbf k,0)$ at $(\pi/3,\pi/3)$ and $(0,\pi/3)$; at the strongest momenta the few-percent residual exceeds the sampling error ($\chi^2/\mathrm{dof}\le3$). Fitting $C_{\rm ex}$ with the same rank-2 PSD-Prony on the same window, and with our measured noise added to estimate its spread, gives the lines in \cref{tab:app-6x6-exact} and \cref{fig:app-6x6-exact}; PP-NQS agrees with them within $1.2\sigma$ at every momentum. The exact lowest lines are lower at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, where two lines lie within the window resolution or the lowest line carries 41--43\,\% of the weight. The spin-contaminated $\alpha=4$ state on 8$\times$8 ($\langle S^2\rangle=0.82$) put 52--59\,\% of the weight at M at $\omega<0$ ($t\le0.35$).

\begin{figure}[t]
\centering
\includegraphics[width=\linewidth]{J1J2/fig_j205_6x6_sameway_t0.30.pdf}
\caption{$6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$. Open grey diamonds: exact Lanczos lowest line. Black diamonds: the exact spectrum analysed with the same window and rank as PP-NQS ($t\le0.30$, rank 2); bars, the 16--84\,\% spread with our measured noise added. Violet: PP-NQS, $w=10$, $t\le0.30$. Green squares: VMC on the same lattice. Exact and VMC values from Ref.~\cite{FerrariBecca2018}, Supplemental Fig.~5.}
\label{fig:app-6x6-exact}
\end{figure}

\begin{table}[t]
\centering\small
\begin{tabular}{@{}lccc@{}}
\toprule
$\mathbf k$ & exact & exact, same window & PP-NQS \\
\midrule
$(2\pi/3,\pi/3)$ & 1.43 & 1.50 & 1.47(8) \\
X $(\pi,0)$ & 0.74 & 0.93 & 0.89(8) \\
$(\pi,\pi/3)$ & 0.84 & 0.94 & 1.00(3) \\
$(\pi,2\pi/3)$ & 0.81 & 0.89 & 0.89(2) \\
M $(\pi,\pi)$ & 0.47 & 0.52 & 0.50(2) \\
$(2\pi/3,2\pi/3)$ & 1.40 & 1.41 & 1.44(3) \\
$(\pi/3,\pi/3)$ & 1.50 & 1.56 & 1.38(31) \\
$(0,\pi/3)$ & 1.05 & 1.36 & 1.58(17) \\
$(0,2\pi/3)$ & 1.11 & 1.41 & 1.42(27) \\
\bottomrule
\end{tabular}
\caption{$6\times6$, $J_2/J_1=0.5$: lowest line in units of $J_1$. Exact: lowest line of the Lanczos spectrum~\cite{FerrariBecca2018}. Same window: that spectrum's $C(\mathbf k,t)$ fitted by rank-2 PSD-Prony on $t\le0.30$. PP-NQS: $t\le0.30$, bootstrap errors over tasks.}
\label{tab:app-6x6-exact}
\end{table}
```

Also in the same appendix subsection, the sentence that still quotes the old exact values (now replaced by the table): none left
after this replacement. Check that `\cref{fig:j1j2}e` is no longer needed in this paragraph.

## 8. Appendix, 16 sites: receive the moved Fig. 3 (after L2450, `\label{app:16sites}`)

INSERT the figure block cut from L717-724 unchanged (`main/fig_accuracy_row.pdf`, `\label{fig:accuracy}`). Its label stays,
so the references at L691, L775 and L947 keep working.
