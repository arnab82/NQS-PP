# 10×10 J2/J1 = 0.5: new pool + same-lattice S = 1 gap at M (26 Nov 2026)

Two changes, only 10×10:
1. New pool `pool_thu`: t ≤ 0.40 from 229 xx / 208 zz tasks (53 650 xx / 83 200 zz samples at t = 0.40; was 194 / 184,
   46 200 / 73 600). The old pool reproduces every current number with the same code.
2. Same-lattice, same-coupling reference at M: S = 1 gap on 10×10 at J2/J1 = 0.5 = 0.2209(14) J, Chen & Heyl, Nat. Phys. 20,
   1476 (2024) [ChenHeyl2024, already in the bib], exact numbers from their Zenodo data (MinSR-main/data/Fig3.csv), saved in
   paper/5_j1j2_J2_0.5/literature/chen_heyl_2024_gap_M_J2_0.5.csv:
   L = 6: 0.47026 (0); 8: 0.30547(45); 10: 0.2209(14); 12: 0.1724(36); 16: 0.120(13); 20: 0.085(12).
   How they get it: deep residual-network NQS (ResNet, ~10^5 parameters) trained with MinSR separately in the ground-state
   sector (S = 0, k = Γ) and in the S = 1, k = M sector (momentum + C4v + spin-inversion projections), each improved by one
   Lanczos step and extrapolated to zero energy variance (their Methods; Extended Data Fig. 3); Δ = E(S=1, M) − E(S=0, Γ).
   They give only M. X: Nomura & Imada [NomuraImada2021] give the triplet along Γ–X–M–Γ on 8×8, 12×12, 16×16 only
   (RBM + pair-product states projected onto momentum, total spin and point group; lowest state of each sector), as figures:
   at X about 0.6 / 0.49 / 0.39 J (Fig. 5b, Fig. 3), weight of the lowest triplet at X falling with L (Fig. 6a) -> text only.

Unchanged: first moment 0.46(3) J, S(M)/N 0.0173(2), norm 96.5 %, "no resolved line shifts by more than 0.09 J".
VMC 22×22 at 0.45 / 0.55 stays in the figures (band shape along the path; Chen & Heyl give M only).

## Figures (upload; staged in overleaf_upload/figures/..., old versions in figures/bak_pre_10x10_thu/)
- main/fig_bands_j1j2.pdf        panel d: new pool + open star at M (C&H 0.221 J), VMC 0.45/0.55 kept
- J1J2/fig_j1j2_sizes.pdf        panel f: same
- appendix/fig_first_moment_M.pdf panel b: C&H S = 1 gap at M for L = 6–20 (stars, dotted)
- main/fig_fss_noss.pdf          10×10 point from the new pool (same value)

## tab:compare (L746–748) — replace the three 10×10 rows by
```latex
 & $10\times10$ / -- & $\omega(\pi,0)$ & $\le0.88(8)$ & $(0.44;\ 0.36)^{d}$ & VMC at 0.45; 0.55 \cite{FerrariBecca2018} \\
 & & six further momenta$^{e}$ & within $2.3\sigma$ of & $(0.45;\ 0.55)^{d}$ & VMC at 0.45; 0.55 \cite{FerrariBecca2018} \\
 & $10\times10$ / $10\times10$ & $\omega(\pi,\pi)$, lowest pole & $0.09(5)$ & $0.221(1)^{f}$ & NQS, $S=1$ gap \cite{ChenHeyl2024} \\
 & $10\times10$ / -- & $\langle\omega\rangle_{\rm M}$ (first moment) & $\le0.46(3)$ & -- & \\
```
Footnote e (L757): find
`three lie between the two VMC curves, and the largest distance from the nearer curve is $1.5\sigma$, at $(\pi,\pi/5)$.`
replace
`three lie between the two VMC curves, two lie within $0.8\sigma$ of the nearer curve, and $(\pi,\pi/5)$ lies $2.3\sigma$ above it.`
New footnote f (after e):
```latex
$^{f}$Gap between the ground state ($S=0$, $\Gamma$) and the lowest $S=1$ state at M on the same lattice and coupling, from deep residual-network states trained separately in the two symmetry sectors, each improved by one Lanczos step and extrapolated to zero energy variance; value from the data deposited with Ref.~\cite{ChenHeyl2024}. Over $t\le0.40$ both this gap and the fitted pole give a phase $\omega t<0.1$, so the window does not separate them.
```

## Main text, 10×10 paragraph (L909–912)
Find:
```latex
At $M$, most spectral weight lies near $\omega=0$.
The first moment of the spectrum, $\langle\omega\rangle_{\mathrm M}=\int\omega\,S(\mathrm M,\omega)\,d\omega/S(\mathrm M)$, follows from the slope of $\mathrm{Im}\,C(\mathrm M,t)$ at $t=0$ without a fit and bounds the lowest excitation from above; it is $0.46(3)\,J$ (\cref{fig:app-first-moment}).
Together with the exact lowest level falling from $0.87\,J$ on 16 sites to $0.50\,J$ on 36 sites, this is consistent with a small or vanishing gap.
At $X$, the fitted line is window-limited and should be treated as an upper bound: it shifts downward as the window widens while its spectral weight decreases.
```
Replace:
```latex
At $M$, most spectral weight lies near $\omega=0$; the lowest pole is $0.09(5)\,J$.
On the same lattice and at the same coupling, the gap to the lowest $S=1$ state at M is $0.221(1)\,J$, obtained with deep neural-network states trained separately in the $S=0$ and $S=1$ symmetry sectors, each improved by a Lanczos step and extrapolated to zero energy variance~\cite{ChenHeyl2024}.
Over $t\le0.40$ both frequencies advance the phase by less than $0.1$, so the window resolves only that the line lies near zero, not its value.
The first moment of the spectrum, $\langle\omega\rangle_{\mathrm M}=\int\omega\,S(\mathrm M,\omega)\,d\omega/S(\mathrm M)$, follows from the slope of $\mathrm{Im}\,C(\mathrm M,t)$ at $t=0$ without a fit and bounds the lowest excitation from above; it is $0.46(3)\,J$, above the $S=1$ gap (\cref{fig:app-first-moment}).
Together with the exact lowest level falling from $0.87\,J$ on 16 sites to $0.50\,J$ on 36 sites, and with the $S=1$ gap of Ref.~\cite{ChenHeyl2024} falling to $0.085(12)\,J$ on $20\times20$, this is consistent with a small or vanishing gap.
At $X$, the fitted line is window-limited and should be treated as an upper bound: it shifts downward as the window widens while its spectral weight decreases.
Finite-lattice studies at the same coupling place the lowest triplet at X near $0.6$ and $0.49\,J$ on $8\times8$ and $12\times12$, from RBM--pair-product states projected onto each momentum and total-spin sector, and find that it carries a decreasing fraction of the weight at X as the lattice grows~\cite{NomuraImada2021}; our $10\times10$ line, $0.88(8)\,J$, lies above it, as expected for a window-limited momentum.
```

## Other text
L915: `to at most $0.94(8)\,J$ at $0.5$` → `to at most $0.88(8)\,J$ at $0.5$`
L966 (conclusion): find
`At $X$, the excitation is bounded from above by $0.94(8)\,J$; at $M$, most of the spectral weight lies near zero frequency, and the fit-free first moment is $0.46(3)\,J$.`
replace
`At $X$, the excitation is bounded from above by $0.88(8)\,J$; at $M$, most of the spectral weight lies near zero frequency, and the fit-free first moment, $0.46(3)\,J$, lies above the $S=1$ gap of $0.22\,J$ computed on the same lattice~\cite{ChenHeyl2024}.`

## Captions
fig:bands-frustrated (L840), find
`with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ (dashed) and $0.55$ (dotted) \cite{FerrariBecca2018}; the near-zero pole at M is drawn at its fitted value, $0.07(6)\,J$.`
replace
`with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ (dashed) and $0.55$ (dotted) \cite{FerrariBecca2018} and the $S=1$ gap at M on the same lattice and coupling (star, $0.221\,J$) \cite{ChenHeyl2024}; the near-zero pole at M is drawn at its fitted value, $0.09(5)\,J$.`

fig:app-first-moment (after the sentence ending `Supplemental Fig.~5 of Ref.~\cite{FerrariBecca2018}.`), add:
`Stars in (b): gap to the lowest $S=1$ state at M for $L=6$--20 at $J_2/J_1=0.5$, from neural-network states in the $S=0$ and $S=1$ sectors with a Lanczos step and zero-variance extrapolation, from the data deposited with Ref.~\cite{ChenHeyl2024}.`

fig:j1j2 (L2982), find
`46\,200 $xx$ and 73\,600 $zz$ samples)` → `53\,650 $xx$ and 83\,200 $zz$ samples)`
and find
`dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 \cite{FerrariBecca2018}.}`
replace
`dashed and dotted: VMC on 22$\times$22 at $J_2=0$ and 0.3 in (b, c) and at $J_2=0.45$ and 0.55 in (f) \cite{FerrariBecca2018}; star in (f): $S=1$ gap at M on the same lattice \cite{ChenHeyl2024}.}`

## Appendix table, 10×10 rows (L2916–2931): replace all 16 rows
```latex
$(3\pi/5,2\pi/5)$ & 0.70 & 1.56(8) & 1.58(4) & 1.60(4) & -- & -- & & \\
$(4\pi/5,\pi/5)$ & 0.73 & 1.06(7) & 1.11(4) & 1.15(3) & -- & -- & & \\
$(\pi,0)$ & 0.72 & 0.97(9) & 0.94(7) & 0.88(8) & 0.44 & 0.36 & & \\
$(\pi,\pi/5)$ & 0.97 & 0.82(7) & 0.79(5) & 0.79(5) & 0.68 & 0.48 & & \\
$(\pi,2\pi/5)$ & 1.44 & 0.95(3) & 0.93(3) & 0.91(3) & 0.98 & 0.77 & & \\
$(\pi,3\pi/5)$ & 2.09 & 0.94(3) & 0.90(2) & 0.87(2) & 0.98 & 0.82 & & \\
$(\pi,4\pi/5)$ & 3.47 & 0.57(2) & 0.53(2) & 0.51(2) & 0.58 & 0.53 & & \\
$(\pi,\pi)$ & 6.93 & 0.19(4) & 0.15(3) & 0.09(5) & 0.03 & 0.03 & & \\
$(4\pi/5,4\pi/5)$ & 2.42 & 0.89(2) & 0.86(2) & 0.83(2) & 0.88 & 0.80 & & \\
$(3\pi/5,3\pi/5)$ & 1.01 & 1.51(7) & 1.52(4) & 1.50(4) & 1.63 & 1.52 & & \\
$(2\pi/5,2\pi/5)$ & 0.44 & 1.74(14) & 1.71(14) & 1.77(8) & 1.62 & 1.59 & & \\
$(\pi/5,\pi/5)$ & 0.13 & 0.67(38) & 1.24(29) & 1.18(23) & 0.89 & 0.82 & & \\
$(0,\pi/5)$ & 0.08 & 0.86(30) & 0.96(31) & 0.68(35) & 0.62 & 0.59 & & \\
$(0,2\pi/5)$ & 0.18 & 1.31(24) & 1.26(23) & 1.06(28) & 1.01 & 0.96 & & \\
$(0,3\pi/5)$ & 0.38 & 1.28(29) & 1.08(24) & 1.28(16) & 1.04 & 1.09 & & \\
$(0,4\pi/5)$ & 0.56 & 1.05(15) & 1.13(9) & 1.05(10) & 0.76 & 0.71 & & \\
```
Table caption: after `where it is digitized;` add `the $S=1$ gap at M on the same lattice is $0.221(1)\,J$ \cite{ChenHeyl2024};`
