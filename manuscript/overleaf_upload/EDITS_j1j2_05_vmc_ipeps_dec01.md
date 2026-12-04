# J1–J2, J2 = 0.5: same-lattice VMC gap at M + iPEPS note (1 Dec)

Figure 3(d) and fig_j1j2_sizes stay as they are (VMC 22×22 at 0.45/0.55 + Chen–Heyl star). Line numbers refer to the Nov27 mirror.

**New reference value.** Ferrari & Becca 2020, Fig. 4 (upper panel, 10×10): lowest triplet at q = (π,π), J2/J1 = 0.50 → **0.216(3) J₁**.
- It was read from the vector paths of `fig4.pdf` in the arXiv source, not by eye. The error is the plotted error bar.
- Stored in `paper/5_j1j2_J2_0.5/literature/ferrari_becca_2020_triplet_gap_M.csv`, which also has J2 = 0.48–0.58 on 10×10 and 16×16.
- Hamiltonian: J1 Σ S·S + J2 Σ S·S with spin-1/2 operators, the same convention as Chen & Heyl, whose 10×10 gap is 0.2209(14).

---

## E1. Table `tab:compare`, M row (L757)

FIND
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$ & NQS, $S=1$ gap \cite{ChenHeyl2024} \\
```
REPLACE
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$; $0.216(3)^{g}$ & NQS \cite{ChenHeyl2024}; VMC \cite{FerrariBecca2020}, $S=1$ gap \\
```

## E2. Table footnotes: add (g) after footnote (f) (after L768, before `}` of the caption)

FIND
```latex
Over $t\le0.40$ this gap advances the phase by only $0.35$\,rad (about $6\,\%$ of a period) and the fitted pole by $0.14$\,rad, so the window does not separate them.
```
REPLACE
```latex
Over $t\le0.40$ this gap advances the phase by only $0.35$\,rad (about $6\,\%$ of a period) and the fitted pole by $0.14$\,rad, so the window does not separate them.
$^{g}$Lowest $S=1$ excitation at M on the same lattice and coupling from Gutzwiller-projected fermionic wave functions, read from Fig.~4 of Ref.~\cite{FerrariBecca2020}.
```

## E3. Footnote (d) (L766)

FIND
```latex
as no large-lattice spectrum has been published at this coupling;
```
REPLACE
```latex
as no converged large-lattice spectrum has been published at this coupling (iPEPS excitations up to bond dimension $D=4$ are not converged in $D$~\cite{Tu2024});
```

## E4. Results text, M point (L923)

FIND
```latex
The same-lattice $S=1$ gap, $0.221(1)\,J$~\cite{ChenHeyl2024} (\cref{tab:compare}), lies between these values.
```
REPLACE
```latex
The same-lattice $S=1$ gap, $0.221(1)\,J$ from neural-network states~\cite{ChenHeyl2024} and $0.216(3)\,J$ from VMC~\cite{FerrariBecca2020} (\cref{tab:compare}), lies between these values.
```

## E5. Results text, X point (L926)

FIND
```latex
with a weight that decreases with system size~\cite{NomuraImada2021}.
```
REPLACE
```latex
with a weight that decreases with system size~\cite{NomuraImada2021}. In iPEPS excitation calculations at this coupling, the gap at X decreases as the bond dimension grows to $D=4$ and may close~\cite{Tu2024}.
```

## E6. Bibliography (`theory_refs.bib`, append). Both checked on Crossref.

```bibtex
@article{FerrariBecca2020,
  author  = {Ferrari, Francesco and Becca, Federico},
  title   = {Gapless spin liquid and valence-bond solid in the {$J_1$--$J_2$} {Heisenberg} model on the square lattice: Insights from singlet and triplet excitations},
  journal = {Phys. Rev. B}, volume = {102}, pages = {014417}, year = {2020}, doi = {10.1103/PhysRevB.102.014417}}
@article{Tu2024,
  author  = {Tu, Wei-Lin and Vanderstraeten, Laurens and Schuch, Norbert and Lee, Hyun-Yong and Kawashima, Naoki and Chen, Ji-Yao},
  title   = {Generating Function for Projected Entangled-Pair States},
  journal = {PRX Quantum}, volume = {5}, pages = {010335}, year = {2024}, doi = {10.1103/PRXQuantum.5.010335}}
```

### Notes (not for the paper)
- Tu et al. call (π,0) "M". In our notation that point is X, which E5 uses.
- On 16×16, Ferrari–Becca give 0.068(4) J and Chen–Heyl give 0.120(13) J. The two agree only on 10×10, which is the lattice we compare on.
- Ferrari–Becca's (π,0) excitation is a singlet, which S(k,ω) does not see, so there is still no same-lattice reference at X.

---

## Figures (user 1 Dec: add the 10×10 VMC point)

Upload from `upload_figures_dec01/`, replacing the files of the same name. The old versions are kept as `*.bak_pre_fb2020.pdf`.
- `main/fig_bands_j1j2.pdf` (Fig. 3). Panel (d) gains an open square: the F&B 2020 VMC gap of 0.216 J. The star and the square sit ±0.18 path units on either side of M because they differ by only 0.005 J. A fourth entry is added to the legend under (d).
- `J1J2/fig_j1j2_sizes.pdf` (appendix). Panel (f) gets the same change, and the legend gains a third row under the C&H entry.

Both figures were redrawn with `J10POOL=pool_thu`, the 26 Nov freeze pool. Before the change, that pool reproduced the staged figures pixel for pixel; the scripts' default pool does not.

## E7. Fig. 3 caption (L851)

FIND
```latex
and the $S=1$ gap at M on the same lattice and coupling (star, $0.221\,J$) \cite{ChenHeyl2024};
```
REPLACE
```latex
and the $S=1$ gap at M on the same lattice and coupling from neural-network states (star, $0.221\,J$) \cite{ChenHeyl2024} and from VMC (square, $0.216\,J$) \cite{FerrariBecca2020}, drawn slightly apart for visibility;
```

## E8. Appendix sizes-figure caption (L3000)

FIND
```latex
star in (f): $S=1$ gap at M on the same lattice \cite{ChenHeyl2024}
```
REPLACE
```latex
star and square in (f): $S=1$ gap at M on the same lattice from neural-network states \cite{ChenHeyl2024} and VMC \cite{FerrariBecca2020}, drawn slightly apart for visibility
```
