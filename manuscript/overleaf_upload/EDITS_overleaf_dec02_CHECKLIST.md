# What to put in Overleaf, 2 Dec (against overleaf_dec1.tex)

## 1. Figures to upload

Upload from `overleaf_upload/upload_figures_new/`. All three are new file names, so nothing already in Overleaf is replaced.

| Upload | Overleaf folder | Used at | Status |
|---|---|---|---|
| `main/fig_bands_signfree_strips.pdf` | `figures/main/` | L831 | Already included in dec1 |
| `main/fig_bands_j1j2_strips.pdf` | `figures/main/` | L874 | Renamed (no date): change the include, see below; panel (c) is now 58/58 at t ≤ 0.35, with Lanczos in dark orange |
| `J1J2/fig_j1j2_sizes_v2.pdf` | `figures/J1J2/` | L3004 | Change the include, item 2.F |

Not uploaded: the standalone 6×6 figures (`J1J2/fig_j205_6x6_sameway_t0.35_x58z58.pdf`, `J1J2/fig_j205_6x6_bands_main_t035_x58z58.pdf`). They are not in the paper.

### Includes for the renamed figures (L831, L874)

FIND
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_signfree_strips.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_bands_signfree_strips.pdf}
```
FIND
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_j1j2_dec01_strips.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_bands_j1j2_strips.pdf}
```

## 2. Text edits, in this order

### A. Band captions and includes: `EDITS_band_captions_dec01.md`
- **S1:** the sign-free caption.
- **J1:** the J₁–J₂ caption (already in dec1 at L874–879).
- **J2:** the J₂ = 0.3 second-line sentence.
- **J3:** the 6×6 window in the methods, after reading the 6×6 norm at t = 0.35 from the Quartz log.
- **Sign-free side edits:** E2–E4 of `EDITS_fig_bands_signfree_caption_dec01.md`.

### B. 10×10 references and iPEPS: `EDITS_j1j2_05_vmc_ipeps_dec01.md`
Apply E1–E6. Skip E7, which the J1 caption replaces, and E8, which item F below replaces.

**E6 is required.** `\cite{FerrariBecca2020}` is already in the dec1 caption (L878), but `theory_refs.bib` has neither `FerrariBecca2020` nor `Tu2024`.

### C. Bilayer weight sentence (results L898)
dec1 has reworded the item-7 sentence, so the old FIND in `EDITS_bilayer_weight_dec01.md` no longer matches. Use this instead:

FIND
```latex
At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution; the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```
REPLACE
```latex
At $(4\pi/5,4\pi/5,\pi)$, next to the Goldstone mode, two lines share the weight but lie closer than the frequency resolution: the lower one, which we show, carries only $24\,\%$ of $S(\mathbf k)$, most of the weight lies in a second pole near $1.9\,J$, and the lower one lies within $2\sigma$ of QMC (\cref{app:sys-bilayer}).
```

### D. 6×6, J₂ = 0.5: `tab:compare` (L745–747 and caption L755)

The pool is 58 xx / 58 zz tasks at t ≤ 0.35, 116 000 samples per channel. The reference values in the table stay as they are.

FIND
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.50(2)$ &
```
REPLACE
```latex
$J_1$--$J_2$, $J_2/J_1=0.5$ & $6\times6$ / $6\times6$ & $\omega(\pi,\pi)$ & $0.48(1)$ &
```
FIND
```latex
 & & $\omega(2\pi/3,\pi/3)$ & $1.47(8)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
```
REPLACE
```latex
 & & $\omega(2\pi/3,\pi/3)$ & $1.50(3)$ & $1.45$ & Lanczos \cite{FerrariBecca2018} \\
```
FIND
```latex
 & & $\omega(\pi,0)$ & $0.89(8)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```
REPLACE
```latex
 & & $\omega(\pi,0)$ & $0.93(3)$ & $0.78$, $1.33^{c}$ & Lanczos \cite{FerrariBecca2018} \\
```
FIND (caption)
```latex
($t\le0.35$ for the $2\times10\times10$ bilayer,
```
REPLACE
```latex
($t\le0.35$ for the $2\times10\times10$ bilayer and the $6\times6$ lattice at $J_2/J_1=0.5$,
```

### E. 6×6 results paragraph (L939–940)

FIND (two lines)
```latex
On the $6\times6$ lattice, the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
At $X$, two exact eigenstates lie closer than the frequency resolution of the time window, and the extracted line, $0.89(8)\,J$, lies close to the lower of them ($0.78\,J$), within $1.4$ standard errors.
```
REPLACE
```latex
On the $6\times6$ lattice ($t\le0.35$), the PP-NQS spectrum reproduces the exact Lanczos energies at $M$ and $(2\pi/3, \pi/3)$ (\cref{fig:bands-frustrated}c, \cref{tab:compare}).
Along the zone boundary the lines lie $0.1$--$0.2\,J$ above the lowest exact level; at $X$, two exact eigenstates ($0.78$ and $1.33\,J$) lie closer than the frequency resolution of the window.
The exact spectrum, fitted in the same way on the same window, gives the same lines: PP-NQS agrees with it within $0.04\,J$ at every momentum with $S(\mathbf k)>0.5$, so the remaining offset reflects the window, not the state.
The PP-NQS lines also lie closer to the exact levels than the VMC results of Ref.~\cite{FerrariBecca2018} at seven of nine momenta (median deviation $0.10$ against $0.16\,J$).
```

### F. Appendix sizes figure (L3004–3005)

FIND
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes.pdf}
```
REPLACE
```latex
\includegraphics[width=0.95\linewidth]{J1J2/fig_j1j2_sizes_v2.pdf}
```
FIND
```latex
Windows $t\le0.30$, and $t\le0.40$ for 10$\times$10
```
REPLACE
```latex
Windows $t\le0.30$, $t\le0.35$ for 6$\times$6 at $J_2=0.5$ (58 $xx$ and 58 $zz$ tasks), and $t\le0.40$ for 10$\times$10
```
This version also contains E8 of `EDITS_j1j2_05_vmc_ipeps_dec01.md`: the square marker in (f), with a third legend row. Apply E8's caption text too.

### G. Appendix 6×6 paragraph (L2993–2996)

FIND
```latex
is the reference (\cref{fig:j1j2}e): M 0.49(4) / 0.50(2)\,$J$ (exact 0.50), X 0.84(14) / 0.89(8)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.39(16) / 1.47(8)\,$J$ (exact 1.45) at $t\le0.25$ / 0.30; no weight at $\omega<0$.
```
REPLACE
```latex
is the reference (\cref{fig:j1j2}e): M 0.49(1) / 0.48(1)\,$J$ (exact 0.50), X 0.94(4) / 0.93(3)\,$J$ (exact 0.78), $(2\pi/3,\pi/3)$
1.48(5) / 1.50(3)\,$J$ (exact 1.45) at $t\le0.30$ / 0.35 (58 $xx$ and 58 $zz$ tasks, 116\,000 samples per channel); no weight at $\omega<0$.
```
FIND
```latex
The flat part of the zone boundary, $(\pi,\pi/3)$ 1.00(3) and $(\pi,2\pi/3)$ 0.89(2)\,$J$,
```
REPLACE
```latex
The flat part of the zone boundary, $(\pi,\pi/3)$ 0.96(2) and $(\pi,2\pi/3)$ 0.89(1)\,$J$,
```

### H. Appendix "What is resolved" (L3014–3018)

FIND
```latex
within 0.08\,$J$ and the pencil within 0.03\,$J$.
```
REPLACE
```latex
within 0.07\,$J$ and the pencil within 0.01\,$J$.
```
FIND
```latex
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within error, and X, 0.89(8)\,$J$, lies 0.11\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), within 1.4 standard deviations. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.2--0.3\,$J$, as expected from their weight, and are shown with these errors.
```
REPLACE
```latex
Against the exact spectrum, M and $(2\pi/3,\pi/3)$ agree within two standard deviations, and X, 0.93(3)\,$J$, lies 0.15\,$J$ above the lower of the two
exact peaks at X (0.78 and 1.33\,$J$), which the window cannot separate; the exact spectrum fitted on the same window gives 0.93(4)\,$J$. The three momenta nearest $\Gamma$, with $S(\mathbf k)<0.45$, are
sampling-limited: their lines carry errors of 0.08--0.14\,$J$, as expected from their weight, and are shown with these errors.
```

### I. Appendix table `tab:app-j1j2-05`, 6×6 block (L2923–2932) and caption (L2957)

Replace the header row and the nine rows:
```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.30$ & $t\le0.35$ & pencil & exact, same fit & Lanczos & VMC & \\
\midrule
$(2\pi/3,\pi/3)$ & 0.70 & 1.48(5) & 1.50(3) & 1.50 & 1.50(3) & 1.45, 2.10 & 1.66 & \\
$(\pi,0)$ & 0.80 & 0.94(4) & 0.93(3) & 0.92 & 0.93(4) & 0.78, 1.33 & 0.96 & \\
$(\pi,\pi/3)$ & 1.31 & 0.99(2) & 0.96(2) & 0.96 & 0.94(2) & -- & 0.99 & \\
$(\pi,2\pi/3)$ & 2.42 & 0.90(1) & 0.89(1) & 0.89 & 0.89(1) & -- & 0.95 & \\
$(\pi,\pi)$ & 4.95 & 0.49(1) & 0.48(1) & 0.48 & 0.52(1) & 0.50 & 0.51 & \\
$(2\pi/3,2\pi/3)$ & 1.34 & 1.45(2) & 1.44(1) & 1.44 & 1.41(2) & -- & 1.55 & \\
$(\pi/3,\pi/3)$ & 0.33 & 1.32(23) & 1.40(14) & 1.54 & 1.56(9) & -- & 1.45 & \\
$(0,\pi/3)$ & 0.15 & 1.52(9) & 1.48(8) & 1.53 & 1.36(13) & -- & 1.35 & \\
$(0,2\pi/3)$ & 0.41 & 1.29(15) & 1.38(10) & 1.63 & 1.41(9) & -- & 1.47 & \\
```

Caption, FIND
```latex
Middle: $J_2/J_1=0.5$ on $6\times6$, with the exact Lanczos peaks of the same lattice \cite{FerrariBecca2018}.
```
REPLACE
```latex
Middle: $J_2/J_1=0.5$ on $6\times6$, rank 2 on $t\le0.30$ and $0.35$ and the pencil on $t\le0.35$ (58 $xx$ and 58 $zz$ tasks), with the exact spectrum fitted in the same way on $t\le0.35$, and the exact Lanczos peaks and VMC of the same lattice \cite{FerrariBecca2018}.
```

## Notes

- **All 6×6 numbers come from one pool** (58/58, `out/j1j2_05_6_dec02_x58z58_table.csv`), including the t ≤ 0.30 column. The 100/100 t ≤ 0.30 pool is not used in the paper.
- **The lowest exact level at X is 0.78 J in the table but 0.74 J on the drawn Lanczos line**, which comes from a separate intensity-profile digitization. The text and tables use the table's peak reading. The "median deviation 0.10 against 0.16 J" uses the line values at all nine momenta. Neither choice changes the seven-of-nine result.
- **Negative-frequency weight** in the new 6×6 fit appears only at Γ, where it is 0.3 % of a near-zero S(Γ). So "no weight at ω < 0" still holds on the path.
