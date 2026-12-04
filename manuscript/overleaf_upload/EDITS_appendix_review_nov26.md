# Appendix review, Nov26-overleaf.tex (26 Nov 2026) — line by line, logic + data

Line numbers refer to Nov26-overleaf.tex as saved 14:35. Apply bottom-up so the numbers stay valid.
A = wrong or contradictory (fix), B = needs your decision, C = typo / wording.

## A. Wrong or contradictory

A1. L2310 `\crefname{section}{App.}{Apps.}` relabels MAIN-text sections cited after it: the PDF prints "App. II B",
"App. III A" (5 references: sec:th-gs, sec:th-extract, sec:res-protocol x2, sec:res-accuracy).
Delete L2310 and add before `\begin{document}`:
```latex
\crefname{appendix}{App.}{Apps.}\crefname{subappendix}{App.}{Apps.}\crefname{subsubappendix}{App.}{Apps.}
```
(tested: compiles, appendix refs print "App. G 2", main refs print as sections).

A2. L2599 phase in the wrong units. Find
`A line near $2.4\,J$ accumulates a phase of only $\omega t_{\max}\approx0.7$ by $t_{\max}=0.30$, corresponding to about one ninth of an oscillation.`
Replace
`A line near $2.4\,J$ accumulates a phase of only $\omega t_{\max}\approx2.9$ (code units, $\omega=4\times2.4$) by $t_{\max}=0.30$, less than half an oscillation.`
(L1958 already says 2.9 rad.)

A3. L2736 fig:bilayer-sizes caption, panels (c, f) are stale (figure script: 2×10×10 = (2xx+zz)/3, t ≤ 0.30, 48 tasks). Find
`(c, f) $2\times10\times10$, $C^{zz}$ only (equal to $C^{xx}$ for a singlet; the channel that reaches $t=0.35$), 8000 samples, $t\le0.35$.`
Replace
`(c, f) $2\times10\times10$, $(2C^{xx}+C^{zz})/3$, $24\,000$ samples per channel, $t\le0.30$.`

A4. L3297–3301 sample count contradicts 190 000 used everywhere else (fig:square-sizes, fig:app-tdvp8; data: 19 chunks × 10 000). Find
`the production 8$\times$8 square-lattice bands use 5.5--6.4$\times10^5$ samples per time (a fraction $3\times10^{-13}$ of the`
Replace
`the production 8$\times$8 square-lattice bands use $1.9\times10^5$ samples per time and channel (a fraction $1\times10^{-13}$ of the`
Find
`need $2\tau_{\rm int}$ times fewer, so about $2$--$5\times10^5$ for the same errors; at 685 core-hours per sample carried to
$t=0.30$, that is of order $10^8$ core-hours, against $1.5\times10^4$ for the NQS contraction (99 core-seconds per sample to $t=0.30$).`
Replace
`need $2\tau_{\rm int}$ times fewer, so about $0.4$--$1.9\times10^5$ for the same errors; at 685 core-hours per sample carried to
$t=0.30$, that is $10^7$--$10^8$ core-hours, against $5\times10^3$ for the NQS contraction (99 core-seconds per sample to $t=0.30$).`

A5. L3062–3063 zero-variance extrapolation: the bilayer has no reference, and both values are below the reference. Find
`gives energies within $0.06\,\%$ of the references
for the square, bilayer and 6$\times$6 states, on both sides of the reference (\cref{tab:app-nqs}).`
Replace
`gives energies $0.023\,\%$ and $0.062\,\%$ below the references
for the square and 6$\times$6 $J_1$--$J_2$ states (\cref{tab:app-nqs}).`

A6. L3051 `converge within
300--500 iterations to $0.06$--$0.11\,\%$ above QMC` — tab:app-nqs has only the 10×10 square, +0.062 %. Replace by
`converge within 300--500 iterations to $0.06\,\%$ above QMC ($10\times10$ square)`.

A7. L2616 `$2.43(5)\,J$ at X` → `$2.42(5)\,J$ at X` (data: 2.425 at t ≤ 0.35; L1939 and L2618 say 2.42).

A8. L2338 `0.12--0.39\,$J$` → `0.12--0.35\,$J$` (tab:app-methods rank-1 column max +0.35).
A9. L2345 `0.001--0.029\,$J$` → `0.001--0.015\,$J$` (tab:app-methods rank-3 column).

A10. L1910–1919 vs L1927: "A momentum is retained only when … and the selected pole remains stable under the rank, window, and
extraction-method checks" contradicts reporting unstable momenta as window-/sampling-limited. Replace the end of item 3 by
`A momentum is retained when \cref{eq:momentum-selection} holds; a retained momentum whose pole changes under the rank, window or extraction-method checks is labeled window- or sampling-limited (below).`

A11. L1941 delete `0.9973 ($J_2/J_1=0.2$) and` — there is no 10×10 J2 = 0.2 result in the paper.

A12. Norm-rule exception not stated where the rule is claimed (L1901–1904, L2405–2406; 10×10 J2 = 0.5 uses t ≤ 0.40 at 96.5 %).
L2406: after `unless their retained norm has been verified.` add
` The one exception is the $10\times10$ $J_1$--$J_2$ lattice at $J_2/J_1=0.5$, fitted on $t\le0.40$ with $96.5\,\%$ of the norm (\cref{sec:res-frustrated}).`

A13. L2689 last sentence is wrong (the window-limited 2×10×10 momenta are (π/5,0,0) and (3π/5,0,0)). Replace
`On $2\times10\times10$ these are the momenta we treat as sampling- or window-limited.`
by
`The analogous slow, weak lines on $2\times10\times10$, at $(\pi/5,0,0)$ and $(3\pi/5,0,0)$, are reported as window-limited.`

A14. L1862–1868 selection rule ω > 0.05 J vs the near-zero poles reported at M (0.09(5), −0.18(6)). After eq. band-selection add
`A pole with at least $20\,\%$ of the weight at $-0.5<\omega\le0.05\,J$ is reported as a soft mode at its own fitted value (M on the larger lattices).`

A15. L1027 `The couplings are complex for the Heisenberg models and real for the TFIM` — the 6×6 square state is real (L384,
fig:square-sizes) and the 4×4 J2 = 0.2 state is real (tab:4x4). Replace by
`The couplings are complex for the Heisenberg models, except the $6\times6$ square-lattice and $4\times4$ $J_2/J_1=0.2$ states, and real for the TFIM`.

A16. L1329 `and $\langle S^2\rangle$ falls to 0.003--0.09 (\cref{tab:app-nqs})` — not true for the Shastry–Sutherland states
(long-chain check up to 2, L2799) nor the 2×10×10 bilayer (0.19). Replace by
`and $\langle S^2\rangle$ falls to 0.003--0.09 for the square, bilayer $2\times8\times8$ and $J_1$--$J_2$ states (\cref{tab:app-nqs}); the Shastry--Sutherland states are discussed in \cref{app:ss}`.

A17. L3134 `exact evolution of the pair-product state reproduces every tested line within $0.05\,J$ (\cref{tab:4x4})` —
tab:4x4 shows the sampled state with largest deviation 0.151 J; it does not contain exact evolution of the trained J1–J2 state.
Point to the right source (if this is the exact-evolution test in local_4x4_checks) or replace by
`whereas the pair-product state places the lines with a median deviation of $0.015\,J$ (\cref{tab:4x4})`.

A18. L2807 `(66--80\,\%)` vs fig:ss-bands caption L2856 `60--72\,\%` — same quantity, two ranges. Use one (check which sizes each covers).

A19. L2810 `lattices of up to 64 sites` → `lattices of up to 100 sites` (10×10 is used); and say which normalization: S(M)/N here is in
Pauli units (0.29, 0.19), unlike fig:fss (spin units, /4).

A20. L2811 `0.72(4), 0.93(7) and 1.05(7)\,$J$ on $6\times6$ for 0.63, 0.72 and 0.80` contradicts L2803 (X = 0.618 J on 6×6 with the
exact dimer state). If 0.72(4) is an NQS state at 0.63, say so; otherwise `0.62, 0.93(7) and 1.05(7)`.

A21. fig:app-j1j2-03-sizes caption L2961 `Momenta with $S(\mathbf k)<0.5$ are sampling-limited.` vs text L2954 `S\lesssim0.7`.
Unify (and see B3).

A22. L3247 `(\cref{app:extract})` → `(\cref{fig:app-tdvp8-cost})`.

A23. L3239 `20 core-seconds per sample through $t=0.30$` vs 99 core-seconds (L2185, L3276): the 20 is the zz channel only.
Write `20 core-seconds per sample ($zz$ channel) through $t=0.30$`.

A24. L2250 `Four ingredients` but tab:costs has five rows → `Five ingredients`. L2255 `adds essentially no cost in the contraction`
and tab:costs `$\approx1\times$` contradict L1727 (less than 2× per active group, plus |G| group updates): use
`adds less than a factor of two in the contraction (\cref{sec:orbit})` and `$<2\times$` in the table.

A25. L1578 `The 8$\times$8 operator at $J_2/J_1=0.5$ is continued in this way from $t=0.40$ to 0.50, in six parts per channel.` —
that run is not used in the paper. Add `(a test; not used for the results reported here)` or delete.

A26. L1668 `tables of $\cosh2W$, $\sinh2W$` → `tables of $\cosh2\mathcal W$, $\sinh2\mathcal W$` (missed by the rename).

A27. L1146–1147 and L2968: the 6×6 projected-RBM "+6.6 %" is the saved heavy-tail spike (L1394: the run ended at +1.1 %).
L1147: `On 6$\times$6 its independent check gives $+6.6\,\%$ in energy, with $\operatorname{var}(E)/N=68$ and $\langle S^2\rangle=1.0$.`
→ `On 6$\times$6 its training ends at $+1.1\,\%$ (the saved state, a heavy-tailed spike, checks at $+6.6\,\%$ with $\operatorname{var}(E)/N=68$ and $\langle S^2\rangle=1.0$), against $+0.17\,\%$ with the pair product.`

A28. L1503 production truncation omits the TFIM: `$w=8$ or 10` → `$w=8$ or 10 ($w=6$ for the TFIM)`;
L1490 `We use $\delta t=0.05$.` → `We use $\delta t=0.05$ ($0.025$ for the TFIM).`

A29. L1800 the factor-4 conversion applies to the Heisenberg models; the TFIM energies (band to ≈10 at M ≈ 2g+4) are in units of
its Ising coupling. Add: `For the TFIM, energies are given in units of its Ising coupling.` (please confirm against the code)

A30. L2522 `because at $t\le0.5\ll1/\Delta$` (4×4: 1/Δ ≈ 0.9, not ≪) → `because $t\le0.5$ is only about half of $1/\Delta$`;
`within 0.5\,\%` → `within 0.6\,\%` (7.13 vs 7.09); `3.7\,\%` → `3.6\,\%`.

A31. L2495 `9.7\,$J$ at M` vs L2501 `M 9.8\,$J$` — unify.

A32. 2×10×10 bilayer ground state (main-text system, tab:compare) has no quality numbers anywhere. 21 Nov check (TO_RUN):
+0.101 % (reference to confirm) and ⟨S²⟩ = 0.19. Add a row to tab:app-nqs or a sentence in app:sys-bilayer.

A33. L3187 / fig:app-tdvp8 caption `translation-symmetric complex RBM` vs fig:square-sizes `C$_{4v}$-projected` for the same 8×8 state.
Use `C$_{4v}$-projected complex RBM` in both (512 parameters either way).

## B. Your decision

B1. 6×6 J2 = 0.5 exact M: the paper uses 0.50 J (Ferrari–Becca, read from a figure); Chen & Heyl's data give 0.47026 (error 0,
exact). Appears at L1953, L2299, L2911–2915, L2979, L3003, tab:compare.
B2. Filter diagonalization is still used as a cross-check (L1802 title, L1821–1831, L1962, L2683, tab:budget) — your rule was
"PSD-Prony rank 2 + symmetric pencil only". Keep as a cross-check or remove?
B3. J2 = 0.3 Σ and Γ–X′: L2954 and tab:compare footnote b call them sampling-limited; doubling the samples (26 Nov) did not shrink
their errors → window-limited.
B4. L3136 says the 4×4 J2 = 0.2 band state is α = 8 with fidelity 1.00000; tab:4x4 says real RBM α = 4, not checked against the
exact wavefunction. Which one is the band state?
B5. tab:app-conv 4×4 J2 = 0.5 α = 4: +0.17 %; tab:app-ansatz α = 4 C4v: +0.284 % (and L1195 +0.28 %). Two different trainings —
label them (e.g. "600 iterations, independent check" vs "production").
B6. L1326 λ = 4 for all states; the retrained 6×6 S–S state (L2799) used λ = 8 (c8l8). Mention.

## C. Typos and wording

C1. L1006 `couples $N$ visible spins, $\sigma_q=\pm1$ to $M=\alpha N$ hidden spins, $\eta_h=\pm1$,` →
`couples $N$ visible spins $\sigma_q=\pm1$ to $M=\alpha N$ hidden spins $\eta_h=\pm1$`.
C2. L1095 `every translation $T$` → `every lattice translation $T$`; and `$\ket\psi$` here is the full state, so add
`(together with the translation-invariant pair product and point-group projection, \cref{sec:pp-factor,prop:pg})`.
C3. L1162–1163 move `As the reference we take the lowest energy reported there for each lattice.` after the two differences.
C4. L1681–1682 duplicate: delete `The steps are summarized in \cref{alg:contract}.`
C5. L2329 `the effective rank-1 frequency\ntriangles)` → `the effective rank-1 frequency (triangles)`.
C6. L2340 `wherease` → `whereas`.
C7. L2394 `\sum_S|c_S(t)|^2` → `\sum_P|c_P(t)|^2`.
C8. L2467 `criticality\cite` → `criticality~\cite`; L2468 `variance(\cref` → `variance (\cref`.
C9. L2567 caption starts `normalized correlation` → `Normalized correlation`; L2712 `normalized as in that work` → `Normalized as in that work`.
C10. L2969–2971 two parentheses in a row: `on the independent check ($+0.162\,\%$ averaged over the last 100 training iterations, \cref{tab:app-nqs}; $\langle S^2\rangle=0.0030$, var$/N$ 0.039)`.
C11. L2983 uses the t ≤ 0.25 values: `$(\pi,\pi/3)$ 1.01(6) and $(\pi,2\pi/3)$ 0.91(2)` → `1.00(3)` and `0.89(2)` (t ≤ 0.30).
C12. L2688 `the same comparison gives 2.91, 2.43, 2.75 and 2.42\,$J$` — name the four momenta.
