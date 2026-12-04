# dec02 → v3: FIND/REPLACE list for Overleaf

Apply **in order**, top to bottom, on the Overleaf file (= `dec02_overleaf.tex`). Replaying this list on dec02 reproduces `v3.tex`
(identical up to blank lines and `%=====` separator comments). Each FIND is unique at the moment you apply it.
Multi-line FINDs: search for the first line, then select through the last line.

Upload first (from `overleaf_upload/upload_figures_new/`, same subfolders; every file is new, none replaces an Overleaf file): `TFIM/fig_tfim_checks_v3.pdf`, `TFIM/fig_tfim_v2.pdf`, `appendix/fig_cost_8x8_v2.pdf`, `appendix/fig_marshall_v2.pdf`, `appendix/fig_psd_vs_pencil_v4.pdf`, `appendix/fig_tdvp_vs_literature_qmc_8x8_v3.pdf`, `appendix/fig_tdvp_vs_ppnqs_timing_8x8_v3.pdf`, `appendix/fig_tdvp_vs_ppnqs_v3.pdf`, `appendix/fig_training_v3.pdf`, `appendix/fig_var_energy_v4.pdf`, `appendix/fig_window_norm_v3.pdf`, `bilayer-heis/fig_bilayer_8x8_sk_v2.pdf`, `bilayer-heis/fig_bilayer_sizes_v2.pdf`, `main/fig_accuracy_row_v2.pdf`, `main/fig_correlations_main_v5.pdf`, `main/fig_fss_noss_v2.pdf`, `main/fig_lattices_v2.pdf`.
Bibliography: apply `overleaf_upload/references2_patch.bib` (change two lines in existing entries, append four new entries). Step 1 defines `\NORMSIX`, a red placeholder for the 6×6 norm at t = 0.35; replace it once known.


## macro for the pending 6x6 norm (A4)

**1.** INSERT on new lines directly above the line
```latex
\begin{document}
```
the text
```latex
\providecommand{\NORMSIX}{\textcolor{red}{[norm at $t=0.35$]}}
```


## 0. spin parity (EDITS_remove_spin_parity.md)

**2.** FIND
```latex
We then describe how translation, point-group and spin-parity symmetries are imposed, and introduce the pair-product factor used for the frustrated $J_1$--$J_2$ model.
```
REPLACE
```latex
We then describe how translation and point-group symmetries are imposed, and introduce the pair-product factor used for the frustrated $J_1$--$J_2$ model.
```

**3.** FIND
```latex
We initialize $\phi$ from the projected d-wave BCS state used to describe the $J_1$--$J_2$ model near $J_2/J_1=0.5$~\cite{Hu2013}, and then optimize $\phi$ and the RBM jointly without a sign prior, setting $s_0=1$. On the $4\times4$ lattice, the exact ground state assigns $1.27\,\%$ of its probability weight to configurations whose sign violates the Marshall sign rule. The projected $\alpha=4$ RBM assigns only $0.33\,\%$ to these configurations. At the same $\alpha$, adding the pair product increases this weight to $1.48\,\%$; with spin-parity projection it is $1.45\,\%$, while the relative energy error becomes $+0.32\,\%$, comparable to $+0.28\,\%$ for the RBM alone. The optimized $\alpha=8$ pair-product state gives $1.14\,\%$ (\cref{tab:app-ansatz,fig:app-marshall}). The physically relevant departure from the Marshall sign rule is therefore supplied by the pair product rather than by increasing the RBM width.
```
REPLACE
```latex
We initialize $\phi$ from the projected d-wave BCS state used to describe the $J_1$--$J_2$ model near $J_2/J_1=0.5$~\cite{Hu2013}, and then optimize $\phi$ and the RBM jointly without a sign prior, setting $s_0=1$. On the $4\times4$ lattice, the exact ground state assigns $1.27\,\%$ of its probability weight to configurations whose sign violates the Marshall sign rule. The projected $\alpha=4$ RBM assigns only $0.33\,\%$ to these configurations. At the same $\alpha$, adding the pair product increases this weight to $1.48\,\%$. The optimized $\alpha=8$ pair-product state gives $1.14\,\%$, at a relative energy error of $+0.16\,\%$ (\cref{tab:app-ansatz,fig:app-marshall}). The physically relevant departure from the Marshall sign rule is therefore supplied by the pair product rather than by increasing the RBM width.
```

**4.** FIND
```latex
    \item \emph{Pair product and spin parity in the contraction}
```
REPLACE
```latex
    \item \emph{Pair product in the contraction}
```

**5.** FIND
```latex
Spin parity adds the $|G|$ terms at $-g^{-1}\sigma$.
There the global flip conjugates the strings, $Y\to-Y$ and $Z\to-Z$, so no new kernel is required.
Both extensions agree with a brute-force evaluation on 4$\times$4 to $4.7\times10^{-14}$.
```
REPLACE
```latex
The pair-product contraction agrees with a brute-force evaluation on 4$\times$4 to $4.7\times10^{-14}$.
```

**6.** FIND
```latex
Five ingredients of the ansatz contribute, and their costs are summarized in \cref{tab:costs}.
```
REPLACE
```latex
Four ingredients of the ansatz contribute, and their costs are summarized in \cref{tab:costs}.
```

**7.** FIND
```latex
Spin parity doubles the number of terms and costs 1.6 times as much per training iteration, as measured on 4$\times$4.
```
REPLACE
```latex
% Spin parity doubles the number of terms and costs 1.6 times as much per training iteration, as measured on 4$\times$4.
```

**8.** FIND
```latex
spin parity & $1.6\times$ (measured) & $\approx2\times$ (terms doubled; not measured) \\
```
REPLACE
```latex
% spin parity & $1.6\times$ (measured) & $\approx2\times$ (terms doubled; not measured) \\
```

**9.** FIND
```latex
 & $\alpha=4$, C$_{4v}$ $\times$ pair product $\times$ spin parity & $+0.319\,\%$ & 0.162 & 0.0142 & 0.9929 & 0.9711 \\
```
REPLACE
```latex
% & $\alpha=4$, C$_{4v}$ $\times$ pair product $\times$ spin parity & $+0.319\,\%$ & 0.162 & 0.0142 & 0.9929 & 0.9711 \\
```


## figures (new file names)

**10.** FIND
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_marshall.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_marshall_v2.pdf}
```

**11.** FIND
```latex
\includegraphics[width=\linewidth]{main/fig_correlations_main.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_correlations_main_v4.pdf}
```

**12.** FIND
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil_v3.pdf}
```

**13.** FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_training_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_training_v3.pdf}
```

**14.** FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy_v3.pdf}
```

**15.** FIND
```latex
\includegraphics[width=0.85\linewidth]{appendix/fig_cost_8x8.pdf}
```
REPLACE
```latex
\includegraphics[width=0.85\linewidth]{appendix/fig_cost_8x8_v2.pdf}
```

**16.** FIND
```latex
\includegraphics[width=0.99\linewidth]{main/fig_fss_noss.pdf}
```
REPLACE
```latex
\includegraphics[width=0.99\linewidth]{main/fig_fss_noss_v2.pdf}
```


## A2: 6x6 X value

**17.** FIND
```latex
At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.
```
REPLACE
```latex
At $X$, two exact levels, $0.78$ and $1.33\,J$, lie closer than the frequency resolution of the time window; the extracted line, $0.93(3)\,J$, lies between them and coincides with the exact spectrum fitted over the same window, $0.93(4)\,J$.
```

**18.** FIND
```latex
\paragraph{\textbf{What is resolved.}} The six momenta with $S(\mathbf k)\ge0.69$ are resolved (\cref{tab:app-j1j2-05}): the windows agree
within 0.08\,$J$ and the pencil within 0.03\,$J$.
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within error, and X, 0.89(8)\,$J$, lies 0.11\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), within 1.4 standard deviations. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.2--0.3\,$J$, as expected from their weight, and are shown with these errors.
```
REPLACE
```latex
\paragraph{\textbf{What is resolved.}} The six momenta with $S(\mathbf k)\ge0.69$ are resolved (\cref{tab:app-j1j2-05}): the windows $t\le0.30$ and 0.35 agree
within 0.03\,$J$ and the pencil within 0.01\,$J$.
Against the exact spectrum fitted over the same window, M, X and $(2\pi/3,\pi/3)$ agree within 0.04\,$J$; X, 0.93(3)\,$J$, lies between the two
exact levels at X (0.78 and 1.33\,$J$), which the window cannot separate. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.08--0.14\,$J$, as expected from their weight, and are shown with these errors.
```


## A3: 10x10 square

**19.** FIND
```latex
$(\pi,0)$ & 0.67 & 2.39(4) & 2.41(2) & 2.72(2) & 2.50(1) & 2.43(5) \\
```
REPLACE
```latex
$(\pi,0)$ & 0.67 & 2.39(4) & 2.41(2) & 2.72(2) & 2.50(1) & 2.42(5) \\
```

**20.** FIND
```latex
The $10\times10$ lattice does not contain $(\pi/2,\pi/2)$; using the nearest zone-boundary momentum, $(3\pi/5,2\pi/5)$, gives a dip of $0.13(5)\,J$, consistent with the $8\times8$ result.
```
REPLACE
```latex
The $10\times10$ lattice does not contain $(\pi/2,\pi/2)$; using the nearest zone-boundary momentum, $(3\pi/5,2\pi/5)$, gives a dip of $0.13(6)\,J$, consistent with the $8\times8$ result.
```

**21.** FIND
```latex
The equal-time structure factor remains close to QMC (\cref{fig:fss}b). We obtain $S(\pi,\pi)/N=0.0538(3)$ at $L=10$, compared with the QMC value $0.0531$, an excess of $1.3\,\%$; at $L=8$, the corresponding values are $0.0606(3)$ and $0.0593$, an excess of $2.2\,\%$~\cite{Sandvik1997}. The zone-boundary dip observed on $8\times8$ also persists on $10\times10$, although $(\pi/2,\pi/2)$ is not an allowed momentum. At $t\le0.35$, the extracted line rises from $2.42(5)\,J$ at X and $2.43(2)\,J$ at $(4\pi/5,\pi/5)$ to $2.56(1)\,J$ at $(3\pi/5,2\pi/5)$, giving a dip of $0.13(5)\,J$. At the same window, the $8\times8$ difference between X and $(\pi/2,\pi/2)$ is $0.17(1)\,J$.
```
REPLACE
```latex
The equal-time structure factor remains close to QMC (\cref{fig:fss}b). We obtain $S(\pi,\pi)/N=0.0538(3)$ at $L=10$, compared with the QMC value $0.0531$, an excess of $1.3\,\%$; at $L=8$, the corresponding values are $0.0606(3)$ and $0.0593$, an excess of $2.2\,\%$~\cite{Sandvik1997}. The zone-boundary dip observed on $8\times8$ also persists on $10\times10$, although $(\pi/2,\pi/2)$ is not an allowed momentum. At $t\le0.35$, the extracted line rises from $2.42(5)\,J$ at X and $2.43(2)\,J$ at $(4\pi/5,\pi/5)$ to $2.56(1)\,J$ at $(3\pi/5,2\pi/5)$, giving a dip of $0.13(6)\,J$. At the same window, the $8\times8$ difference between X and $(\pi/2,\pi/2)$ is $0.17(1)\,J$.
```

**22.** FIND
```latex
It is nearly absent on $4\times4$, where $\omega(\pi/2,\pi/2)-\omega(\pi,0)=0.003\,J$, and is $0.17(1)\,J$ on $8\times8$.
```
REPLACE
```latex
It is nearly absent on $4\times4$, where $\omega(\pi/2,\pi/2)-\omega(\pi,0)=0.003\,J$, and is $0.17(1)\,J$ on $8\times8$ ($t\le0.35$).
```


## A5: methods table row

**23.** FIND
```latex
$J_1$--$J_2$ 0.5, 6$\times$6 & 10 & 0.008 & 0.015 & $+0.27$ & 0.90 \\
```
REPLACE
```latex
$J_1$--$J_2$ 0.5, 6$\times$6$^{*}$ & 10 & 0.006 & 0.018 & $+0.27$ & 0.80 \\
```

**24.** FIND
```latex
\caption{Method sensitivity at $t\le0.30$ (in $J$). Pencil, rank 3: median $|\Delta\omega|$ to the PSD-Prony rank-2 line; rank 1:
```
REPLACE
```latex
\caption{Method sensitivity at $t\le0.30$ (in $J$; $^{*}$at the production window $t\le0.35$). Pencil, rank 3: median $|\Delta\omega|$ to the PSD-Prony rank-2 line; rank 1:
```

**25.** FIND
```latex
Rank 3 changes the rank-2 line by a median of 0.001--0.015\,$J$ (\cref{tab:app-methods}): the data do not support a third line at these windows, so we use rank 2.
```
REPLACE
```latex
Rank 3 changes the rank-2 line by a median of 0.001--0.018\,$J$ (\cref{tab:app-methods}): the data do not support a third line at these windows, so we use rank 2.
```


## A6: Ferrari-Becca 2020 gap back in table and text

**26.** FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$ & NQS, $S=1$ gap \cite{ChenHeyl2024} \\
```
REPLACE
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
```

**27.** FIND
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(5)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```
REPLACE
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(5)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```


## B2: cut the 16-site bilayer table (numbers stay in the paragraph)

**28.** DELETE
```latex
\begin{table}[t]
\centering\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lccccc@{}}
\toprule
$\mathbf k$ & $S(\mathbf k)$ & exact & $10^{-6}+w_8$ & $10^{-6}+w_{10}$ & PP-NQS ($w_{10}$) \\
\midrule
$(0,0,\pi)$ & 0.28 & 2.773 & 2.403 & 2.711 & 2.744(58) \\
X, $k_z=0$ & 0.55 & 3.230 & 3.229 & 3.225 & 3.246(40) \\
X, $k_z=\pi$ & 0.81 & 3.218 & 3.199 & 3.206 & 3.191(15) \\
M, $k_z=0$ & 1.40 & 2.598 & 2.601 & 2.585 & 2.573(10) \\
M, $k_z=\pi$ & 6.18 & 0.700 & 0.449 & 0.618 & 0.599(39) \\
$(\pi/2,\pi/2,0)$ & 0.55 & 3.238 & 3.237 & 3.234 & 3.231(43) \\
$(\pi/2,\pi/2,\pi)$ & 0.81 & 3.237 & 3.213 & 3.221 & 3.227(11) \\
\bottomrule
\end{tabular}
\caption{Heisenberg bilayer on 16 sites, $J_\perp=J$: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.30$. ``exact'': exact evolution of the exact ground state; $10^{-6}+w_8$ and $10^{-6}+w_{10}$: the truncated operator contracted with the exact ground state; PP-NQS: the $10^{-6}+w_{10}$ operator contracted with the projected RBM state (fidelity $0.99999$; $8\,000$ samples per time step and channel; bootstrap errors).}
\label{tab:app-bilayer16}
\end{table}
```


## B3: keep tab:app-conv (the 6x6 rows carry the zero-variance fit, the 4x4 rows the exact test); shorten the paragraph

**29.** FIND
```latex
For $\alpha\ge4$ the contracted $C(\mathbf r,t)$ agrees with it within the statistical error (median $|\Delta C|/\sigma=1.0$ and 0.65),
and the strong lines follow: M within 0.01--0.03\,$J$, X and $(\pi/2,\pi)$ within one to two standard deviations. The $\alpha=2$ state
($+2.6\,\%$, heavy-tailed variance) is the only one that fails: its signal is off by up to 0.09, and near $\Gamma$, where the
weight is small, its rank-2 fit returns soft modes that the exact signal does not have. On 6$\times$6 the line at M moves
systematically with the state, from 0.327(3)\,$J$ at $\alpha=2$ to 0.284(2)\,$J$ at $\alpha=16$, while the energy changes by only
0.07\,\%: the line is more sensitive to the state than the energy is, and the variance, which falls by a factor of five over the
same sequence, tracks it better. The other 6$\times$6 lines agree with $\alpha=16$ within their statistical errors (0.1--0.5\,$J$
at this sample count). Weight at $\omega<0$ is at most 7\,\% at $\alpha\ge4$ on 4$\times$4 (none at $\alpha=8$, up to 30\,\% at
$\alpha=2$) and at most 6\,\% for $\alpha=8$, 16 on 6$\times$6; the 6$\times$6 $\alpha=4$ state has up to 17\,\% at the
weak momenta next to $\Gamma$, where the signal is smallest relative to the noise.
```
REPLACE
```latex
Every state with $\alpha\ge4$ reproduces the exact $C(\mathbf r,t)$ within the statistical error (median $|\Delta C|/\sigma=1.0$ and 0.65), with M within 0.01--0.03\,$J$ and X and $(\pi/2,\pi)$ within two standard deviations; only the $\alpha=2$ state ($+2.6\,\%$, heavy-tailed variance) fails.
On 6$\times$6 the line at M moves from 0.327(3)\,$J$ at $\alpha=2$ to 0.284(2)\,$J$ at $\alpha=16$ while the energy changes by only 0.07\,\%: the line is more sensitive to the state than the energy is, and the variance, which falls by a factor of five, tracks it better.
Weight at $\omega<0$ is at most 7\,\% for $\alpha\ge4$.
```


## B4: footnote d

**30.** FIND
```latex
$^{d}$Not a direct benchmark at $J_2/J_1=0.5$, as no large-lattice spectrum has been published at this coupling; values in parentheses show $22\times22$ VMC results at the neighboring couplings $J_2/J_1=0.45$ (N\'eel) and $0.55$ (gapless spin liquid), straddling the transition at $J_2/J_1\approx0.48$ \cite{FerrariBecca2018}, for reference only.
```
REPLACE
```latex
$^{d}$No large-lattice spectrum has been published at $J_2/J_1=0.5$. The values in parentheses are $22\times22$ VMC at $J_2/J_1=0.45$ (N\'eel) and $0.55$ (gapless spin liquid), which straddle the transition near $0.48$ \cite{FerrariBecca2018}, and are given for context only.
```


## B5

**31.** FIND
```latex
All momenta but two lie within $0.24\,J$ of the larger-lattice QMC line. At $(\pi/5,0,0)$, next to $\Gamma$ in the $k_z=0$ channel, $S(\mathbf k)$ is small and the line changes with the set of pooled samples, so this momentum is sampling-limited. At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution; the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```
REPLACE
```latex
Except at two momenta, the lines lie within $0.24\,J$ of QMC on the larger lattice. At $(\pi/5,0,0)$, next to $\Gamma$ in the $k_z=0$ channel, $S(\mathbf k)$ is small and the line changes with the set of pooled samples, so this momentum is sampling-limited. At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution; the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```

**32.** FIND
```latex
Between $\Gamma$ and $X'$, $(0,\pi/2)$ is window-limited and $(0,\pi/4)$ is not resolved; at $M$ the weight lies in a near-zero pole. Next to \(\Gamma\), where the weight is small, the \((\pi/4,\pi/4)\) PP-NQS line lies \(0.19(10)\,J\) below the corresponding \(22\times22\) VMC value (\cref{fig:bands-frustrated}b); the difference in lattice size may contribute to this offset. 
```
REPLACE
```latex
Three momenta are not fitted as lines: $(0,\pi/2)$ is window-limited, $(0,\pi/4)$ is not resolved, and at $M$ the weight lies in a pole near zero frequency. Next to \(\Gamma\), where the weight is small, the \((\pi/4,\pi/4)\) PP-NQS line lies \(0.19(10)\,J\) below the corresponding \(22\times22\) VMC value (\cref{fig:bands-frustrated}b); the difference in lattice size may contribute to this offset. 
```


## C1: real-time paragraphs on the new pool (then moved to Validation, P3)

**33.** FIND
```latex
We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.30$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.05\,C(\mathbf k,0)$ at the seven momenta with $S(\mathbf k)>0.35$, and by $0.09$ and $0.14\,C(\mathbf k,0)$ at the two weakest momenta, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.06\,J_1$ at the strong momenta.
```
REPLACE
```latex
We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.35$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.055\,C(\mathbf k,0)$ at all nine momenta, including the two weakest, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.05\,J_1$ at the strong momenta.
```

**34.** FIND
```latex
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within about one standard error at every momentum.
The remaining differences from the exact lowest lines, $0.1$--$0.5\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.30$ to separate them.
```
REPLACE
```latex
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
The remaining differences from the exact lowest lines, $0.1$--$0.3\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.35$ to separate them.
```

**35.** FIND
```latex
(g,\,h)~$J_1$--$J_2$ model at $J_2/J_1=0.5$ on $6\times6$ ($t\le0.30$) and $10\times10$ ($t\le0.40$).}
```
REPLACE
```latex
(g,\,h)~$J_1$--$J_2$ model at $J_2/J_1=0.5$ on $6\times6$ ($t\le0.35$) and $10\times10$ ($t\le0.40$).
Dashed lines: $|C(\mathbf k,t)/C(\mathbf k,0)|=1$, which an exact correlator cannot exceed; in (c,\,d) a few bilayer points at $t=0.30$--$0.35$, beyond the norm rule, lie outside.}
```


## C2: name the reference

**36.** FIND
```latex
The largest deviation is $0.15(28)\,J$, at $(\pi/2,0)$ for the $4\times4$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, where $S(\mathbf k)=0.26$.
```
REPLACE
```latex
The largest deviation from the exact signal fitted the same way is $0.15(28)\,J$, at $(\pi/2,0)$ for the $4\times4$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, where $S(\mathbf k)=0.26$.
```

**37.** FIND
```latex
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Rows: $J_2=0.2$, (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; $J_2=0.3$, (d) 4$\times$4, (e) 6$\times$6, (f) 8$\times$8; $J_2=0.5$, (g) 4$\times$4, (h) 6$\times$6, (i) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 8$\times$8 at $J_2=0.3$ and for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 53\,650 $xx$ and 83\,200 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c), at the same coupling in (e, f), and at $J_2=0.45$ and 0.55 in (i) \cite{FerrariBecca2018}; star and square in (i): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, drawn slightly apart for visibility.}
```
REPLACE
```latex
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Rows: $J_2=0.2$, (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; $J_2=0.3$, (d) 4$\times$4, (e) 6$\times$6, (f) 8$\times$8; $J_2=0.5$, (g) 4$\times$4, (h) 6$\times$6, (i) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 8$\times$8 at $J_2=0.3$ and for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 53\,650 $xx$ and 83\,200 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}; lowest level with $\ge20\,\%$ of the weight, which at weak momenta the window cannot separate from the next level, \cref{fig:accuracy}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c), at the same coupling in (e, f), and at $J_2=0.45$ and 0.55 in (i) \cite{FerrariBecca2018}; star and square in (i): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, drawn slightly apart for visibility.}
```


## C3: truncation test, same window

**38.** FIND
```latex
On 6$\times$6 at $J_2/J_1=0.5$, $w=8$ shifts the line at $(\pi,\pi)$ to 0.28\,$J$, whereas $w=10$ gives 0.50\,$J$, in agreement with the exact value of 0.50\,$J$.
```
REPLACE
```latex
On 6$\times$6 at $J_2/J_1=0.5$, at $t\le0.35$, $w=8$ lowers the line at $(\pi,\pi)$ to 0.37(5)\,$J$, whereas $w=10$ gives 0.48(1)\,$J$, in agreement with the exact value.
```

**39.** FIND
```latex
A separate truncation test on \(6\times6\) at this coupling shifts the \(M\)-point line from \(0.50\,J\) with \(w=10\), in agreement with the exact value, to \(0.28\,J\) with \(w=8\); truncation may therefore also contribute to the downward drift of the \(10\times10\) pole.
```
REPLACE
```latex
A separate truncation test on \(6\times6\) at this coupling shifts the \(M\)-point line from \(0.48(1)\,J\) with \(w=10\), in agreement with the exact value, to \(0.37(5)\,J\) with \(w=8\) (\(t\le0.35\)); truncation may therefore also contribute to the downward drift of the \(10\times10\) pole.
```


## C4: 6x6 in the window lists

**40.** FIND
```latex
Each momentum is fit using rank-2 PSD-Prony over \(t\le0.30\), the longest common window at which every operator retains at least \(98\,\%\) of its norm (\cref{tab:norm}). We use \(t\le0.35\) for the \(10\times10\) square-lattice Heisenberg model and \(t\le0.5\) for the TFIM. The exceptions below the norm threshold are \(t\le0.40\) for \(10\times10\) at \(J_2/J_1=0.5\) and \(8\times8\) at \(J_2/J_1=0.3\), which retain \(96.5\,\%\) and \(96.4\,\%\), and \(t\le0.35\) for the \(2\times10\times10\) bilayer, which retains about \(96\,\%\).
```
REPLACE
```latex
Each momentum is fit using rank-2 PSD-Prony over \(t\le0.30\), the longest common window at which every operator retains at least \(98\,\%\) of its norm (\cref{tab:norm}). We use \(t\le0.35\) for the \(10\times10\) square-lattice Heisenberg model and \(t\le0.5\) for the TFIM. The exceptions below the norm threshold are \(t\le0.40\) for \(10\times10\) at \(J_2/J_1=0.5\) and \(8\times8\) at \(J_2/J_1=0.3\), which retain \(96.5\,\%\) and \(96.4\,\%\), and \(t\le0.35\) for the \(2\times10\times10\) bilayer, which retains about \(96\,\%\). The \(6\times6\) lattice at \(J_2/J_1=0.5\) is fitted on \(t\le0.35\) (retained norm \NORMSIX).
```

**41.** FIND
```latex
\item We use \(t_{\max}=0.30\), the longest common window at which every operator retains \(\sum_P |c_P(t)|^2\ge0.98\), unless stated otherwise. The longer windows and the two below-threshold exceptions are listed in \cref{sec:res-protocol}.
```
REPLACE
```latex
\item We use \(t_{\max}=0.30\), the longest common window at which every operator retains \(\sum_P |c_P(t)|^2\ge0.98\), unless stated otherwise. The longer windows and the below-threshold exceptions are listed in \cref{sec:res-protocol}.
```

**42.** FIND
```latex
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$).
```
REPLACE
```latex
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$). The $6\times6$ operator at $J_2/J_1=0.5$, fitted to $t\le0.35$, retains 0.9959 at $t=0.30$ and \NORMSIX{} at $t=0.35$.
```

**43.** FIND
```latex
We therefore use $t\le0.30$ as the longest common production window. Longer records are used only as sensitivity tests unless their retained norm has been verified. The exceptions are $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$ ($t\le0.40$, norm $96.5$ and $96.4\,\%$), and the $2\times10\times10$ bilayer ($t\le0.35$, norm about $96\,\%$).
```
REPLACE
```latex
We therefore use $t\le0.30$ as the longest common production window. Longer records are used only as sensitivity tests unless their retained norm has been verified. The exceptions are $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$ ($t\le0.40$, norm $96.5$ and $96.4\,\%$), and the $2\times10\times10$ bilayer ($t\le0.35$, norm about $96\,\%$). The $6\times6$ lattice at $J_2/J_1=0.5$ uses $t\le0.35$ (norm \NORMSIX).
```


## C5: fullbz panel letters

**44.** FIND
```latex
Over the full zone (\cref{fig:fullbz-all}h) the line rises isotropically from the $\Gamma$ gap, the cone of the critical point, to 9.8\,$J$ at M, and $S^{zz}(\mathbf k)$ is concentrated at $\Gamma$.
```
REPLACE
```latex
Over the full zone (\cref{fig:fullbz-all}a) the line rises isotropically from the $\Gamma$ gap, the cone of the critical point, to 9.8\,$J$ at M, and $S^{zz}(\mathbf k)$ is concentrated at $\Gamma$.
```

**45.** FIND
```latex
\Cref{fig:fullbz-all}a shows the 10$\times$10 line on every momentum of the zone: the tower-of-states minimum at M, a flat
```
REPLACE
```latex
\Cref{fig:fullbz-all}b shows the 10$\times$10 line on every momentum of the zone: the tower-of-states minimum at M, a flat
```

**46.** FIND
```latex
Over the full zone (\cref{fig:fullbz-all}b, c) the $k_z=\pi$ channel is gapless only at M and the $k_z=0$ channel only at
```
REPLACE
```latex
Over the full zone (\cref{fig:fullbz-all}c, d) the $k_z=\pi$ channel is gapless only at M and the $k_z=0$ channel only at
```


## P1: MPS remarks from the NQS theory into "alternative contractions"

**47.** DELETE
```latex
The ability of the RBM wavefunction to preserve translational symmetry is a particularly valuable feature compared to the more commonly used matrix-product state (MPS) ansatz.
On a two-dimensional torus, a one-dimensional MPS path makes one of the lattice translations a non-local permutation of the tensors.
Two-dimensional translation symmetry is therefore not naturally enforced at the tensor level, and a finite bond-dimension DMRG state generally preserves it only approximately unless an additional symmetry projection is performed; correlators from such a state then depend on the source site and must be averaged over sources.
The bond dimension also grows rapidly with the width of the lattice; the $8\times8$ DMRG reference state of Ref.~\cite{CAMPSPP}, for example, needed $D=2000$ (\cref{app:mps}).
```

**48.** FIND
```latex
The symmetry-projected RBM used here is complementary: each hidden unit is connected to every site through a lattice-spanning filter, allowing the ansatz to support volume-law entanglement~\cite{DengLiDasSarma2017}.
```
REPLACE
```latex
In the symmetry-projected RBM used here, each hidden unit is connected to every site through a lattice-spanning filter, allowing the ansatz to support volume-law entanglement~\cite{DengLiDasSarma2017}.
```

**49.** DELETE
```latex
A sampled MPS instead requires a contraction along its one-dimensional path for every distinct ratio.
```

**50.** DELETE
```latex
In the $8\times8$, $D=2000$ benchmark, timings on a random subset of the flip groups and extrapolation to all of them give an MPS cost per sample approximately $1.9$--$2.6\times10^4$ times that of the NQS (\cref{sec:mps-sampled}).
```

**51.** INSERT on new lines directly above the line
```latex
In this work, the stored $W(t)$ is contracted with NQS and MPS states. 
```
the text
```latex
The ability of the RBM wavefunction to preserve translational symmetry is a particularly valuable feature compared to the more commonly used matrix-product state (MPS) ansatz.
On a two-dimensional torus, a one-dimensional MPS path makes one of the lattice translations a non-local permutation of the tensors.
Two-dimensional translation symmetry is therefore not naturally enforced at the tensor level, and a finite bond-dimension DMRG state generally preserves it only approximately unless an additional symmetry projection is performed; correlators from such a state then depend on the source site and must be averaged over sources.
The bond dimension also grows rapidly with the width of the lattice; the $8\times8$ DMRG reference state of Ref.~\cite{CAMPSPP}, for example, needed $D=2000$ (\cref{app:mps}).
In the $8\times8$, $D=2000$ benchmark, timings on a random subset of the flip groups and extrapolation to all of them give an MPS cost per sample approximately $1.9$--$2.6\times10^4$ times that of the NQS (\cref{sec:mps-sampled}).
```


## P3: 6x6 exact-signal comparison -> end of Validation

**52.** FIND
```latex
The lines in the following sections come from a fit to this signal, and their resolution is set by the length of the time window.
We therefore also test the signal itself.
```
REPLACE
```latex
The lines in the following sections come from a fit to this signal, and their resolution is set by the length of the time window; the signal itself is tested against an exact reference in \cref{sec:res-accuracy}.
```

**53.** DELETE
```latex
On the $6\times6$ lattice at $J_2/J_1=0.5$, the exact spectrum is known from Lanczos diagonalization~\cite{FerrariBecca2018}.
We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.35$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.055\,C(\mathbf k,0)$ at all nine momenta, including the two weakest, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.05\,J_1$ at the strong momenta.
At the strongest momenta the residual is larger than the sampling error, so the agreement is at the level of a few percent rather than within the statistical error everywhere.
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
The remaining differences from the exact lowest lines, $0.1$--$0.3\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.35$ to separate them.
A window scan of the exact signal recovers these lines within $0.03\,J_1$ only for $t\approx1$--$1.5$ with rank 4--5.
```

**54.** INSERT on new lines directly above the line
```latex
\subsection{Real-time correlators}
```
the text
```latex
The real-time signal itself can be tested on the $6\times6$ lattice at $J_2/J_1=0.5$, where the exact spectrum is known from Lanczos diagonalization~\cite{FerrariBecca2018}.
We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.35$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.055\,C(\mathbf k,0)$ at all nine momenta, including the two weakest, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.05\,J_1$ at the strong momenta.
At the strongest momenta the residual is larger than the sampling error, so the agreement is at the level of a few percent rather than within the statistical error everywhere.

Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
The remaining differences from the exact lowest lines, $0.1$--$0.3\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.35$ to separate them.
A window scan of the exact signal recovers these lines within $0.03\,J_1$ only for $t\approx1$--$1.5$ with rank 4--5.
```


## P2 + B1: "Protocol and its tests" -> Extraction diagnostics, no headings

**55.** CUT → keep as **Block B1** (about 34 lines, include the `%=====` line above it if there is one): from the line
```latex
\subsection{Protocol and its tests}
```
through the line
```latex
\end{itemize}
```
i.e. everything up to (not including) the next line
```latex
\section{Comparison with time-dependent NQS and matrix product states}
```

**56.** INSERT on new lines directly above the line
```latex
\subsection{PSD-Prony versus the symmetric matrix pencil}
```
the text
```latex
Fitting decaying poles ($\gamma\ge0$) to the same data moves the line down by 0.4--0.9\,$J$, because within less than one oscillation period (at $t\le0.30$ the zone-boundary line advances by $\omega t\approx2.9$\,rad) a width and a frequency cannot be separated.
On a finite lattice the exact signal contains only undamped lines (\cref{eq:lines}), and on the time-doubled data a damped line can enter only as a decaying--growing pair (\cref{sec:pencil}).
Rank 3 and the symmetric matrix pencil (\cref{sec:pencil}), applied to the same bootstrap replicas, agree with rank 2 where one line carries most of the weight.
Where two lines share the weight, as between M and X in the $J_1$--$J_2$ model, they spread by up to 0.5\,$J$, and the momentum is reported as window-limited.
```

**57.** INSERT on new lines directly below the line
```latex
\label{app:window}
```
the text
```latex
Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.15\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.03\,$J$ of zero for every system, so the two windows do not differ systematically on these lattices.
On the 10$\times$10 square lattice (106\,000 samples) the zone-boundary line is stable from $t\le0.30$ on: X is 2.47(5), 2.42(5) and 2.39(4)\,$J$ at $t\le0.30$, 0.35 and 0.40, after 2.36(24)\,$J$ at $t\le0.25$, and the zone-boundary momenta move by a median of 0.02--0.04\,$J$ between successive windows.
This operator retains 0.9995, 0.9970, 0.9884 and 0.9681 of the norm at $t=0.25$, 0.30, 0.35 and 0.40, so $t\le0.35$ is the longest window inside the norm rule and is used for this lattice.
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$). The $6\times6$ operator at $J_2/J_1=0.5$, fitted to $t\le0.35$, retains 0.9959 at $t=0.30$ and \NORMSIX{} at $t=0.35$.
```


## B1: "What limits the method" without subsubsection headings

**58.** FIND
```latex
\subsubsection{Time window}
The number of strings $|W(t)|$ grows rapidly with time.
```
REPLACE
```latex
\paragraph{\textbf{Time window.}} The number of strings $|W(t)|$ grows rapidly with time.
```

**59.** FIND
```latex
\subsubsection{Truncation bias}
The truncation can mimic a physical feature.
```
REPLACE
```latex
\paragraph{\textbf{Truncation bias.}} The truncation can mimic a physical feature.
```

**60.** FIND
```latex
\subsubsection{Statistics and cost at large $N$}
The relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).
```
REPLACE
```latex
\paragraph{\textbf{Statistics and cost at large $N$.}} The relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).
```


## P9: duplicates in the cost appendix

**61.** DELETE
```latex
\subsection{Exact lattice symmetry}
\label{sec:why-sym}
Because the weight-shared state is exactly translation invariant, we can use a single source site. Within each sample, summing over target sites gives $C(\mathbf k,t)$ at every momentum from the same $W(t)$, with no additional propagation (\cref{sec:kernel}). Point-group projection introduces $|G|$ related terms, but symmetry groups the target sites into orbits, so only one representative per orbit is needed (\cref{sec:orbit}). By contrast, a state without translation symmetry, such as an unsymmetrized MPS, gives source-dependent correlators that must be averaged over source sites (\cref{sec:th-gs}).
```

**62.** FIND
```latex
\subsection{Learned signs at small constant cost}
Why QMC in the $S^z$ basis has a sign problem for every $J_2>0$, even where the ground state keeps the Marshall sign, is explained in \cref{sec:res-frustrated}.
PP-NQS samples only $|\psi|^2$ and evaluates the phases of $\psi$ and of the string coefficients within each local estimator, so the variance bound of \cref{sec:variance} holds in the frustrated regime as well.
Near \(J_2/J_1=0.5\), the Marshall-violating sector carries only \(1\)--\(2\,\%\) of the probability weight but materially affects weak spectral features (\cref{fig:app-marshall}).
```
REPLACE
```latex
\subsection{Cost of the ansatz ingredients}
\label{sec:why-sym}
```


## P6: rename the model appendix

**63.** FIND
```latex
\section{AFM Heisenberg results}
```
REPLACE
```latex
\section{Model-by-model results}
```


## P4: one comparison appendix

**64.** CUT → keep as **Block B2** (about 70 lines, include the `%=====` line above it if there is one): from the line
```latex
\section{Large-lattice comparison with TDVP-NQS}
```
through the line
```latex
\end{itemize}
```
i.e. everything up to (not including) the next line
```latex
\section{PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)}
```

**65.** CUT → keep as **Block B3** (about 85 lines, include the `%=====` line above it if there is one): from the line
```latex
\section{PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)}
```
through the line
```latex
CAMPS-PP \cite{CAMPSPP}), whereas the sampled estimator keeps every string.
```
i.e. everything up to (not including) the next line
```latex
\end{document}
```

**66.** PASTE **Block B2** on new lines directly above the line
```latex
\subsection{MPS ground states and MPS contraction}
```
then, inside the pasted block:
FIND
```latex
\section{Large-lattice comparison with TDVP-NQS}
```
REPLACE
```latex
\subsection{Large-lattice comparison with TDVP-NQS}
```
FIND
```latex
The TDVP procedure and the controlled 4$\times$4 comparison with exact dynamics are given in \cref{sec:compare}.
```
REPLACE
```latex
The TDVP procedure and the controlled 4$\times$4 comparison with exact dynamics are given in \cref{app:tdvp4}.
```

**67.** PASTE **Block B3** on new lines directly above the line
```latex
\section{Error budget and validation}
```
then, inside the pasted block:
FIND
```latex
\section{PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)}
```
REPLACE
```latex
\subsection{PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)}
```


## P5: Validation on 16 sites -> subsection of the error budget

**68.** CUT → keep as **Block B4** (about 39 lines, include the `%=====` line above it if there is one): from the line
```latex
\section{Validation on 16 sites}
```
through the line
```latex
\end{figure}
```
i.e. everything up to (not including) the next line
```latex
\section{Transverse-field Ising model at the critical point}
```

**69.** PASTE **Block B4** on new lines directly above the line
```latex
\section{Cost analysis and limitations}
```
then, inside the pasted block:
FIND
```latex
\section{Validation on 16 sites}
```
REPLACE
```latex
\subsection{Validation on 16 sites}
```


## P7: training appendix next to the VMC appendix

**70.** CUT → keep as **Block B5** (about 160 lines, include the `%=====` line above it if there is one): from the line
```latex
\section{NQS ground states: training and convergence}
```
through the line
```latex
\end{table*}
```
i.e. everything up to (not including) the next line
```latex
\end{document}
```

**71.** PASTE **Block B5** on new lines directly above the line
```latex
\section{Pauli propagation: derivations and truncation}
```


## STYLE: long lists -> run-in paragraphs, short parallel ones stay lists; all heads end in a colon; subsubsection titles

**72.** FIND
```latex
\subsubsection{Exact translation symmetry} Following Carleo and Troyer in Ref.~\cite{CarleoTroyer2017}, the hidden units ($\alpha N$) are labeled by a filter $\ell$ and a lattice translation $T$. All hidden units of one filter carry translated copies of the same couplings, $\mathcal W_{(\ell,T),q}=f_\ell(T^{-1}q)$, and the biases are set to zero.
```
REPLACE
```latex
\paragraph{\textbf{Exact translation symmetry:}} Following Carleo and Troyer in Ref.~\cite{CarleoTroyer2017}, the hidden units ($\alpha N$) are labeled by a filter $\ell$ and a lattice translation $T$. All hidden units of one filter carry translated copies of the same couplings, $\mathcal W_{(\ell,T),q}=f_\ell(T^{-1}q)$, and the biases are set to zero.
```

**73.** FIND
```latex
\subsubsection{Point-group projection}
Translation-tied filters place the RBM in the zero-momentum sector but do not determine its transformation under rotations and reflections.
```
REPLACE
```latex
\paragraph{\textbf{Point-group projection:}}
Translation-tied filters place the RBM in the zero-momentum sector but do not determine its transformation under rotations and reflections.
```

**74.** FIND
```latex
\subsubsection{Amplitude ratios only} Every stochastic quantity required from the state can be expressed through local estimators involving configurations related by spin flips.
```
REPLACE
```latex
\paragraph{\textbf{Amplitude ratios only:}} Every stochastic quantity required from the state can be expressed through local estimators involving configurations related by spin flips.
```

**75.** FIND
```latex
\subsubsection{State evolution vs Operator evolution}
```
REPLACE
```latex
\paragraph{\textbf{State evolution vs operator evolution:}}
```

**76.** FIND
```latex
\subsubsection{Neural-network vs alternative contractions.}
```
REPLACE
```latex
\paragraph{\textbf{Neural-network vs alternative contractions:}}
```

**77.** FIND
```latex
\subsubsection{Transverse-field Ising model.}
```
REPLACE
```latex
\subsubsection{Transverse-field Ising model}
```

**78.** FIND
```latex
\subsubsection{Square-lattice Heisenberg model.}
```
REPLACE
```latex
\subsubsection{Square-lattice Heisenberg model}
```

**79.** FIND
```latex
\subsubsection{Heisenberg bilayer.}
```
REPLACE
```latex
\subsubsection{Heisenberg bilayer}
```

**80.** FIND
```latex
\subsubsection{Ratios without transcendental functions}
```
REPLACE
```latex
\paragraph{\textbf{Ratios without transcendental functions:}}
```

**81.** FIND
```latex
\begin{itemize}
    \item \emph{Initialization:}
```
REPLACE
```latex
\paragraph{\textbf{Initialization:}}
```

**82.** FIND
```latex
\item \emph{Fast updates:}
```
REPLACE
```latex
\paragraph{\textbf{Fast updates:}}
```

**83.** FIND
```latex
\item \emph{Sign structure:}
```
REPLACE
```latex
\paragraph{\textbf{Sign structure:}}
```

**84.** FIND
```latex
\item \emph{Configurations near $\det\mathcal F=0$:}
```
REPLACE
```latex
\paragraph{\textbf{Configurations near $\det\mathcal F=0$:}}
```

**85.** FIND
```latex
\end{itemize}
%\subsection{Exact dimer state}
```
REPLACE
```latex
%\subsection{Exact dimer state}
```

**86.** FIND
```latex
\begin{itemize}
    \item \emph{Detailed balance:}
```
REPLACE
```latex
\paragraph{\textbf{Detailed balance:}}
```

**87.** FIND
```latex
\item \emph{Detection of unequilibrated chains:}
```
REPLACE
```latex
\paragraph{\textbf{Detection of unequilibrated chains:}}
```

**88.** FIND
```latex
\end{itemize}
\subsection{Local estimators}
```
REPLACE
```latex
\subsection{Local estimators}
```

**89.** FIND
```latex
    \item \emph{Local energy:}
```
REPLACE
```latex
\item \emph{Local energy:}
```

**90.** FIND
```latex
    \item \emph{Heavy-tailed local energies:}
```
REPLACE
```latex
\item \emph{Heavy-tailed local energies:}
```

**91.** INSERT on new lines directly above the line
```latex
%\subsubsection{Projection on frustrated lattices}
```
the text
```latex
\end{itemize}
```

**92.** FIND
```latex
\end{itemize}
\subsection{Acceptance of a state}
```
REPLACE
```latex
\subsection{Acceptance of a state}
```

**93.** FIND
```latex
\begin{itemize}
    \item \emph{Pair product in the contraction}
```
REPLACE
```latex
\paragraph{\textbf{Pair product in the contraction:}}
```

**94.** FIND
```latex
\end{itemize}
\subsection{Statistics}
```
REPLACE
```latex
\subsection{Statistics}
```

**95.** FIND
```latex
\paragraph{Rank dependence:}
```
REPLACE
```latex
\paragraph{\textbf{Rank dependence:}}
```

**96.** FIND
```latex
\paragraph{Square-lattice reference:}
```
REPLACE
```latex
\paragraph{\textbf{Square-lattice reference:}}
```

**97.** FIND
```latex
\paragraph{Extraction protocol:}
```
REPLACE
```latex
\paragraph{\textbf{Extraction protocol:}}
```

**98.** FIND
```latex
\paragraph{Time-step convergence.}
```
REPLACE
```latex
\begin{itemize}
\item \emph{Time-step convergence:}
```

**99.** FIND
```latex
\paragraph{Correlation functions and fidelity:}
```
REPLACE
```latex
\item \emph{Correlation functions and fidelity:}
```

**100.** FIND
```latex
\paragraph{Extracted lines:}
```
REPLACE
```latex
\item \emph{Extracted lines:}
```

**101.** INSERT on new lines directly above the line
```latex
\subsection{Large-lattice comparison with TDVP-NQS}
```
the text
```latex
\end{itemize}
```

**102.** FIND
```latex
\begin{itemize}
    \item \emph{Setup:}
```
REPLACE
```latex
\paragraph{\textbf{Setup:}}
```

**103.** FIND
```latex
\item \emph{Time-step stability:}
```
REPLACE
```latex
\paragraph{\textbf{Time-step stability:}}
```

**104.** FIND
```latex
\item \emph{Equal-time correlations:}
```
REPLACE
```latex
\paragraph{\textbf{Equal-time correlations:}}
```

**105.** FIND
```latex
\item \emph{Extracted lines:}
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b--d). The PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
```
REPLACE
```latex
\paragraph{\textbf{Extracted lines:}}
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b--d). The PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
```

**106.** FIND
```latex
\item \emph{Fidelity of the evolving state:}
```
REPLACE
```latex
\paragraph{\textbf{Fidelity of the evolving state:}}
```

**107.** FIND
```latex
\item \emph{Computational cost:}
```
REPLACE
```latex
\paragraph{\textbf{Computational cost:}}
```

**108.** FIND
```latex
\end{itemize}
\subsection{MPS ground states and MPS contraction}
```
REPLACE
```latex
\subsection{MPS ground states and MPS contraction}
```

**109.** FIND
```latex
\subsubsection{Ground-state preparation}
```
REPLACE
```latex
\label{sec:mps-sampled}
\paragraph{\textbf{Ground-state preparation:}}
```

**110.** FIND
```latex
Configurations are drawn from these states by perfect sampling (\cref{sec:mps-sampled}).
```
REPLACE
```latex
Configurations are drawn from these states by perfect sampling (described below).
```

**111.** FIND
```latex
\subsubsection{Contraction through a matrix-product operator}
```
REPLACE
```latex
\paragraph{\textbf{Contraction through a matrix-product operator:}}
```

**112.** FIND
```latex
\subsubsection{Contraction with sampled MPS configurations}
\label{sec:mps-sampled}
```
REPLACE
```latex
\paragraph{\textbf{Contraction with sampled MPS configurations:}}
```

**113.** FIND
```latex
\begin{itemize}
\item \emph{Cost per sample.} On 4$\times$4, where $D=256$ is exact, the MPS route already costs more per sample than the NQS route:
```
REPLACE
```latex
\paragraph{\textbf{Cost per sample:}} On 4$\times$4, where $D=256$ is exact, the MPS route already costs more per sample than the NQS route:
```

**114.** FIND
```latex
\item \emph{Number of samples.} Perfect sampling gives independent configurations, a Markov chain does not: for the same error the NQS
```
REPLACE
```latex
\paragraph{\textbf{Number of samples:}} Perfect sampling gives independent configurations, a Markov chain does not: for the same error the NQS
```

**115.** FIND
```latex
\item \emph{Accuracy on 4$\times$4.} On the same $W(t)$ of the 4$\times$4 square lattice, PP-MPS with 2000 independent samples per
```
REPLACE
```latex
\paragraph{\textbf{Accuracy on 4$\times$4:}} On the same $W(t)$ of the 4$\times$4 square lattice, PP-MPS with 2000 independent samples per
```

**116.** FIND
```latex
\item \emph{Ground state on the torus.} The lattices are periodic in both directions. An MPS orders the sites along a line, so the
```
REPLACE
```latex
\paragraph{\textbf{Ground state on the torus:}} The lattices are periodic in both directions. An MPS orders the sites along a line, so the
```

**117.** FIND
```latex
\end{itemize}
Compressing the Pauli sum into an MPO instead requires clipping the operator before contraction ($\varepsilon_{\rm clip}=10^{-3}$ in
```
REPLACE
```latex
Compressing the Pauli sum into an MPO instead requires clipping the operator before contraction ($\varepsilon_{\rm clip}=10^{-3}$ in
```

**118.** FIND
```latex
\paragraph{\textbf{Time window.}} The number of strings $|W(t)|$ grows rapidly with time.
```
REPLACE
```latex
\begin{itemize}
\item \emph{Time window:} The number of strings $|W(t)|$ grows rapidly with time.
```

**119.** FIND
```latex
\paragraph{\textbf{Truncation bias.}} The truncation can mimic a physical feature.
```
REPLACE
```latex
\item \emph{Truncation bias:} The truncation can mimic a physical feature.
```

**120.** FIND
```latex
\paragraph{\textbf{Statistics and cost at large $N$.}} The relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).
```
REPLACE
```latex
\item \emph{Statistics and cost at large $N$:} The relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).
\end{itemize}
```

**121.** FIND
```latex
\paragraph{\textbf{4$\times$4 against exact dynamics.}} On 16 sites the trained RBM is $+0.0008\,\%$ above the exact energy, and the PP-NQS correlators (80\,000 samples, $t\le0.5$) agree with the exact dynamics of the exact ground state to a largest deviation of 0.023 (\cref{fig:app-tfim-checks}a). The dominant lines at X and M, 7.13 and 9.92\,$J$, are within 0.6\,\% of the exact signal (7.09, 9.89\,$J$); the $\Gamma$ line from rank 1 on $t\le0.5$ is 1.137\,$J$ against the exact gap 1.097\,$J$, 3.6\,\% high, because at $t\le0.5\approx1/(2\Delta)$ rank 1 still contains the small weight above the gap.
```
REPLACE
```latex
\begin{itemize}
\item \emph{4$\times$4 against exact dynamics:} On 16 sites the trained RBM is $+0.0008\,\%$ above the exact energy, and the PP-NQS correlators (80\,000 samples, $t\le0.5$) agree with the exact dynamics of the exact ground state to a largest deviation of 0.023 (\cref{fig:app-tfim-checks}a). The dominant lines at X and M, 7.13 and 9.92\,$J$, are within 0.6\,\% of the exact signal (7.09, 9.89\,$J$); the $\Gamma$ line from rank 1 on $t\le0.5$ is 1.137\,$J$ against the exact gap 1.097\,$J$, 3.6\,\% high, because at $t\le0.5\approx1/(2\Delta)$ rank 1 still contains the small weight above the gap.
```

**122.** FIND
```latex
\paragraph{\textbf{$\Gamma$ gap and the fit window.}}
```
REPLACE
```latex
\item \emph{$\Gamma$ gap and the fit window:}
```

**123.** FIND
```latex
\paragraph{\textbf{Weight cap, TFIM.}}\label{app:tfim-trunc} The weight cap is converged by contracting the same samples with $W(t)$ at two caps.
```
REPLACE
```latex
\item \emph{Weight cap, TFIM:}\label{app:tfim-trunc} The weight cap is converged by contracting the same samples with $W(t)$ at two caps.
```

**124.** FIND
```latex
\paragraph{\textbf{Training.}} The TFIM states (RBM, $\alpha=4$, translation symmetry, no spin penalty, so no $\langle S^2\rangle$) converge in 200--400 iterations at every size; from $L=8$ on the energy ends below the CNN and the variance several times lower.
```
REPLACE
```latex
\item \emph{Training:} The TFIM states (RBM, $\alpha=4$, translation symmetry, no spin penalty, so no $\langle S^2\rangle$) converge in 200--400 iterations at every size; from $L=8$ on the energy ends below the CNN and the variance several times lower.
```

**125.** INSERT on new lines directly above the line
```latex
\section{Model-by-model results}
```
the text
```latex
\end{itemize}
```

**126.** FIND
```latex
\paragraph{\textbf{Ground state.}} 6$\times$6: $+0.12\,\%$ vs the exact energy \cite{SchulzZimanPoilblanc1996}, $\langle S^2\rangle=0.024$; 8$\times$8:
```
REPLACE
```latex
\paragraph{\textbf{Ground state:}} 6$\times$6: $+0.12\,\%$ vs the exact energy \cite{SchulzZimanPoilblanc1996}, $\langle S^2\rangle=0.024$; 8$\times$8:
```

**127.** FIND
```latex
\paragraph{\textbf{Magnon band.}} At 8$\times$8 ($t\le0.25$ / 0.30) the zone-boundary lines are $\omega(\pi,0)=2.39(4)$ / 2.41(2)\,$J$ and
```
REPLACE
```latex
\paragraph{\textbf{Magnon band:}} At 8$\times$8 ($t\le0.25$ / 0.30) the zone-boundary lines are $\omega(\pi,0)=2.39(4)$ / 2.41(2)\,$J$ and
```

**128.** FIND
```latex
\paragraph{\textbf{Equal-time correlations.}}
```
REPLACE
```latex
\paragraph{\textbf{Equal-time correlations:}}
```

**129.** FIND
```latex
\paragraph{\textbf{Offset from the QMC magnon energy.}}
```
REPLACE
```latex
\paragraph{\textbf{Offset from the QMC magnon energy:}}
```

**130.** FIND
```latex
\paragraph{\textbf{Time signals.}} In the 8$\times$8 data behind \cref{tab:app-square}, the signals at X, $(\pi/2,\pi/2)$ and $(\pi,3\pi/4)$ are smooth over the whole window $t\le0.30$ and determine the rank-2 lines to 0.01--0.02\,$J$.
```
REPLACE
```latex
\paragraph{\textbf{Time signals:}} In the 8$\times$8 data behind \cref{tab:app-square}, the signals at X, $(\pi/2,\pi/2)$ and $(\pi,3\pi/4)$ are smooth over the whole window $t\le0.30$ and determine the rank-2 lines to 0.01--0.02\,$J$.
```

**131.** FIND
```latex
\paragraph{\textbf{The $10\times10$ lattice and size dependence.}}
```
REPLACE
```latex
\paragraph{\textbf{The $10\times10$ lattice and size dependence:}}
```

**132.** FIND
```latex
\paragraph{\textbf{Resolved momenta.}}
```
REPLACE
```latex
\paragraph{\textbf{Resolved momenta:}}
```

**133.** FIND
```latex
\paragraph{\textbf{Ground state.}}
```
REPLACE
```latex
\paragraph{\textbf{Ground state:}}
```

**134.** FIND
```latex
\paragraph{\textbf{Acoustic and optical bands.}} On $2\times8\times8$ the production window is $t\le0.30$ (retained norm $98.3\,\%$). The signals also exist to $t=0.35$, where the operator retains about $96\,\%$ of its norm; the $2\times8\times8$ figures (\cref{fig:bilayer-sizes}b, e) show this longer record as a
```
REPLACE
```latex
\paragraph{\textbf{Acoustic and optical bands:}} On $2\times8\times8$ the production window is $t\le0.30$ (retained norm $98.3\,\%$). The signals also exist to $t=0.35$, where the operator retains about $96\,\%$ of its norm; the $2\times8\times8$ figures (\cref{fig:bilayer-sizes}b, e) show this longer record as a
```

**135.** FIND
```latex
\paragraph{\textbf{Truncation test on 16 sites.}} On the 16-site bilayer (two tilted $\sqrt8\times\sqrt8$ layers, $J_\perp=J$) the exact dynamics is available, so the truncation can be tested on its own by contracting the truncated operator with the exact ground state. With the production truncation, $10^{-6}+w_8$, five of the seven lines agree with the exact ones within $0.04\,J$, but the two slowest and weakest lines are shifted: $(0,0,\pi)$ by $0.37\,J$ and the Goldstone-like line at $(\pi,\pi,\pi)$ by $0.25\,J$, although the operator still retains $99.25\,\%$ of its norm at $t=0.30$ (\cref{tab:norm}). Raising the weight cap to 10 (norm $99.86\,\%$) reduces these shifts to $0.06$ and $0.08\,J$ and keeps the other lines within $0.02\,J$; we therefore use $10^{-6}+w_{10}$ for the 16-site bilayer in \cref{fig:accuracy}.
```
REPLACE
```latex
\paragraph{\textbf{Truncation test on 16 sites:}} On the 16-site bilayer (two tilted $\sqrt8\times\sqrt8$ layers, $J_\perp=J$) the exact dynamics is available, so the truncation can be tested on its own by contracting the truncated operator with the exact ground state. With the production truncation, $10^{-6}+w_8$, five of the seven lines agree with the exact ones within $0.04\,J$, but the two slowest and weakest lines are shifted: $(0,0,\pi)$ by $0.37\,J$ and the Goldstone-like line at $(\pi,\pi,\pi)$ by $0.25\,J$, although the operator still retains $99.25\,\%$ of its norm at $t=0.30$ (\cref{tab:norm}). Raising the weight cap to 10 (norm $99.86\,\%$) reduces these shifts to $0.06$ and $0.08\,J$ and keeps the other lines within $0.02\,J$; we therefore use $10^{-6}+w_{10}$ for the 16-site bilayer in \cref{fig:accuracy}.
```

**136.** FIND
```latex
\paragraph{\textbf{Static structure factor.}} \Cref{fig:bilayer} compares the $2\times8\times8$ static structure factor with QMC on the larger $2\times20\times20$ lattice \cite{Lohofer2015}, so part of every difference is the difference in lattice size.
```
REPLACE
```latex
\paragraph{\textbf{Static structure factor:}} \Cref{fig:bilayer} compares the $2\times8\times8$ static structure factor with QMC on the larger $2\times20\times20$ lattice \cite{Lohofer2015}, so part of every difference is the difference in lattice size.
```

**137.** FIND
```latex
%\paragraph{\textbf{$J'/J=0.72$ and $0.80$.}}
```
REPLACE
```latex
%\paragraph{\textbf{$J'/J=0.72$ and $0.80$:}}
```

**138.** FIND
```latex
%\paragraph{\textbf{Signals and the full zone.}}
```
REPLACE
```latex
%\paragraph{\textbf{Signals and the full zone:}}
```

**139.** FIND
```latex
%\paragraph{\textbf{Resolved modes.}}
```
REPLACE
```latex
%\paragraph{\textbf{Resolved modes:}}
```

**140.** FIND
```latex
\paragraph{\textbf{Ground state.}} 6$\times$6 $+0.052\,\%$ vs exact \cite{SchulzZimanPoilblanc1996}, $\langle S^2\rangle=0.011$; 8$\times$8
```
REPLACE
```latex
\paragraph{\textbf{Ground state:}} 6$\times$6 $+0.052\,\%$ vs exact \cite{SchulzZimanPoilblanc1996}, $\langle S^2\rangle=0.011$; 8$\times$8
```

**141.** FIND
```latex
\paragraph{\textbf{Bands.}} 6$\times$6 ($t\le0.25$ / 0.30): M 0.30(1) / 0.31(1)\,$J$ (tower of states), X 1.79(7) / 1.72(6)\,$J$,
```
REPLACE
```latex
\paragraph{\textbf{Bands:}} 6$\times$6 ($t\le0.25$ / 0.30): M 0.30(1) / 0.31(1)\,$J$ (tower of states), X 1.79(7) / 1.72(6)\,$J$,
```

**142.** FIND
```latex
\paragraph{\textbf{What is resolved.}} Five momenta are resolved to 0.06\,$J$ or better (\cref{tab:app-j1j2-02}): $(3\pi/4,\pi/4)$ 1.89(6),
```
REPLACE
```latex
\paragraph{\textbf{What is resolved:}} Five momenta are resolved to 0.06\,$J$ or better (\cref{tab:app-j1j2-02}): $(3\pi/4,\pi/4)$ 1.89(6),
```

**143.** DELETE
```latex
\paragraph{\textbf{Bands and size dependence.}}
```

**144.** FIND
```latex
\paragraph{\textbf{Ground state.}} C$_{4v}$ projection alone fails beyond 4$\times$4 (6$\times$6: training at $+1.1\,\%$, independent check
```
REPLACE
```latex
\paragraph{\textbf{Ground state:}} C$_{4v}$ projection alone fails beyond 4$\times$4 (6$\times$6: training at $+1.1\,\%$, independent check
```

**145.** FIND
```latex
\paragraph{\textbf{6$\times$6 bands against the exact spectrum.}} The exact Lanczos spectrum of the same 36-site lattice \cite{FerrariBecca2018}
```
REPLACE
```latex
\paragraph{\textbf{6$\times$6 bands against the exact spectrum:}} The exact Lanczos spectrum of the same 36-site lattice \cite{FerrariBecca2018}
```

**146.** FIND
```latex
\paragraph{\textbf{What is resolved.}} The six momenta with $S(\mathbf k)\ge0.69$ are resolved (\cref{tab:app-j1j2-05}): the windows $t\le0.30$ and 0.35 agree
```
REPLACE
```latex
\paragraph{\textbf{What is resolved:}} The six momenta with $S(\mathbf k)\ge0.69$ are resolved (\cref{tab:app-j1j2-05}): the windows $t\le0.30$ and 0.35 agree
```


## P10: Validation and accuracy -> overview in the main text, detail in the error-budget appendix

**147.** PASTE **Block B2** on new lines directly above the line
```latex
\subsection{Validation and accuracy}
```
then, inside the pasted block:
FIND
```latex
\section{Large-lattice comparison with TDVP-NQS}
\label{app:tdvp}
The TDVP procedure and the controlled 4$\times$4 comparison with exact dynamics are given in \cref{sec:compare}.
Here both methods are run on the 8$\times$8 square Heisenberg torus from the same ground state and compared with the QMC results published for this lattice.
\begin{itemize}
    \item \emph{Setup:}
Both calculations use the same variational ground state: a $C_{4v}$-projected complex RBM with $\alpha=8$, 512 independent parameters, and the Marshall sign. Its energy is $E/N=-2.68959(26)$, $0.16\,\%$ above the QMC value. After exporting the state to NetKet, the two implementations of $\log\psi$ agree to $10^{-13}$ on the validation configurations. The comparison therefore uses the same initial state and isolates the subsequent treatment of the dynamics.
TDVP represents the locally excited state $Z_c\ket{\psi_0}$ by augmenting the ground-state RBM with an unconstrained RBM of density $\alpha_x=1$, giving 4736 parameters in total. The parameters are evolved with RK4 at $\delta t=0.005$, using 4096 samples per step, a diagonal shift of $10^{-4}$, and either the standard or signal-to-noise-regularized driver described in \cref{sec:compare}. Each driver is run for three independent seeds through $t=0.40$, giving an aggregate sampling budget of $12\,288$ samples per time step. The seed-to-seed variation provides the TDVP uncertainty. Because TDVP measures only the $zz$ channel, we use the same channel for PP-NQS. The external references are QMC results for the $8\times8$ torus: the equal-time correlations of Sandvik~\cite{Sandvik1997} and the zone-boundary magnon energies of Sandvik and Singh~\cite{SandvikSingh2001}.
```
REPLACE
```latex
\subsection{Real-time correlators}
\label{sec:res-realtime}
```
FIND
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_tdvp_vs_literature_qmc_8x8.pdf}
\caption{TDVP-NQS and PP-NQS on the 8$\times$8 square Heisenberg torus against published QMC for the same lattice, $zz$ channel.
Both methods start from the same ground state ($C_{4v}$-projected complex RBM, $\alpha=8$, $+0.16\,\%$ above QMC).
PP-NQS: stored $W(t)$ ($10^{-6}$, $w_{\max}=8$), 190\,000 samples, task-bootstrap errors.
TDVP-NQS: the standard and the signal-to-noise regularized NetKet drivers, RK4 at $\delta t=0.005$, three trajectories of 4096 samples each, seed-bootstrap errors.
(a) Equal-time correlations at $t=0$ against the SSE QMC values for $L=8$ of Sandvik~\cite{Sandvik1997}: nearest-neighbor $\langle ZZ\rangle$, $\langle Z_0Z_{(4,4)}\rangle$ and $S^{zz}(\mathrm M)$; open triangles: single TDVP trajectories.
At $t=0$ the two TDVP drivers are identical.
(b) Lowest line along $\Gamma$--X--M--$\Gamma$ (rank-2 PSD-Prony, $t\le0.30$); stars: QMC magnon energies for $L=8$. (c, d) Lowest line at $(\pi,0)$ and $(\pi/2,\pi/2)$ against the fit window $t_{\max}$; solid line: QMC magnon energy for $L=8$, dotted: its $L\to\infty$ extrapolation (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b); windows beyond $t=0.30$ (shaded) are sensitivity tests only.}
\label{fig:app-tdvp8}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_correlations_main_v4.pdf}
\caption{Real-time correlators ${\rm Re}\,C(\mathbf k,t)/C(\mathbf k,0)$ on the production lattices, at a few momenta per lattice.
Points: PP-NQS in the fit window (shaded), with bootstrap errors over tasks; lines: the rank-2 PSD-Prony model fitted in the window and continued to $t=1$, shown only to display the fitted frequencies.
(a)~TFIM, $30\times30$, $g_c$ ($t\le0.5$).
(b)~Square-lattice Heisenberg model, $10\times10$ ($t\le0.35$).
(c,\,d)~Heisenberg bilayer, $2\times10\times10$, $k_z=0$ and $\pi$ ($t\le0.35$).
(e,\,f)~$J_1$--$J_2$ model on $8\times8$ at $J_2/J_1=0.2$ ($t\le0.30$) and $0.3$ ($t\le0.40$).
(g,\,h)~$J_1$--$J_2$ model at $J_2/J_1=0.5$ on $6\times6$ ($t\le0.35$) and $10\times10$ ($t\le0.40$).
Dashed lines: $|C(\mathbf k,t)/C(\mathbf k,0)|=1$, which an exact correlator cannot exceed; in (c,\,d) a few bilayer points at $t=0.30$--$0.35$, beyond the norm rule, lie outside.}
\label{fig:corr-main}
```
FIND
```latex
\begin{figure*}[t]
\centering
\includegraphics[width=0.85\linewidth]{appendix/fig_tdvp_vs_ppnqs_timing_8x8.pdf}
\caption{Cost of $C^{zz}_j(t)$ on the 8$\times$8 torus, TDVP-NQS against PP-NQS from the same ground state: core-hours to time $t$ at equal numbers of samples per time.
(a) 4096 samples: one TDVP trajectory (band: three seeds) and one PP-NQS task.
(b) 12\,288 samples: three TDVP trajectories and three PP-NQS tasks of 4096 samples.
(c) 190\,000 samples: PP-NQS measured (19 tasks); TDVP estimated from the 4096-sample runs, as 46 independent trajectories (lines) down to one trajectory with 190\,000 samples per step if half of each step, the linear solve, does not grow with the number of samples (band).
TDVP: wall time on 64 cores.
PP-NQS: one propagation of $W(t)$ (64 threads), string grouping per task and contraction per sample, from the production timings.
Shaded: beyond the production window.}
\label{fig:app-tdvp8-cost}
\end{figure*}
\item \emph{Time-step stability:}
Energy conservation provides an internal diagnostic of the TDVP evolution. At $\delta t=0.005$, the energy remains within $\pm0.3\,\%$ of its initial value in all six trajectories. At $\delta t=0.05$, the production Trotter step used by PP-NQS, the standard and regularized TDVP drivers change the energy by $-57\,\%$ and $-74\,\%$, respectively, after the first step, and by $-151\,\%$ and $-79\,\%$ at $t=0.40$. The same instability is observed on $4\times4$ (\cref{fig:tdvp-dt}).
\item \emph{Equal-time correlations:}
At $t=0$, PP-NQS evaluates the fixed state with $190\,000$ samples. Relative to QMC, it gives deviations of $-0.25(44)\,\%$ for the nearest-neighbor correlation, $+0.7(17)\,\%$ for $\langle Z_0Z_{(4,4)}\rangle$, and $+1.0(11)\,\%$ for $S^{zz}(\mathrm M)$ (\cref{fig:app-tdvp8}a). TDVP estimates the same quantities using 4096 samples in each of three trajectories. Individual trajectories deviate by as much as $18\,\%$ for $\langle Z_0Z_{(4,4)}\rangle$ and $11\,\%$ for $S^{zz}(\mathrm M)$. Averaging the three seeds gives deviations of $-3.7(16)\,\%$, $+2.9(64)\,\%$, and $-4.9(31)\,\%$, respectively. Because these differences are already present at $t=0$, they arise from the finite-sample overlap estimator rather than from the time evolution. Their larger uncertainties relative to PP-NQS also reflect the smaller sampling budget, $12\,288$ rather than $190\,000$ samples.
\item \emph{Extracted lines:}
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b--d). The PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
As the PP-NQS window increases from $t_{\max}=0.30$ to $0.35$ and $0.40$, the extracted energies at $(\pi,0)$ are $2.43$, $2.40$, and $2.40\,J$, while those at $(\pi/2,\pi/2)$ are $2.59$, $2.59$, and $2.57\,J$. The TDVP estimates at $t\le0.30$ are statistically compatible with the QMC energies, but their uncertainties are 2--20 times larger than those of PP-NQS. Given the smaller TDVP sampling budget and its seed-to-seed and window dependence, this agreement does not establish greater accuracy. Computational costs at matched sample counts are compared separately below.
The TDVP lines vary by as much as $0.5\,J$ between fitting windows, while the two drivers differ by as much as $0.24\,J$ at a fixed window. For a single trajectory, the median variation between seeds is $0.12\,J$ for the standard driver and $0.09\,J$ for the regularized driver. Along the full momentum path, the methods agree within the TDVP uncertainties except near M. At that point, both TDVP drivers give $0.27$--$0.33\,J$ in every trajectory, whereas PP-NQS gives $0.16\,J$; no published QMC value for the $L=8$ M-point line is available.
\item \emph{Fidelity of the evolving state:}
An exact fidelity benchmark is possible only on $4\times4$. We define
\begin{equation}
F(t)=\left|\langle\psi_{\rm exact}(t)\vert\psi_{\rm TDVP}(t)\rangle\right|^2,
\end{equation}
where $\ket{\psi_{\rm exact}(t)}=e^{-iHt}Z_c\ket{\psi_{\rm exact}}$. The initial value therefore includes the ground-state infidelity, while its subsequent decrease measures the accumulated TDVP error. At $\delta t=0.005$, $F(t)$ decreases from $0.99999$ to $0.981$ at $t=0.30$ and $0.971$ at $t=0.40$ for $J_2/J_1=0$. At $J_2/J_1=0.5$, it decreases from $0.9966$ to $0.866$ and $0.821$, respectively. Nearly the same loss is obtained with exact sums and with 2000 samples, showing that its dominant component is systematic rather than statistical. In one of the four sampled $J_2/J_1=0.5$ runs, both drivers reach only $F=0.64$--$0.70$ at $t=0.40$.
\item \emph{Computational cost:}
A TDVP trajectory requires 45--52 core-hours per interval $\Delta t=0.05$, corresponding to ten RK4 steps, and reaches $t=0.30$ in 4--5.5 hours on 64 cores (\cref{fig:app-tdvp8-cost}). PP-NQS incurs a one-time operator-propagation cost of 25 core-hours through $t=0.30$ and 131 core-hours through $t=0.40$. Its contraction cost follows the number of retained flip groups and grows rapidly with time: summed over all output times, it is 20 core-seconds per sample ($zz$) through $t=0.30$ and 64 core-seconds per sample through $t=0.40$.
At matched sample counts through $t=0.30$, TDVP requires 280 core-hours for 4096 samples and 841 core-hours for $12\,288$ samples; the corresponding regularized-driver costs are 318 and 955 core-hours. PP-NQS requires 49 and 97 core-hours, respectively. Extrapolating TDVP to the $190\,000$ samples used in the production PP-NQS calculation gives 6600--13\,000 core-hours for the standard driver and 7500--14\,800 core-hours for the regularized driver, compared with the measured PP-NQS cost of 1111 core-hours. The range reflects whether the sample-independent linear solve can be amortized within one larger trajectory or whether the calculation is divided among many trajectories.
A direct TDVP calculation with $190\,000$ samples would therefore require substantially more computational time than was available for the present comparison. We restrict the TDVP calculations to three trajectories of 4096 samples each and defer a benchmark at the full PP-NQS production sample count to future work. Accordingly, the unequal-sample results compare the statistical quality presently attained by the two calculations, while the efficiency comparison is based on the matched budgets of 4096 and $12\,288$ samples.
At matched sample counts, TDVP is approximately 6--10 times more expensive through $t=0.30$; the extrapolation to $190\,000$ samples gives a factor of approximately 6--13. By $t=0.40$, this ratio decreases to 2--5 because the incremental PP-NQS contraction cost grows with the Pauli expansion, whereas the TDVP cost per integration step remains approximately constant.
For the short-time signals used here, PP-NQS is therefore less expensive at a fixed sampling budget (\cref{fig:app-tdvp8-cost}). TDVP cost increases with both the sample count and the number of variational parameters. Because the local excitation breaks translation symmetry, its unconstrained parameter count grows with system size. By contrast, before the operator wraps around the periodic lattice, the number of Pauli-string groups in PP-NQS is controlled primarily by the operator light cone rather than by the total number of sites.
\end{itemize}
```
REPLACE
```latex
PP-NQS computes the real-time correlator $C(\mathbf k,t)$ rather than a spectrum.
The lines in the following sections come from a fit to this signal, and their resolution is set by the length of the time window; the signal itself is tested against an exact reference in \cref{sec:res-validation16,app:exact6}.
\Cref{fig:corr-main} shows $C(\mathbf k,t)$ on the production lattices.
In most panels the signal completes less than one oscillation inside the window, which is why we fit only two lines and why some momenta are window-limited (\cref{sec:res-protocol}).
Several features are visible before any fit.
On the square lattice and in the $k_z=\pi$ channel of the bilayer, the signal at M barely changes within the window (\cref{fig:corr-main}b,\,d), as expected for the tower-of-states and Goldstone lines near zero frequency.
In the TFIM, the signal at $(\pi/5,0)$, next to $\Gamma$, changes slowly, reflecting the small gap at the critical point.
In the $J_1$--$J_2$ model, the X signal decays more slowly as $J_2$ increases (\cref{fig:corr-main}e--h), the softening of the zone-boundary line discussed in \cref{sec:res-frustrated}.
The error bars are largest at momenta with small $S(\mathbf k)$, such as $(\pi/4,0)$ in \cref{fig:corr-main}e,\,f, consistent with the $S(\mathbf k)^{-1/2}$ scaling of the sampling error (\cref{sec:variance}).
```

**148.** DELETE
```latex
\label{sec:res-accuracy}
We validate the full procedure on 16-site lattices, where both the ground state and its real-time dynamics can be computed exactly. For each model, we train a variational state from a cold start and compare PP-NQS with the exact evolution of the exact ground state, using the same spectral extraction procedure (\cref{tab:4x4,app:16sites}).
At the production window $t\le0.30$, the median deviation of the lowest lines is $0.013$--$0.033\,J$ for all six models (\cref{tab:4x4}).
```

**149.** FIND
```latex
These benchmarks measure the combined effects of ground-state and fitting errors.
They provide an empirical accuracy scale for the production calculations, rather than a general error bound inferred from the variational energy alone.
Across the momenta with exact references (\cref{fig:accuracy}), the accuracy tracks spectral weight more closely than model or excitation frequency.
For $S(\mathbf k)\ge0.5$, the PP-NQS excitation energy is within $0.1\,J$ of the reference in all but one case, the Goldstone-like line $(\pi,\pi,\pi)$ of the bilayer ($0.10\,J$, of which $0.08\,J$ is operator truncation; \cref{app:sys-bilayer}), with typical deviations of about $0.02\,J$ across energies ranging from the $1\,J$ critical TFIM gap to its $10\,J$ zone-boundary excitation.
Weak momenta are less accurate, consistent with the sampling error scaling as $\sqrt{N/[N_sS(\mathbf k)]}$ (\cref{sec:variance}).
The largest deviation from the exact signal fitted the same way is $0.15(28)\,J$, at $(\pi/2,0)$ for the $4\times4$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, where $S(\mathbf k)=0.26$.
This deviation is within the statistical uncertainty.
A low variational energy does not by itself make a state reliable for dynamics, because small admixtures of wrong symmetry sectors or long-range correlations can barely affect the energy while severely distorting the dynamical structure factor.
Spin contamination is a clear example: an $\alpha=4$ RBM within $0.2\,\%$ of the QMC energy on the $8\times8$ square lattice has $\langle S^2\rangle=0.49$, and its admixed components relax into lower levels, placing 52--54\,\% of the weight at $\mathrm{M}$ at $\omega<0$; an $\alpha=4$ $J_1$--$J_2$ state on $8\times8$ at $J_2/J_1=0.5$ with $\langle S^2\rangle=0.82$ places 52--59\,\% there (\cref{sec:objective,app:sys-j1j2-05}).
Long-range correlations behave the same way: on the $30\times30$ TFIM at $g_c$, $E/N$ changes by less than $3\times10^{-6}$ while a uniform Jastrow factor shifts $S^{zz}(\Gamma)$ from $26$ to $34$.
Similarly, sign structure matters as well: on $4\times4$ at $J_2/J_1=0.5$, an $\alpha=4$ RBM of comparable energy that stays too close to the Marshall sign misses the weak $(\pi/2,0)$ line by $0.45\,J$ even under exact evolution, whereas the pair-product state gets it right (\cref{fig:app-marshall,tab:app-ansatz}).
%When Markov chains are too short, a state whose training samples look converged can still hide weight in a high-energy, spin-contaminated region that only long, well-mixed chains reach; training with persistent chains from the first iteration removes it (\cref{app:ss}).
% We therefore check energy, variance, total spin, and symmetry sector together using long chains.
% Spectral weight at $\omega<0$ flags a bad state for free, and wherever exact states or published QMC exist, we compare the correlators directly.
Accordingly, every state is checked as described in \cref{sec:res-protocol}, using long, well-mixed Monte Carlo chains.
Negative-frequency spectral weight flags a poor state at no extra cost.
Where exact-state or published QMC results are available, we compare the correlators directly.
The real-time signal itself can be tested on the $6\times6$ lattice at $J_2/J_1=0.5$, where the exact spectrum is known from Lanczos diagonalization~\cite{FerrariBecca2018}.
We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.35$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.055\,C(\mathbf k,0)$ at all nine momenta, including the two weakest, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.05\,J_1$ at the strong momenta.
At the strongest momenta the residual is larger than the sampling error, so the agreement is at the level of a few percent rather than within the statistical error everywhere.
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
The remaining differences from the exact lowest lines, $0.1$--$0.3\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.35$ to separate them.
A window scan of the exact signal recovers these lines within $0.03\,J_1$ only for $t\approx1$--$1.5$ with rank 4--5.
\subsection{Real-time correlators}
\label{sec:res-realtime}
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{main/fig_correlations_main_v4.pdf}
\caption{Real-time correlators ${\rm Re}\,C(\mathbf k,t)/C(\mathbf k,0)$ on the production lattices, at a few momenta per lattice.
Points: PP-NQS in the fit window (shaded), with bootstrap errors over tasks; lines: the rank-2 PSD-Prony model fitted in the window and continued to $t=1$, shown only to display the fitted frequencies.
(a)~TFIM, $30\times30$, $g_c$ ($t\le0.5$).
(b)~Square-lattice Heisenberg model, $10\times10$ ($t\le0.35$).
(c,\,d)~Heisenberg bilayer, $2\times10\times10$, $k_z=0$ and $\pi$ ($t\le0.35$).
(e,\,f)~$J_1$--$J_2$ model on $8\times8$ at $J_2/J_1=0.2$ ($t\le0.30$) and $0.3$ ($t\le0.40$).
(g,\,h)~$J_1$--$J_2$ model at $J_2/J_1=0.5$ on $6\times6$ ($t\le0.35$) and $10\times10$ ($t\le0.40$).
Dashed lines: $|C(\mathbf k,t)/C(\mathbf k,0)|=1$, which an exact correlator cannot exceed; in (c,\,d) a few bilayer points at $t=0.30$--$0.35$, beyond the norm rule, lie outside.}
\label{fig:corr-main}
\end{figure*}
PP-NQS computes the real-time correlator $C(\mathbf k,t)$ rather than a spectrum.
The lines in the following sections come from a fit to this signal, and their resolution is set by the length of the time window; the signal itself is tested against an exact reference in \cref{sec:res-accuracy}.
\Cref{fig:corr-main} shows $C(\mathbf k,t)$ on the production lattices.
In most panels the signal completes less than one oscillation inside the window, which is why we fit only two lines and why some momenta are window-limited (\cref{sec:res-protocol}).
Several features are visible before any fit.
On the square lattice and in the $k_z=\pi$ channel of the bilayer, the signal at M barely changes within the window (\cref{fig:corr-main}b,\,d), as expected for the tower-of-states and Goldstone lines near zero frequency.
In the TFIM, the signal at $(\pi/5,0)$, next to $\Gamma$, changes slowly, reflecting the small gap at the critical point.
In the $J_1$--$J_2$ model, the X signal decays more slowly as $J_2$ increases (\cref{fig:corr-main}e--h), the softening of the zone-boundary line discussed in \cref{sec:res-frustrated}.
The error bars are largest at momenta with small $S(\mathbf k)$, such as $(\pi/4,0)$ in \cref{fig:corr-main}e,\,f, consistent with the $S(\mathbf k)^{-1/2}$ scaling of the sampling error (\cref{sec:variance}).
```
REPLACE
```latex
We validate the full procedure on 16-site lattices, where the ground state and its real-time dynamics can be computed exactly, by comparing PP-NQS with the exact evolution of the exact ground state analyzed in the same way.
At the production window $t\le0.30$, the median deviation of the lowest lines is $0.013$--$0.033\,J$ for all six models (\cref{tab:4x4,fig:accuracy}).
The accuracy tracks spectral weight rather than model or excitation energy: for $S(\mathbf k)\ge0.5$ the lines lie within $0.1\,J$ of the reference in all but one case, and weak momenta are sampling-limited, with errors that scale as $S(\mathbf k)^{-1/2}$.
On the $6\times6$ lattice at $J_2/J_1=0.5$, the PP-NQS signal differs from the exact one, rebuilt from the Lanczos spectrum, by at most $0.055\,C(\mathbf k,0)$ over $t\le0.35$, and its lines agree with the exact signal fitted the same way within $1.3$ standard errors at eight of the nine momenta.
A low variational energy alone does not make a state reliable for dynamics, so every state is checked as described in \cref{sec:res-protocol}.
The detailed analysis is given in \cref{sec:res-accuracy,app:exact6}, and the comparisons with published results for all models are collected in \cref{tab:compare}.
```

**150.** FIND
```latex
\Cref{tab:4x4} lists the 16-site states and line errors discussed in \cref{sec:res-accuracy}, and \cref{fig:accuracy} shows every line against its reference and its deviation against $S(\mathbf k)$.
```
REPLACE
```latex
We validate the full procedure on 16-site lattices, where both the ground state and its real-time dynamics can be computed exactly. For each model, we train a variational state from a cold start and compare PP-NQS with the exact evolution of the exact ground state, using the same spectral extraction procedure (\cref{tab:4x4}).
At the production window $t\le0.30$, the median deviation of the lowest lines is $0.013$--$0.033\,J$ for all six models (\cref{tab:4x4}).
\Cref{tab:4x4} lists the 16-site states and line errors, and \cref{fig:accuracy} shows every line against its reference and its deviation against $S(\mathbf k)$.
```

**151.** PASTE **Block B1** on new lines directly above the line
```latex
\section{Cost analysis and limitations}
```
then, inside the pasted block:
FIND
```latex
\subsection{Protocol and its tests}
The protocol summarized in \cref{sec:th-spectra} rests on the following choices and tests.
% \subsubsection{Lowest line}
% Lowering the weight threshold of \cref{eq:band-selection} from 20 to 10\,\% selects a noise pole at X on the 8$\times$8 $J_1$--$J_2$ lattice at $J_2/J_1=0.2$.
\begin{itemize}
    \item \emph{Window:}
Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.15\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.03\,$J$ of zero for every system, so the two windows do not differ systematically on these lattices.
On the 10$\times$10 square lattice (106\,000 samples) the zone-boundary line is stable from $t\le0.30$ on: X is 2.47(5), 2.42(5) and 2.39(4)\,$J$ at $t\le0.30$, 0.35 and 0.40, after 2.36(24)\,$J$ at $t\le0.25$, and the zone-boundary momenta move by a median of 0.02--0.04\,$J$ between successive windows.
This operator retains 0.9995, 0.9970, 0.9884 and 0.9681 of the norm at $t=0.25$, 0.30, 0.35 and 0.40, so $t\le0.35$ is the longest window inside the norm rule and is used for this lattice.
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$). The $6\times6$ operator at $J_2/J_1=0.5$, fitted to $t\le0.35$, retains 0.9959 at $t=0.30$ and \NORMSIX{} at $t=0.35$.
\item \emph{Rank and window against exact dynamics}
On the 4$\times$4 $J_1$--$J_2$ lattice, we compare exact and PP-NQS signals on the same window grid and record the median error of the lowest line over all momenta.
On exact signals at $t\le0.25$, rank 2 is within 0.014\,$J$ ($J_2/J_1=0.2$) and 0.056\,$J$ ($J_2/J_1=0.5$).
On PP-NQS signals from trained 4$\times$4 states, the errors are 0.066 and 0.124\,$J$ at $t\le0.25$, falling to 0.037\,$J$ ($J_2/J_1=0.2$, $t\le0.30$) and 0.028\,$J$ ($J_2/J_1=0.5$, $t\le0.40$).
The short window therefore amplifies the small errors of the state.
At $t\le0.25$, rank 1 lies 0.08--0.18\,$J$ above the lowest line, and rank 3 is no better than rank 2.
The production window is therefore the longest one at which the operator retains its norm, $t\le0.30$ for most systems.
\item \emph{Comparison with an exact spectrum on 36 sites:}
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$, where the exact Lanczos spectrum is known~\cite{FerrariBecca2018}, the rank-2 lowest line on $t\le0.35$ agrees with the exact lowest level at M (0.48 against 0.50\,$J$) and at $(2\pi/3,\pi/3)$ (1.50 against 1.45\,$J$).
At X the exact spectrum has two lines, near 0.78 and 1.33\,$J$, and rank 2 returns 0.93\,$J$, between them; the exact spectrum fitted in the same way gives the same value (\cref{app:sys-j1j2-05}).
\item \emph{Damping:}
Fitting decaying poles ($\gamma\ge0$) to the same data moves the line down by 0.4--0.9\,$J$, because within less than one oscillation period (at $t\le0.30$ the zone-boundary line advances by $\omega t\approx2.9$\,rad) a width and a frequency cannot be separated.
On a finite lattice the exact signal contains only undamped lines (\cref{eq:lines}), and on the time-doubled data a damped line can enter only as a decaying--growing pair (\cref{sec:pencil}).
\item \emph{Other methods:}
Rank 3 and the symmetric matrix pencil (\cref{sec:pencil}), applied to the same bootstrap replicas, agree with rank 2 where one line carries most of the weight.
Where two lines share the weight, as between M and X in the $J_1$--$J_2$ model, they spread by up to 0.5\,$J$, and the momentum is reported as window-limited.
\end{itemize}
```
REPLACE
```latex
\subsection{Accuracy and spectral weight}
\label{sec:res-accuracy}
These benchmarks measure the combined effects of ground-state and fitting errors.
They provide an empirical accuracy scale for the production calculations, rather than a general error bound inferred from the variational energy alone.
Across the momenta with exact references (\cref{fig:accuracy}), the accuracy tracks spectral weight more closely than model or excitation frequency.
For $S(\mathbf k)\ge0.5$, the PP-NQS excitation energy is within $0.1\,J$ of the reference in all but one case, the Goldstone-like line $(\pi,\pi,\pi)$ of the bilayer ($0.10\,J$, of which $0.08\,J$ is operator truncation; \cref{app:sys-bilayer}), with typical deviations of about $0.02\,J$ across energies ranging from the $1\,J$ critical TFIM gap to its $10\,J$ zone-boundary excitation.
Weak momenta are less accurate, consistent with the sampling error scaling as $\sqrt{N/[N_sS(\mathbf k)]}$ (\cref{sec:variance}).
The largest deviation from the exact signal fitted the same way is $0.15(28)\,J$, at $(\pi/2,0)$ for the $4\times4$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, where $S(\mathbf k)=0.26$.
This deviation is within the statistical uncertainty.
A low variational energy does not by itself make a state reliable for dynamics, because small admixtures of wrong symmetry sectors or long-range correlations can barely affect the energy while severely distorting the dynamical structure factor.
Spin contamination is a clear example: an $\alpha=4$ RBM within $0.2\,\%$ of the QMC energy on the $8\times8$ square lattice has $\langle S^2\rangle=0.49$, and its admixed components relax into lower levels, placing 52--54\,\% of the weight at $\mathrm{M}$ at $\omega<0$; an $\alpha=4$ $J_1$--$J_2$ state on $8\times8$ at $J_2/J_1=0.5$ with $\langle S^2\rangle=0.82$ places 52--59\,\% there (\cref{sec:objective,app:sys-j1j2-05}).
Long-range correlations behave the same way: on the $30\times30$ TFIM at $g_c$, $E/N$ changes by less than $3\times10^{-6}$ while a uniform Jastrow factor shifts $S^{zz}(\Gamma)$ from $26$ to $34$.
Similarly, sign structure matters as well: on $4\times4$ at $J_2/J_1=0.5$, an $\alpha=4$ RBM of comparable energy that stays too close to the Marshall sign misses the weak $(\pi/2,0)$ line by $0.45\,J$ even under exact evolution, whereas the pair-product state gets it right (\cref{fig:app-marshall,tab:app-ansatz}).
%When Markov chains are too short, a state whose training samples look converged can still hide weight in a high-energy, spin-contaminated region that only long, well-mixed chains reach; training with persistent chains from the first iteration removes it (\cref{app:ss}).
% We therefore check energy, variance, total spin, and symmetry sector together using long chains.
% Spectral weight at $\omega<0$ flags a bad state for free, and wherever exact states or published QMC exist, we compare the correlators directly.
Accordingly, every state is checked as described in \cref{sec:res-protocol}, using long, well-mixed Monte Carlo chains.
Negative-frequency spectral weight flags a poor state at no extra cost.
Where exact-state or published QMC results are available, we compare the correlators directly.
\subsection{The exact real-time signal on 6$\times$6 at $J_2/J_1=0.5$}
\label{app:exact6}
The real-time signal itself can be tested on the $6\times6$ lattice at $J_2/J_1=0.5$, where the exact spectrum is known from Lanczos diagonalization~\cite{FerrariBecca2018}.
We rebuild the exact $C(\mathbf k,t)$ from this spectrum and compare it with the PP-NQS data ($t\le0.35$, $w_{\max}=10$).
Over the whole window, the two differ by at most $0.055\,C(\mathbf k,0)$ at all nine momenta, including the two weakest, $(\pi/3,\pi/3)$ and $(0,\pi/3)$, next to $\Gamma$.
The first moment, obtained from the initial slope of the imaginary part, agrees within $0.05\,J_1$ at the strong momenta.
At the strongest momenta the residual is larger than the sampling error, so the agreement is at the level of a few percent rather than within the statistical error everywhere.
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
The remaining differences from the exact lowest lines, $0.1$--$0.3\,J_1$ at X, $(\pi,\pi/3)$ and the two momenta between $\Gamma$ and $\mathrm X'$, are therefore present in the exact signal as well: either two lines lie too close together, or the lowest line carries less than half of the weight, for a window $t\le0.35$ to separate them.
A window scan of the exact signal recovers these lines within $0.03\,J_1$ only for $t\approx1$--$1.5$ with rank 4--5.
```


## Algorithm 1: horizontal rules

**152.** INSERT on new lines directly above the line
```latex
\caption{PP-NQS contraction at one output time $t$ ($x$ channel). For the $z$ channel the extra flip at $j$ is replaced by the factor $(\sigma\oplus F)_j$.}
```
the text
```latex
\noindent\rule{\linewidth}{0.8pt}\vspace{-8pt}
```

**153.** INSERT on new lines directly above the line
```latex
\begin{algorithmic}[1]
```
the text
```latex
\vspace{-2pt}\noindent\rule{\linewidth}{0.4pt}
```

**154.** INSERT on new lines directly above the line
```latex
\end{algorithm*}
```
the text
```latex
\vspace{2pt}\noindent\rule{\linewidth}{0.8pt}
```


## STYLE 4: last dot-style heads -> colon; sampled-MPS steps and window checks -> lists

**155.** FIND
```latex
\emph{Bands against state quality.} To separate the state from the propagation, one stored $W(t)$ per model ($zz$ channel,
```
REPLACE
```latex
\paragraph{\textbf{Bands against state quality:}} To separate the state from the propagation, one stored $W(t)$ per model ($zz$ channel,
```

**156.** FIND
```latex
\emph{Ansatz, symmetry, and sign structure.}
```
REPLACE
```latex
\paragraph{\textbf{Ansatz, symmetry, and sign structure:}}
```

**157.** FIND
```latex
\emph{Amplitudes and environments.}
```
REPLACE
```latex
\begin{itemize}
\item \emph{Amplitudes and environments:}
```

**158.** FIND
```latex
\emph{Perfect sampling.}
```
REPLACE
```latex
\item \emph{Perfect sampling:}
```

**159.** FIND
```latex
\emph{One amplitude ratio.}
```
REPLACE
```latex
\item \emph{One amplitude ratio:}
```

**160.** FIND
```latex
\emph{Path length.}
```
REPLACE
```latex
\item \emph{Path length:}
```

**161.** FIND
```latex
\emph{Cost ratio.}
```
REPLACE
```latex
\item \emph{Cost ratio:}
```

**162.** FIND
```latex
\emph{Scaling with system size.}
```
REPLACE
```latex
\item \emph{Scaling with system size:}
```

**163.** INSERT on new lines directly above the line
```latex
\subsection{PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)}
```
the text
```latex
\end{itemize}
```

**164.** FIND
```latex
\emph{Window scan, square 8$\times$8} (\cref{fig:app-window}b,c): The PP-NQS signals of this lattice exist to $t=0.40$, so the three checks can be made at four windows.
(i) \emph{Window sensitivity}: between successive windows the rank-2 line changes by a median of $+0.025$ ($0.25\to0.30$), $+0.005$ ($0.30\to0.35$) and $-0.014\,J$ ($0.35\to0.40$) over the 12 resolved momenta, with median magnitudes 0.029, 0.014 and 0.014\,$J$.
```
REPLACE
```latex
\paragraph{\textbf{Window scan, square 8$\times$8:}} The PP-NQS signals of this lattice (\cref{fig:app-window}b,c) exist to $t=0.40$, so the three checks can be made at four windows.
\begin{itemize}
\item \emph{Window sensitivity:} Between successive windows the rank-2 line changes by a median of $+0.025$ ($0.25\to0.30$), $+0.005$ ($0.30\to0.35$) and $-0.014\,J$ ($0.35\to0.40$) over the 12 resolved momenta, with median magnitudes 0.029, 0.014 and 0.014\,$J$.
```

**165.** FIND
```latex
(ii) \emph{Super-resolution sensitivity}:
rank 3 and the pencil differ from rank 2 by a median of 0.007 and 0.002\,$J$ at $t\le0.30$, and of 0.001 and 0.007\,$J$ at $t\le0.40$.
(iii) \emph{Errors}: the median bootstrap error falls from 0.020\,$J$ at $t\le0.25$ to 0.009, 0.005 and 0.004\,$J$, the gain from a longer record that motivates the longest verified window.
```
REPLACE
```latex
\item \emph{Super-resolution sensitivity:}
Rank 3 and the pencil differ from rank 2 by a median of 0.007 and 0.002\,$J$ at $t\le0.30$, and of 0.001 and 0.007\,$J$ at $t\le0.40$.
\item \emph{Errors:} The median bootstrap error falls from 0.020\,$J$ at $t\le0.25$ to 0.009, 0.005 and 0.004\,$J$, the gain from a longer record that motivates the longest verified window.
\end{itemize}
```

**166.** FIND
```latex
\emph{Window dependence on $4\times4$} (\cref{fig:app-window}c).
```
REPLACE
```latex
\paragraph{\textbf{Window dependence on $4\times4$:}}
```

**167.** FIND
```latex
We isolate the finite-window effect on $4\times4$, where the exact ground state and its dynamics can be evaluated through $t=0.40$ without sampling or truncation.
```
REPLACE
```latex
We isolate the finite-window effect on $4\times4$ (\cref{fig:app-window}c), where the exact ground state and its dynamics can be evaluated through $t=0.40$ without sampling or truncation.
```


## R1: 10x10 J2=0.5 M point with the standard lowest-pole bootstrap error

**168.** FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
```
REPLACE
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(43)$ & $0.221(1)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
```

**169.** FIND
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(5)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```
REPLACE
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(43)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```

**170.** FIND
```latex
At $X$, the excitation energy is bounded above by $0.88(8)\,J$. At $M$, most spectral weight lies near zero frequency, but the fitted pole, $0.09(5)\,J$, is window-limited. The fit-free first moment gives an upper bound of $0.46(3)\,J$. The same-lattice $S=1$ gap, $0.22\,J$~\cite{ChenHeyl2024}, lies between these estimates; resolving it directly would require a longer propagation window.
```
REPLACE
```latex
At $X$, the excitation energy is bounded above by $0.88(8)\,J$. At $M$, most spectral weight lies near zero frequency, but the fitted pole, $0.09(43)\,J$, is window-limited. The fit-free first moment gives an upper bound of $0.46(3)\,J$. The same-lattice $S=1$ gap, $0.22\,J$~\cite{ChenHeyl2024}, lies between these estimates; resolving it directly would require a longer propagation window.
```

**171.** FIND
```latex
$(\pi,\pi)$ & 6.93 & 0.19(4) & 0.15(3) & 0.09(5) & 0.03 & 0.03 & & \\
```
REPLACE
```latex
$(\pi,\pi)$ & 6.93 & 0.23(11) & 0.19(15) & 0.09(43) & 0.03 & 0.03 & & \\
```


## R2: fixes from the full-paper review (2 Dec decisions)

**172.** FIND
```latex
The resulting bands reproduce the band shapes of available quantum Monte Carlo and convolutional neural-network results, and the zone-boundary dip of the square lattice agrees with QMC on the same lattice.
```
REPLACE
```latex
The resulting bands reproduce the band shapes of available quantum Monte Carlo results and the critical gap of a convolutional neural-network calculation, and the zone-boundary dip of the square lattice agrees with QMC on the same lattice.
```

**173.** FIND
```latex
At the strongest frustration studied, the results are consistent with a small or vanishing gap at $(\pi,\pi)$.
```
REPLACE
```latex
At the strongest frustration studied, PP-NQS follows the exact $6\times6$ signal, and on $10\times10$ the spectral weight at $(\pi,\pi)$ lies near zero frequency, with a first spectral moment of at most $0.46(3)\,J$, consistent with a small or vanishing gap at $(\pi,\pi)$.
```

**174.** FIND
```latex
Across these systems, we examine the square-lattice zone-boundary anomaly, the acoustic and optical modes of the bilayer, and frustration-induced changes in the \(J_1\)–\(J_2\) spectrum. PP-NQS reproduces the main features seen in available benchmarks and, at \(J_2/J_1=0.5\), finds results consistent with a small or vanishing gap at \(M\).
```
REPLACE
```latex
Across these systems, we examine the square-lattice zone-boundary anomaly, the acoustic and optical modes of the bilayer, and frustration-induced changes in the \(J_1\)–\(J_2\) spectrum. PP-NQS reproduces the main features seen in available benchmarks and, at \(J_2/J_1=0.5\), finds the spectral weight at \(M\) near zero frequency, consistent with a small or vanishing gap; the first spectral moment bounds the lowest excitation from above, while the present windows do not resolve the gap itself.
```

**175.** FIND
```latex
Using NQS-based ground state, $\ket{\psi}$ introduced in \cref{sec:th-gs},
```
REPLACE
```latex
Using the NQS ground state $\ket{\psi}$ introduced in \cref{sec:th-gs},
```

**176.** DELETE
```latex
We test convergence in $\varepsilon$ and $w$.
```

**177.** FIND
```latex
The bond dimension also grows rapidly with the width of the lattice; the $8\times8$ DMRG reference state of Ref.~\cite{CAMPSPP}, for example, needed $D=2000$ (\cref{app:mps}).
```
REPLACE
```latex
The bond dimension also grows rapidly with the width of the lattice; the $8\times8$ DMRG reference state of Ref.~\cite{CAMPSPP}, for example, used $D=2000$ (\cref{app:mps}).
```

**178.** FIND
```latex
Each momentum is fit using rank-2 PSD-Prony over \(t\le0.30\), the longest common window at which every operator retains at least \(98\,\%\) of its norm (\cref{tab:norm}). We use \(t\le0.35\) for the \(10\times10\) square-lattice Heisenberg model and \(t\le0.5\) for the TFIM. The exceptions below the norm threshold are \(t\le0.40\) for \(10\times10\) at \(J_2/J_1=0.5\) and \(8\times8\) at \(J_2/J_1=0.3\), which retain \(96.5\,\%\) and \(96.4\,\%\), and \(t\le0.35\) for the \(2\times10\times10\) bilayer, which retains about \(96\,\%\). The \(6\times6\) lattice at \(J_2/J_1=0.5\) is fitted on \(t\le0.35\) (retained norm \NORMSIX).
```
REPLACE
```latex
Each momentum is fit using rank-2 PSD-Prony over a window \(t\le t_{\max}\) with \(t_{\max}=0.30\)--\(0.40\), inside which every operator retains at least \(95\,\%\) of its norm (\cref{tab:norm}). We use \(t\le0.30\) unless stated otherwise; \(t\le0.35\) for the \(10\times10\) square-lattice Heisenberg model, the \(2\times10\times10\) bilayer (retained norm about \(96\,\%\)) and the \(6\times6\) lattice at \(J_2/J_1=0.5\) (\NORMSIX); \(t\le0.40\) for \(10\times10\) at \(J_2/J_1=0.5\) and \(8\times8\) at \(J_2/J_1=0.3\) (\(96.5\,\%\) and \(96.4\,\%\)); and \(t\le0.5\) for the TFIM.
```

**179.** FIND
```latex
A rank-1 fit, which over a short window approximates the weight-averaged frequency of the low-energy line and the higher-energy spectral weight, lies higher, by a median of $0.12$--$0.27\,J$ (\cref{tab:app-methods}), whereas allowing damped poles lowers the frequency by $0.4$--$0.9\,J$, because damping and frequency cannot be separated reliably over the short window
```
REPLACE
```latex
A rank-1 fit, which over a short window approximates the weight-averaged frequency of the low-energy line and the higher-energy spectral weight, lies higher, by a median of $0.12$--$0.27\,J$ on the $J_1$--$J_2$ lattices of \cref{tab:app-methods}, whereas allowing damped poles lowers the frequency by $0.4$--$0.9\,J$, because damping and frequency cannot be separated reliably over the short window
```

**180.** FIND
```latex
Dashed lines: $|C(\mathbf k,t)/C(\mathbf k,0)|=1$, which an exact correlator cannot exceed; in (c,\,d) a few bilayer points at $t=0.30$--$0.35$, beyond the norm rule, lie outside.}
```
REPLACE
```latex
Dashed lines: $|C(\mathbf k,t)/C(\mathbf k,0)|=1$, which an exact correlator cannot exceed; in (c,\,d) bilayer points at $t=0.25$--$0.30$ exceed it by up to $1.6\sigma$, and at $t=0.35$ by up to $7\sigma$ (Goldstone mode, (d)).}
```

**181.** FIND
```latex
On the square lattice and in the $k_z=\pi$ channel of the bilayer, the signal at M barely changes within the window (\cref{fig:corr-main}b,\,d), as expected for the tower-of-states and Goldstone lines near zero frequency.
```
REPLACE
```latex
On the square lattice and in the $k_z=\pi$ channel of the bilayer up to $t=0.30$, the signal at M barely changes within the window (\cref{fig:corr-main}b,\,d), as expected for the tower-of-states and Goldstone lines near zero frequency.
```

**182.** FIND
```latex
2D Heisenberg & $8\times8$ / $8\times8$ & $\omega(\pi,0)$ & $2.41(2)$ & $2.273$ & QMC \cite{SandvikSingh2001} \\
 & & $\omega(\pi/2,\pi/2)$ & $2.58(1)$ & $2.440$ & QMC \cite{SandvikSingh2001} \\
 & & $\omega(\pi,0)/\omega(\pi/2,\pi/2)$ & $0.935(7)$ & $0.932$ & QMC \cite{SandvikSingh2001} \\
 & -- / $L\to\infty$ & $\omega(\pi,0)/\omega(\pi/2,\pi/2)$ & -- & $0.914$; $0.89$--$0.90$ & series \cite{ZhengOitmaaHamer2005}; QMC \cite{SandvikSingh2001,Shao2017} \\
```
REPLACE
```latex
2D Heisenberg & $8\times8$ / $8\times8$ & $\omega(\pi,0)$ & $2.41(2)$ & $2.27^{g}$; $2.29$ & QMC \cite{SandvikSingh2001}; \cite{Shao2017} \\
 & & $\omega(\pi/2,\pi/2)$ & $2.58(1)$ & $2.44^{g}$; $2.49$ & QMC \cite{SandvikSingh2001}; \cite{Shao2017} \\
 & & $\omega(\pi,0)/\omega(\pi/2,\pi/2)$ & $0.935(7)$ & $0.93^{g}$; $0.92$ & QMC \cite{SandvikSingh2001}; \cite{Shao2017} \\
 & -- / $L\to\infty$ & $\omega(\pi,0)/\omega(\pi/2,\pi/2)$ & -- & $0.914$; $0.88$--$0.90$ & series \cite{ZhengOitmaaHamer2005}; QMC \cite{SandvikSingh2001,Shao2017} \\
```

**183.** FIND
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.48(1)$ & $0.50$; $0.470$ & Lanczos \cite{FerrariBecca2018}; NQS \cite{ChenHeyl2024} \\
 & & $\omega(2\pi/3,\pi/3)$ & $1.50(3)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
 & & $\omega(\pi,0)$ & $0.93(3)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```
REPLACE
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.48(1)$ & $0.47$; $0.470$ & Lanczos \cite{FerrariBecca2018}; NQS \cite{ChenHeyl2024} \\
 & & $\omega(2\pi/3,\pi/3)$ & $1.50(3)$ & $1.43$ & Lanczos \cite{FerrariBecca2018} \\
 & & $\omega(\pi,0)$ & $0.93(3)$ & $0.74$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```

**184.** FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(43)$ & $0.221(1)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
```
REPLACE
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(43)$ & $0.221(2)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
```

**185.** FIND
```latex
\caption{Comparison of PP-NQS with published results. Frequencies are in units of $J$ (or $J_1$ for the $J_1$--$J_2$ model), obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$, $t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$; values give upper bounds where a momentum is window-limited, see \cref{sec:res-extraction}).
```
REPLACE
```latex
\caption{Comparison of PP-NQS with published results. Frequencies are in units of $J$ (or $J_1$ for the $J_1$--$J_2$ model), obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$, $t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$; the TFIM gap from rank 1 over $t\le0.5$; values give upper bounds where a momentum is window-limited, see \cref{sec:res-extraction}).
```

**186.** INSERT on new lines directly below the line
```latex
$^{f}$Gap between the ground state ($S=0$, $\Gamma$) and the lowest $S=1$ state at M on the same lattice and coupling, from deep residual-network states trained separately in the two symmetry sectors, each improved by one Lanczos step and extrapolated to zero energy variance; value from the data deposited with Ref.~\cite{ChenHeyl2024}. Over $t\le0.40$ this gap advances the phase by only $0.35$\,rad (about $6\,\%$ of a period) and the fitted pole by $0.14$\,rad, so the window does not separate them.
```
the text
```latex
$^{g}$Read from Fig.~2(b) of Ref.~\cite{SandvikSingh2001} ($\pm0.01\,J$): transverse magnon of the $L=8$ lattice with a staggered field ($h/J=0.023$) at $\beta J=32$. QMC with stochastic analytic continuation without a field gives $2.29$ and $2.49\,J$ (ratio $0.92$) on the same lattice [Fig.~7(a) of Ref.~\cite{Shao2017}].
```

**187.** FIND
```latex
On the $6\times6$ lattice at $J_2/J_1=0.5$, the PP-NQS signal differs from the exact one, rebuilt from the Lanczos spectrum, by at most $0.055\,C(\mathbf k,0)$ over $t\le0.35$, and its lines agree with the exact signal fitted the same way within $1.3$ standard errors at eight of the nine momenta.
```
REPLACE
```latex
On the $6\times6$ lattice at $J_2/J_1=0.5$, the PP-NQS signal differs from the exact one, rebuilt from the Lanczos spectrum, by at most $0.055\,C(\mathbf k,0)$ over $t\le0.35$, and its lines agree with the exact signal fitted the same way within $1.3$ combined standard errors (PP-NQS and the fit of the exact signal) at eight of the nine momenta.
```

**188.** FIND
```latex
The magnon band follows the QMC dispersion across the full path (\cref{fig:bands-signfree}b).
```
REPLACE
```latex
On $10\times10$ the magnon band follows the shape of the QMC dispersion of the larger $48\times48$ lattice across the full path (\cref{fig:bands-signfree}b); at $(\pi,0)$, where QMC is also available on the same $10\times10$ lattice ($2.22\,J$~\cite{Shao2017}), PP-NQS lies $0.20(5)\,J$ higher, the same short-window offset as on $8\times8$.
```

**189.** FIND
```latex
On the $8\times8$ lattice the short window shifts both $(\pi,0)$ and $(\pi/2,\pi/2)$ up by about $0.14\,J$ (\cref{tab:compare,app:sys-square}), so their difference is more accurate than either absolute energy.
```
REPLACE
```latex
On the $8\times8$ lattice both $(\pi,0)$ and $(\pi/2,\pi/2)$ lie $0.09$--$0.14\,J$ above QMC on the same lattice~\cite{SandvikSingh2001,Shao2017}, and the offset does not change between $t\le0.30$ and $0.40$ (\cref{tab:compare,app:sys-square,app:window}); we attribute it to the short window, which cannot separate the magnon from the continuum above it, so the difference of the two energies is more accurate than either absolute energy.
```

**190.** FIND
```latex
PP-NQS reproduces the resulting dip, in agreement with QMC on the same lattice (\cref{tab:compare}).
```
REPLACE
```latex
PP-NQS reproduces the resulting dip, in agreement with the QMC of Refs.~\cite{SandvikSingh2001,Shao2017} on the same lattice (ratio $0.935(7)$ against $0.92$--$0.93$, \cref{tab:compare}).
```

**191.** FIND
```latex
It is nearly absent on $4\times4$, where $\omega(\pi/2,\pi/2)-\omega(\pi,0)=0.003\,J$, and is $0.17(1)\,J$ on $8\times8$ ($t\le0.35$).
```
REPLACE
```latex
On $4\times4$ the two momenta are degenerate by the hypercube symmetry of that lattice; the dip is $0.09(1)\,J$ on $6\times6$, using the zone-boundary partner $(2\pi/3,\pi/3)$, and $0.17(2)\,J$ on $8\times8$ ($t\le0.30$; $0.17(1)\,J$ at $t\le0.35$, \cref{app:window}).
```

**192.** FIND
```latex
(d) The $S=1$ gap at M on the same lattice from neural-network states (star) \cite{ChenHeyl2024} and from VMC (square) \cite{FerrariBecca2020}, drawn slightly apart.
```
REPLACE
```latex
(d) The $S=1$ gap at M on the same lattice from neural-network states (star) \cite{ChenHeyl2024} and from VMC (square) \cite{FerrariBecca2020}, which coincide within the marker size.
```

**193.** FIND
```latex
At $J_\perp = J$, the Heisenberg bilayer has a N\'eel-ordered ground state. Layer parity separates the excitation spectrum into a gapless acoustic branch at $k_z = \pi$---hosting the Goldstone mode at $(\pi, \pi, \pi)$---and a gapped optical branch at $k_z = 0$, whose minimum occurs at $(\pi, \pi, 0)$ with an energy gap governed by the interlayer exchange.
The bilayer probes two capabilities of PP-NQS beyond the single-layer limit: it must resolve a gapped optical branch alongside the gapless Goldstone mode, and its interlayer couplings drive the fastest operator growth among all unfrustrated models studied.
```
REPLACE
```latex
At $J_\perp = J$, the Heisenberg bilayer has a N\'eel-ordered ground state. Layer parity separates the excitation spectrum into a gapless acoustic branch at $k_z = \pi$---hosting the Goldstone mode at $(\pi, \pi, \pi)$---and a $k_z=0$ branch that is gapless only at $\Gamma$, where its weight vanishes, and reaches a finite optical energy at $(\pi,\pi,0)$ set by the interlayer exchange.
The bilayer probes two capabilities of PP-NQS beyond the single-layer limit: it must resolve a optical energy at $(\pi,\pi,0)$ alongside the Goldstone mode at $(\pi,\pi,\pi)$, and its interlayer couplings drive the fastest operator growth among all unfrustrated models studied.
```

**194.** FIND
```latex
Because the two calculations are performed on different lattice sizes, larger offsets, such as $+0.22\,J$ for the optical gap at $(\pi,\pi,0)$, conflate two contributions that cannot be cleanly disentangled here: the upward bias of the short fitting window--which on the single layer, relative to QMC on the same $8\times8$ lattice, is $+0.14\,J$--and finite-size differences between the two lattices.
```
REPLACE
```latex
Because the two calculations are performed on different lattice sizes, larger offsets, such as $+0.22\,J$ for the optical gap at $(\pi,\pi,0)$, conflate two contributions that cannot be cleanly disentangled here: the common upward offset of the short fitting window seen on the single layer ($+0.09$ to $+0.14\,J$ against QMC on the same $8\times8$ lattice), and finite-size differences between the two lattices.
```

**195.** FIND
```latex
The Goldstone-mode gap at $(\pi,\pi,\pi)$ decreases with lattice size. Together with the staggered structure factor approaching a finite value with increasing $L$ (\cref{fig:fss}c), these results are consistent with long-range N\'eel order at $J_\perp=J$.
```
REPLACE
```latex
The Goldstone-like line at $(\pi,\pi,\pi)$ is small on both lattices, $0.09(1)$ and $0.07(1)\,J$ at $t\le0.35$. Together with the staggered structure factor approaching a finite value with increasing $L$ (\cref{fig:fss}c), these results are consistent with long-range N\'eel order at $J_\perp=J$.
```

**196.** FIND
```latex
For $J_2>0$, QMC in the $S^z$ basis has a sign problem. The Marshall rotation makes the nearest-neighbor exchange sign-free, but not the $J_2$ bonds, which connect sites on the same sublattice. This remains true at $J_2/J_1=0.2$ and $0.3$, even though the ground state still obeys the Marshall sign rule (\cref{fig:app-marshall}). PP-NQS, by contrast, samples $|\psi|^2$ and sums the phases directly, so the variational ansatz only needs to represent the sign structure.
```
REPLACE
```latex
For $J_2>0$, QMC in the $S^z$ basis has a sign problem. The Marshall rotation makes the nearest-neighbor exchange sign-free, but not the $J_2$ bonds, which connect sites on the same sublattice. This remains true at $J_2/J_1=0.2$ and $0.3$, even though the exact $4\times4$ ground state obeys the Marshall sign rule and the larger states, trained with a Marshall prior, show no resolved violation (\cref{fig:app-marshall}). PP-NQS, by contrast, samples $|\psi|^2$ and sums the phases directly, so the variational ansatz only needs to represent the sign structure.
```

**197.** FIND
```latex
At $J_2/J_1=0.3$, shorter windows leave the weak momenta window-limited, so we use $t\le0.40$ (retained norm $96.4\,\%$, below the $98\,\%$ rule of \cref{sec:res-protocol}), where rank 3 and the matrix pencil agree with rank 2 (\cref{app:sys-j1j2-03}).
```
REPLACE
```latex
At $J_2/J_1=0.3$, the weak-momentum lines still move on the shorter windows ($\Sigma$: $1.29(41)$, $1.87(12)$ and $1.94(4)\,J$ at $t\le0.30$, $0.35$ and $0.40$), so we use $t\le0.40$ (retained norm $96.4\,\%$, inside the $95\,\%$ rule of \cref{sec:res-protocol}), where rank 3 and the matrix pencil agree with rank 2 (\cref{app:sys-j1j2-03}).
```

**198.** FIND
```latex
On the $6\times6$ lattice, the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
At $X$, two exact levels, $0.78$ and $1.33\,J$, lie closer than the frequency resolution of the time window; the extracted line, $0.93(3)\,J$, lies between them and coincides with the exact spectrum fitted over the same window, $0.93(4)\,J$.
```
REPLACE
```latex
On the $6\times6$ lattice, the PP-NQS lines agree at eight of nine momenta, within $1.3$ combined standard errors, with the exact signal rebuilt from the Lanczos spectrum of Ref.~\cite{FerrariBecca2018} and fitted over the same window; the exact Lanczos energies at $M$ and $(2\pi/3,\pi/3)$ are $0.47$ and $1.43\,J$, against $0.48(1)$ and $1.50(3)\,J$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
At $X$, two exact levels, $0.74$ and $1.33\,J$, lie closer than the frequency resolution of the time window; the extracted line, $0.93(3)\,J$, lies between them and coincides with the exact spectrum fitted over the same window, $0.93(4)\,J$.
```

**199.** FIND
```latex
On $10\times10$, the variational energy is $0.24\,\%$ above the reference of Ref.~\cite{NomuraImada2021}, and $\langle S^2\rangle=0.02$ indicates a near-singlet state. As the fitting window widens, the extracted frequencies shift downward, consistent with a diminishing short-window bias. We therefore use $t\le0.40$, although the propagated operator retains $96.5\,\%$ of its norm, below our usual $98\,\%$ threshold. This choice is supported by the stability of the resolved lines: none shifts by more than $0.09\,J$ between $t\le0.35$ and $t\le0.40$.  Results for all momenta and the three fitting windows are listed in \cref{tab:app-j1j2-05}.
```
REPLACE
```latex
On $10\times10$, the variational energy is $0.24\,\%$ above the reference of Ref.~\cite{NomuraImada2021}, and $\langle S^2\rangle=0.02$ indicates a near-singlet state. As the fitting window widens, the lines along the $k_x=\pi$ edge shift downward, consistent with a diminishing short-window bias. We therefore use $t\le0.40$, although the propagated operator retains $96.5\,\%$ of its norm, below our usual $98\,\%$ threshold. Between $t\le0.35$ and $t\le0.40$, no line with $S(\mathbf k)\ge0.7$ other than M shifts by more than $0.06\,J$.  Results for all momenta and the three fitting windows are listed in \cref{tab:app-j1j2-05}.
```

**200.** FIND
```latex
Along the zone boundary and the diagonal approaching \(M\), the \(10\times10\) PP-NQS band lies between the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\). These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is $0.09(43)\,J$, while the fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}). The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values. The window $t\le0.40$ cannot resolve frequencies this small.
```
REPLACE
```latex
Along the zone boundary between X and M and on the diagonal approaching M, the \(10\times10\) PP-NQS lines lie between or within $2.3\sigma$ of the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\); at X the line, $0.88(8)\,J$, lies well above both. These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is not determined: it moves from $0.23(11)$ to $0.19(15)$ and $0.09(43)\,J$ for $t\le0.30$, $0.35$ and $0.40$, and at $t\le0.40$ the bootstrap replicas split into a group near $0.1\,J$ and one near $1.1\,J$ (\cref{tab:app-j1j2-05}). The fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}), above the same-lattice $S=1$ gap, $0.221(2)\,J$ from NQS~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}). The window $t\le0.40$ cannot resolve frequencies this small.
```

**201.** FIND
```latex
On the $8\times8$ square lattice, the method reproduces the zone-boundary dip: the ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)$ is $0.935(7)$, compared with $0.932$ from QMC on the same lattice.
```
REPLACE
```latex
On the $8\times8$ square lattice, the method reproduces the zone-boundary dip: the ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)$ is $0.935(7)$, compared with $0.92$--$0.93$ from QMC on the same lattice~\cite{SandvikSingh2001,Shao2017}.
```

**202.** FIND
```latex
The variational state represents the sign structure, and the phases are summed directly. At $J_2/J_1=0.5$, where, to our knowledge, no large-lattice excitation spectrum has been published, the pair-product state reproduces the exact Lanczos lines on $6\times6$ at $M$ and $(2\pi/3,\pi/3)$.
On $10\times10$, the band follows variational spectra at neighboring couplings along the zone boundary.
At $X$, the excitation energy is bounded above by $0.88(8)\,J$. At $M$, most spectral weight lies near zero frequency, but the fitted pole, $0.09(43)\,J$, is window-limited. The fit-free first moment gives an upper bound of $0.46(3)\,J$. The same-lattice $S=1$ gap, $0.22\,J$~\cite{ChenHeyl2024}, lies between these estimates; resolving it directly would require a longer propagation window.
Together with the roughly $1/L$ decrease of $S(\mathrm M)/N$, these results are consistent with a small or vanishing gap at this coupling. 
```
REPLACE
```latex
The variational state represents the sign structure, and the phases are summed directly. At $J_2/J_1=0.5$, where, to our knowledge, no large-lattice excitation spectrum has been published, the pair-product state follows the exact $6\times6$ signal: its lines agree with the exact signal fitted over the same window at eight of nine momenta, and lie within $0.01$ and $0.07\,J$ of the exact Lanczos energies at $M$ and $(2\pi/3,\pi/3)$.
On $10\times10$, the band lies between or near the $22\times22$ variational spectra at the neighboring couplings $J_2/J_1=0.45$ and $0.55$ along the zone boundary.
At $X$, the line is $0.88(8)\,J$ and still decreases as the window widens. At $M$, most spectral weight lies near zero frequency, and the lowest pole is not determined by the window $t\le0.40$. The fit-free first moment gives an upper bound of $0.46(3)\,J$, above the same-lattice $S=1$ gap of $0.22\,J$~\cite{ChenHeyl2024}; resolving the gap directly would require a longer propagation window.
Together with the roughly $1/L$ decrease of $S(\mathrm M)/N$ (\cref{fig:fss}d), the weight near zero frequency is consistent with a small or vanishing gap at this coupling. 
```

**203.** FIND
```latex
A glide applied twice closes only up to a lattice translation.
For every element $g$ of the space group and every lattice translation $T$, $gTg^{-1}$ is again a translation, which acts trivially on $\pr$ (\cref{sec:transl}); each glide can therefore be represented by its coset representative and the argument is unchanged.
```
REPLACE
```latex
For every $g\in G$ and every lattice translation $T$, $g^{-1}Tg$ is again a translation, which acts trivially on $\pr$ (\cref{sec:transl}), so that $\psi_\chi(T^{-1}\sigma)=\psi_\chi(\sigma)$.
```

**204.** FIND
```latex
increasing quality: on the 6$\times$6 square lattice, $\alpha=2$, 4, 8, 16 (\cref{tab:app-conv}) lie on a straight line in $E$
```
REPLACE
```latex
increasing quality: on the 6$\times$6 square lattice, $\alpha=2$, 4, 8, 16 lie on a straight line in $E$
```

**205.** CUT → keep as **Block B6** (about 34 lines, include the `%=====` line above it if there is one): from the line
```latex
\paragraph{\textbf{Bands against state quality:}} To separate the state from the propagation, one stored $W(t)$ per model ($zz$ channel,
```
through the line
```latex
\end{table*}
```
i.e. everything up to (not including) the next line
```latex
\paragraph{\textbf{Ansatz, symmetry, and sign structure:}}
```

**206.** FIND
```latex
\quad \(J_2/J_1=0.50\) & 6 & \(10^{-6}+w_{10}\) & 0.9990 & 0.9957 \\
```
REPLACE
```latex
\quad \(J_2/J_1=0.50\) & 6 & \(10^{-6}+w_{10}\) & 0.9990 & 0.9959 \\
```

**207.** FIND
```latex
The rank-1 frequency therefore follows a spectral average rather than
```
REPLACE
```latex
For an exact ground state the first moment is an upper bound on the lowest line that carries weight at $\mathbf k$; on the $10\times10$ lattice at $J_2/J_1=0.5$ the initial slope of ${\rm Im}\,C(\mathrm M,t)$ gives $\le0.46(3)\,J$ at M. The rank-1 frequency therefore follows a spectral average rather than
```

**208.** FIND
```latex
\item We use \(t_{\max}=0.30\), the longest common window at which every operator retains \(\sum_P |c_P(t)|^2\ge0.98\), unless stated otherwise. The longer windows and the below-threshold exceptions are listed in \cref{sec:res-protocol}.
```
REPLACE
```latex
\item We use \(t_{\max}=0.30\)--\(0.40\), inside which every operator retains \(\sum_P |c_P(t)|^2\ge0.95\); the window used for each lattice is listed in \cref{sec:res-protocol}.
```

**209.** FIND
```latex
The TDVP fidelity relative to exact evolution decreases by approximately $3\,\%$ at $J_2/J_1=0$ and $18\,\%$ at $J_2/J_1=0.5$ by $t=0.40$. In one of the four sampled runs at $J_2/J_1=0.5$, both drivers become unstable between $t=0.10$ and $0.15$, with energy changes of $23\,\%$ and $31\,\%$.
```
REPLACE
```latex
The TDVP fidelity $F(t)=|\langle\psi_{\rm exact}(t)|\psi_{\rm TDVP}(t)\rangle|^2$, whose initial value contains the ground-state infidelity, decreases from $0.99999$ to $0.981$ at $t=0.30$ and $0.971$ at $t=0.40$ for $J_2/J_1=0$, and from $0.9966$ to $0.866$ and $0.821$ at $J_2/J_1=0.5$; nearly the same loss is obtained with exact sums, so it is predominantly systematic. In one of the four sampled runs at $J_2/J_1=0.5$, the standard driver becomes unstable between $t=0.10$ and $0.15$ and the regularized driver between $t=0.20$ and $0.25$, with energy changes of $26\,\%$ and $31\,\%$, and both reach only $F=0.64$--$0.70$ at $t=0.40$.
```

**210.** DELETE
```latex
\paragraph{\textbf{Fidelity of the evolving state:}}
An exact fidelity benchmark is possible only on $4\times4$. We define
\begin{equation}
F(t)=\left|\langle\psi_{\rm exact}(t)\vert\psi_{\rm TDVP}(t)\rangle\right|^2,
\end{equation}
where $\ket{\psi_{\rm exact}(t)}=e^{-iHt}Z_c\ket{\psi_{\rm exact}}$. The initial value therefore includes the ground-state infidelity, while its subsequent decrease measures the accumulated TDVP error. At $\delta t=0.005$, $F(t)$ decreases from $0.99999$ to $0.981$ at $t=0.30$ and $0.971$ at $t=0.40$ for $J_2/J_1=0$. At $J_2/J_1=0.5$, it decreases from $0.9966$ to $0.866$ and $0.821$, respectively. Nearly the same loss is obtained with exact sums and with 2000 samples, showing that its dominant component is systematic rather than statistical. In one of the four sampled $J_2/J_1=0.5$ runs, both drivers reach only $F=0.64$--$0.70$ at $t=0.40$.
```

**211.** FIND
```latex
For the 8$\times$8 square lattice, Ref.~\cite{CAMPSPP} contracted $W(t)$ in this way with a $D=2000$ MPS.
```
REPLACE
```latex
For the 8$\times$8 square lattice, Ref.~\cite{CAMPSPP} prepared a $D=2000$ DMRG reference state, but contracted the operator with SVD-truncated copies of bond dimension 500--1200 because contracting with $D=2000$ was too costly.
```

**212.** FIND
```latex
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ standard errors at eight of the nine momenta; at M the difference is $0.04\,J_1$.
```
REPLACE
```latex
Fitting the exact signal with the same rank-2 PSD-Prony over the same window gives the lines that any method limited to this window would report, and the PP-NQS lines agree with them within $1.3$ combined standard errors (PP-NQS and the fit of the exact signal) at eight of the nine momenta; at M the difference is $0.04\,J_1$.
```

**213.** DELETE
```latex
\item \emph{Truncation bias:} The truncation can mimic a physical feature.
On 6$\times$6 at $J_2/J_1=0.5$, at $t\le0.35$, $w=8$ lowers the line at $(\pi,\pi)$ to 0.37(5)\,$J$, whereas $w=10$ gives 0.48(1)\,$J$, in agreement with the exact value.
Every band is therefore checked for convergence in the weight cap.
```

**214.** FIND
```latex
A one-pole fit follows the weight-averaged frequency of the lowest line and the higher-energy weight, so it lies above the lowest line at every momentum with continuum weight: over all systems the median shift rank 1 $-$ rank 2 is 0.12--0.27\,$J$ (\cref{tab:app-methods}).
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ ($t\le0.35$), rank 1 lies 0.09--0.50\,$J$ above rank 2; at X it returns 1.21\,$J$ against the exact lowest level of 0.78\,$J$, whereas rank 2 gives 0.93\,$J$ (\cref{tab:app-j1j2-05}).
Between the two production windows the rank-2 line moves by a median of 0.02--0.15\,$J$; the one-pole frequency moves less with the window but stays above the rank-2 line.
```
REPLACE
```latex
A one-pole fit follows the weight-averaged frequency of the lowest line and the higher-energy weight, so it lies above the lowest line at every momentum with continuum weight: over the three $J_1$--$J_2$ systems of \cref{tab:app-methods} the median shift rank 1 $-$ rank 2 is 0.12--0.27\,$J$ (\cref{tab:app-methods}).
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ ($t\le0.35$), rank 1 lies 0.09--0.50\,$J$ above rank 2; at X it returns 1.21\,$J$ against the exact lowest level of 0.74\,$J$, whereas rank 2 gives 0.93\,$J$ (\cref{tab:app-j1j2-05}).
Between the two production windows the rank-2 line moves by a median of 0.02--0.05\,$J$; the one-pole frequency moves less with the window but stays above the rank-2 line.
```

**215.** FIND
```latex
every resolved momentum of the nine systems of \cref{tab:app-methods}, fit window $t\le0.30$; horizontal bars: PSD-Prony bootstrap
```
REPLACE
```latex
every resolved momentum of the three $J_1$--$J_2$ systems of \cref{tab:app-methods}, fit window $t\le0.30$ ($t\le0.35$ for $6\times6$ at $J_2/J_1=0.5$); horizontal bars: PSD-Prony bootstrap
```

**216.** FIND
```latex
The two extraction methods agree to a median 0.008--0.025\,$J$ at $t\le0.30$, within the bootstrap error at 90--92\,\% of the momenta (\cref{fig:app-pencil},\cref{tab:app-methods}), whereas at $t\le0.25$ the medians are 0.012--0.021\,$J$.
```
REPLACE
```latex
The two extraction methods agree to a median 0.011--0.025\,$J$ at $t\le0.30$ (0.006\,$J$ for $6\times6$ at $J_2/J_1=0.5$ on $t\le0.35$), within the bootstrap error at 80--92\,\% of the momenta (\cref{fig:app-pencil},\cref{tab:app-methods}), whereas at $t\le0.25$ the medians are 0.012--0.021\,$J$.
```

**217.** FIND
```latex
Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.15\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.03\,$J$ of zero for every system, so the two windows do not differ systematically on these lattices.
```
REPLACE
```latex
Unless stated otherwise, we fit through $t\le0.30$. The longer windows are $t\le0.35$ for the $10\times10$ square-lattice Heisenberg model, the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$; $t\le0.40$ for the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$; and $t\le0.5$ for the TFIM, all inside the $95\,\%$ norm rule (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.05\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.05\,$J$ of zero for every system (largest: $+0.05\,J$ for $J_1$--$J_2$ at $J_2/J_1=0.2$ on $8\times8$, $-0.04\,J$ for the bilayer $k_z=0$ channel).
```

**218.** FIND
```latex
This operator retains 0.9995, 0.9970, 0.9884 and 0.9681 of the norm at $t=0.25$, 0.30, 0.35 and 0.40, so $t\le0.35$ is the longest window inside the norm rule and is used for this lattice.
```
REPLACE
```latex
This operator retains 0.9995, 0.9970, 0.9884 and 0.9681 of the norm at $t=0.25$, 0.30, 0.35 and 0.40, and $t\le0.35$, by which the zone-boundary line has converged, is used for this lattice.
```

**219.** FIND
```latex
\caption{Window sensitivity and the norm rule. (a) Retained Hilbert--Schmidt norm of the production operators (\cref{eq:norm}), $x$ channel; markers: operators followed to $t=0.40$ ($10\times10$ square and $J_2/J_1=0.5$, $8\times8$ at $J_2/J_1=0.3$); dashed: the 98\,\% acceptance threshold. (b) Square Heisenberg 8$\times$8, PP-NQS: lowest line at X,
```
REPLACE
```latex
\caption{Window sensitivity and the norm rule. (a) Retained Hilbert--Schmidt norm of the production operators (\cref{eq:norm}), $x$ channel; markers: operators followed to $t=0.40$ ($10\times10$ square and $J_2/J_1=0.5$, $8\times8$ at $J_2/J_1=0.3$); dashed: the 95\,\% acceptance threshold. (b) Square Heisenberg 8$\times$8, PP-NQS: lowest line at X,
```

**220.** FIND
```latex
We therefore use $t\le0.30$ as the longest common production window. Longer records are used only as sensitivity tests unless their retained norm has been verified. The exceptions are $10\times10$ at $J_2/J_1=0.5$ and $8\times8$ at $0.3$ ($t\le0.40$, norm $96.5$ and $96.4\,\%$), and the $2\times10\times10$ bilayer ($t\le0.35$, norm about $96\,\%$). The $6\times6$ lattice at $J_2/J_1=0.5$ uses $t\le0.35$ (norm \NORMSIX).
```
REPLACE
```latex
We therefore use $t\le0.30$ by default. The longer windows listed at the start of this subsection stay inside the $95\,\%$ rule: the norm is $96.5$ and $96.4\,\%$ at $t=0.40$ ($10\times10$ at $J_2/J_1=0.5$, $8\times8$ at $0.3$), about $96\,\%$ at $t=0.35$ (bilayer) and \NORMSIX{} at $t=0.35$ ($6\times6$ at $J_2/J_1=0.5$).
```

**221.** FIND
```latex
The line is therefore converged in the window to about 0.01--0.02\,$J$ from $t\le0.30$ on.
```
REPLACE
```latex
The zone-boundary lines X and $(\pi/2,\pi/2)$ are converged in the window to about 0.01\,$J$ from $t\le0.30$ on; $(\pi,3\pi/4)$ and $(\pi/2,0)$ still drift downward, by 0.09 and 0.07\,$J$ between $t\le0.30$ and $t\le0.40$.
```

**222.** FIND
```latex
Over the other systems, compared between $t\le0.25$ and $t\le0.30$, the line moves by a median of 0.02--0.15\,$J$, in both directions and within the bootstrap errors.
```
REPLACE
```latex
For the other systems, the shifts between $t\le0.25$ and $t\le0.30$ quoted at the start of this subsection lie within the bootstrap errors.
```

**223.** FIND
```latex
$^{a}$Zone-boundary dip, the line at the zone-boundary partner minus $\omega(\pi,0)$: $(\pi/2,\pi/2)$ on $4\times4$ and $8\times8$, $(2\pi/3,\pi/3)$ on $6\times6$ (2.590(4)\,$J$) and $(3\pi/5,2\pi/5)$ on $10\times10$ (2.56(1)\,$J$); QMC on $8\times8$ gives $0.167\,J$~\cite{SandvikSingh2001}.}
```
REPLACE
```latex
$^{a}$Zone-boundary dip, the line at the zone-boundary partner minus $\omega(\pi,0)$: $(\pi/2,\pi/2)$ on $4\times4$ and $8\times8$, $(2\pi/3,\pi/3)$ on $6\times6$ (2.590(4)\,$J$) and $(3\pi/5,2\pi/5)$ on $10\times10$ (2.56(1)\,$J$); QMC on $8\times8$ gives $0.17\,J$~\cite{SandvikSingh2001} and $0.20\,J$~\cite{Shao2017}.}
```

**224.** FIND
```latex
On $2\times10\times10$ ($10\,500$ samples per channel, $(2C_{xx}+C_{zz})/3$) the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$). All momenta but two lie within $0.24\,J$ of QMC on $2\times20\times20$ sites \cite{Lohofer2015}, and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$, against $0.04\,J$ from QMC. At $(\pi/5,0,0)$, where $S(\mathbf k)=0.21$, the line is $0.57(34)\,J$ against $1.10\,J$. It depends on which tasks are pooled (between about $0.4$ and $1.0\,J$ at the same window), and the bootstrap replicas fall into two groups near $0.3$ and $1.0\,J$, so the quoted error understates the uncertainty. At $(4\pi/5,4\pi/5,\pi)$ the line is $0.88(37)\,J$ against $1.52\,J$; a second line at $1.90\,J$ carries $76\,\%$ of the weight, and the two lie within one frequency resolution ($\pi/t_{\max}\approx2.2\,J$).
```
REPLACE
```latex
On $2\times10\times10$ ($10\,500$ samples per channel, $(2C_{xx}+C_{zz})/3$) the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$, inside the $95\,\%$ rule). At $t=0.35$ the $k_z=\pi$ signal at M reaches $|C/C(\mathbf k,0)|=1.22(3)$, $7\sigma$ above the bound $|C(\mathbf k,t)|\le C(\mathbf k,0)$ of an exact correlator, and six further momenta exceed it by $2$--$4\sigma$. All momenta but two lie within $0.24\,J$ of QMC on $2\times20\times20$ sites \cite{Lohofer2015}, and the Goldstone line at $(\pi,\pi,\pi)$ is $0.07(1)\,J$, against $0.04\,J$ from QMC. At $(\pi/5,0,0)$, where $S(\mathbf k)=0.21$, the line is $0.57(34)\,J$ against $1.10\,J$. It depends on which tasks are pooled (between about $0.4$ and $1.0\,J$ at the same window), and the bootstrap replicas fall into two groups near $0.3$ and $1.0\,J$, so the quoted error understates the uncertainty. At $(4\pi/5,4\pi/5,\pi)$ the line is $0.88(37)\,J$ against $1.52\,J$; a second line at $1.90\,J$ carries $76\,\%$ of the weight, and the two lie within one frequency resolution ($\pi/t_{\max}\approx2.2\,J$).
```

**225.** FIND
```latex
$(2\pi/3,\pi/3)$ & 0.70 & 1.48(5) & 1.50(3) & 1.50 & 1.50(3) & 1.45, 2.10 & 1.66 & \\
$(\pi,0)$ & 0.80 & 0.94(4) & 0.93(3) & 0.92 & 0.93(4) & 0.78, 1.33 & 0.96 & \\
```
REPLACE
```latex
$(2\pi/3,\pi/3)$ & 0.70 & 1.48(5) & 1.50(3) & 1.50 & 1.50(3) & 1.43, 2.13 & 1.66 & \\
$(\pi,0)$ & 0.80 & 0.94(4) & 0.93(3) & 0.92 & 0.93(4) & 0.74, 1.33 & 0.96 & \\
```

**226.** FIND
```latex
$(\pi,\pi)$ & 4.95 & 0.49(1) & 0.48(1) & 0.48 & 0.52(1) & 0.50 & 0.51 & \\
```
REPLACE
```latex
$(\pi,\pi)$ & 4.95 & 0.49(1) & 0.48(1) & 0.48 & 0.52(1) & 0.47 & 0.51 & \\
```

**227.** FIND
```latex
\caption{$J_1$--$J_2$ model: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and from the symmetric matrix pencil on $t\le0.30$. Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole; for $0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (production). Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}. Bottom: $J_2/J_1=0.5$ on $10\times10$ along the same path, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.5\,\%$), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ and $0.55$ \cite{FerrariBecca2018} where it is digitized; the $S=1$ gap at M on the same lattice is $0.221(1)\,J$ \cite{ChenHeyl2024}; at M the near-zero pole, $X'=(0,\pi)$ equals X.}
```
REPLACE
```latex
\caption{$J_1$--$J_2$ model: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and from the symmetric matrix pencil on $t\le0.30$. Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole; for $0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (production). Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}. Bottom: $J_2/J_1=0.5$ on $10\times10$ along the same path, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.5\,\%$), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ and $0.55$ \cite{FerrariBecca2018} where it is digitized; the $S=1$ gap at M on the same lattice is $0.221(2)\,J$ \cite{ChenHeyl2024}; at M the lowest pole with at least $20\,\%$ of the weight, all three windows from the $t\le0.40$ task pool (other momenta: the $t\le0.30$ and $0.35$ columns pool all tasks that reach that time); $X'=(0,\pi)$ equals X.}
```

**228.** FIND
```latex
is the reference (\cref{fig:j1j2}h): M 0.49(1) / 0.48(1)\,$J$ (exact 0.50), X 0.94(4) / 0.93(3)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.48(5) / 1.50(3)\,$J$ (exact 1.45) at $t\le0.30$ / 0.35 (58 $xx$ and 58 $zz$ tasks, 116\,000 samples per channel); no weight at $\omega<0$. The spin-contaminated $\alpha=4$ state
```
REPLACE
```latex
is the reference (\cref{fig:j1j2}h): M 0.49(1) / 0.48(1)\,$J$ (exact 0.47), X 0.94(4) / 0.93(3)\,$J$ (exact 0.74), $(2\pi/3,\pi/3)$
1.48(5) / 1.50(3)\,$J$ (exact 1.43) at $t\le0.30$ / 0.35 (58 $xx$ and 58 $zz$ tasks, 116\,000 samples per channel); no weight at $\omega<0$. The spin-contaminated $\alpha=4$ state
```

**229.** FIND
```latex
exact levels at X (0.78 and 1.33\,$J$), which the window cannot separate. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
```
REPLACE
```latex
exact levels at X (0.74 and 1.33\,$J$), which the window cannot separate. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
```


## R3: regenerated figures (no grey, black references, 95 % line) and their captions

**230.** FIND
```latex
\includegraphics[width=\linewidth]{main/fig_lattices.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_lattices_v2.pdf}
```

**231.** FIND
```latex
\includegraphics[width=\linewidth]{main/fig_correlations_main_v4.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_correlations_main_v5.pdf}
```

**232.** FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy_v3.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy_v4.pdf}
```

**233.** FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_tdvp_vs_ppnqs.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{appendix/fig_tdvp_vs_ppnqs_v2.pdf}
```

**234.** FIND
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_tdvp_vs_literature_qmc_8x8.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_tdvp_vs_literature_qmc_8x8_v3.pdf}
```

**235.** FIND
```latex
(b) Lowest line along $\Gamma$--X--M--$\Gamma$ (rank-2 PSD-Prony, $t\le0.30$); stars: QMC magnon energies for $L=8$. (c, d) Lowest line at $(\pi,0)$ and $(\pi/2,\pi/2)$ against the fit window $t_{\max}$; solid line: QMC magnon energy for $L=8$, dotted: its $L\to\infty$ extrapolation (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b); windows beyond $t=0.30$ (shaded) are sensitivity tests only.}
```
REPLACE
```latex
(b) Lowest line along $\Gamma$--X--M--$\Gamma$ (rank-2 PSD-Prony, $t\le0.30$); stars: QMC magnon energies for $L=8$ (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b).}
```

**236.** FIND
```latex
\includegraphics[width=0.85\linewidth]{appendix/fig_tdvp_vs_ppnqs_timing_8x8.pdf}
```
REPLACE
```latex
\includegraphics[width=0.85\linewidth]{appendix/fig_tdvp_vs_ppnqs_timing_8x8_v2.pdf}
```

**237.** FIND
```latex
Shaded: beyond the production window.}
```
REPLACE
```latex
Dotted line: end of the production window, $t=0.30$.}
```

**238.** FIND
```latex
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b--d). The PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
```
REPLACE
```latex
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b). The PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
```

**239.** FIND
```latex
\includegraphics[width=1.0\linewidth]{main/fig_accuracy_row.pdf}
```
REPLACE
```latex
\includegraphics[width=1.0\linewidth]{main/fig_accuracy_row_v2.pdf}
```

**240.** FIND
```latex
(a)~PP-NQS against reference lines for the TFIM at $g_c$, the 2D Heisenberg model, the Heisenberg bilayer at $J_\perp=J$ (operator $10^{-6}+w_{10}$, \cref{app:sys-bilayer}) and the $J_1$--$J_2$ model at $J_2/J_1=0.2$, $0.3$ and $0.5$, with bootstrap errors. The shaded band marks deviations below $0.1\,J$; the inset shows the full range, including the TFIM lines up to $10\,J$.
```
REPLACE
```latex
(a)~PP-NQS against reference lines for the TFIM at $g_c$, the 2D Heisenberg model, the Heisenberg bilayer at $J_\perp=J$ (operator $10^{-6}+w_{10}$, \cref{app:sys-bilayer}) and the $J_1$--$J_2$ model at $J_2/J_1=0.2$, $0.3$ and $0.5$, with bootstrap errors. Dashed lines mark deviations of $\pm0.1\,J$; the inset shows the full range, including the TFIM lines up to $10\,J$.
```

**241.** FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_window_norm_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{appendix/fig_window_norm_v3.pdf}
```

**242.** FIND
```latex
\includegraphics[width=\linewidth]{TFIM/fig_tfim.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{TFIM/fig_tfim_v2.pdf}
```

**243.** FIND
```latex
\includegraphics[width=0.9\linewidth]{TFIM/fig_tfim_checks_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{TFIM/fig_tfim_checks_v3.pdf}
```

**244.** FIND
```latex
\includegraphics[width=0.9\linewidth]{bilayer-heis/fig_bilayer_8x8_sk.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{bilayer-heis/fig_bilayer_8x8_sk_v2.pdf}
```


## R4: conclusion paragraph on the real-time correlator (user 2026-12-02)

**245.** PASTE **Block B1** on new lines directly above the line
```latex
Because the stored operator depends only on the Hamiltonian, it can be contracted with improved variational states without repeating the propagation.
```
then, inside the pasted block:
FIND
```latex
\subsection{Protocol and its tests}
The protocol summarized in \cref{sec:th-spectra} rests on the following choices and tests.
% \subsubsection{Lowest line}
% Lowering the weight threshold of \cref{eq:band-selection} from 20 to 10\,\% selects a noise pole at X on the 8$\times$8 $J_1$--$J_2$ lattice at $J_2/J_1=0.2$.
\begin{itemize}
    \item \emph{Window:}
Unless stated otherwise, we fit through $t\le0.30$, the longest window that satisfies the norm rule for every operator. The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule; the TFIM bands, fitted to $t\le0.5$; and the $10\times10$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ and the $8\times8$ model at $J_2/J_1=0.3$, fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold (\cref{sec:res-protocol}). Each fit is checked against a shorter window.
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.15\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.03\,$J$ of zero for every system, so the two windows do not differ systematically on these lattices.
On the 10$\times$10 square lattice (106\,000 samples) the zone-boundary line is stable from $t\le0.30$ on: X is 2.47(5), 2.42(5) and 2.39(4)\,$J$ at $t\le0.30$, 0.35 and 0.40, after 2.36(24)\,$J$ at $t\le0.25$, and the zone-boundary momenta move by a median of 0.02--0.04\,$J$ between successive windows.
This operator retains 0.9995, 0.9970, 0.9884 and 0.9681 of the norm at $t=0.25$, 0.30, 0.35 and 0.40, so $t\le0.35$ is the longest window inside the norm rule and is used for this lattice.
For the other 10$\times$10 operators, the retained norm at $t=0.30$ is 0.9827 (bilayer) and 0.9944 ($J_2/J_1=0.5$). The $6\times6$ operator at $J_2/J_1=0.5$, fitted to $t\le0.35$, retains 0.9959 at $t=0.30$ and \NORMSIX{} at $t=0.35$.
\item \emph{Rank and window against exact dynamics}
On the 4$\times$4 $J_1$--$J_2$ lattice, we compare exact and PP-NQS signals on the same window grid and record the median error of the lowest line over all momenta.
On exact signals at $t\le0.25$, rank 2 is within 0.014\,$J$ ($J_2/J_1=0.2$) and 0.056\,$J$ ($J_2/J_1=0.5$).
On PP-NQS signals from trained 4$\times$4 states, the errors are 0.066 and 0.124\,$J$ at $t\le0.25$, falling to 0.037\,$J$ ($J_2/J_1=0.2$, $t\le0.30$) and 0.028\,$J$ ($J_2/J_1=0.5$, $t\le0.40$).
The short window therefore amplifies the small errors of the state.
At $t\le0.25$, rank 1 lies 0.08--0.18\,$J$ above the lowest line, and rank 3 is no better than rank 2.
The production window is therefore the longest one at which the operator retains its norm, $t\le0.30$ for most systems.
\item \emph{Comparison with an exact spectrum on 36 sites:}
On the 6$\times$6 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$, where the exact Lanczos spectrum is known~\cite{FerrariBecca2018}, the rank-2 lowest line on $t\le0.35$ agrees with the exact lowest level at M (0.48 against 0.50\,$J$) and at $(2\pi/3,\pi/3)$ (1.50 against 1.45\,$J$).
At X the exact spectrum has two lines, near 0.78 and 1.33\,$J$, and rank 2 returns 0.93\,$J$, between them; the exact spectrum fitted in the same way gives the same value (\cref{app:sys-j1j2-05}).
\item \emph{Damping:}
Fitting decaying poles ($\gamma\ge0$) to the same data moves the line down by 0.4--0.9\,$J$, because within less than one oscillation period (at $t\le0.30$ the zone-boundary line advances by $\omega t\approx2.9$\,rad) a width and a frequency cannot be separated.
On a finite lattice the exact signal contains only undamped lines (\cref{eq:lines}), and on the time-doubled data a damped line can enter only as a decaying--growing pair (\cref{sec:pencil}).
\item \emph{Other methods:}
Rank 3 and the symmetric matrix pencil (\cref{sec:pencil}), applied to the same bootstrap replicas, agree with rank 2 where one line carries most of the weight.
Where two lines share the weight, as between M and X in the $J_1$--$J_2$ model, they spread by up to 0.5\,$J$, and the momentum is reported as window-limited.
\end{itemize}
```
REPLACE
```latex
The primary output of PP-NQS is the real-time correlator $C(\mathbf k,t)$ itself, on periodic lattices up to $30\times30$ and, for the frustrated $J_1$--$J_2$ model, up to $10\times10$.
Only the ground state is treated variationally: the operator is evolved under the full Hamiltonian, with second-order Trotter steps and a monitored truncation, and contracted with a translation- and point-group-symmetric neural-network state, so that neither an ansatz for the excited states nor an analytic continuation is required.
Because the output is a time signal, it can be compared directly with exact dynamics, as on the $6\times6$ lattice at $J_2/J_1=0.5$ (\cref{app:exact6}).
This complements the established routes.
Excitation-ansatz VMC builds spectra in a chosen basis of projected two-spinon states on a parton wavefunction and does not produce a time signal~\cite{FerrariBecca2018}; QMC samples imaginary time, so real-frequency spectra require an ill-posed analytic continuation~\cite{JarrellGubernatis1996,Shao2017}, and frustration introduces a sign problem~\cite{TroyerWiese2005}; time-dependent VMC yields a real-time signal, but its variational error accumulates with time, as our comparisons on $4\times4$ and $8\times8$ show (\cref{app:tdvp4,app:tdvp}); and matrix-product-state methods give controlled real-time correlators on cylinders of modest width~\cite{WhiteFeiguin2004,Verresen2018}.
The price of the operator route is the time window: the growth of the Pauli expansion limits the propagated signals to $t\approx0.40$--$0.50$ on a single node, so the bands are obtained from a positive-semidefinite fit rather than read off directly, and lines closer than $\pi/t_{\max}$ are not separated.
We are therefore extending the signals to longer windows, by splitting the propagated operator over several nodes (\cref{app:split}), which would separate lines that the present windows cannot.
```

**246.** INSERT on new lines directly above the line
```latex
When a single node cannot hold $W(t)$, the stored operator at a time $t_0$ is split by a hash of the string into $k$ parts, $W(t_0)=\sum_{i=1}^kW_i(t_0)$, and each part is propagated on its own node.
```
the text
```latex
\label{app:split}
```


## R5: second-review fixes (user decisions of 3 Dec)

**247.** INSERT on new lines directly above the line
```latex
\crefname{algorithm}{Algorithm}{Algorithms}
```
the text
```latex
\crefname{figure}{Fig.}{Figs.}\Crefname{figure}{Figure}{Figures}
\crefname{table}{Table}{Tables}\Crefname{table}{Table}{Tables}
\crefname{section}{Sec.}{Secs.}\Crefname{section}{Section}{Sections}
\crefname{subsection}{Sec.}{Secs.}\Crefname{subsection}{Section}{Sections}
\crefname{subsubsection}{Sec.}{Secs.}\Crefname{subsubsection}{Section}{Sections}
\crefname{equation}{Eq.}{Eqs.}\Crefname{equation}{Equation}{Equations}
```

**248.** FIND
```latex
We introduce Pauli propagation with neural quantum states (PP-NQS), which combines Pauli propagation of spin operators with Monte Carlo evaluation of their expectation values in a fixed, symmetry-adapted neural quantum state (NQS) representation of the ground state.
```
REPLACE
```latex
We introduce Pauli propagation with neural quantum states (PP-NQS), which combines Pauli propagation of spin operators with Monte Carlo evaluation of their expectation values in a fixed neural quantum state (NQS) representation of the ground state.
```

**249.** FIND
```latex
At the strongest frustration studied, PP-NQS follows the exact $6\times6$ signal, and on $10\times10$ the spectral weight at $(\pi,\pi)$ lies near zero frequency, with a first spectral moment of at most $0.46(3)\,J$, consistent with a small or vanishing gap at $(\pi,\pi)$.
```
REPLACE
```latex
At the strongest frustration studied, PP-NQS follows the exact $6\times6$ signal, and on $10\times10$ the spectral weight at $(\pi,\pi)$ lies near zero frequency, with a first spectral moment of $0.46(3)\,J$, an upper bound on the lowest excitation, consistent with a gap at $(\pi,\pi)$ that vanishes with increasing system size.
```

**250.** FIND
```latex
Across these systems, we examine the square-lattice zone-boundary anomaly, the acoustic and optical modes of the bilayer, and frustration-induced changes in the \(J_1\)–\(J_2\) spectrum. PP-NQS reproduces the main features seen in available benchmarks and, at \(J_2/J_1=0.5\), finds the spectral weight at \(M\) near zero frequency, consistent with a small or vanishing gap; the first spectral moment bounds the lowest excitation from above, while the present windows do not resolve the gap itself.
```
REPLACE
```latex
Across these systems, we examine the square-lattice zone-boundary anomaly, the acoustic and optical modes of the bilayer, and frustration-induced changes in the \(J_1\)–\(J_2\) spectrum. PP-NQS reproduces the main features seen in available benchmarks and, at \(J_2/J_1=0.5\), finds the spectral weight at \(M\) near zero frequency, consistent with a gap that vanishes with increasing system size; the first spectral moment bounds the lowest excitation from above, while the present windows do not resolve the gap itself.
```

**251.** FIND
```latex
In the symmetry-projected RBM used here, each hidden unit is connected to every site through a lattice-spanning filter, allowing the ansatz to support volume-law entanglement~\cite{DengLiDasSarma2017}.
```
REPLACE
```latex
In the translation-symmetric RBM used here, each hidden unit is connected to every site through a lattice-spanning filter, allowing the ansatz to support volume-law entanglement~\cite{DengLiDasSarma2017}.
```

**252.** FIND
```latex
We impose these remaining spatial quantum numbers by projecting onto a one-dimensional irreducible representation \(\chi\),
```
REPLACE
```latex
For most of the Heisenberg states, we impose these remaining spatial quantum numbers by projecting onto a one-dimensional irreducible representation \(\chi\),
```

**253.** FIND
```latex
Hereafter, \(\psi\) denotes the projected state, including the pair-product factor when present.
```
REPLACE
```latex
Hereafter, \(\psi\) denotes the variational state, including the projection and the pair-product factor where they are used; the states without point-group projection are listed in \cref{sec:pg}.
```

**254.** FIND
```latex
It does not, however, bound the error in a particular correlator, so we also compare results obtained with different values of $\varepsilon$ and $w$ (\cref{sec:pp}).
```
REPLACE
```latex
It does not, however, bound the error in a particular correlator, so for some of the systems we also compare results obtained with different weight caps $w$ (\cref{sec:pp}).
```

**255.** FIND
```latex
The state is checked through its energy, variance, and \(\langle S^2\rangle\) on independent samples and required to satisfy the acceptance criteria of \cref{sec:vmc}, while the operator evolution is tested through its discarded Hilbert--Schmidt weight and convergence with the truncation parameters (\cref{tab:norm}).
```
REPLACE
```latex
The state is checked through its energy, variance, and \(\langle S^2\rangle\) on independent samples and required to satisfy the acceptance criteria of \cref{sec:vmc}, while the operator evolution is monitored through its discarded Hilbert--Schmidt weight (\cref{tab:norm}).
```

**256.** FIND
```latex
  & $10\times10$ / -- & $\omega(\pi,0)$ & $\le0.88(8)$ & $(0.44;\ 0.36)^{d}$ & VMC at 0.45; 0.55 \cite{FerrariBecca2018} \\
```
REPLACE
```latex
  & $10\times10$ / -- & $\omega(\pi,0)$ & $0.88(8)$ & $(0.44;\ 0.36)^{d}$ & VMC at 0.45; 0.55 \cite{FerrariBecca2018} \\
```

**257.** FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(43)$ & $0.221(2)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
 & $10\times10$ / -- & $\langle\omega\rangle_{\rm M}$ (first moment) & $\le0.46(3)$ & -- & \\
```
REPLACE
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, soft mode & $0.09(5)$ & $0.221(2)^{f}$; $0.216(3)$ & NQS, $S=1$ gap \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020} \\
 & $10\times10$ / -- & $\langle\omega\rangle_{\rm M}$ (first moment, bounds lowest line) & $0.46(3)$ & -- & \\
```

**258.** FIND
```latex
\caption{Comparison of PP-NQS with published results. Frequencies are in units of $J$ (or $J_1$ for the $J_1$--$J_2$ model), obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$, $t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$; the TFIM gap from rank 1 over $t\le0.5$; values give upper bounds where a momentum is window-limited, see \cref{sec:res-extraction}).
```
REPLACE
```latex
\caption{Comparison of PP-NQS with published results. Frequencies are in units of $J$ (or $J_1$ for the $J_1$--$J_2$ model), obtained from the rank-2 PSD-Prony over $t\le0.30$ ($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$, $t\le0.40$ for the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$; the TFIM gap from rank 1 over $t\le0.5$; at window-limited momenta the line still moves with the window, see \cref{sec:res-extraction}; the $30\times30$ TFIM gap is an upper bound, \cref{app:tfim-res}).
```

**259.** FIND
```latex
Exact diagonalization spectra on the same lattice are our exact benchmarks. Variational Monte Carlo (VMC) spectra on $22\times22$~\cite{FerrariBecca2018} are approximate and belong to a larger lattice; we use them as a qualitative guide to the band shape, not as reference values.
```
REPLACE
```latex
Exact spectra of the same lattices, from our Lanczos diagonalization on $4\times4$ and from Ref.~\cite{FerrariBecca2018} on $6\times6$ at $J_2/J_1=0.5$, are our exact benchmarks. Variational Monte Carlo (VMC) spectra on $22\times22$~\cite{FerrariBecca2018} are approximate and belong to a larger lattice; we use them as a qualitative guide to the band shape, not as reference values.
```

**260.** FIND
```latex
Three momenta are not fitted as lines: $(0,\pi/2)$ is window-limited, $(0,\pi/4)$ is not resolved, and at $M$ the weight lies in a pole near zero frequency. Next to \(\Gamma\), where the weight is small, the \((\pi/4,\pi/4)\) PP-NQS line lies \(0.19(10)\,J\) below the corresponding \(22\times22\) VMC value (\cref{fig:bands-frustrated}b); the difference in lattice size may contribute to this offset. 
```
REPLACE
```latex
Three momenta are not fitted as lines: $(0,\pi/2)$ is window-limited, $(0,\pi/4)$ is sampling-limited, and at $M$ the weight lies in a pole near zero frequency. Next to \(\Gamma\), where the weight is small, the \((\pi/4,\pi/4)\) PP-NQS line lies \(0.19(10)\,J\) below the corresponding \(22\times22\) VMC value (\cref{fig:bands-frustrated}b); the difference in lattice size may contribute to this offset. 
```

**261.** FIND
```latex
On the $6\times6$ lattice, the PP-NQS lines agree at eight of nine momenta, within $1.3$ combined standard errors, with the exact signal rebuilt from the Lanczos spectrum of Ref.~\cite{FerrariBecca2018} and fitted over the same window; the exact Lanczos energies at $M$ and $(2\pi/3,\pi/3)$ are $0.47$ and $1.43\,J$, against $0.48(1)$ and $1.50(3)\,J$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
```
REPLACE
```latex
On the $6\times6$ lattice, the PP-NQS lines agree at eight of nine momenta, within $1.3$ combined standard errors, with the exact signal rebuilt from the Lanczos spectrum of Ref.~\cite{FerrariBecca2018} and fitted over the same window; at the ninth, M, PP-NQS lies $0.04\,J$ below that fit and closer to the Lanczos level; the exact Lanczos energies at $M$ and $(2\pi/3,\pi/3)$ are $0.47$ and $1.43\,J$, against $0.48(1)$ and $1.50(3)\,J$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
```

**262.** FIND
```latex
On $10\times10$, the variational energy is $0.24\,\%$ above the reference of Ref.~\cite{NomuraImada2021}, and $\langle S^2\rangle=0.02$ indicates a near-singlet state. As the fitting window widens, the lines along the $k_x=\pi$ edge shift downward, consistent with a diminishing short-window bias. We therefore use $t\le0.40$, although the propagated operator retains $96.5\,\%$ of its norm, below our usual $98\,\%$ threshold. Between $t\le0.35$ and $t\le0.40$, no line with $S(\mathbf k)\ge0.7$ other than M shifts by more than $0.06\,J$.  Results for all momenta and the three fitting windows are listed in \cref{tab:app-j1j2-05}.
```
REPLACE
```latex
On $10\times10$, the variational energy is $0.24\,\%$ above the reference of Ref.~\cite{NomuraImada2021}, and $\langle S^2\rangle=0.02$ indicates a near-singlet state. As the fitting window widens, the lines along the $k_x=\pi$ edge shift downward, consistent with a diminishing short-window bias. We therefore use $t\le0.40$, where the propagated operator retains $96.5\,\%$ of its norm, inside the $95\,\%$ rule of \cref{sec:res-protocol}. Between $t\le0.35$ and $t\le0.40$, no line with $S(\mathbf k)\ge0.7$ other than M shifts by more than $0.06\,J$.  Results for all momenta and the three fitting windows are listed in \cref{tab:app-j1j2-05}.
```

**263.** FIND
```latex
Along the zone boundary between X and M and on the diagonal approaching M, the \(10\times10\) PP-NQS lines lie between or within $2.3\sigma$ of the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\); at X the line, $0.88(8)\,J$, lies well above both. These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is not determined: it moves from $0.23(11)$ to $0.19(15)$ and $0.09(43)\,J$ for $t\le0.30$, $0.35$ and $0.40$, and at $t\le0.40$ the bootstrap replicas split into a group near $0.1\,J$ and one near $1.1\,J$ (\cref{tab:app-j1j2-05}). The fit-free first moment gives an upper bound of $0.46(3)\,J$ (\cref{eq:spectral-centroid}), above the same-lattice $S=1$ gap, $0.221(2)\,J$ from NQS~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}). The window $t\le0.40$ cannot resolve frequencies this small.
A separate truncation test on \(6\times6\) at this coupling shifts the \(M\)-point line from \(0.48(1)\,J\) with \(w=10\), in agreement with the exact value, to \(0.37(5)\,J\) with \(w=8\) (\(t\le0.35\)); truncation may therefore also contribute to the downward drift of the \(10\times10\) pole.
```
REPLACE
```latex
Along the zone boundary between X and M and on the diagonal approaching M, the \(10\times10\) PP-NQS lines lie between or within $2.3\sigma$ of the \(22\times22\) VMC dispersions at \(J_2/J_1=0.45\) and \(0.55\); at X the line, $0.88(8)\,J$, lies well above both. These curves provide qualitative context: both the coupling and lattice size differ (\cref{fig:bands-frustrated}d, \cref{tab:compare}). At $M$, most spectral weight lies near $\omega=0$. The lowest pole is a soft mode, $0.09(5)\,J$ at $t\le0.40$, below the same-lattice $S=1$ gap, $0.221(2)\,J$ from NQS~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020}, which this window cannot resolve (\cref{tab:compare}, footnote $f$). The fit-free first moment, $0.46(3)\,J$ (\cref{eq:spectral-centroid}), bounds the lowest excitation from above. The closing of the gap is a statement about system size: on $6\times6$ the M line is $0.48(1)\,J$, on $10\times10$ the weight moves to near zero frequency, and $S(\mathrm M)/N$ decreases roughly as $1/L$ (\cref{fig:fss}d), consistent with the same-lattice gaps of Ref.~\cite{ChenHeyl2024}, $0.470\,J$ on $6\times6$ and $0.221\,J$ on $10\times10$.
A separate truncation test on \(6\times6\) at this coupling shifts the \(M\)-point line from \(0.48(1)\,J\) with \(w=10\), in agreement with the exact value, to \(0.37(5)\,J\) with \(w=8\) (\(t\le0.35\)); truncation may therefore also contribute to the low value of the \(10\times10\) soft mode.
```

**264.** FIND
```latex
At $X$, the line is window-limited and provides an upper bound: it shifts downward as the window widens. Previous finite-lattice studies place the lowest triplet near $0.6\,J$ on $8\times8$ and $0.49\,J$ on $12\times12$, with a weight that decreases with system size~\cite{NomuraImada2021}. The available data do not separate window and finite-size effects (\cref{app:sys-j1j2-05}).
```
REPLACE
```latex
At $X$, the line is window-limited: it shifts downward as the window widens, from $0.97(9)$ to $0.94(7)$ and $0.88(8)\,J$ (\cref{tab:app-j1j2-05}). Previous finite-lattice studies place the lowest triplet near $0.6\,J$ on $8\times8$ and $0.49\,J$ on $12\times12$, with a weight that decreases with system size~\cite{NomuraImada2021}. The available data do not separate window and finite-size effects (\cref{app:sys-j1j2-05}).
```

**265.** FIND
```latex
The extracted \(X\)-point energy decreases across the studied couplings, from \(1.35(18)\,J\) at \(J_2/J_1=0.2\) and \(1.13(7)\,J\) at \(0.3\) on \(8\times8\), to at most \(0.88(8)\,J\) at \(0.5\) on \(10\times10\) (\cref{fig:bands-frustrated}).
The first two values differ by \(1.1\sigma\); the last is a window-limited upper bound from a different lattice size. Together, the results are consistent with softening, but they do not isolate the effects of coupling and system size.
```
REPLACE
```latex
The extracted \(X\)-point energy decreases across the studied couplings, from \(1.35(18)\,J\) at \(J_2/J_1=0.2\) and \(1.13(7)\,J\) at \(0.3\) on \(8\times8\), to \(0.88(8)\,J\) at \(0.5\) on \(10\times10\) (\cref{fig:bands-frustrated}).
The first two values differ by \(1.1\sigma\); the last is a window-limited line, still decreasing with the window, on a different lattice size. Together, the results are consistent with softening, but they do not isolate the effects of coupling and system size.
```

**266.** FIND
```latex
Evolving the state with the time-dependent variational principle requires a tenfold smaller time step, is sensitive to the regularizer, and, at matched sample counts on $8\times8$, costs 6--10 times more than PP-NQS through $t=0.30$ and 2--5 times more through $t=0.40$, where the PP-NQS contraction grows faster (\cref{app:tdvp}).
Thus, NQS is the practically more feasible contraction state for two-dimensional tori, with QMC providing a reference where the model is sign-problem-free.
```
REPLACE
```latex
Evolving the state with the time-dependent variational principle (TDVP) instead requires a tenfold smaller time step and is sensitive to the regularizer.
At matched sample counts on $8\times8$, it costs 6--10 times more than PP-NQS through $t=0.30$; through $t=0.40$ the factor falls to 2--5, because the PP-NQS contraction cost grows with the Pauli expansion, whereas the TDVP cost per step stays nearly constant (\cref{app:tdvp}).
The TDVP error, however, also grows with time: the evolved state loses fidelity with the exact evolution, and the correlators inherit this error.
On $4\times4$, by $t=0.40$, the fidelity falls to $0.97$ at $J_2/J_1=0$ and $0.82$ at $0.5$ (exact sums), and the RMS error of the TDVP correlators grows to $0.02$--$0.04$ and about $0.055$, while that of PP-NQS stays at its sampling level of $0.010$ (\cref{app:tdvp4}).
PP-NQS keeps the state fixed, and its time-dependent error, the truncation, is monitored through the discarded norm (\cref{tab:norm}).
On sign-problem-free lattices, the stored $W(t)$ could also be contracted with projector QMC instead of an NQS; we leave this to future work.
For both the sign-problem-free and the frustrated models studied here, the NQS is therefore the more practical contraction state on two-dimensional tori.
```

**267.** FIND
```latex
Since the network respects the translations and point-group symmetries of the torus, propagating the operator from one source site gives the dynamical structure factor at every momentum.
```
REPLACE
```latex
Since the network respects the translation symmetry of the torus, propagating the operator from one source site gives the dynamical structure factor at every momentum.
```

**268.** FIND
```latex
For the sign-problem-free models, PP-NQS gives accurate lowest-excitation bands.
```
REPLACE
```latex
For the sign-problem-free models, PP-NQS gives accurate lowest-excitation bands: their shape and the zone-boundary dip agree with QMC on the same lattice, and the absolute energies lie within $0.1$--$0.2\,J$ of it.
```

**269.** FIND
```latex
The variational state represents the sign structure, and the phases are summed directly. At $J_2/J_1=0.5$, where, to our knowledge, no large-lattice excitation spectrum has been published, the pair-product state follows the exact $6\times6$ signal: its lines agree with the exact signal fitted over the same window at eight of nine momenta, and lie within $0.01$ and $0.07\,J$ of the exact Lanczos energies at $M$ and $(2\pi/3,\pi/3)$.
On $10\times10$, the band lies between or near the $22\times22$ variational spectra at the neighboring couplings $J_2/J_1=0.45$ and $0.55$ along the zone boundary.
At $X$, the line is $0.88(8)\,J$ and still decreases as the window widens. At $M$, most spectral weight lies near zero frequency, and the lowest pole is not determined by the window $t\le0.40$. The fit-free first moment gives an upper bound of $0.46(3)\,J$, above the same-lattice $S=1$ gap of $0.22\,J$~\cite{ChenHeyl2024}; resolving the gap directly would require a longer propagation window.
Together with the roughly $1/L$ decrease of $S(\mathrm M)/N$ (\cref{fig:fss}d), the weight near zero frequency is consistent with a small or vanishing gap at this coupling. 
At this coupling, resolving the low-energy spectrum on larger lattices will require both a longer propagation window and an improved ground state.
```
REPLACE
```latex
The variational state represents the sign structure, and the phases are summed directly. At $J_2/J_1=0.5$, where, to our knowledge, no large-lattice excitation spectrum has been published, the pair-product state follows the exact $6\times6$ signal: its lines agree with the exact signal fitted over the same window at eight of nine momenta (at M it lies $0.04\,J$ below), and lie within $0.01$ and $0.07\,J$ of the exact Lanczos energies at $M$ and $(2\pi/3,\pi/3)$.
On $10\times10$, the band lies between or near the $22\times22$ variational spectra at the neighboring couplings $J_2/J_1=0.45$ and $0.55$ along the zone boundary (except at X).
At $X$, the line is $0.88(8)\,J$ and still decreases as the window widens. At $M$, most spectral weight lies near zero frequency, in a soft mode below the resolution of the window. The fit-free first moment gives an upper bound of $0.46(3)\,J$, above the same-lattice $S=1$ gap of $0.22\,J$~\cite{ChenHeyl2024}.
Together with the roughly $1/L$ decrease of $S(\mathrm M)/N$ (\cref{fig:fss}d), the weight near zero frequency is consistent with a gap that vanishes with increasing system size at this coupling. 
At this coupling, larger lattices will also require an improved ground state.
```

**270.** FIND
```latex
Only the ground state is treated variationally: the operator is evolved under the full Hamiltonian, with second-order Trotter steps and a monitored truncation, and contracted with a translation- and point-group-symmetric neural-network state, so that neither an ansatz for the excited states nor an analytic continuation is required.
```
REPLACE
```latex
Only the ground state is treated variationally: the operator is evolved under the full Hamiltonian, with second-order Trotter steps and a monitored truncation, and contracted with a translation-symmetric neural-network state, so that neither an ansatz for the excited states nor an analytic continuation is required.
```

**271.** FIND
```latex
Excitation-ansatz VMC builds spectra in a chosen basis of projected two-spinon states on a parton wavefunction and does not produce a time signal~\cite{FerrariBecca2018}; QMC samples imaginary time, so real-frequency spectra require an ill-posed analytic continuation~\cite{JarrellGubernatis1996,Shao2017}, and frustration introduces a sign problem~\cite{TroyerWiese2005}; time-dependent VMC yields a real-time signal, but its variational error accumulates with time, as our comparisons on $4\times4$ and $8\times8$ show (\cref{app:tdvp4,app:tdvp}); and matrix-product-state methods give controlled real-time correlators on cylinders of modest width~\cite{WhiteFeiguin2004,Verresen2018}.
The price of the operator route is the time window: the growth of the Pauli expansion limits the propagated signals to $t\approx0.40$--$0.50$ on a single node, so the bands are obtained from a positive-semidefinite fit rather than read off directly, and lines closer than $\pi/t_{\max}$ are not separated.
```
REPLACE
```latex
Excitation-ansatz VMC builds spectra in a chosen basis of projected two-spinon states on a parton wavefunction and does not produce a time signal~\cite{FerrariBecca2018}; QMC samples imaginary time, so real-frequency spectra require an ill-posed analytic continuation~\cite{JarrellGubernatis1996,Shao2017}, and frustration introduces a sign problem~\cite{TroyerWiese2005}; time-dependent VMC yields a real-time signal, but its variational error accumulates with time and is larger for the frustrated model (on $4\times4$, with exact sums, the fidelity with exact evolution falls to $0.97$ at $J_2/J_1=0$ and $0.82$ at $0.5$ by $t=0.40$, \cref{app:tdvp4}), and on $8\times8$ it needs a tenfold smaller time step and depends on the regularizer (\cref{app:tdvp}); and matrix-product-state methods give controlled real-time correlators on cylinders of modest width~\cite{WhiteFeiguin2004,Verresen2018}.
The price of the operator route is the time window: the growth of the Pauli expansion limits the propagated signals to $t\approx0.35$--$0.50$ on a single node, so the bands are obtained from a positive-semidefinite fit rather than read off directly, and lines closer than $\pi/t_{\max}$ are not separated.
```

**272.** FIND
```latex
All production states lie in the trivial representation $A_1$.
```
REPLACE
```latex
All projected states lie in the trivial representation $A_1$. The TFIM states, the square-lattice states on $6\times6$ and $8\times8$, and the 16-site state at $J_2/J_1=0.2$ are translation-symmetric only, without point-group projection.
```

**273.** FIND
```latex
(b) V-score of every production ground state of this work (one color and marker per model), median of the last 100 iterations (open: $2\times10\times10$ bilayer, from its independent check); bar: 16--84\,\% range over those iterations; open diamonds: Ref.~\cite{NomuraImada2021} on the same lattices (VarBench). All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```
REPLACE
```latex
(b) V-score of 15 production ground states (the $30\times30$ TFIM state is not shown) (one color and marker per model), median of the last 100 iterations (open: $2\times10\times10$ bilayer, from its independent check); bar: 16--84\,\% range over those iterations; open diamonds: Ref.~\cite{NomuraImada2021} on the same lattices (VarBench). All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```

**274.** FIND
```latex
\Cref{fig:app-varE}b gives it for all 21 production states.
```
REPLACE
```latex
\Cref{fig:app-varE}b gives it for 15 of the production states.
```

**275.** FIND
```latex
increasing quality: on the 6$\times$6 square lattice, $\alpha=2$, 4, 8, 16 lie on a straight line in $E$
```
REPLACE
```latex
increasing quality: on the 6$\times$6 square lattice, separately trained projected RBMs with $\alpha=2$, 4, 8 and 16 ($\Delta E/|E|=+0.075$, $+0.033$, $+0.019$ and $+0.009\,\%$ at $\Var E/N=0.045$, 0.026, 0.015 and 0.010, independent checks with 20\,000 samples) lie on a straight line in $E$
```

**276.** FIND
```latex
We therefore fix \(\delta t=0.05\) in the production calculations and assess truncation convergence independently by varying \(\varepsilon\) and \(w\). Because truncation is applied after each elementary rotation, convergence in \(\delta t\) and \(\varepsilon\) must otherwise be performed jointly.
```
REPLACE
```latex
We therefore fix \(\delta t=0.05\) in the production calculations and, for some of the systems, test the truncation separately by varying \(w\). Because truncation is applied after each elementary rotation, convergence in \(\delta t\) and \(\varepsilon\) must otherwise be performed jointly.
```

**277.** FIND
```latex
With millions of discarded strings this bound is valid but far too loose to be useful, and the truncation is converged empirically.
```
REPLACE
```latex
With millions of discarded strings this bound is valid but far too loose to be useful, and for some of the systems the truncation is instead tested empirically.
```

**278.** FIND
```latex
The truncation error is therefore measured directly, by comparing weight caps $w=6$, 8 and 10 at fixed cutoff.
```
REPLACE
```latex
For some of the systems the truncation error is therefore measured directly, by comparing weight caps at fixed cutoff: $w=6$ and 8 for the TFIM and the square lattice, and $w=8$ and 10 for the 16-site bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$.
```

**279.** FIND
```latex
The relative statistical error of $C(\mathbf k,t)/C(\mathbf k,0)$ is therefore at most $\sqrt{N/(N_sS(\mathbf k))}$, again independent of $t$.
```
REPLACE
```latex
The relative statistical error of $C(\mathbf k,t)/C(\mathbf k,0)$ is therefore at most $\sqrt{N/(N_{\mathrm{eff}}S(\mathbf k))}$, again independent of $t$.
```

**280.** FIND
```latex
Second, the error is smallest where $S(\mathbf k)$ is large, near $(\pi,\pi)$ in N\'eel-ordered phases.
```
REPLACE
```latex
Second, the error is smallest where $S(\mathbf k)$ is large, near $(\pi,\pi)$ in N\'eel-ordered phases. These per-sample statements refer to $K_j$ evaluated at every site; with one site per orbit (\cref{sec:orbit}), as in the production runs, the mean is unchanged, but the per-sample momentum estimator is no longer the local estimator of a single operator, so $K_\Gamma$ vanishes on average rather than in every sample.
```

**281.** FIND
```latex
\caption{PP-NQS contraction at one output time $t$ ($x$ channel). For the $z$ channel the extra flip at $j$ is replaced by the factor $(\sigma\oplus F)_j$.}
```
REPLACE
```latex
\caption{PP-NQS contraction at one output time $t$ ($x$ channel). For the $z$ channel the extra flip at $j$ is replaced by the factor $(\sigma\oplus F)_j$. Shown for the plain RBM; for projected states each ratio is the weighted sum of \cref{eq:pratio}, the pair product adds the determinant ratio of \cref{eq:mdl}, and only one representative site per orbit is evaluated (\cref{sec:orbit}).}
```

**282.** FIND
```latex
For an exact ground state the first moment is an upper bound on the lowest line that carries weight at $\mathbf k$; on the $10\times10$ lattice at $J_2/J_1=0.5$ the initial slope of ${\rm Im}\,C(\mathrm M,t)$ gives $\le0.46(3)\,J$ at M. The rank-1 frequency therefore follows a spectral average rather than
```
REPLACE
```latex
The rank-1 frequency therefore follows a spectral average rather than
```

**283.** FIND
```latex
a continuum or another band.
```
REPLACE
```latex
a continuum or another band. For an exact ground state all $w_n\ge0$ and $\omega_n\ge0$, so the first moment is an upper bound on the lowest line that carries weight at $\mathbf k$, and hence on the lowest excitation at $\mathbf k$; on the $10\times10$ lattice at $J_2/J_1=0.5$ the initial slope of ${\rm Im}\,C(\mathrm M,t)$ gives $\overline{\omega}(\mathrm M)=0.46(3)\,J$, an upper bound up to the error of the variational state.
```

**284.** FIND
```latex
$7$--$9\,\%$ lower
```
REPLACE
```latex
$7$--$12\,\%$ lower (series $9\,\%$, QMC $10$--$12\,\%$, neutron scattering $7(1)\,\%$; \cref{tab:compare})
```

**285.** FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_tdvp_vs_ppnqs_v2.pdf}
\caption{TDVP-NQS and PP-NQS on $4\times4$, with the state, time step and sampling budget of \cref{app:tdvp4}; error bars from bootstrapping the four runs. (a,b) RMS error of $C^{zz}_j(t)$ relative to exact evolution at $J_2/J_1=0$ and $0.5$. Filled symbols show sampled calculations, open dotted symbols show exact sums, and open squares show exact-sum PP-NQS at its production step $\delta t=0.05$. (c) Infidelity of the TDVP state relative to exact evolution. (d,e) Lowest rank-2 line extracted through $t\le0.40$. Open diamonds show the exact Lanczos energies, horizontal bars show the same fit applied to the exact signal, and the remaining symbols show the two sampled methods. At \((\pi/2,0)\), even the rank-2 fit to the exact signal differs from the Lanczos energy, indicating that \(t\le0.40\) is too short to resolve this excitation on the 16-site lattice.
```
REPLACE
```latex
\includegraphics[width=\linewidth]{appendix/fig_tdvp_vs_ppnqs_v3.pdf}
\caption{TDVP-NQS and PP-NQS on $4\times4$, with the state, time step and sampling budget of \cref{app:tdvp4}; error bars from bootstrapping the four runs. (a,b) RMS error of $C^{zz}_j(t)$ relative to exact evolution at $J_2/J_1=0$ and $0.5$. Filled symbols show sampled calculations, open dotted symbols show exact sums, and open squares show exact-sum PP-NQS at its production step $\delta t=0.05$. (c) Infidelity of the TDVP state relative to exact evolution (filled: four sampled runs; open: exact sums). (d,e) Lowest rank-2 line extracted through $t\le0.40$. Open diamonds show the exact Lanczos energies, horizontal bars show the same fit applied to the exact signal, and the remaining symbols show the sampled methods (dark grey triangles: TDVP-NQS with the signal-to-noise-regularized driver). At \((\pi/2,0)\), even the rank-2 fit to the exact signal differs from the Lanczos energy, indicating that \(t\le0.40\) is too short to resolve this excitation on the 16-site lattice.
```

**286.** FIND
```latex
The TDVP integration step is determined from the exact-sum calculation (\cref{fig:tdvp-dt}). At $t=0.30$, the fidelity with exact evolution is $0.98$ for both $\delta t=0.005$ and $0.0025$, showing that $\delta t=0.005$ is converged with respect to the RK4 step. The corresponding fidelities at $\delta t=0.01$, $0.02$, $0.025$, and $0.05$ are $0.97$, $0.83$, $0.52$, and $0.15$. At the larger steps, most of the loss occurs during the first step and is accompanied by an abrupt change in the energy, which exact evolution conserves (see \ref{fig:tdvp-dt}).
```
REPLACE
```latex
The TDVP integration step is determined from the exact-sum calculation (\cref{fig:tdvp-dt}). At $t=0.30$, the fidelity with exact evolution is $0.98$ for both $\delta t=0.005$ and $0.0025$, showing that $\delta t=0.005$ is converged with respect to the RK4 step. The corresponding fidelities at $\delta t=0.01$, $0.02$, $0.025$, and $0.05$ are $0.97$, $0.83$, $0.52$, and $0.15$. At the larger steps, most of the loss occurs during the first step and is accompanied by an abrupt change in the energy, which exact evolution conserves (\cref{fig:tdvp-dt}b).
```

**287.** FIND
```latex
The TDVP fidelity $F(t)=|\langle\psi_{\rm exact}(t)|\psi_{\rm TDVP}(t)\rangle|^2$, whose initial value contains the ground-state infidelity, decreases from $0.99999$ to $0.981$ at $t=0.30$ and $0.971$ at $t=0.40$ for $J_2/J_1=0$, and from $0.9966$ to $0.866$ and $0.821$ at $J_2/J_1=0.5$; nearly the same loss is obtained with exact sums, so it is predominantly systematic. In one of the four sampled runs at $J_2/J_1=0.5$, the standard driver becomes unstable between $t=0.10$ and $0.15$ and the regularized driver between $t=0.20$ and $0.25$, with energy changes of $26\,\%$ and $31\,\%$, and both reach only $F=0.64$--$0.70$ at $t=0.40$.
```
REPLACE
```latex
The TDVP fidelity $F(t)=|\langle\psi_{\rm exact}(t)|\psi_{\rm TDVP}(t)\rangle|^2$, whose initial value contains the ground-state infidelity, decreases, with exact sums, from $0.99999$ to $0.981$ at $t=0.30$ and $0.971$ at $t=0.40$ for $J_2/J_1=0$, and from $0.9966$ to $0.866$ and $0.821$ at $J_2/J_1=0.5$; the four sampled runs give $F=0.980(2)$ and $0.969(6)$ at $J_2/J_1=0$ and $0.83(6)$ and $0.78(6)$ at $J_2/J_1=0.5$, so the loss is predominantly systematic. In one of the four sampled runs at $J_2/J_1=0.5$, the standard driver becomes unstable between $t=0.10$ and $0.15$ and the regularized driver between $t=0.20$ and $0.25$, with energy changes of $26\,\%$ and $31\,\%$, and both reach only $F=0.64$--$0.70$ at $t=0.40$.
```

**288.** FIND
```latex
Both calculations use the same variational ground state: a $C_{4v}$-projected complex RBM with $\alpha=8$, 512 independent parameters, and the Marshall sign. Its energy is $E/N=-2.68959(26)$, $0.16\,\%$ above the QMC value. After exporting the state to NetKet, the two implementations of $\log\psi$ agree to $10^{-13}$ on the validation configurations. The comparison therefore uses the same initial state and isolates the subsequent treatment of the dynamics.
```
REPLACE
```latex
Both calculations use the same variational ground state: a translation-symmetric complex RBM with $\alpha=8$, 512 independent parameters, and the Marshall sign, without point-group projection. Its energy is $E/N=-2.68959(26)$, $0.16\,\%$ above the QMC value. After exporting the state to NetKet, the two implementations of $\log\psi$ agree to $10^{-13}$ on the validation configurations. The comparison therefore uses the same initial state and isolates the subsequent treatment of the dynamics.
```

**289.** FIND
```latex
Both methods start from the same ground state ($C_{4v}$-projected complex RBM, $\alpha=8$, $+0.16\,\%$ above QMC).
```
REPLACE
```latex
Both methods start from the same ground state (translation-symmetric complex RBM, $\alpha=8$, $+0.16\,\%$ above QMC).
```

**290.** FIND
```latex
\includegraphics[width=0.85\linewidth]{appendix/fig_tdvp_vs_ppnqs_timing_8x8_v2.pdf}
```
REPLACE
```latex
\includegraphics[width=0.85\linewidth]{appendix/fig_tdvp_vs_ppnqs_timing_8x8_v3.pdf}
```

**291.** FIND
```latex
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b). The PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
```
REPLACE
```latex
At the production window $t\le0.30$, both methods place the two zone-boundary lines above the $L=8$ QMC magnon energies, $2.27$ and $2.44\,J$ at $(\pi,0)$ and $(\pi/2,\pi/2)$ from Ref.~\cite{SandvikSingh2001} ($2.29$ and $2.49\,J$ from Ref.~\cite{Shao2017}; \cref{fig:app-tdvp8}b). In this $zz$-only comparison the PP-NQS offsets are $0.16(3)$ and $0.15(1)\,J$ against Ref.~\cite{SandvikSingh2001} and $0.14$ and $0.10\,J$ against Ref.~\cite{Shao2017}; those of the standard TDVP driver are $0.09(9)$ and $0.09(19)\,J$; and those of the regularized driver are $0.26(6)$ and $0.24(9)\,J$. The common upward displacement is consistent with the short-window bias discussed in \cref{app:window}. Over this interval, the rank-2 model does not fully separate the magnon from the higher-frequency continuum, which carries $26\,\%$ of the transverse spectral weight at $(\pi,0)$ and $12\,\%$ at $(\pi/2,\pi/2)$ for $L=8$~\cite[Fig.~2(a)]{SandvikSingh2001}.
```

**292.** FIND
```latex
propagation & $\delta t$, cutoff $\varepsilon$, weight cap $w$ & $w=8\to10$, $\varepsilon$ sweep; exact 4$\times$4 evolution \\
extraction & finite time window & window $0.25\to0.30$; rank 1/2/3, pencil, filter diagonalization; exact 4$\times$4 test; norm rule \\
```
REPLACE
```latex
propagation & $\delta t$, cutoff $\varepsilon$, weight cap $w$ & $w=6\to8$ (TFIM), $w=8\to10$ (16-site bilayer, $6\times6$ at $J_2/J_1=0.5$); exact 4$\times$4 evolution \\
extraction & finite time window & shorter window; rank 1/2/3, pencil, filter diagonalization; exact 4$\times$4 test; norm rule \\
```

**293.** FIND
```latex
\item Results are converged in $\alpha$, $N_s$, $\delta t$, $\varepsilon$ and $w$.
```
REPLACE
```latex
\item Results are checked for their dependence on $\alpha$, $N_s$ and $\delta t$, and on $w$ where the cost allows.
```

**294.** FIND
```latex
We validate the full procedure on 16-site lattices, where both the ground state and its real-time dynamics can be computed exactly. For each model, we train a variational state from a cold start and compare PP-NQS with the exact evolution of the exact ground state, using the same spectral extraction procedure (\cref{tab:4x4}).
At the production window $t\le0.30$, the median deviation of the lowest lines is $0.013$--$0.033\,J$ for all six models (\cref{tab:4x4}).
```
REPLACE
```latex
For each model of the 16-site validation (\cref{sec:res-validation16}), a variational state is trained from a cold start, and PP-NQS is compared with the exact evolution of the exact ground state, using the same spectral extraction.
```

**295.** FIND
```latex
Between the two production windows the rank-2 line moves by a median of 0.02--0.05\,$J$; the one-pole frequency moves less with the window but stays above the rank-2 line.
```
REPLACE
```latex
Between the two production windows the rank-2 line moves by a median of 0.02--0.08\,$J$; the one-pole frequency moves less with the window but stays above the rank-2 line.
```

**296.** FIND
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil_v3.pdf}
```
REPLACE
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil_v4.pdf}
```

**297.** FIND
```latex
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.05\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.05\,$J$ of zero for every system (largest: $+0.05\,J$ for $J_1$--$J_2$ at $J_2/J_1=0.2$ on $8\times8$, $-0.04\,J$ for the bilayer $k_z=0$ channel).
```
REPLACE
```latex
Across all systems, the median magnitude of the line shift between the two windows is 0.02--0.08\,$J$ for rank 2 and 0.01--0.02\,$J$ for rank 1, which is smooth but measures the centroid.
The median of the signed shift lies within 0.08\,$J$ of zero for every system (largest: $-0.07\,J$ for the $k_z=0$ channel of the $2\times10\times10$ bilayer between $t\le0.30$ and $0.35$, and $+0.05\,J$ for $J_1$--$J_2$ at $J_2/J_1=0.2$ on $8\times8$).
```

**298.** FIND
```latex
\paragraph{\textbf{Window scan, square 8$\times$8:}} The PP-NQS signals of this lattice (\cref{fig:app-window}b,c) exist to $t=0.40$, so the three checks can be made at four windows.
```
REPLACE
```latex
\paragraph{\textbf{Window scan, square 8$\times$8:}} The PP-NQS signals of this lattice (\cref{fig:app-window}b) exist to $t=0.40$, so the three checks can be made at four windows.
```

**299.** FIND
```latex
For $L=8$, QMC places the zone-boundary magnon at $2.273\,J$ at $(\pi,0)$ and $2.440\,J$ at $(\pi/2,\pi/2)$, with the magnon carrying $74\,\%$ and $88\,\%$ of the spectral weight, respectively; the remaining weight forms a continuum at higher frequencies~\cite{SandvikSingh2001}. At $t\le0.30$, the PP-NQS lines lie $0.13$--$0.16\,J$ above these energies (\cref{tab:app-square,app:tdvp}), although the equal-time correlations of the same state agree with QMC to approximately $2\,\%$.
```
REPLACE
```latex
For $L=8$, QMC places the zone-boundary magnon at $2.27\,J$ at $(\pi,0)$ and $2.44\,J$ at $(\pi/2,\pi/2)$ (Ref.~\cite{SandvikSingh2001}; $2.29$ and $2.49\,J$ in Ref.~\cite{Shao2017}), with the magnon carrying $74\,\%$ and $88\,\%$ of the spectral weight, respectively; the remaining weight forms a continuum at higher frequencies~\cite{SandvikSingh2001}. At $t\le0.30$, the PP-NQS lines lie $0.09$--$0.14\,J$ above these energies ($C_{\rm iso}$, \cref{tab:app-square}; $0.10$--$0.16\,J$ in the $zz$-only comparison of \cref{app:tdvp}), although the equal-time correlations of the same state agree with QMC to approximately $2\,\%$.
```

**300.** FIND
```latex
This offset is consistent with the limited time window. A line near $2.4\,J$ accumulates a phase of only $\omega t_{\max}\approx2.9$ by $t_{\max}=0.30$, less than half an oscillation. Over such a short record, a rank-2 model cannot reliably separate the magnon from continuum weight lying only a few tenths of $J$ above it, and its lower pole is displaced toward the continuum. In the short-time limit, the fit is controlled primarily by low-order spectral moments. Approximating a non-negative spectrum by two moment-matched poles is analogous to a two-node Gaussian quadrature, whose lower node lies above the lower edge of the spectral support. The extracted line is therefore expected to approach the magnon energy from above as the window increases, consistent with the exact $4\times4$ results (\cref{app:window}). On $8\times8$, extending the window from $t\le0.30$ to $t\le0.40$ moves the line by at most $0.03\,J$, so the accessible windows do not eliminate this offset.
```
REPLACE
```latex
This offset is consistent with the limited time window. A line near $2.4\,J$ accumulates a phase of only $\omega t_{\max}\approx2.9$ by $t_{\max}=0.30$, less than half an oscillation. Over such a short record, a rank-2 model cannot reliably separate the magnon from continuum weight lying only a few tenths of $J$ above it, and its lower pole is displaced toward the continuum. In the short-time limit, the fit is controlled primarily by low-order spectral moments. Approximating a non-negative spectrum by two moment-matched poles is analogous to a two-node Gaussian quadrature, whose lower node lies above the lower edge of the spectral support. The extracted line is therefore expected to approach the magnon energy from above as the window increases, consistent with the exact $4\times4$ results (\cref{app:window}). On $8\times8$, extending the window from $t\le0.30$ to $t\le0.40$ moves the zone-boundary lines by at most $0.01\,J$ ($C_{\rm iso}$; at most $0.04\,J$ in the $zz$ channel), so the accessible windows do not eliminate this offset.
```

**301.** FIND
```latex
in agreement with the same-size QMC ratio $2.273/2.440=0.932$. The infinite-lattice estimates, $0.914$ from series expansion~\cite{ZhengOitmaaHamer2005} and approximately $0.90$ from QMC~\cite{SandvikSingh2001}, are lower because the dip at $(\pi,0)$ deepens with system size; QMC gives $0.905$ at $L=16$. The QMC magnon weight at $(\pi,0)$ also decreases to $63\,\%$ at $L=16$, increasing the influence of the continuum and the time window required to isolate the magnon. We therefore use QMC to benchmark the magnon pole itself, while the intrinsic accuracy of PP-NQS at a fixed window is assessed against exact $4\times4$ dynamics (\cref{app:16sites}).
```
REPLACE
```latex
in agreement with the same-size QMC ratios, $0.93$~\cite{SandvikSingh2001} and $0.92$~\cite{Shao2017}. The infinite-lattice estimates, $0.914$ from series expansion~\cite{ZhengOitmaaHamer2005} and $0.88$--$0.90$ from QMC~\cite{SandvikSingh2001,Shao2017}, are lower because the dip at $(\pi,0)$ deepens with system size; QMC gives $0.905$ at $L=16$. The QMC magnon weight at $(\pi,0)$ also decreases to $63\,\%$ at $L=16$, increasing the influence of the continuum and the time window required to isolate the magnon. We therefore use QMC to benchmark the magnon pole itself, while the intrinsic accuracy of PP-NQS at a fixed window is assessed against exact $4\times4$ dynamics (\cref{app:16sites}).
```

**302.** FIND
```latex
\paragraph{\textbf{Acoustic and optical bands:}} On $2\times8\times8$ the production window is $t\le0.30$ (retained norm $98.3\,\%$). The signals also exist to $t=0.35$, where the operator retains about $96\,\%$ of its norm; the $2\times8\times8$ figures (\cref{fig:bilayer-sizes}b, e) show this longer record as a
sensitivity extension, because at $t\le0.30$ rank 2 splits the $k_z=0$ line at X (below).
```
REPLACE
```latex
\paragraph{\textbf{Acoustic and optical bands:}} On $2\times8\times8$, as on $2\times10\times10$, the bands are fitted on $t\le0.35$ (retained norm about $96\,\%$, inside the $95\,\%$ rule; $98.3\,\%$ at $t=0.30$); $t\le0.30$ is the shorter-window check, and there rank 2 splits the $k_z=0$ line at X (below).
```

**303.** FIND
```latex
Against QMC with stochastic analytic continuation on 2$\times$20$\times$20 sites \cite{Lohofer2015}, the verified $t\le0.30$ values agree
within 0.24\,$J$ away from X and $(\pi,3\pi/4,\pi)$; the Goldstone line at $(\pi,\pi,\pi)$ is 0.08(7)\,$J$ (QMC $\approx0.04\,J$).
```
REPLACE
```latex
Against QMC with stochastic analytic continuation on 2$\times$20$\times$20 sites \cite{Lohofer2015}, the $t\le0.35$ lines agree within $0.24\,J$ except at the window-limited $(\pi,3\pi/4,\pi)$ (median offset $+0.08\,J$); the Goldstone line at $(\pi,\pi,\pi)$ is $0.09(1)\,J$ (QMC $\approx0.04\,J$).
```

**304.** FIND
```latex
\includegraphics[width=0.95\linewidth]{bilayer-heis/fig_bilayer_sizes.pdf}
\caption{Square bilayer, $J_\perp=J$, on three lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ in the $k_z=0$ (top) and $k_z=\pi$ (bottom) channels from the pooled rank-2 PSD-Prony poles ($\sigma=0.1\,J$, log scale), with the PP-NQS lowest line (circles; open circles at $\Gamma$ of $k_z=0$: $\omega=0$ with zero weight for a singlet, not fitted). (a, d) $2\times6\times6$, $(2C^{xx}+C^{zz})/3$, $t\le0.30$ (the record ends at $t=0.30$); (b, e) $2\times8\times8$, $(2C^{xx}+C^{zz})/3$, exploratory extension to $t\le0.35$; (c, f) $2\times10\times10$, $C_{\rm iso}$, $10\,500$ samples per channel, $t\le0.35$. Black lines: QMC with stochastic analytic continuation on $2\times20\times20$ sites \cite{Lohofer2015}.}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{bilayer-heis/fig_bilayer_sizes_v2.pdf}
\caption{Square bilayer, $J_\perp=J$, on three lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ in the $k_z=0$ (top) and $k_z=\pi$ (bottom) channels from the pooled rank-2 PSD-Prony poles ($\sigma=0.1\,J$, log scale), with the PP-NQS lowest line (circles, bootstrap errors over tasks; open circles at $\Gamma$ of $k_z=0$: $\omega=0$ with zero weight for a singlet, not fitted). (a, d) $2\times6\times6$, $(2C^{xx}+C^{zz})/3$, $t\le0.30$ (the record ends at $t=0.30$); (b, e) $2\times8\times8$, $(2C^{xx}+C^{zz})/3$, $t\le0.35$; (c, f) $2\times10\times10$, $C_{\rm iso}$, $10\,500$ samples per channel, $t\le0.35$. Black lines: QMC with stochastic analytic continuation on $2\times20\times20$ sites \cite{Lohofer2015}.}
```

**305.** FIND
```latex
$(\pi,\pi)$ & 6.93 & 0.23(11) & 0.19(15) & 0.09(43) & 0.03 & 0.03 & & \\
```
REPLACE
```latex
$(\pi,\pi)$ & 6.93 & 0.23(5) & 0.19(5) & 0.09(5) & 0.03 & 0.03 & & \\
```

**306.** FIND
```latex
\caption{$J_1$--$J_2$ model: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and from the symmetric matrix pencil on $t\le0.30$. Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole; for $0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (production). Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}. Bottom: $J_2/J_1=0.5$ on $10\times10$ along the same path, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.5\,\%$), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ and $0.55$ \cite{FerrariBecca2018} where it is digitized; the $S=1$ gap at M on the same lattice is $0.221(2)\,J$ \cite{ChenHeyl2024}; at M the lowest pole with at least $20\,\%$ of the weight, all three windows from the $t\le0.40$ task pool (other momenta: the $t\le0.30$ and $0.35$ columns pool all tasks that reach that time); $X'=(0,\pi)$ equals X.}
```
REPLACE
```latex
\caption{$J_1$--$J_2$ model: lowest line in $J$ from rank-2 PSD-Prony on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and from the symmetric matrix pencil on $t\le0.30$. Top: $J_2/J_1=0.2$ and $0.3$ on $8\times8$, along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once); at M the near-zero pole; for $0.3$, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (production). Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}. Bottom: $J_2/J_1=0.5$ on $10\times10$ along the same path, rank 2 on $t\le0.30$, $0.35$ and $0.40$ (the production window, retained norm $96.5\,\%$), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ and $0.55$ \cite{FerrariBecca2018} where it is digitized; the $S=1$ gap at M on the same lattice is $0.221(2)\,J$ \cite{ChenHeyl2024}; at M the soft mode (the lowest pole with at least $20\,\%$ of the weight, without the $0.05\,J$ floor of \cref{eq:band-selection}), all three windows from the $t\le0.40$ task pool; its drift below the same-lattice gap reflects the window and the truncation, not a trend in the gap (other momenta: the $t\le0.30$ and $0.35$ columns pool all tasks that reach that time); $X'=(0,\pi)$ equals X.}
```

**307.** FIND
```latex
On $8\times8$, we use the production window $t\le0.40$, with $110\,000$ $xx$ samples and $108\,000$ $zz$ samples. The weak-momentum lines are sensitive to the window: at $\Sigma$, the extracted energies are $1.29(41)$, $1.87(12)$, and $1.94(4)\,J$ for $t\le0.30$, $0.35$, and $0.40$, respectively; at $(0,3\pi/4)$, they are $1.04(11)$, $1.27(10)$, and $1.31(6)\,J$ (\cref{tab:app-j1j2-03}). At $t\le0.40$, rank 3 and the matrix pencil agree with rank 2 within errors at every momentum except $M$, where all three place the pole within $0.1\,J$ of zero. At $t\le0.35$, the methods differ by as much as $0.5\,J$. The strong lines shift by $0.04$--$0.06\,J$ between $t\le0.35$ and $0.40$; we use this shift to estimate their window uncertainty. The line at $(0,\pi/2)$ continues to rise with the window, while $(0,\pi/4)$ remains unresolved.
```
REPLACE
```latex
On $8\times8$, we use the production window $t\le0.40$, with $110\,000$ $xx$ samples and $108\,000$ $zz$ samples. The weak-momentum lines are sensitive to the window: at $\Sigma$, the extracted energies are $1.29(41)$, $1.87(12)$, and $1.94(4)\,J$ for $t\le0.30$, $0.35$, and $0.40$, respectively; at $(0,3\pi/4)$, they are $1.04(11)$, $1.27(10)$, and $1.31(6)\,J$ (\cref{tab:app-j1j2-03}). At $t\le0.40$, rank 3 and the matrix pencil agree with rank 2 within errors at every momentum except $M$, where all three place the pole within $0.1\,J$ of zero. At $t\le0.35$, the methods differ by as much as $0.5\,J$. The strong lines shift by $0.04$--$0.06\,J$ between $t\le0.35$ and $0.40$; we use this shift to estimate their window uncertainty. The line at $(0,\pi/2)$ continues to rise with the window, while $(0,\pi/4)$ remains sampling-limited.
```

**308.** FIND
```latex
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Rows: $J_2=0.2$, (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; $J_2=0.3$, (d) 4$\times$4, (e) 6$\times$6, (f) 8$\times$8; $J_2=0.5$, (g) 4$\times$4, (h) 6$\times$6, (i) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 8$\times$8 at $J_2=0.3$ and for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 53\,650 $xx$ and 83\,200 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}; lowest level with $\ge20\,\%$ of the weight, which at weak momenta the window cannot separate from the next level, \cref{fig:accuracy}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c), at the same coupling in (e, f), and at $J_2=0.45$ and 0.55 in (i) \cite{FerrariBecca2018}; star and square in (i): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, drawn slightly apart for visibility.}
```
REPLACE
```latex
\caption{$J_1$--$J_2$ model on all lattice sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles (log scale) with the PP-NQS lowest line (circles; bars: bootstrap over tasks where available; open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted). Rows: $J_2=0.2$, (a) 4$\times$4, (b) 6$\times$6, (c) 8$\times$8; $J_2=0.3$, (d) 4$\times$4, (e) 6$\times$6, (f) 8$\times$8; $J_2=0.5$, (g) 4$\times$4, (h) 6$\times$6, (i) 10$\times$10. Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 8$\times$8 at $J_2=0.3$ and for 10$\times$10 ($(2C^{xx}+C^{zz})/3$ from the tasks that reach $t=0.40$: 53\,650 $xx$ and 83\,200 $zz$ samples). Open diamonds: exact Lanczos lines of the same lattice (4$\times$4, ours; 6$\times$6 at $J_2=0.5$, \cite{FerrariBecca2018}; lowest level with $\ge20\,\%$ of the weight, which at weak momenta the window cannot separate from the next level, \cref{fig:accuracy}); dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c), at the same coupling in (e, f), and at $J_2=0.45$ and 0.55 in (i) \cite{FerrariBecca2018}; star and square in (i): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, which coincide within the marker size.}
```

**309.** FIND
```latex
0.50\,$J$ as N\'eel order weakens).
```
REPLACE
```latex
0.48\,$J$ as N\'eel order weakens).
```
