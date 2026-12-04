# Fig. bands-frustrated (main/fig_bands_j1j2): new caption (1 Dec)

The new panel (c) has the 70/70 pool, Lanczos drawn dash-dot, VMC 6×6 dotted, and magenta "exact, fitted as PP-NQS" points. Panel (d) gains the F&B 2020 VMC square at M.

FIND: the whole `\caption{...}` of `fig:bands-frustrated` (Nov27 mirror L846–853). `\label{fig:bands-frustrated}` stays.

Two variants differ in one sentence:
- **(S)** goes with the weight-strip figure (`figures/main/fig_bands_j1j2_strips.pdf`; the full-heat-map variant is `fig_bands_j1j2_v2.pdf`).
- **(H)** goes with the full-heat-map figure.

Use exactly one of them.

## REPLACE WITH

```latex
\caption{Low-energy excitation bands of the $J_1$--$J_2$ model, from the rank-2 PSD-Prony fit (\cref{sec:psdprony}) on $t\le0.30$ except for panels (b) and (d) ($t\le0.40$).
Symbols follow \cref{fig:bands-signfree}; the open marker at $\Gamma$ marks the singlet's zero weight, not a fitted line.
% (S) strip version:
The green background shows only the drawn line, broadened by a Gaussian of width $0.1\,J$ (logarithmic scale); the strips below each panel give the weight of that line (bars) and the total $S(\mathbf k)$ (ticks) on a common logarithmic scale. The full rank-2 spectra are shown in \cref{fig:j1j2}.
% (H) full-heat-map version, instead of the sentence above:
% The green background is $S(\mathbf k,\omega)$ reconstructed from the fitted poles, on a logarithmic scale normalized in each panel.
Between $\Gamma$ and $\mathrm X'$ the equal-time weight is small, $S(\mathbf k)=0.08$--$0.56$; there the lines are sampling- or window-limited, and on $8\times8$ at $J_2/J_1=0.3$ a second line at $2.3$--$2.7\,J$ carries $37$--$57\,\%$ of the weight.
(a) $8\times8$, $J_2/J_1=0.2$, with the VMC dispersions on $22\times22$ at $J_2/J_1=0$ (dashed) and $0.3$ (dotted) \cite{FerrariBecca2018}.
(b) $8\times8$, $J_2/J_1=0.3$, $t\le0.40$ (retained norm $96.4\,\%$), with the VMC dispersion on $22\times22$ at the same coupling (dotted) \cite{FerrariBecca2018}.
(c) $6\times6$, $J_2/J_1=0.5$, $140\,000$ samples per channel, with the lowest exact Lanczos level (dash-dot) and the VMC dispersion (dotted) of the same 36-site lattice \cite{FerrariBecca2018}; both are drawn to zero at $\Gamma$ only to close the path.
Magenta diamonds: the exact spectrum analysed in the same way as PP-NQS, with $C(\mathbf k,t)$ rebuilt from the Lanczos intensities and fitted with the same window and rank-2 code. Over $t\le0.30$ the fit cannot separate the lowest level from weight lying close above it (at X two exact levels lie within $\pi/t_{\max}$), so these points mark what the method can resolve on this window.
(d) $10\times10$, $J_2/J_1=0.5$, $t\le0.40$ (retained norm $96.5\,\%$; see text), with the VMC magnon on $22\times22$ at $J_2/J_1=0.45$ (dashed) and $0.55$ (dotted) \cite{FerrariBecca2018}, and the $S=1$ gap at M on the same lattice and coupling from neural-network states (star, $0.221\,J$) \cite{ChenHeyl2024} and from VMC (square, $0.216\,J$) \cite{FerrariBecca2020}, drawn slightly apart for visibility; the near-zero pole at M is drawn at its fitted value, $0.09(5)\,J$.
$\Sigma=(\pi/2,\pi/2)$ and $\mathrm X'=(0,\pi)$.
The $22\times22$ VMC dispersions are the lowest-intensity maxima digitized from the heat maps of Fig.~3 of Ref.~\cite{FerrariBecca2018} (about $\pm0.03\,J$); the $6\times6$ Lanczos and VMC lines are read from its Supplemental Fig.~5.}
```

## Notes (not for the paper)

- **Supersedes E7 of `EDITS_j1j2_05_vmc_ipeps_dec01.md`.** The panel (d) sentence above already includes that edit, so skip E7 if you use this caption.
- **(c) is drawn from the interim pool** (70 xx / 70 zz tasks, task IDs 1–72 and 1–80, t ≤ 0.30). Update the sample count after the final pool.
- **The lowest exact level at X differs by 0.04 J between sources.** The line in (c) uses the intensity-profile digitization, 0.74 J (`lit_j205_peaks.csv`). `tab:compare` and the appendix quote 0.78 J (the peak reading in `pb.LANCZOS6`). Use one value in both places; the caption gives no number, so it is safe either way.
- **The magenta points are derived, not published.** They are our reconstruction from digitized intensities, which is why the caption says "rebuilt from the Lanczos intensities" rather than quoting a Ferrari–Becca result.
- **Variant (S) depends on the sign-free figure.** "Symbols follow fig:bands-signfree" holds for both variants. The heat-map sentence in (S) only matches if the sign-free figure also switches to the strip version; otherwise use (H).
