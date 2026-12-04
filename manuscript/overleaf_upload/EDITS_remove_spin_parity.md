# Remove spin parity from the paper (no result uses it)

No production state uses the spin-parity projection: 4×4, 6×6 and 10×10 J₁–J₂ J₂ = 0.5 are all `c8l4_pp` without it, and the
8×8 spin-parity states are not in the paper. Each FIND occurs exactly once (in overleaf_dec1.tex and in overleaf_v2.tex).
Upload `upload_figures_new/appendix/fig_marshall_v2.pdf` (same figure without the dotted α = 4 × PP spin-parity curve).

## 1. Methods intro
FIND
```latex
We then describe how translation, point-group and spin-parity symmetries are imposed,
```
REPLACE
```latex
We then describe how translation and point-group symmetries are imposed,
```

## 2. Subsection "Spin-parity projection": comment out all of it
From `\subsection{Spin-parity projection}` through the line
`On 10$\times$10, a cold start with spin parity diverged (...), and the projection is therefore not used at this size.`
(11 lines, including the equation). It has no \label and nothing cites it.

## 3. Pair-product section, 4×4 Marshall weight (1.48 % checked: α = 4 × PP without spin parity)
FIND
```latex
At the same $\alpha$, adding the pair product increases this weight to $1.48\,\%$; with spin-parity projection it is $1.45\,\%$, while the relative energy error becomes $+0.32\,\%$, comparable to $+0.28\,\%$ for the RBM alone. The optimized $\alpha=8$ pair-product state gives $1.14\,\%$ (
```
REPLACE
```latex
At the same $\alpha$, adding the pair product increases this weight to $1.48\,\%$. The optimized $\alpha=8$ pair-product state gives $1.14\,\%$, at a relative energy error of $+0.16\,\%$ (
```

## 4. Contraction subsubsection
FIND
```latex
\subsubsection{Pair product and spin parity in the contraction}
```
REPLACE
```latex
\subsubsection{Pair product in the contraction}
```

FIND
```latex
Spin parity adds the $|G|$ terms at $-g^{-1}\sigma$.
There the global flip conjugates the strings, $Y\to-Y$ and $Z\to-Z$, so no new kernel is required.
Both extensions agree with a brute-force evaluation on 4$\times$4 to $4.7\times10^{-14}$.
```
REPLACE
```latex
The pair-product contraction agrees with a brute-force evaluation on 4$\times$4 to $4.7\times10^{-14}$.
```

## 5. Cost section
FIND
```latex
Five ingredients of the ansatz contribute,
```
REPLACE
```latex
Four ingredients of the ansatz contribute,
```

Comment out the line
```latex
Spin parity doubles the number of terms and costs 1.6 times as much per training iteration, as measured on 4$\times$4.
```

Comment out the row of tab:costs
```latex
spin parity & $1.6\times$ (measured) & $\approx2\times$ (terms doubled; not measured) \\
```

## 6. Ansatz table (tab:app-ansatz): comment out the row
```latex
 & $\alpha=4$, C$_{4v}$ $\times$ pair product $\times$ spin parity & $+0.319\,\%$ & 0.162 & 0.0142 & 0.9929 & 0.9711 \\
```

## 7. Marshall figure
FIND
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_marshall.pdf}
```
REPLACE
```latex
\includegraphics[width=0.9\linewidth]{appendix/fig_marshall_v2.pdf}
```
The caption needs no change.
