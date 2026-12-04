# 'What limits the method': plain paragraphs, no subsubsection headings (content unchanged)

Replace the subsection with:
```latex
\subsection{What limits the method}
The time window is limited because the number of strings $|W(t)|$ grows rapidly with time.
With $w=8$--10, a single node with 500\,GB of memory reaches $t\approx0.35$--0.5, depending on the lattice and the truncation, and split propagation extends this range.
The bands use the windows of \cref{sec:extract}, so only the lowest line is resolved.
Two lines of comparable weight that lie much closer than the Fourier resolution $\pi/t_{\max}$, which is 2.6\,$J$ at $t_{\max}=0.30$, are not reliably separated.
An example is the second Lanczos peak at X at $J_2/J_1=0.5$.

The truncation can also mimic a physical feature.
On 6$\times$6 at $J_2/J_1=0.5$, $w=8$ shifts the line at $(\pi,\pi)$ to 0.28\,$J$, whereas $w=10$ gives 0.50\,$J$, in agreement with the exact value of 0.50\,$J$.
Every band is therefore checked for convergence in the weight cap.

At large $N$, the relative error of $C(\mathbf k,t)$ grows as $\sqrt{N/(N_sS(\mathbf k))}$, so the same error bars require $N_s\propto N$, while the work per flip group grows as $\alpha N^2$ (\cref{eq:cost}).



%==============================================================================
% Appendices: results (from results.tex)
%==============================================================================


%==============================================================================
```
