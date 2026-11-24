# Review of overleaf-Nov22.tex (saved 18:35) — everything still to fix, in manuscript order

The file compiles (64 pages). Each item: **Find** → **Replace / Add**. Items marked *must* fix a contradiction or a broken reference.

---

### 1. Theory › Neural-network ground states — define RVB *(must)*
**Find:** `The pair-product determinant supplies an RVB sign structure,`
**Replace:** `The pair-product determinant supplies a resonating-valence-bond (RVB) sign structure,`

### 2. Theory › Contraction with the neural-network state — cite the schematic *(must; fig:schematic is never cited)*
**Find:** `Once $W(t)$ has been propagated, the remaining task is to contract it with the variational ground state.`
**Replace:** `Once $W(t)$ has been propagated, the remaining task is to contract it with the variational ground state (\cref{fig:schematic}).`

### 3. Discussion › Ground-state acceptance — J2 = 0.3 *(must; the appendix now claims J2 = 0.3 via fig:app-marshall)*
**Find:** `At $J_2=0.2$ all states, exact and trained, obey the Marshall sign (\cref{fig:app-marshall}).`
**Replace:**
```latex
At $J_2=0.2$ and $0.3$ all states, exact and trained, obey the Marshall sign, including pair products trained without the prior and the sampled 8$\times$8 band states (\cref{fig:app-marshall}).
```

### 4. Appendix › RBM × pair product › Sign structure, 2nd paragraph *(optional, shorter)*
**Find:** from `On the $4\times4$ lattice, the exact ground state assigns $1.27\,\%$` to `rather than by increasing the RBM width.`
**Replace:**
```latex
On the $4\times4$ lattice, where the exact ground state puts $1.27\,\%$ of its weight on configurations whose sign violates the Marshall rule (\cref{fig:app-marshall}), the projected $\alpha=4$ RBM puts only $0.33\,\%$ there; at the same $\alpha$, adding the pair product raises this to $1.48\,\%$, or $1.45\,\%$ with spin parity at a comparable energy ($+0.32$ against $+0.28\,\%$; \cref{tab:app-ansatz}). The departure from the Marshall rule is therefore supplied by the pair product rather than by a wider RBM.
```

### 5. Same subsubsection, 3rd paragraph *(must: "wrong Marshall sign" is not what was measured, 1.1 vs 1.14, and the reader is not told which state was taken apart)*
**Find:** `Evaluated using the probability weights of the full state, the pair-product factor alone has the wrong Marshall sign on \(3.6\,\%\) of the weight, whereas combining it with the RBM reduces this fraction to \(1.1\,\%\), close to the exact \(1.27\,\%\).`
**Replace:**
```latex
Switching off the RBM in the trained $\alpha=8$ state shows how the two factors share the sign. Evaluated with the probability weights of the full state, the pair-product factor alone places $3.6\,\%$ of the weight on Marshall-violating configurations; with the RBM this drops to $1.14\,\%$, close to the exact $1.27\,\%$. The pair product thus supplies the sign structure, and the RBM corrects it.
```

### 6. Appendix › Learned signs at small constant cost *(optional)*
**Find:** `Four ingredients represent this sign structure, and their costs are summarized in \cref{tab:costs}.`
**Replace:** `Four ingredients of the ansatz contribute, and their costs are summarized in \cref{tab:costs}.`
(point-group projection and spin parity are not sign structure)

### 7. Appendix › TFIM — broken reference *(must)*
**Find:** `Over the full zone (\cref{fig:tfim-fullbz})`
**Replace:** `Over the full zone (\cref{fig:fullbz-all}h)`

### 8. Appendix › Square bilayer — missing table *(must; \cref{tab:app-bilayer} is cited in the Fig. bands-signfree caption and in Results › Square bilayer, but the table is gone)*
Paste the block in `restore_tab_app_bilayer.tex` at the end of the subsection *Square bilayer, $J_\perp=J$*, i.e. just before `\subsection{Shastry--Sutherland model}`.

### 9. Appendix › Ansatz, symmetry, and sign structure, J2 = 0.5 paragraph — 10×10 *(must; the Discussion quotes 1.8 % with no appendix source)*
**Find:** `Its $6\times6$ counterpart gives $\langle s\rangle_M=0.979(1)$ and a violating weight of $1.05(5)\,\%$.`
**Add after:**
```latex
The $10\times10$ band state gives $\langle s\rangle_M=0.964(2)$ and a violating weight of $1.81(8)\,\%$, with the violating configurations spread evenly over the sample blocks; no exact reference exists at this size.
```

### 10. Next paragraph (J2 = 0.2) — 8×8 and J2 = 0.3 *(must; the text elsewhere now says 0.2 and 0.3)*
**Find:** from `For the sampled $6\times6$ band state, $\langle s\rangle_M=0.9999$,` to the paragraph end `... must be represented explicitly.`
**Replace:**
```latex
For the sampled band states, $\langle s\rangle_M=0.9999$ on $6\times6$ and $0.9996$ on $8\times8$, and no Marshall-violating configurations were observed among 40\,000 samples of either.
The same holds at $J_2=0.3$: the exact $4\times4$ ground state has $\langle s\rangle_M=1.00000$, the $\alpha=8$ state with the Marshall prior reaches fidelity 0.99995, a pair-product state trained without the prior recovers the Marshall sign by itself ($\langle s\rangle_M=0.99980$, fidelity 0.9991), and the sampled $8\times8$ band state shows no violating configuration ($\langle s\rangle_M=0.9994$).
Thus, on the lattices examined here, the Marshall prior is consistent with the ground-state sign structure at $J_2=0.2$ and $0.3$, whereas at $J_2=0.5$ the physically relevant departure from that rule must be represented explicitly.
```

### 11. Figure fig:app-marshall *(must; the new PDF has four panels (a) 0.2, (b) 0.3, (c) 0.5, (d) bars and is two columns wide; the current caption describes the old three-panel figure)*
**Find:** the block from `\begin{figure}[t]` (with `\includegraphics[width=0.9\linewidth]{appendix/fig_marshall.pdf}`) to its `\end{figure}`.
**Replace:**
```latex
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{appendix/fig_marshall.pdf}
\caption{Sign structure of the $J_1$--$J_2$ states relative to the Marshall sign $M(\sigma)=(-1)^{N_\uparrow^A}$.
(a--c)~Probability-weighted distribution of the phase difference $|\phi(\sigma)|=|\arg\psi(\sigma)-\arg M(\sigma)|$, after removal of the global phase, at (a)~$J_2=0.2$, (b)~$J_2=0.3$ and (c)~$J_2=0.5$; $|\phi|=0$ is the Marshall sign and $|\phi|=\pi$ the opposite sign.
The $4\times4$ distributions are evaluated over the complete basis; the $6\times6$, $8\times8$ and $10\times10$ band states are sampled from $|\psi|^2$ (40\,000 samples each).
(d)~Weight with $|\phi|>\pi/2$, on configurations whose sign is opposite to the Marshall sign. Hatched bars denote sampled states, with errors from 20 sample blocks; values shown as $0.00\,\%$ are below $0.005\,\%$, and no violating configuration was found among the samples of the $6\times6$ and $8\times8$ states at $J_2=0.2$ and $0.3$.}
\label{fig:app-marshall}
\end{figure*}
```
(Upload `overleaf_upload/figures/appendix/fig_marshall.pdf` if you have not yet.)

### 12. Table tab:app-ansatz *(must for 12a–b: the Sign-structure text cites the table for 1.48 / 1.45 %)*
**12a.** In the row `& $\alpha=4$, C$_{4v}$ $\times$ pair product & $+0.683\,\%$ & 0.443 & 0.0357 & 0.9901 & -- \\` replace the final `--` by `0.9694`.
**12b.** In the row `& $\alpha=4$, C$_{4v}$ $\times$ pair product $\times$ spin parity & $+0.319\,\%$ & 0.162 & 0.0142 & 0.9929 & -- \\` replace the final `--` by `0.9711`.
**12c.** Before the row `$J_1$--$J_2$ 4$\times$4, $J_2=0.5$ & $\alpha=8$, no projection & ...` paste:
```latex
$J_1$--$J_2$ 4$\times$4, $J_2=0.2$ & $\alpha=8$, C$_{4v}$, Marshall prior & $+0.0004\,\%$ & 0.0004 & $<10^{-4}$ & 1.0000 & 1.00000 \\
 & $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.077\,\%$ & 0.065 & 0.0012 & 0.9990 & 0.99998 \\
 & exact ground state & 0 & 0 & 0 & 1 & 1.00000 \\
\midrule
$J_1$--$J_2$ 4$\times$4, $J_2=0.3$ & $\alpha=8$, C$_{4v}$, Marshall prior & $+0.004\,\%$ & 0.0036 & 0.0002 & 0.99995 & 0.99998 \\
 & $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.060\,\%$ & 0.044 & 0.0009 & 0.9991 & 0.99980 \\
 & exact ground state & 0 & 0 & 0 & 1 & 1.00000 \\
\midrule
```
**12d.** After the row `& $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.170\,\%$ & 0.039 & 0.0030 & -- & 0.979(1) \\` paste:
```latex
\midrule
$J_1$--$J_2$ 10$\times$10, $J_2=0.5$ & $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.240\,\%$ & 0.060 & 0.019 & -- & 0.964(2) \\
```
**12e.** In the table caption, replace `6$\times$6 against \cite{SchulzZimanPoilblanc1996}).` by
`6$\times$6 against \cite{SchulzZimanPoilblanc1996}, 10$\times$10 against \cite{NomuraImada2021}; $\langle s\rangle_M$ on 10$\times$10 from 40\,000 samples).`

---

**Already good:** the Theory pair-product sentence (now one sentence with a pointer), the Learned-signs subsection (repetition removed), the Symmetry paragraph (now the 10×10 check instead of a repeated claim), the schematic caption ("spreads with time"), the Trotter section.

**Still open, waiting on data:** the orange 10×10 J2 = 0.5 placeholder in Results (draft ready, numbers after tomorrow's re-pool); the abstract/conclusion 10×10 sentence and the caption sample counts.
