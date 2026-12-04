# Band figures, sign-free and J1–J2: short captions for the strip versions (1 Dec, against overleaf_dec1.tex)

This supersedes `EDITS_fig_bands_signfree_caption_dec01.md` (E1 only; its E2–E4 still apply) and `EDITS_fig_bands_j1j2_caption_dec01.md`.

Figures to upload to `figures/main/` in Overleaf:
- `fig_bands_signfree_strips.pdf`
- `fig_bands_j1j2_strips.pdf`

Both captions say only what a reader needs to read the figure. Windows, sample counts, digitization accuracy and per-point remarks are in the text, the appendices or `tab:compare` (see the table at the end).

---

## S1. Sign-free figure (L831–839)

FIND (L831)
```latex
\includegraphics[width=\linewidth]{figures/main/fig_bands_signfree_strips.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_bands_signfree_strips.pdf}
```

FIND: the whole `\caption{Low-energy excitation bands of the sign-problem-free models: ... in \cref{fig:tfim}.}`

REPLACE
```latex
\caption{Low-energy excitation bands of the sign-problem-free models: (a) TFIM on $30\times30$ at $g_c$, (b) 2D Heisenberg model on $10\times10$, (c, d) Heisenberg bilayer on $2\times10\times10$ in the $k_z=0$ and $k_z=\pi$ channels.
Violet: the PP-NQS lowest line (\cref{eq:band-selection}; the dominant line for the TFIM). The open marker at $\Gamma$ marks the singlet's zero weight, not a fitted line; in (d) the Goldstone mode at M is drawn at its fitted value.
Green: the weight of the drawn line, broadened by a Gaussian (logarithmic scale). The strips below give this weight (points) and the full $S(\mathbf k)$ (dotted).
Black: QMC with stochastic analytic continuation, on $48\times48$ sites in (b) \cite{Shao2017}, with the open diamond at $(\pi,0)$ on the same $10\times10$ lattice, and on $2\times20\times20$ sites in (c, d) \cite{Lohofer2015}.
Fit windows are listed in \cref{sec:res-extraction} and numerical comparisons in \cref{tab:compare}.}
```

## J1. J1–J2 figure (L877–885)

FIND (L877)
```latex
\includegraphics[width=\linewidth]{main/fig_bands_j1j2.pdf}
```
REPLACE
```latex
\includegraphics[width=\linewidth]{main/fig_bands_j1j2_strips.pdf}
```

FIND: the whole `\caption{Low-energy excitation bands of the $J_1$--$J_2$ model, ... Supplemental Fig.~5.}`

REPLACE
```latex
\caption{Low-energy excitation bands of the $J_1$--$J_2$ model: (a) $J_2/J_1=0.2$ and (b) $0.3$ on $8\times8$, (c) $0.5$ on $6\times6$, and (d) $0.5$ on $10\times10$. Symbols, background and strips are as in \cref{fig:bands-signfree}; $\Sigma=(\pi/2,\pi/2)$ and $\mathrm X'=(0,\pi)$.
(a, b, d) VMC on $22\times22$ \cite{FerrariBecca2018}, shown for the band shape: $J_2/J_1=0$ (dashed) and $0.3$ (dotted) in (a), $0.3$ (dotted) in (b), and $0.45$ (dashed) and $0.55$ (dotted) in (d).
(c) Exact Lanczos (dash-dot) and VMC (dotted) on the same $6\times6$ lattice \cite{FerrariBecca2018}, drawn to zero at $\Gamma$ only to close the path. The magenta diamonds show the exact spectrum, rebuilt from the Lanczos intensities and fitted with the same window and rank-2 code as PP-NQS.
(d) The $S=1$ gap at M on the same lattice from neural-network states (star) \cite{ChenHeyl2024} and from VMC (square) \cite{FerrariBecca2020}, drawn slightly apart.
Fit windows are listed in \cref{sec:res-extraction} and numerical comparisons in \cref{tab:compare}.}
```

## J2. Results text, J2 = 0.3 (L941): the second-line remark that leaves the caption

FIND
```latex
at $M$ the weight lies in a near-zero pole.
```
REPLACE
```latex
at $M$ the weight lies in a near-zero pole, and between $\Gamma$ and $X'$ a second line at $2.3$--$2.7\,J$ carries $37$--$57\,\%$ of the weight.
```

---

## What left the captions and where it is now

| Removed | Now in |
|---|---|
| Windows (t ≤ 0.30, 0.35, 0.40, 0.5) and retained norms (96.4 %, 96.5 %) | Methods "Window" (L1940); results text, J₂ = 0.3 (L939) and 10×10 (L952) |
| "S(k) = 0.08–0.56 between Γ and X′, sampling- or window-limited" | The strips show it; results text (L941) |
| 8×8 J₂ = 0.3 second line, 2.3–2.7 J, 37–57 % | Results text, via J2 |
| 10×10 near-zero pole at M, 0.09(5) J; the C&H gap of 0.221 J and the F&B gap of 0.216 J | Results text (L954, L1009); `tab:compare` |
| 22×22 VMC digitization (±0.03 J); Lanczos from Suppl. Fig. 5 | `tab:compare` caption (L757) |
| Why the magenta points sit above the lowest exact level (window resolution) | 6×6 results paragraph, to be rewritten with the final pool |
| Sign-free: windows, sample counts, Goldstone 0.07(1) J against QMC 0.04 J, digitization, (π/5,0,0) and (4π/5,4π/5,π) remarks | Text, appendix and `tab:compare`; E2–E4 of `EDITS_fig_bands_signfree_caption_dec01.md` |

## Still to do

The 6×6 results paragraph (from L945) and the 6×6 rows of `tab:compare` use the paper's pool (24 xx / 18 zz tasks). Panel (c) uses the interim 70/70 pool. Update both together after the final pool, including the sentence that the magenta points are the target on this window.

---

## J3. 6×6 J₂ = 0.5 window is now t ≤ 0.35 (user, 2 Dec): methods "Window" (L1940)

Panel (c) uses 58 xx / 58 zz tasks at t ≤ 0.35, 116 000 samples per channel. The magenta points come from the exact spectrum fitted on the same t ≤ 0.35 window.

**Before applying,** read the retained norm of the 6×6 w10 operator at t = 0.35 from the propagation log (Quartz jobs 12754731/32) and fill in `XX`. Use variant (a) if it is ≥ 98 %, variant (b) if it is below.

FIND
```latex
The exceptions are the $10\times10$ square-lattice Heisenberg model, fitted to $t\le0.35$ within the rule;
```
REPLACE (a), norm ≥ 98 %
```latex
The exceptions are the $10\times10$ square-lattice Heisenberg model and the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$, fitted to $t\le0.35$ within the rule;
```

FIND
```latex
fitted to $t\le0.40$, and the $2\times10\times10$ bilayer, fitted to $t\le0.35$, all below the norm threshold
```
REPLACE (b), norm < 98 % (leave the first FIND unchanged)
```latex
fitted to $t\le0.40$, and the $2\times10\times10$ bilayer and the $6\times6$ $J_1$--$J_2$ model at $J_2/J_1=0.5$ (retained norm XX\,\%), fitted to $t\le0.35$, all below the norm threshold
```

The J1 caption above needs no change: it points to \cref{sec:res-extraction} for the windows, and "fitted with the same window" now means t ≤ 0.35.
