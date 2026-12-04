# Overleaf edits — 24 Nov 2026 (cluster copies of 24 Nov, both machines)

Base: your Overleaf recopy of 24 Nov 11:03 (`results_discussion_standalone.tex.bak_20261124tue`).
The full updated Results section is `results_discussion_standalone.tex` (every edit in Part B applied there).
Each item: **find** (your current text) → **replace**. Read the paragraph in Overleaf first; if it differs, tell me.

**Still open (Part F):** the 16-site bilayer w10 test (running), the Goldstone sentence, the bilayer bootstrap rule.

---

## A. Figures to upload

| Overleaf path | Change |
|---|---|
| `main/fig_bands_j1j2.pdf` | new 8×8 (J2 = 0.2, 0.3) and 10×10 pools; line through Γ in all panels; J2 = 0.3 Σ = 2.32 (standard rule) |
| `main/fig_bands_signfree.pdf` | 10×10 QMC + SAC diamond at X in (b); bilayer (0,0,π), (π/5,0,0) from the t ≤ 0.25 bootstrap |
| `main/fig_accuracy.pdf`, `main/fig_accuracy_row.pdf` | J2 = 0.5 4×4 from 14 xx / 16 zz tasks; no 16-site bilayer |
| `bilayer-heis/fig_bilayer_sizes.pdf` | same two bilayer points in the 2×10×10 panels |
| `J1J2/fig_j1j2_03_sizes.pdf` | **new** (appendix, Part E2) |

---

## B. Results section (`results_discussion_standalone.tex`)

**B1. Accuracy caption, sample counts**
find: `and $8\,000$ at $J_2/J_1=0.5$.`
replace: `and $28\,000$ ($C^{xx}$) and $32\,000$ ($C^{zz}$) at $J_2/J_1=0.5$.`

**B2. Accuracy paragraph**
find: `and $0.01\,J$ at $J_2/J_1=0.5$ with the $\alpha=8$ pair-product state, the largest being $0.23(29)\,J$`
replace: `and $0.015\,J$ at $J_2/J_1=0.5$ with the $\alpha=8$ pair-product state, the largest being $0.15(28)\,J$`

**B3. Weak-momenta sentence**
find: `the largest deviation, $0.23(29)\,J$ at $(\pi/2,0)$`
replace: `the largest deviation, $0.15(28)\,J$ at $(\pi/2,0)$`

**B4. `tab:compare` — new row** (after the 2D Heisenberg $8\times8$ ratio rows, before the $10\times10$ $S(\pi,\pi)/N$ row)
```latex
 & $10\times10$ / $10\times10$ & $\omega(\pi,0)$ & $2.42(5)$ & $2.22$ & QMC + SAC \cite{Shao2017} \\
```

**B5. `tab:compare` — bilayer rows**
```latex
Heisenberg bilayer, & $2\times10\times10$ / $2\times20\times20$ & $\omega(\pi,\pi,0)$ & $2.54(10)$ & $2.34$ & QMC + SAC \cite{Lohofer2015} \\
$J_\perp=J$ & & $\omega(\pi,0,\pi)$ & $2.89(7)$ & $2.87$ & QMC + SAC \cite{Lohofer2015} \\
 & & $\omega(\pi,0,0)$ & $2.97(11)$ & $2.83$ & QMC + SAC \cite{Lohofer2015} \\
 & & median $\omega-\omega_{\rm QMC}$ & $0.11$ & -- & \\
```
(was 2.52(10), 2.93(17), 2.94(13), 0.12). The draft note "provisional until the remaining tasks are pooled" stays (37 xx / 41 zz of 48 tasks).

**B6. `tab:compare` — J1–J2 rows**
- J2 = 0.2: `$1.26(25)$` → `$1.35(18)$`; `$2.17(13)$` → `$2.16(10)$`
- J2 = 0.3: `$1.34(34)^{b}$` → `$2.32(35)^{b}$`
- 10×10 J2 = 0.5: `$\le0.83(13)$` → `$\le0.97(9)$`

**B7. Footnote b**
find: `$^{b}$Sampling-limited: the pole carries $24\,\%$ of the spectral weight.`
replace: `$^{b}$Sampling-limited ($S(\mathbf k)=0.66$); a weaker pole below the line carries $18\,\%$ of the weight and is not stable across task subsets.`

**B8. `fig:bands-signfree` caption** — append to the panel (b) sentence (after "no points at M and $\Gamma$)."):
```latex
 The open diamond marks the QMC + SAC magnon energy at $(\pi,0)$ on the same $10\times10$ lattice, $2.22\,J$, from Fig.~7(a) of Ref.~\cite{Shao2017}.
```
and append to the panels (c, d) sentence (after "better than $0.01\,J$)."):
```latex
 At $(0,0,\pi)$ and $(\pi/5,0,0)$, where $S(\mathbf k)$ is small and the $t\le0.30$ fit is unstable, the symbol shows the median of the task bootstrap on $t\le0.25$ and the bar its 16--84\,\% range; $(\pi/5,0,0)$, next to $\Gamma$, remains window-limited.
```

**B9. `fig:bands-frustrated` caption, panel (d)**
find: `drawn at its fitted value, $-0.06(14)\,J$.`
replace: `drawn at its fitted value, $0.06(7)\,J$.`

**B10. Bilayer paragraph**
- find: `PP-NQS lies a median $0.12\,J$ above` → replace: `PP-NQS lies a median $0.11\,J$ above`
- find the sentence `Nearly all momenta agree with QMC within $0.24\,J$, with only two exceptions: … (\cref{app:sys-bilayer}).` → replace:
```latex
All momenta but one agree with QMC within $0.24\,J$. The exception, $(0,0,\pi)$, is sampling-limited: on $t\le0.30$ the bootstrap replicas split between two poles, while on $t\le0.25$ the line is $2.35\,J$ ($16$--$84\,\%$ range $2.16$--$2.53\,J$) against $2.31\,J$ from QMC (\cref{app:sys-bilayer}).
```
- find: `A longer window, a rank-1 fit, or the larger lattice gives a single pole consistent with QMC (\cref{app:sys-bilayer}).` → replace:
```latex
A longer window, a rank-1 fit, or the larger lattice gives a single pole consistent with QMC; on $2\times10\times10$ it is $2.97(11)\,J$ against $2.83\,J$ (\cref{app:sys-bilayer}).
```
- delete: `{\color{orange}re-check the 2x10x10 X value against the iso t<=0.30 pool before upload}`

**B11. J2 = 0.3 paragraph** — replace the two sentences starting `At $J_2/J_1=0.3$, the spectrum lies above the VMC band` and `Along the path, only $\Sigma$…`, and the orange note, with:
```latex
At $J_2/J_1=0.3$, the $8\times8$ line follows the VMC band at $X$, $1.04(25)\,J$ against $1.07\,J$, and between $X$ and $M$ (\cref{fig:bands-frustrated}b); between $\Gamma$ and $X'$, where the weight is small, it lies below the band with large uncertainties. It also shows a softened mode at $M$.
At $\Sigma=(\pi/2,\pi/2)$ the line is $2.32(35)\,J$, between the exact $4\times4$ value ($2.17\,J$) and VMC on $22\times22$ ($1.93\,J$); this momentum is sampling-limited (\cref{tab:compare}).
```

**B12. 10×10 J2 = 0.5 paragraph** — delete `{\color{orange}update X and S(M)/N at J2 = 0.5 after the extra samples are pooled.}` ("no resolved line shifts by more than $0.09\,J$" stays: still 0.09 J).

**B13. X across couplings**
find: `The softening at $X$ is systematic across the three couplings: the line falls from $1.26(25)\,J$ at $J_2/J_1=0.2$ to at most $0.83(13)\,J$ at $J_2/J_1=0.5$ (\cref{fig:bands-frustrated}).`
replace:
```latex
The line at $X$ decreases with frustration, from $1.35(18)\,J$ at $J_2/J_1=0.2$ through $1.04(25)\,J$ at $0.3$ to at most $0.97(9)\,J$ at $0.5$ (\cref{fig:bands-frustrated}); neighbouring values agree within their uncertainties, so the trend rests on the three couplings together.
```

**B14. Leftovers** — delete the stray line `That makes the size dependence clearer. I’d write:` and `{\color{orange}update X and S(M)/N at J2 = 0.3 after the extra samples are pooled.}`. $S(\mathrm M)/N$ values (0.054, 0.048, 0.034, 0.0175) are unchanged.

---

## C. `fig:accuracy` caption
Only B1 changes. The 16-site bilayer stays out (Part F1).

---

## D. Appendix — J1–J2, J2 = 0.2 (`app:sys-j1j2-02`)

**D1. Table `tab:app-j1j2-02`** — replace the body (8×8, now 210 xx / 208 zz tasks):
```latex
$(\pi/2,\pi/2)$ & 0.70 & 2.10(22) & 2.16(10) & 2.20 \\
$(3\pi/4,\pi/4)$ & 0.67 & 1.84(11) & 1.89(6) & 1.89 \\
$(\pi,0)$ & 0.66 & 1.09(40) & 1.35(18) & 1.26 \\
$(\pi,\pi/4)$ & 0.82 & 1.73(15) & 1.74(9) & 1.74 \\
$(\pi,\pi/2)$ & 1.23 & 1.78(6) & 1.77(4) & 1.77 \\
$(\pi,3\pi/4)$ & 2.24 & 1.26(1) & 1.25(1) & 1.23 \\
$(\pi,\pi)$ & 13.86 & 0.10(2) & 0.12(1) & 0.12 \\
$(3\pi/4,3\pi/4)$ & 1.62 & 1.64(2) & 1.62(1) & 1.62 \\
$(\pi/4,\pi/4)$ & 0.24 & 0.91(45) & 1.24(22) & 1.22 \\
$(0,\pi/4)$ & 0.20 & 0.51(30) & 0.61(18) & 0.57 \\
$(0,\pi/2)$ & 0.35 & 1.66(13) & 1.70(7) & 1.71 \\
$(0,3\pi/4)$ & 0.56 & 1.28(35) & 1.59(12) & 1.64 \\
```

**D2. Bands paragraph, 8×8 part**
find: `$(\pi/2,\pi/2)$ 2.06(24) / 2.17(13)\,$J$; at X the two windows give 0.76(57) and 1.26(25)\,$J$ so the line at X is sampling-limited with the present samples.`
replace: `$(\pi/2,\pi/2)$ 2.10(22) / 2.16(10)\,$J$, X 1.09(40) / 1.35(18)\,$J$.`
(and `$(\pi,3\pi/4)$ 1.26(2)` → `1.26(1)`, `$(3\pi/4,3\pi/4)$ 1.64(3)` → `1.64(2)`)

**D3. "What is resolved" paragraph** — replace with:
```latex
\paragraph{What is resolved.} Five momenta are resolved to 0.06\,$J$ or better (\cref{tab:app-j1j2-02}): $(3\pi/4,\pi/4)$ 1.89(6),
$(\pi,\pi/2)$ 1.77(4), $(\pi,3\pi/4)$ 1.25(1), M 0.12(1) and $(3\pi/4,3\pi/4)$ 1.62(1)\,$J$, with the windows and the pencil within
0.05\,$J$. At $(\pi/2,\pi/2)$, $(\pi,\pi/4)$ and $(0,\pi/2)$ the windows and the pencil agree within 0.10\,$J$, with errors of 0.07--0.10\,$J$ on $t\le0.30$.
At X the two windows give 1.09(40) and 1.35(18)\,$J$ and the pencil 1.26\,$J$, consistent within the errors of the shorter window. At $(0,3\pi/4)$ the shorter window lies 0.3\,$J$ lower, and $(\pi/4,\pi/4)$ and $(0,\pi/4)$, where $S(\mathbf k)\le0.25$, remain sampling-limited.
```

---

## E. Appendix — J1–J2, J2 = 0.3 (new)

**E1. Line table** (8×8, 128 xx / 147 zz tasks; same columns as `tab:app-j1j2-02`). M is the soft pole (≥ 20 % of the weight near zero):
```latex
\begin{table}[t]
\centering\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lcccc@{}}
\toprule
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil, $t\le0.30$ \\
\midrule
$(\pi/2,\pi/2)$ & 0.66 & 2.26(29) & 2.32(35) & 1.88 \\
$(3\pi/4,\pi/4)$ & 0.69 & 1.11(27) & 1.43(13) & 1.73 \\
$(\pi,0)$ & 0.69 & 0.97(35) & 1.04(25) & 1.53 \\
$(\pi,\pi/4)$ & 0.84 & 1.46(12) & 1.48(8) & 1.49 \\
$(\pi,\pi/2)$ & 1.32 & 1.63(5) & 1.61(3) & 1.61 \\
$(\pi,3\pi/4)$ & 2.32 & 1.16(2) & 1.15(1) & 1.15 \\
$(\pi,\pi)$ & 12.39 & $-0.01(5)$ & 0.07(3) & 0.07 \\
$(3\pi/4,3\pi/4)$ & 1.65 & 1.46(5) & 1.46(3) & 1.47 \\
$(\pi/4,\pi/4)$ & 0.25 & 0.50(57) & 0.78(31) & 0.70 \\
$(0,\pi/4)$ & 0.28 & 0.36(45) & 0.06(66) & 1.30 \\
$(0,\pi/2)$ & 0.33 & 0.48(63) & 0.78(31) & 1.05 \\
$(0,3\pi/4)$ & 0.54 & 0.85(35) & 1.15(18) & 1.31 \\
\bottomrule
\end{tabular}
\caption{$J_1$--$J_2$ model, $J_2/J_1=0.3$, $8\times8$: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), rank 2 on $t\le0.25$ and $t\le0.30$ (bootstrap errors) and the symmetric matrix pencil on $t\le0.30$; at M the near-zero pole.}
\label{tab:app-j1j2-03}
\end{table}
```

**E2. Size figure**
```latex
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{J1J2/fig_j1j2_03_sizes.pdf}
\caption{$J_1$--$J_2$ model at $J_2/J_1=0.3$: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ on (a) $4\times4$, (b) $6\times6$ and (c) $8\times8$ lattices, rank-2 spectral fit on $t\le0.30$, with the PP-NQS lowest line and task-bootstrap errors. Grey open symbols: $S(\mathbf k)<0.5$, sampling-limited. Diamonds in (a): exact Lanczos lines of the same lattice; dotted in (b, c): VMC on $22\times22$ at the same coupling \cite{FerrariBecca2018}.}
\label{fig:app-j1j2-03-sizes}
\end{figure*}
```

**E3. Text** (one paragraph):
```latex
\paragraph{Bands and size dependence.} On $8\times8$ the zone-boundary and diagonal lines are resolved to $0.03\,J$ or better: $(\pi,\pi/2)$ 1.61(3), $(\pi,3\pi/4)$ 1.15(1) and $(3\pi/4,3\pi/4)$ 1.46(3)\,$J$, with the windows and the pencil within $0.02\,J$ (\cref{tab:app-j1j2-03}). Momenta with $S(\mathbf k)\lesssim0.7$, including $\Sigma$ and X, carry errors of 0.13--0.35\,$J$ and differ between the windows and the pencil by up to 0.6\,$J$; they are sampling-limited. Across lattice sizes (\cref{fig:app-j1j2-03-sizes}) the line at X is 1.72(11)\,$J$ on $4\times4$ (exact 1.69\,$J$), 1.34(6)\,$J$ on $6\times6$ and 1.04(25)\,$J$ on $8\times8$, against 1.07\,$J$ from VMC on $22\times22$, and the line at M softens from 0.64 to 0.32 to 0.07\,$J$, as expected for the tower of states of the N\'eel state.
```

---

## F. Still open

**F1. 16-site bilayer** (exact benchmark; running). Production truncation 1e-6 + w8 shifts two lines on 16 sites; w10 fixes most of it at t ≤ 0.30:

| k | exact | w8, t ≤ 0.30 | w10, t ≤ 0.30 | w8, t ≤ 0.40 | w10, t ≤ 0.40 |
|---|---|---|---|---|---|
| (0,0,π) | 2.771 | 2.403 | 2.711 | 1.813 | *running* |
| M, k_z = π | 0.701 | 0.449 | 0.618 | 0.852 | *running* |

Appendix sentence (bilayer section) — final numbers after the w10 t ≤ 0.40 fit:
```latex
On the 16-site bilayer, where the exact dynamics is available, the production truncation ($10^{-6}+w_8$) shifts the two slowest and weakest lines, $(0,0,\pi)$ and the Goldstone-like line at $(\pi,\pi,\pi)$, by 0.37 and 0.25\,$J$ on $t\le0.30$, while the other five lines agree with the exact ones within $0.04\,J$; a weight cap of 10 reduces these shifts to 0.06 and 0.08\,$J$. On $2\times10\times10$ these are the momenta we treat as sampling- or window-limited.
```

**F2. Goldstone sentence** (bilayer paragraph) — proposed replacement for `The Goldstone-mode gap at $(\pi,\pi,\pi)$ also decreases with lattice size.`:
```latex
At $(\pi,\pi,\pi)$ the line lies far below the frequency resolution of the window on all three lattices, as expected for the Goldstone mode; the window does not resolve its finite-size gap.
```
(keep the following sentence on $S(\pi,\pi,\pi)/N$ and Néel order as is)

**F3. Bilayer bootstrap rule** — now only (0,0,π) and (π/5,0,0) use the t ≤ 0.25 bootstrap median; alternative: bootstrap median at every point (resolved points change by ≤ 0.03 J; (2π/5,0,0) 1.75 → 2.01, QMC 1.96).

**F4. Optional appendix sentence** (J2 = 0.5, 10×10, method cross-check):
```latex
On $10\times10$ at $J_2/J_1=0.5$ ($t\le0.40$), the symmetric matrix pencil and filter diagonalization applied to the same task-bootstrap replicas reproduce the rank-2 lines within $0.05\,J$ at all resolved momenta, including $\omega(\pi,0)=0.95$--$1.00\,J$.
```
