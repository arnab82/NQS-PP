# Remove the TFIM benchmark figure (energy per site, RBM against CNN): fig:tfim-bench, TFIM/fig_tfim_benchmark.pdf

## 1. Comment out the figure block
```latex
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{TFIM/fig_tfim_benchmark.pdf}
\caption{TFIM at $g_c$: ground states and truncation. (a) Energy per site relative to the CNN of Mendes-Santos \emph{et al.}
\cite{MendesSantos2023} (negative: ours lower). (b) Energy variance per site, PP-NQS (RBM, $\alpha=4$) and CNN \cite{MendesSantos2023}. (c)
$|S(\Gamma,t)|/S(\Gamma,0)$ for $L=8$--30 (shaded: $\pm2\,\%$; all curves stay within $4\,\%$), a check of the truncated operator on the uniform mode.}
\label{fig:tfim-bench}
\end{figure*}
```

## 2. Delete its four citations (each sentence already gives the numbers)

Delete these, including the space before each:
- ` (\cref{fig:tfim-bench}a, b)`, twice: "...6.5--8.6 times smaller variance" and the Training paragraph
- ` (\cref{fig:tfim-bench}a,b)`, once: "...variance per site is ... $\times10^{-4}$"
- ` (\cref{fig:tfim-bench}c)`, once: "...stays within 4\,\% of 1 to $t=0.5$ at every size: the truncated operator keeps the uniform mode."
