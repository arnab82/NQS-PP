# Remove the Shastry–Sutherland model (against overleaf_dec1.tex)

Line numbers refer to `overleaf_dec1.tex` as it is now. **Comment out the blocks in part 1 first, starting from the bottom of the file**, so the line numbers above stay valid. Then apply the rewordings in part 2; each FIND occurs exactly once.

After both parts, no active `\cref` points to a removed label (sec:ref, sec:dimer, sec:dimer-rbm, app:ss, fig:ss-lattice, fig:ss-bands, tab:app-ss). Unused bibliography entries (ShastrySutherland1981, CorbozMila2013, …) are harmless.


## 1. Lines to comment out (prefix each line with `%`)

| Lines | What |
|---|---|
| 214 | Intro: the sentence pointing to the Shastry–Sutherland appendix |
| 452 | Theory: "Contracting it with an exact ground state ... (\cref{sec:ref})" |
| 670 | Results intro: "The Shastry--Sutherland model ... \cref{app:ss}" |
| 781 | Results: the trapped-chain sentence (its evidence is the Shastry–Sutherland appendix) |
| 974 | Scope and outlook: the Shastry–Sutherland limitation sentence |
| 1067 | NQS sign prior: the Shastry–Sutherland sentence |
| 1128 | Point group: the p4g sentence |
| 1229–1235 | Subsection "Exact dimer state" |
| 1268–1273 | Subsubsection "Bond moves" (used only for Shastry–Sutherland) |
| 1428–1429 | Subsubsection "Projection on frustrated lattices" (Shastry–Sutherland only) |
| 1450–1464 | Section "Reference ground state: the exact dimer product" (sec:ref, sec:dimer) |
| 1572–1575 | Truncation table: the Shastry–Sutherland rows |
| 2383–2388 | Method-sensitivity table: the six S–S rows |
| 2460–2464 | 16-site table: \midrule and the four Shastry–Sutherland rows |
| 2791–2874 | Subsection "Shastry–Sutherland model" (app:ss), through the end of fig:ss-bands |
| 3050 | V-score table: the Shastry–Sutherland row |
| 3166–3168 | Ansatz table: the two S–S rows and the \midrule after them |

## 2. Sentences to reword

### 2.1 Methods, symmetry sector (L1149–1150)

FIND
```latex
All production states lie in the trivial representation $A_1$, except the Shastry--Sutherland dimer product, for which a $C_4$ rotation reverses the orientation of $N/4$ singlets, so that $\chi(C_4)=(-1)^{N/4}$, i.e.\ $-1$ on 36 and 100 sites.
```
REPLACE
```latex
All production states lie in the trivial representation $A_1$.
```

### 2.2 Methods, symmetry sector (L1150)

FIND
```latex
The representation is chosen before the optimization and kept fixed, $A_1$ by default and the representation of the exact product when the optimization starts from the dimer product.
```
REPLACE
```latex
The representation is chosen before the optimization and kept fixed.
```

### 2.3 Methods, spin penalty (L1350)

FIND
```latex
 (\cref{tab:app-nqs}); the Shastry--Sutherland states are discussed in \cref{app:ss}.
```
REPLACE
```latex
 (\cref{tab:app-nqs}).
```

### 2.4 Truncation (L1535)

FIND
```latex
by comparing weight caps $w=6$, 8 and 10 at fixed cutoff and, where available, by an exact contraction (\cref{sec:dimer}).
```
REPLACE
```latex
by comparing weight caps $w=6$, 8 and 10 at fixed cutoff.
```

### 2.5 Storage (L1543)

FIND
```latex
whether NQS, MPS or dimer product.
```
REPLACE
```latex
whether NQS or MPS.
```

### 2.6 Momentum signals (L1754)

FIND
```latex
such as the bilayer ($m=2$) and the Shastry--Sutherland lattice ($m=4$), the physical
```
REPLACE
```latex
such as the bilayer ($m=2$), the physical
```

### 2.7 Extraction comparison (L1834)

FIND
```latex
of the $J_1$--$J_2$ and Shastry--Sutherland lattices at $t\le0.30$
```
REPLACE
```latex
of the $J_1$--$J_2$ lattices at $t\le0.30$
```

### 2.8 Window and norm (L1939)

FIND
```latex
0.9944 ($J_2/J_1=0.5$); the Shastry--Sutherland operators keep at least 0.9987 on $6\times6$ and $8\times8$.
```
REPLACE
```latex
0.9944 ($J_2/J_1=0.5$).
```

### 2.9 Other methods (L1961)

FIND
```latex
as near X on the 8$\times$8 Shastry--Sutherland lattice and between M and X in the $J_1$--$J_2$ model,
```
REPLACE
```latex
as between M and X in the $J_1$--$J_2$ model,
```

### 2.10 Error-budget table (L2212)

FIND
```latex
$w=8\to10$, $\varepsilon$ sweep; exact dimer contraction \\
```
REPLACE
```latex
$w=8\to10$, $\varepsilon$ sweep; exact 4$\times$4 evolution \\
```

### 2.11 Limitations (L2310)

FIND
```latex
Examples are the second Lanczos peaks at $J_2/J_1=0.5$ and the momenta of the Shastry--Sutherland model with several lines.
```
REPLACE
```latex
An example is the second Lanczos peak at X at $J_2/J_1=0.5$.
```

### 2.12 Method-sensitivity table caption (L2393)

FIND
```latex
$n_{\mathbf k}$: resolved momenta. S--S: Shastry--Sutherland.}
```
REPLACE
```latex
$n_{\mathbf k}$: resolved momenta.}
```

### 2.13 Pencil text (L2397), numbers recomputed without S–S

FIND
```latex
The two extraction methods agree to a median 0.005--0.031\,$J$ at $t\le0.30$, within the bootstrap error at 75--100\,\% of the momenta (\cref{fig:app-pencil},\cref{tab:app-methods}), whereas at $t\le0.25$ the medians are 0.006--0.055\,$J$.
```
REPLACE
```latex
The two extraction methods agree to a median 0.008--0.025\,$J$ at $t\le0.30$, within the bootstrap error at 90--92\,\% of the momenta (\cref{fig:app-pencil},\cref{tab:app-methods}), whereas at $t\le0.25$ the medians are 0.012--0.021\,$J$.
```

### 2.14 Pencil outliers (L2398)

FIND
```latex
(8$\times$8 Shastry--Sutherland near X, $J_1$--$J_2$ between M and X)
```
REPLACE
```latex
($J_1$--$J_2$ between M and X)
```

### 2.15 Window spread (L2433)

FIND
```latex
The largest spreads are the 8$\times$8 Shastry--Sutherland model at $J'/J=0.80$ and $J_1$--$J_2$ at $J_2=0.2$, where several momenta carry two lines.
```
REPLACE
```latex
The largest spread is $J_1$--$J_2$ at $J_2=0.2$, where several momenta carry two lines.
```

### 2.16 Full-zone figure caption (L2595), with the regenerated 5-panel figure

FIND
```latex
(d) $J_1$--$J_2$, 8$\times$8, $J_2=0.2$ ($t\le0.30$); (e--g) Shastry--Sutherland, 10$\times$10, $J'/J=0.63$ (exact dimer state, no sampling), 0.72 and 0.80 ($t\le0.30$); (h) TFIM,
```
REPLACE
```latex
(d) $J_1$--$J_2$, 8$\times$8, $J_2=0.2$ ($t\le0.30$); (e) TFIM,
```

### 2.17 Training figure caption (L3028–3029)

FIND
```latex
complex RBM, $\alpha=8$; $\alpha=4$
for Shastry--Sutherland). Top: relative energy error against the reference named in \cref{tab:app-nqs} (bilayer and Shastry--Sutherland, no reference: $E/N$);
```
REPLACE
```latex
complex RBM, $\alpha=8$). Top: relative energy error against the reference named in \cref{tab:app-nqs} (bilayer, no reference: $E/N$);
```

### 2.18 V-score figure caption (L3039)

FIND
```latex
 The wide bar of the $6\times6$ Shastry--Sutherland state at $J'/J=0.72$ comes from variance spikes during training (\cref{app:ss}).}
```
REPLACE
```latex
}
```

### 2.19 Ansatz table caption (L3184)

FIND
```latex
independent sampled checks (Shastry--Sutherland on 16 sites,

```
REPLACE
```latex
independent sampled checks (

```

## 3. Figures: upload the v2 versions and switch the includes

Upload to `figures/appendix/` in Overleaf, from `overleaf_upload/upload_figures_new/appendix/`:
- `fig_fullbz_all_v2.pdf`: 5 panels; TFIM is now (e). Caption: item 2.16.
- `fig_training_v2.pdf`: four states. Caption: item 2.17.
- `fig_var_energy_v2.pdf`: no Shastry–Sutherland points. Caption: item 2.18.
- `fig_psd_vs_pencil_v2.pdf`: J₁–J₂ only.
- `fig_window_norm_v2.pdf`: no Shastry–Sutherland operators.

FIND
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil.pdf}
```
REPLACE
```latex
\includegraphics[width=0.8\linewidth]{appendix/fig_psd_vs_pencil_v2.pdf}
```

FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_window_norm.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{appendix/fig_window_norm_v2.pdf}
```

FIND
```latex
\includegraphics[width=\linewidth]{appendix/fig_fullbz_all.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{appendix/fig_fullbz_all_v2.pdf}
```

FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_training.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_training_v2.pdf}
```

FIND
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{appendix/fig_var_energy_v2.pdf}
```

## Notes

- **Intro (L212–213):** "four model Hamiltonian families spanning six parameter settings" is still correct: square, bilayer, TFIM, and J₁–J₂ at three couplings.
- **Item 2.13:** the pencil numbers are recomputed without Shastry–Sutherland (`figures/appendix/table_psd_vs_pencil_v2.csv`): at t ≤ 0.30 the median is 0.008–0.025 J, with 90–92 % of momenta within 1σ; at t ≤ 0.25 it is 0.012–0.021 J.
- **Item 1, L781:** the trapped-chain lesson only had Shastry–Sutherland evidence in the active text; the J₁–J₂ version is already commented out (L1418–1423), so the sentence goes.

## 4. Two sentences the list above missed (found 2 Dec)

FIND
```latex
and introduce the pair-product factor used for the frustrated $J_1$--$J_2$ model and the exact dimer state of the Shastry--Sutherland model.
```
REPLACE
```latex
and introduce the pair-product factor used for the frustrated $J_1$--$J_2$ model.
```

FIND
```latex
By contrast, the Shastry--Sutherland states have $V=0.03$--$0.07$, corresponding under the same empirical calibration to energy errors of approximately $0.3$--$3\,\%$. For these states, ground-state quality is therefore the dominant limitation on the extracted bands and the principal target for improvement with larger variational ansätze.
```
REPLACE
```latex
(delete)
```
