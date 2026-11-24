# Overleaf change log — since the Overleaf update of 2026-11-18, 18:30

Every change to `results-combined.tex`, `theory-combined.tex` and the figures made after 18:30 on 18 Nov, so they can be
applied in Overleaf in one pass. Status: **DONE locally** = edited in the local files, block below is paste-ready;
**WAITING (local)** = needs the local 4×4 runs; **WAITING (cluster)** = later, with the cluster runs.

Local files of record: `manuscript/results-combined.tex`, `manuscript/theory-combined.tex` = `theory_main.tex` (the results file reads
its cross-references from `theory_main`; both theory files carry the same edits). Copies + the three figures in `overleaf_upload/`.
Build check 19 Nov ~02:00: results-combined 0 errors, 0 undefined refs; theory_main 0 errors (only `tab:systems`, pre-existing).

--------

## MERGE STATUS — Overleaf snapshot of 20 Nov (`overleaf_upload/overleaf_main_nov20.tex`)

The Overleaf project is now ONE file (intro + theory + results + appendices, `\bibliography{references2}`).
`overleaf_upload/overleaf_main_merged_nov20.tex` = that snapshot + ALL items 1–27, with the user's own Overleaf edits kept
(compiles: 0 errors, 73 pages; only pre-existing undefined refs `fig:j1j2-8` (label commented out) and `tab:systems`).
- Kept from Overleaf (user's version wins): J_ij / ⟨i,j⟩ bond notation; Marshall-sign sentences; block size B sentence (replaces item 16); VB-QMC loop-update text in the user's wording (replaces item 14 sec:vbqmc); “stochastic analytic continuation” for
  Lohöfer 2015; shortened dip sentence and “QMC estimates 0.89–0.90”; “1.4σ”; added \cite{BloteDeng2002}, Kos2016, ITensor2022, …
- Fixed in the user's text: “and and”, a duplicated “weight and lies within …;” in the Fig. 1 caption, “is main feature” → “is the main feature”.
- No new bibliography keys are needed (references2.bib already has every key the merged file cites).
- Figures to upload with it: the 11 PDFs listed under “WHERE things changed” (all current in overleaf_upload/figures/).

- **Do not upload yet**: the PI is editing Overleaf now. When the PI's version arrives, 3-way merge with
  base = overleaf_main_nov20.tex, ours = overleaf_main_merged_nov20.tex, theirs = PI version (`git merge-file`), plus any items
  added after 20 Nov 19:00. Tools: `manuscript/overleaf_merge/` (merge_overleaf.py, resolve.py, itemstatus.py).

---

## WHERE things changed since 19 Nov (morning) — in document order

Use this to merge with the PI-driven edits already made in Overleaf: go file by file, top to bottom; the item number points to the
paste-ready block further down (search “### Item N”). Do NOT upload the local .tex files over Overleaf — apply the blocks.
(Items 2–8 and 12 were applied ~02:00 on 19 Nov and are included; item 1 is from 18 Nov evening.)

**introduction.tex** — Introduction, NQS-contraction paragraph
0. Pauli-propagation paragraph: “one at a time” sentence made concrete — item 30
1. VMC-estimator sentence (“The configurations σ are sampled from |ψ(σ)|² …”) — item 19
2. String-grouping sentence (per-sample phase-weighted sum; 3.8×10⁶ patterns for 1.7×10⁸ strings) — item 20
3. Single-source / translation-invariance sentence — item 21
4. End of the paragraph + the whole “Why an NQS” paragraph → 3 sentences pointing to `sec:th-why`; both placeholders removed — item 22

**Item 29 (own QMC out) touches:** intro contraction paragraph; theory `sec:th-why` ("In this work…"); results square-lattice paragraph, finite-size trends, Fig. accuracy + Fig. fss captions; Discussion error budget, acceptance, choice of contraction state; App. reference ground states (dimer only), PP storage sentence, `sec:ppqmc` deleted, error table, summaries; App. square (equal-time paragraph, offset paragraph, fig:ppqmc deleted, time signals, table, what is resolved); App. bilayer ground state; App. NQS training table.

**theory_main.tex = theory-combined.tex**
0. NQS paragraph (s₀ sentences: Shastry–Sutherland Néel prior) and Exact translation symmetry (αN → linear in N) — item 28
5. Neural-network ground states · Exact translation symmetry: “one source site” sentences (lattice, PROJ_FAST orbits) — item 23
6. Same subsection, MPS-comparison sentence (filter f_ℓ, αN couplings, 512 on 8×8) — item 24
7. Why combine PP with an NQS (`sec:th-why`) · Neural-network vs alternative contractions: MPS cost / MPO / what QMC and the dimer state isolate — item 22 (theory block)
8. Sec. 2 placeholder “(see Appendix..)” → `\cref{sec:ref,sec:compare}` — item 14 (second block)
9. NQS construction · Amplitude ratios / Ratios without transcendental functions: block-of-64 sentence (⌈M/64⌉ logarithms) — item 16
10. VMC training · Acceptance of a state: V-score definition — item 7
11. Reference ground states · Valence-bond projector QMC (`sec:vbqmc`): loop updates, run parameters, “no wavefunction ψ₀(σ)” — item 14
12. Pauli propagation · Second-order Trotter steps: measured Trotter error; a smaller step truncates more (item 5 merged here) — item 3
13. Comparison · TDVP-NQS against PP-NQS on 4×4 (`sec:compare`): whole body rewritten + `fig_tdvp_vs_ppnqs` + `fig_tdvp_dt_4x4` — item 2; δt ≲ 0.01 statement — item 12; TDVP procedure, NetKet role, both drivers NetKet's — item 13
14. MPS · Contraction with sampled MPS configurations: 8×8 cost measurement — item 8
14b. Appendix: RBM s₀ paragraph; Prop. 1 proof + Marshall-sign sentence; Prop. 2 glide step; spin parity; variance support — item 28
15. `theory_refs.bib`: NetKet3 (item 13), SandvikEvertz2010 (item 14)

**results-combined.tex**
16. Fig. 1 (`fig:bands-signfree`) caption: square panel = 10×10, t ≤ 0.35, 106k, no PP-QMC — item 18 (+ figure `main/fig_bands_signfree.pdf`)
17. Discussion · Error budget: first (Trotter) sentence — item 4
18. Discussion · Choice of contraction state: “This factor dwarfs …” → TDVP cost sentence — item 15
19. App. Time window and the operator norm (`app:window`) — item 1 (18 Nov, listed for completeness)
20. App. System-by-system · Square (`app:sys-square`):
    a. NEW paragraph “Offset from the QMC magnon energy” after “Same operator, QMC ground state” — item 25
    b. “10×10 and finite size”: 106k samples, M 0.109(3) J, dip resolved — item 26; S(π,π)/N sentence + 6000-sample clause removed — item 27
    c. sentence on fig:square-sizes after “… up to $L=48$ \cite{Shao2017}.” + NEW figure `fig:square-sizes` — item 18
    d. figure `fig:square-heat` DELETED — item 27
    e. `fig:square-fss` caption + figure; `fig:square-fullbz` sentence, caption + figure — item 27
21. App. NQS ground states (`app:nqs`): V-score paragraphs, 19 → 20 states, `fig:app-varE` caption — item 6
22. App. Large-cluster comparison with TDVP-NQS (`app:tdvp`): WHOLE section replaced — item 15 (supersedes the results parts of items 12 and 13)
23. App. PP-MPS (`app:mps`) · Cost per sample: two sentences (sampling not the bottleneck; prefix sharing) — item 17

**Figures uploaded/changed since 19 Nov:** appendix/fig_tdvp_vs_ppnqs, appendix/fig_var_energy, appendix/fig_tdvp_dt_4x4 (ticks redone 20 Nov),
appendix/fig_tdvp_vs_literature_qmc_8x8, appendix/fig_tdvp_vs_ppnqs_timing_8x8, appendix/fig_tdvp_fidelity_4x4, main/fig_bands_signfree,
Heisenberg/fig_square_heatmaps_sizes, Heisenberg/fig_square_fss, Heisenberg/fig_square_fullbz.
**No longer used (delete in Overleaf):** appendix/fig_tdvp_vs_pp_8x8.pdf, Heisenberg/fig_square_heatmaps.pdf.

---

## Summary

| # | File · section | Change | Status |
|---|---|---|---|
| 1 | results · Time window and the operator norm (`app:window`) | `fig_window_norm` panel (c) → 4×4 exact dynamics (window alone); caption (c); `(b,c)`→`(b)`; new paragraph | **DONE locally** |
| 2 | theory · Comparison · TDVP-NQS against PP-NQS on 4×4 (`sec:compare`) | rewrite: same ground state, same Trotter step, same samples, error bars, t ≤ 0.40, lines vs exact; add `fig_tdvp_vs_ppnqs` (not currently included anywhere) | **DONE locally** |
| 3 | theory · Second-order Trotter steps | measured Trotter error (δt 0.05 vs 0.005, untruncated, same state); why δt stays 0.05 (cutoff must shrink with δt) | **DONE locally** |
| 4 | results · Discussion · Error budget | replace "Trotter step … was not varied" by the measured Trotter error | **DONE locally** |
| 5 | theory · Truncation | one sentence: at fixed cutoff a smaller δt truncates more | **DONE locally** (merged into the item 3 block, Trotter section) |
| 6 | results · NQS ground states (`app:nqs`) + `fig_var_energy` | V-score in literature context (Wu et al. 0.016·V; VarBench Nomura–Imada values); V from the independent check; V ≲ 0.01 stated as empirical; figure gains Wu line + N–I points | **DONE locally** |
| 7 | theory · Acceptance of a state | short V-score definition and scale | **DONE locally** |
| 8 | theory · Contraction with sampled MPS configurations | add the 8×8 measurement (2–3×10⁴ per sample; ~10⁸ vs ~10⁴ operations per amplitude ratio) | **DONE locally** |
| 9 | results · Large-cluster comparison with TDVP-NQS (`app:tdvp`) + `fig_tdvp_vs_pp_8x8` | like-for-like rewrite: our 8×8 state ported to NetKet, TDVP at δt = 0.005 (3 seeds × 4096, both drivers; δt = 0.05 shown to fail), PP-NQS = the existing 190k-sample run on the same state (δt = 0.05; matched-sample errors rescaled), Trotter band from 4×4; **fix caption: PP-NQS state is the translation-symmetric complex RBM with Marshall sign, not "C4v RBM"** | WAITING (cluster) |
| 10 | results · J1–J2, J2 = 0.5 | replace the orange "will be updated later" text with the 10×10 bands | WAITING (cluster) |
| 11 | results · J1–J2 (optional) | 8×8 J2 = 0.3 vs Ferrari–Becca J2 = 0.3 | WAITING (cluster) |
| 12 | theory · `sec:compare` + results · `app:tdvp` | state that TDVP needs δt ≲ 0.01 (RK4): at δt = 0.05 (the PP Trotter step) it fails in one step even with exact sums; TDVP is run at δt = 0.005, PP at 0.05 with its Trotter error measured (band) | **DONE locally** |
| 13 | theory · `sec:compare` 4×4 TDVP + results · `app:tdvp` + bib | TDVP procedure written out (ansatz, TDVP eqs, RK4, the two regularisations, phase tracking, estimator); NetKet's role stated; SNR driver = NetKet's `TDVPSchmitt`, not ours; NetKet 3 cited | **DONE locally** |
| 14 | theory · `sec:vbqmc` + intro placeholder + bib | VB-QMC: loop updates (Sandvik & Evertz 2010) and run parameters as in the code; states that VB-QMC has no wavefunction ψ₀(σ) (no ratios, no TDVP, no overlap) — reference, not ansatz; “(see Appendix..)” → \cref{sec:ref,sec:compare} | **DONE locally** |
| 15 | results · `app:tdvp` (whole 8×8 section) + Discussion “Choice of contraction state” | TDVP rerun from the SAME PP-NQS state (3 seeds × 2 drivers, Big Red 20 Nov); reference = published QMC for L = 8 (Sandvik 1997, Sandvik & Singh 2001), no PP-QMC; matched-sample cost figure; replaces the one-seed Quartz run | **DONE locally** |
| 16 | theory · amplitude ratios (blocked products) | block of 64 hidden units is a fixed constant; last block holds M mod 64; ⌈M/64⌉ logarithms per ratio | **DONE locally** |
| 17 | results · `app:mps`, item “Cost per sample” | 2 sentences: perfect sampling is not the bottleneck (ratios are); prefix sharing along the snake ≤ 2L–3L, MPS still ~10³× NQS | **DONE locally** |
| 18 | results · Fig. 1 (`fig:bands-signfree`) + square appendix | panel (b) 8×8 → 10×10 (t ≤ 0.35, 106k, no PP-QMC); caption updated; NEW fig:square-sizes (4×4, 6×6, 8×8, 10×10 heatmaps) + one sentence | **DONE locally** |
| 19 | introduction · NQS contraction paragraph | VMC-estimator sentence rewritten to continue the contraction sentence | **DONE locally** |
| 20 | introduction · NQS contraction paragraph | string-grouping sentence rewritten (per-sample phase-weighted sum, one ratio per flip pattern; 10×10 numbers) | **DONE locally** |
| 21 | introduction · NQS contraction paragraph | “A single source site therefore yields all crystal momenta.” → explicit translation-invariance argument | **DONE locally** |
| 22 | introduction (end of NQS paragraph + “Why an NQS” paragraph) + theory `sec:th-why` | intro shortened to motivation, placeholders removed, points to sec:th-why; MPS cost + MPO compression + what QMC/dimer isolate moved to theory | **DONE locally** |
| 23 | theory · Exact translation symmetry | “one source site” sentence: one propagated operator from site c, measured at every site j | **DONE locally** |
| 24 | theory · Exact translation symmetry (MPS comparison paragraph) | “cluster-spanning filters” sentence: filter described in words, αN parameters (512 on 8×8) | **DONE locally** |
| 25 | results · square appendix (`app:sys-square`) | NEW paragraph “Offset from the QMC magnon energy”: lines 0.13–0.16 J above Sandvik–Singh L = 8 (PP-QMC too → window, not state); rank-2 lowest pole ≈ upper bound (2-point Gauss quadrature); ratio 0.934 vs QMC L = 8 0.932; (π,0) magnon weight 74 → 63 % (L = 16) | **DONE locally** |
| 26 | results · square appendix, “10×10 and finite size” | 6000 → 106k samples (t ≤ 0.35); M 0.109(3) J vs 1/N expectation 0.108; zone-boundary dip resolved at 10×10 (0.13(5) J; 8×8 0.17(1) J); older 6000-sample figures named | **DONE locally** |
| 27 | results · square appendix (`app:sys-square`) | `fig:square-heat` deleted (duplicate of fig:square-sizes); `fig:square-fss` regenerated (8×8 190k + 10×10 106k, t ≤ 0.35, QMC Sandvik–Singh L = 8–32, no PP-QMC) + caption; `fig:square-fullbz` regenerated (106k, t ≤ 0.35, no hatched momenta) + caption + sentence; S(π,π)/N sentence 0.0538(3) vs 0.0531 | **DONE locally** |
| 28 | theory + appendix (merged file) | proofs checked; Prop. 1 proof + Marshall-sign invariance; SS uses Néel prior (not s₀ = 1); αmN couplings; spin parity, glide and variance wording | **DONE in merged** |
| 29 | intro, theory, results, discussion, appendices (merged file) | all own QMC removed (VB-QMC, PP-QMC, SSE bilayer); 4 figures regenerated; fig:ppqmc and sec:ppqmc deleted | **DONE in merged** |
| 30 | introduction · Pauli-propagation paragraph | “cannot be evaluated one at a time” made concrete (closed form only for product/stabilizer states; per-string contraction or per-string Monte Carlo infeasible) | **DONE** (merged + introduction.tex) |
| 31 | results · Discussion · Scope and outlook | one sentence: W(t) can also be contracted with QMC or tensor-network ground states (outlook only, no own QMC results) | **DONE in merged** |
| 32 | introduction · validation paragraph | rewritten in introduction style after QMC removal: state-independent operator → errors separable where an exact state exists; NQS for frustrated lattices; alternatives in sec:th-why | **DONE** (merged + introduction.tex) |
| 33 | introduction (Overleaf paragraph) | MPS sentence: ground-state MPS + perfect sampling (Ferris & Vidal 2012) as a simple alternative / benchmark; TDVP sentence pending decision | **DONE** (introduction.tex + merged); paste-ready for Overleaf |
| 34 | introduction · last paragraph | two headline-results sentences before the roadmap | **DONE** (introduction.tex + merged) |
| 35 | introduction (5), (6) | (5) no repeat of “different states”; (6) single source site justified by translation invariance | (5) DONE locally + merged; (6) Overleaf paste |
| 36 | introduction · last paragraph | item-34 sentences merged with the 6×6 Lanczos sentence (no duplicate) | **DONE** (all three files) |

## Figures to upload

- NEW 20 Nov (item 27): `figures/Heisenberg/fig_square_fss.pdf`, `figures/Heisenberg/fig_square_fullbz.pdf` (regenerated); `Heisenberg/fig_square_heatmaps.pdf` no longer used.

- NEW 20 Nov (item 18): `figures/main/fig_bands_signfree.pdf` (regenerated, 10×10 square), `figures/Heisenberg/fig_square_heatmaps_sizes.pdf` (new).

- NEW 20 Nov (item 15): `figures/appendix/fig_tdvp_vs_literature_qmc_8x8.pdf`, `figures/appendix/fig_tdvp_vs_ppnqs_timing_8x8.pdf`, `figures/appendix/fig_tdvp_fidelity_4x4.pdf` (copied to overleaf_upload/figures/appendix/); `fig_tdvp_vs_pp_8x8.pdf` is no longer used.

| Figure (Overleaf path) | Status |
|---|---|
| `figures/appendix/fig_window_norm.pdf` | **DONE** (regenerated 18 Nov ~20:30; panel c new) |
| `figures/appendix/fig_tdvp_vs_ppnqs.pdf` | **DONE** (19 Nov ~01:50; same state, same δt, 4×2000 both, t ≤ 0.40; now \includegraphics'd in theory `sec:compare`) |
| `figures/appendix/fig_var_energy.pdf` | **DONE** (19 Nov ~01:55; Wu fit line, Nomura–Imada points, 10×10 J2 = 0.5 row) |
| `figures/appendix/fig_tdvp_dt_4x4.pdf` (NEW; items 2, 12) | **DONE** (final 18 Nov ~23:45; \includegraphics'd in theory `sec:compare`) |
| `figures/appendix/fig_tdvp_vs_pp_8x8.pdf` | WAITING (cluster, item 9) |
| 10×10 J1–J2 band figures | WAITING (cluster, item 10) |

---

## 1 · DONE — `results-combined.tex`, Time window and the operator norm

**(a)** In the caption of `fig:app-window`, replace the `(c) …` part with:

```latex
(c) The window alone: exact time evolution of the exact
4$\times$4 ground state at $J_2=0$, 0.2 and 0.5 (no truncation, no sampling); change of the rank-2 line between successive windows,
$\omega(t_{\max})-\omega(t_{\max}-0.05)$, for every momentum of the irreducible wedge (15); box: quartiles, whiskers: full range,
markers: momenta.}
```

**(b)** In the paragraph "Window scan, square 8×8": `(\cref{fig:app-window}b,c)` → `(\cref{fig:app-window}b)`.

**(c)** After the sentence ending "…where several momenta carry two lines.", add:

```latex
\emph{The window alone, 4$\times$4} (\cref{fig:app-window}c). On 8$\times$8 the change between windows mixes the window with the
sampling noise and the truncation of $W(t)$. On 4$\times$4 the exact ground state can be evolved exactly to $t=0.40$, without
truncation or sampling, which isolates the window. Between successive windows the rank-2 line then moves by a median of
0.0003\,$J$ and by at most 0.006\,$J$ over the 15 momenta of $J_2=0$, 0.2 and 0.5. The largest move is at $(0,\pi/2)$ for $J_2=0.5$,
where the lowest line carries only 31\,\% of $S(\mathbf k)$. The small downward drift is the rank-2 line approaching the exact line
from above: its median distance to the exact Lanczos line falls from 0.0074\,$J$ at $t\le0.20$ to 0.0061\,$J$ at $t\le0.40$, while
the rank-1 frequency falls from 0.090 to 0.041\,$J$. The changes of 0.01--0.03\,$J$ on 8$\times$8 are therefore not a property of the
window as such; they come from the sampling and truncation of the data and from the denser spectrum of the larger cluster, where
more lines lie within $\pi/t_{\max}$ of the lowest one.
```

Data/scripts: `figure_scripts/protocol_bands/superres/exact4_window.py`, `exact4_lines.py`, `exact4_window_analyse.py`
(exact evolution with exp(−iHt), not Trotter); figure: `paper_figures.py window_norm`.

---

## Items 2–8, 12 · DONE locally (2026-11-19 ~02:00) — paste-ready blocks
Applied to the local `results-combined.tex` / `theory-combined.tex` (compiled). Each block: where, then the text.

### Item 2 — theory · Comparison · TDVP-NQS against PP-NQS on 4×4: replace the whole body of the subsection (from “In \cref{sec:th-why} we noted …” to “… grows with time in this test.”)

Replace the subsection body with (the two new figures go at its end):
```latex
In \cref{sec:th-why} we noted that the errors of time-dependent VMC can accumulate during the evolution, whereas PP-NQS keeps the state fixed.
We test this on 4$\times$4 clusters at $J_2/J_1=0$ and 0.5, where the exact dynamics is available, with the two methods on equal footing.
Both start from the same ground state, a $C_{4v}$-projected complex RBM with $\alpha=4$ trained once with NetKet and stored (fidelity with the exact ground state 0.99999 and 0.9966).
Both use the same time step, $\delta t=0.005$, and the same number of samples, four independent runs of 2000 samples per time, and the errors are obtained by resampling the four runs.
Both are also evaluated with exact sums over all configurations, which removes the sampling error.
The reference is the exact evolution $e^{-iHt}$ of the exact ground state.

For TDVP-NQS, the locally excited state $Z_c\ket{\psi_0}$ is written exactly into the network through a visible bias $i\pi/2$ at the source.
A non-symmetric RBM is added to represent the evolving state, which breaks translation symmetry, and all parameters follow the TDVP equations~\cite{SchmittHeyl2020,MendesSantos2023}, integrated by a fourth-order Runge--Kutta scheme with a regularized quantum geometric tensor.
We run the standard driver of NetKet and the signal-to-noise regularized one of Ref.~\cite{SchmittHeyl2020}.
For PP-NQS, $W(t)$ is the second-order Trotter product of \cref{sec:pp} at the same step, here evaluated without truncation on the full $2^{16}$-dimensional space, so that only the state and the sampling enter.

The time step is set by TDVP (\cref{fig:tdvp-dt}).
With exact sums and fixed-step Runge--Kutta integration, the TDVP state keeps 98\,\% of its fidelity with the exact evolved state at $t=0.30$ for both $\delta t=0.005$ and $0.0025$, so $\delta t=0.005$ is converged.
At $\delta t=0.01$, 0.02, 0.025 and 0.05 it keeps 97, 83, 52 and 15\,\%.
The loss occurs in the first step, together with a jump of the energy, which the exact evolution conserves, by $4\times10^{-3}$ to 15\,\%.
TDVP therefore needs about ten times as many steps as the Trotter step of PP-NQS, $\delta t=0.05$, each with four solutions of the geometric-tensor equations; whether an adaptive integrator relaxes this was not tested.
For PP-NQS the step enters only through the Trotter error: at $\delta t=0.05$ the correlators differ from those at $\delta t=0.005$ by a root mean square of 0.002--0.003 over the sites, against a sampling error of 0.010 with 8000 samples.

\Cref{fig:tdvp-vs-ppnqs} compares the two methods.
The PP-NQS error of $C^{zz}_j(t)$ stays at its sampling level, about 0.010, at all times and at both couplings; with exact sums it is below $3\times10^{-3}$, the error of the ground state.
The TDVP error grows with time, to 0.02--0.04 at $J_2/J_1=0$ and 0.055 at $J_2/J_1=0.5$ at $t=0.40$, and it does not decrease with exact sums.
It is systematic, as the decreasing fidelity of the TDVP state shows: about 3\,\% at $J_2/J_1=0$ and 18\,\% at $J_2/J_1=0.5$ are lost by $t=0.40$.
In one of the four sampled runs at $J_2/J_1=0.5$, both drivers diverged between $t=0.10$ and 0.15, with energy drifts of 23 and 31\,\%.
For the lowest lines (rank 2, $t\le0.40$), compared with the same fit to the exact signal, the median deviation is 0.010\,$J$ for PP-NQS and 0.029\,$J$ for TDVP at $J_2/J_1=0$, and 0.034\,$J$ against 0.11 and 0.08\,$J$ (standard and regularized TDVP) at $J_2/J_1=0.5$.
At equal state, time step and samples, PP-NQS is therefore about three times more accurate on these clusters.
Its error is statistical and decreases as $1/\sqrt{N_s}$, whereas the TDVP error is systematic and grows with time.

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_dt_4x4.pdf}
\caption{Time-step sensitivity of TDVP-NQS on 4$\times$4 at $J_2/J_1=0$: exact sums, one stored ground state (fidelity 0.99999),
fixed-step fourth-order Runge--Kutta. (a) Infidelity of the TDVP state with the exact evolved state; (b) relative change of its energy,
which the exact evolution conserves; (c) infidelity at $t=0.30$ against $\delta t$ (top axis: steps to $t=0.30$); dotted: the
Trotter step of PP-NQS.}
\label{fig:tdvp-dt}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_vs_ppnqs.pdf}
\caption{TDVP-NQS against PP-NQS on 4$\times$4 from the same ground state (a $C_{4v}$-projected complex RBM with $\alpha=4$), the same time step
$\delta t=0.005$ and the same samples (four runs of 2000 per time; bars: bootstrap over the runs). (a, b) Root-mean-square error of
$C^{zz}_j(t)$ against the exact evolution of the exact ground state at $J_2/J_1=0$ and 0.5: sampled (filled), exact sums (open, dotted),
and PP-NQS with exact sums at the production Trotter step $\delta t=0.05$ (open squares). (c) Infidelity of the TDVP state. (d, e) Lowest
line (rank-2 PSD-Prony, $t\le0.40$): exact Lanczos line (open diamonds), the same fit applied to the exact signal (bars), and the two
methods with four runs of 2000 samples.}
\label{fig:tdvp-vs-ppnqs}
\end{figure*}
```

### Item 3 — theory · Second-order Trotter steps: after “We use $\delta t=0.05$ ($\delta t\,J=0.2$).” add

After:
```latex
We use $\delta t=0.05$ ($\delta t\,J=0.2$).
```
Insert:
```latex
On 4$\times$4, where the Trotter product can be evaluated without truncation, this step changes the correlators by a root mean square of 0.002--0.003 over the sites relative to $\delta t=0.005$, and the lowest lines by a median of 0.004\,$J$ (at most 0.02\,$J$) relative to the exact evolution (\cref{sec:compare}).
A smaller step is not more accurate at a fixed coefficient cutoff.
Each rotation then produces smaller new coefficients, more of them fall below $\varepsilon$, and on 4$\times$4 at $\varepsilon=10^{-6}$ and $w=8$ the error of the truncated propagation at $t=0.30$ grows from 0.014 at $\delta t=0.05$ to 0.033 at $\delta t=0.005$.
The cutoff must therefore be reduced together with the step.
```

### Item 4 — results · Discussion · Error budget: replace the first sentence about the Trotter step

Find:
```latex
The Trotter step is fixed at $\delta t=0.05$ ($\delta t\,J=0.2$, second order) in all production runs and was not varied on the large clusters.
```
Replace with:
```latex
The Trotter step is fixed at $\delta t=0.05$ ($\delta t\,J=0.2$, second order) in all production runs; on 4$\times$4, where it can be evaluated without truncation, it shifts the lines by a median of 0.004\,$J$ and at most 0.02\,$J$ (\cref{sec:compare}).
```

### Item 6 — results · NQS ground states (`app:nqs`) · caption of `fig:app-varE`: replace “Dotted: … a guide.”

Find:
```latex
Dotted: $\Delta E/|E|=0.3\,V$, a guide.
```
Replace with:
```latex
Dotted: $\Delta E/|E|=0.3\,V$, a guide; dash-dotted: $\Delta E/|E|=10^{-1.8}\,V$, the fit of Ref.~\cite{Wu2024VarBench} over many models and methods; open diamond: the RBM with pair product of Ref.~\cite{NomuraImada2021} on 6$\times$6 at $J_2=0.5$ (VarBench).
```

### Item 6 — results · `fig:app-varE` caption, panel (b): replace “iterations. All models have …”

Find:
```latex
iterations. All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```
Replace with:
```latex
iterations; open diamonds: Ref.~\cite{NomuraImada2021} on the same clusters (VarBench). All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```

### Item 6 — results · `app:nqs` text: after “… $\Delta E/|E|=(0.09$--$0.4)\,V$.” add

After:
```latex
for the final states $\Delta E/|E|=(0.09$--$0.4)\,V$.
```
Insert:
```latex
Across many models and methods Ref.~\cite{Wu2024VarBench} finds $\Delta E/|E|\approx10^{-1.8}\,V$, an order-of-magnitude relation; our $J_1$--$J_2$ states lie above it, as does the 6$\times$6 state of Ref.~\cite{NomuraImada2021} ($0.075\,V$).
```

### Item 6 — results · `app:nqs` text: “for all 19 production states” → 20

Find:
```latex
gives it for all 19 production states.
```
Replace with:
```latex
gives it for all 20 production states.
```

### Item 6 — results · `app:nqs` text: after “… it is the target for larger networks.” add

After:
```latex
$J_2=0.55$ at 0.17. The latter group is where the ground state, not the propagation, limits the bands, and it is the target for
larger networks.
```
Insert:
```latex
The 10$\times$10 $J_1$--$J_2$ state at $J_2=0.5$ has $V=0.0085$.
For comparison, the RBM with pair product and full projections of Ref.~\cite{NomuraImada2021} reaches $V=2.5\times10^{-4}$, $9.8\times10^{-4}$ and $2.0\times10^{-3}$ on the 6$\times$6, 8$\times$8 and 10$\times$10 clusters at $J_2=0.5$ (VarBench), 15, 60 and 4 times below ours.
The accuracy of the bands is established by the dynamical checks, not by $V$, and such states can be contracted with the stored $W(t)$ without propagating it again.
```

### Item 7 — theory · Acceptance of a state: after “… A state is retained for the dynamics only if these quantities satisfy the prescribed tolerances.” add

After:
```latex
A state is retained for the dynamics only if these quantities satisfy the prescribed tolerances.
```
Insert:
```latex
We also quote the V-score $V=N\operatorname{var}(E)/E^2$~\cite{Wu2024VarBench}, a form of the variance that is independent of the energy unit and of the system size; the Hamiltonians are traceless, so no energy offset is needed.
```

### Item 8 — theory · Contraction with sampled MPS configurations: after “This ratio grows as $D^2/\alpha$ …” add

After:
```latex
This ratio grows as $D^2/\alpha$ with the bond dimension that a larger torus requires.
```
Insert:
```latex
On the 8$\times$8 square lattice, with $D=2000$, the bond dimension needed for 0.45\,\% of the QMC energy, one amplitude ratio costs about $10^8$ operations against about $10^4$ for the RBM, and the measured cost per sample is 2--3$\times10^4$ times that of PP-NQS at every time.
```

### Item 12 — results · Large-cluster comparison with TDVP-NQS (`app:tdvp`): after “… evolved by RK4 ($\delta t=0.005$, 4096 samples, diagonal shift $10^{-4}$) …” sentence, add (before the cluster rewrite of item 9)

Find:
```latex
\cite{SchmittHeyl2020}. TDVP measured the $zz$ channel only,
```
Replace with:
```latex
\cite{SchmittHeyl2020}. TDVP needs this small step: on 4$\times$4, at the Trotter step of PP-NQS, $\delta t=0.05$, it loses 85\,\% of the fidelity with the exact state in the first step (\cref{fig:tdvp-dt}). TDVP measured the $zz$ channel only,
```

---

### Item 13 — theory · Comparison · TDVP-NQS against PP-NQS on 4×4: replace the three sentences from “For TDVP-NQS, the locally excited state …” to “… the signal-to-noise regularized one of Ref.~\cite{SchmittHeyl2020}.” with

```latex
TDVP-NQS follows the standard time-dependent VMC route~\cite{SchmittHeyl2020,MendesSantos2023}.
NetKet~\cite{NetKet3} is used only for this baseline: it trains the ground state and integrates the evolution.
PP-NQS uses our own code (PauliNQS.jl); here it is evaluated on the NetKet ground state.
One evolution, $\ket{\psi(t)}=e^{-iHt}Z_c\ket{\psi_0}$, gives every correlator, $C^{zz}_j(t)=e^{iE_0t}\braket{Z_j\psi_0|\psi(t)}$.
The evolving network is
\begin{equation}
\log\psi_\theta(\sigma)=\log\psi_0(\sigma)+\sum_i a_i\sigma_i+\log\psi_{\rm RBM}(\sigma).
\label{eq:tdvp-ansatz}
\end{equation}
Here $\psi_0$ is the stored symmetric ground state.
The visible biases start at $a_i=i\tfrac{\pi}{2}\delta_{ic}$, so that $e^{a_c\sigma_c}=i\sigma_c$ and the evolution starts exactly from $iZ_c\ket{\psi_0}$.
The additional RBM $\psi_{\rm RBM}$ has no symmetry ($\alpha_x=1$, small random initial weights) and supplies the freedom that the translation-broken state needs.
All parameters $\theta$ evolve.
Projecting the Schr\"odinger equation on the tangent space of \cref{eq:tdvp-ansatz} gives the TDVP equations
\begin{equation}
\sum_q S_{pq}\,\dot\theta_q=-iF_p,\quad
S_{pq}=\langle O_p^*O_q\rangle-\langle O_p^*\rangle\langle O_q\rangle,\quad
F_p=\langle O_p^*E_{\rm loc}\rangle-\langle O_p^*\rangle\langle E_{\rm loc}\rangle.
\label{eq:tdvp}
\end{equation}
Here $O_p(\sigma)=\partial_{\theta_p}\log\psi_\theta(\sigma)$, $E_{\rm loc}(\sigma)=\braket{\sigma|H|\psi_\theta}/\psi_\theta(\sigma)$, and the averages are over $|\psi_\theta|^2$, either Monte Carlo samples or exact sums.
\Cref{eq:tdvp} is integrated by fixed-step fourth-order Runge--Kutta (RK4), which needs four solutions per step.
The quantum geometric tensor $S$ is ill-conditioned, so each solution is regularised, and this is the only place where the two drivers differ.
Both drivers are NetKet's own; neither regularisation is ours.
\begin{itemize}
\item The standard driver (\texttt{TDVP}) adds a diagonal shift, $S\to S+10^{-4}\,\mathbb 1$, and solves the system by a pseudo-inverse with a smooth cutoff of the small singular values.
\item The second driver (\texttt{TDVPSchmitt}) is NetKet's implementation of the method of Schmitt and Heyl~\cite{SchmittHeyl2020}. It diagonalises $S$ and estimates from the samples the signal-to-noise ratio of each component of $F$ in that eigenbasis. Components with a ratio below 1 are suppressed, in addition to the singular-value cutoff.
\end{itemize}
NetKet does not evolve the global phase and norm, which \cref{eq:tdvp} leaves undetermined.
We track them with a constant $c$, $\psi=e^{c}\psi_\theta$, integrating $\dot c=-i\langle E_{\rm loc}\rangle-\sum_p\dot\theta_p\langle O_p\rangle$ alongside each step.
The correlator is $C^{zz}_j(t)=e^{iE_0t}e^{i\,{\rm Im}\,c(t)}\,\braket{Z_j\psi_0|\psi_\theta}/(\|\psi_0\|\,\|\psi_\theta\|)$, normalised so that $C^{zz}_c(0)=1$.
On samples of $|\psi_\theta|^2$, the overlap is estimated as $\mathbb E[\sigma_j e^{d}]/\mathbb E[|e^{d}|^2]^{1/2}$ with $d=\overline{\log\psi_0-\log\psi_\theta}$; on 4$\times$4 it is also evaluated exactly.
```

### Item 13 — results · `app:tdvp` (8×8): replace “with two drivers, the standard TDVP and the signal-to-noise regularised one of Schmitt and Heyl \cite{SchmittHeyl2020}.” with

```latex
with two NetKet drivers, the standard TDVP and NetKet's implementation of the signal-to-noise regularisation of Schmitt and Heyl
\cite{SchmittHeyl2020} (the procedure is described in \cref{sec:compare}).
```

### Item 13 — `theory_refs.bib`: add

```bibtex
@article{NetKet3,
  author  = {Vicentini, Filippo and Hofmann, Damian and Szab{\'o}, Attila and Wu, Dian and Roth, Christopher and Giuliani, Clemens and Pescia, Gabriel and Nys, Jannes and Vargas-Calder{\'o}n, Vladimir and Astrakhantsev, Nikita and Carleo, Giuseppe},
  title   = {{NetKet} 3: Machine Learning Toolbox for Many-Body Quantum Systems},
  journal = {SciPost Phys. Codebases},
  pages   = {7},
  year    = {2022},
  doi     = {10.21468/SciPostPhysCodeb.7}
}
```

### Item 14 — theory · Valence-bond projector QMC (`sec:vbqmc`): replace the last sentence “Updates replace one bond, proposed with probability proportional to $J_b$, and are accepted by the Metropolis rule on $\prod(\text{factors})\,2^{N_{\rm loops}}$.” with

```latex
Configurations are sampled with the loop updates of Ref.~\cite{SandvikEvertz2010}.
The projection power is $m=20N$ on each side; on 4$\times$4 the results do not change for $m=10N$--$40N$.
Each task runs 2000 equilibration sweeps and then takes one sample per sweep; its error is estimated from ten bins.
The projector gives no amplitude $\psi_0(\sigma)$: the ground state is represented only through the sampled pairs $(V_L,V_R)$, and only expectation values are accessible.
The amplitude-ratio estimator of \cref{eq:K} therefore does not apply, and each Pauli string is instead evaluated between $V_L$ and $V_R$ (\cref{sec:ppqmc}).
For the same reason the VB-QMC state cannot be evolved in time or compared with another state through their overlap.
It serves as a numerically exact reference ground state for the sign-free models, not as an alternative variational state.
```

### Item 14 — theory · Sec. 2 (line ~328): replace

```latex
we contract the same stored $(W(t)$) with NQS, MPS, and valence-bond QMC states where available (see Appendix..).
```
with

```latex
we contract the same stored $W(t)$ with NQS, MPS, and valence-bond QMC states where available (\cref{sec:ref,sec:compare}).
```

### Item 14 — `theory_refs.bib`: add

```bibtex
@article{SandvikEvertz2010,
  author  = {Sandvik, Anders W. and Evertz, Hans Gerd},
  title   = {Loop updates for variational and projector quantum {M}onte {C}arlo simulations in the valence-bond basis},
  journal = {Phys. Rev. B},
  volume  = {82},
  pages   = {024407},
  year    = {2010},
  doi     = {10.1103/PhysRevB.82.024407}
}
```

### Item 15 — results · replace the whole section from “\section{Large-cluster comparison with TDVP-NQS}” to just before “\section{PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)}” with

```latex
\section{Large-cluster comparison with TDVP-NQS}
\label{app:tdvp}
The TDVP procedure and the controlled 4$\times$4 comparison with exact dynamics are given in \cref{sec:compare}.
Here both methods are run on the 8$\times$8 square Heisenberg torus from the same ground state and compared with the QMC results published for this lattice.

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_vs_literature_qmc_8x8.pdf}
\caption{TDVP-NQS and PP-NQS on the 8$\times$8 square Heisenberg torus against published QMC for the same lattice, $zz$ channel.
Both methods start from the same ground state (translation-symmetric complex RBM, $\alpha=8$, $+0.16\,\%$ above QMC).
PP-NQS: stored $W(t)$ ($10^{-6}$, $w_{\max}=8$), 190\,000 samples, task-bootstrap errors.
TDVP-NQS: the standard and the signal-to-noise regularised NetKet drivers, RK4 at $\delta t=0.005$, three trajectories of 4096 samples each, seed-bootstrap errors.
(a) Equal-time correlations at $t=0$ against the SSE QMC values for $L=8$ of Sandvik~\cite{Sandvik1997}: nearest-neighbour $\langle ZZ\rangle$, $\langle Z_0Z_{(4,4)}\rangle$ and $S^{zz}(\mathrm M)$; open triangles: single TDVP trajectories.
At $t=0$ the two TDVP drivers are identical.
(b, c) Lowest line at $(\pi,0)$ and $(\pi/2,\pi/2)$ against the fit window $t_{\max}$; solid line: QMC magnon energy for $L=8$, dotted: its $L\to\infty$ extrapolation (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b); windows beyond $t=0.30$ (shaded) are sensitivity tests only.
(d) Lowest line along $\Gamma$--X--M--$\Gamma$ (rank-2 PSD-Prony, $t\le0.30$); stars: QMC magnon energies for $L=8$.}
\label{fig:app-tdvp8}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_vs_ppnqs_timing_8x8.pdf}
\caption{Cost of $C^{zz}_j(t)$ on the 8$\times$8 torus, TDVP-NQS against PP-NQS from the same ground state: core-hours to time $t$ at equal numbers of samples per time.
(a) 4096 samples: one TDVP trajectory (band: three seeds) and one PP-NQS task.
(b) 12\,288 samples: three TDVP trajectories and three PP-NQS tasks of 4096 samples.
(c) 190\,000 samples: PP-NQS measured (19 tasks); TDVP estimated from the 4096-sample runs, as 46 independent trajectories (lines) down to one trajectory with 190\,000 samples per step if half of each step, the linear solve, does not grow with the number of samples (band).
TDVP: wall time on 64 cores.
PP-NQS: one propagation of $W(t)$ (64 threads), string grouping per task and contraction per sample, from the production timings.
Shaded: beyond the production window.}
\label{fig:app-tdvp8-cost}
\end{figure*}

\emph{Setup.}
Both methods start from the PP-NQS ground state: a complex RBM with $\alpha=8$, filters shared over translations (512 parameters) and the Marshall sign, $E/N=-2.68959(26)$, $+0.16\,\%$ above QMC.
The state is exported to NetKet, where $\log\psi$ agrees with ours to $10^{-13}$, so neither method trains its own state and the comparison isolates the treatment of the dynamics.
TDVP evolves $Z_c\ket{\psi_0}$ with an added non-symmetric RBM ($\alpha_x=1$, 4736 parameters in total) by RK4 at $\delta t=0.005$, with 4096 samples per step, a diagonal shift $10^{-4}$ and the two drivers of \cref{sec:compare}.
Each driver is run three times with different seeds to $t=0.40$; the spread of the three trajectories gives TDVP an error estimate.
TDVP measures the $zz$ channel only, so PP-NQS is compared on $zz$ as well.
The reference is the QMC published for the 8$\times$8 torus: the equal-time correlations of Sandvik~\cite{Sandvik1997} and the zone-boundary magnon energies of Sandvik and Singh~\cite{SandvikSingh2001}, obtained by analytic continuation of imaginary-time data with a small staggered field.

\emph{Time step.}
At $\delta t=0.005$ the energy of the evolving state, which the exact evolution conserves, stays within $\pm0.3\,\%$ in all six runs.
At the Trotter step of PP-NQS, $\delta t=0.05$, it changes by $-57\,\%$ (standard driver) and $-74\,\%$ (regularised) in the first step and by $-151\,\%$ and $-79\,\%$ by $t=0.40$, as on 4$\times$4 (\cref{fig:tdvp-dt}).

\emph{Equal-time correlations.}
At $t=0$, PP-NQS evaluates the stored state with 190\,000 samples and agrees with the QMC values within its errors: $-0.25(44)\,\%$ for the nearest-neighbour correlation, $+0.7(17)\,\%$ for $\langle Z_0Z_{(4,4)}\rangle$ and $+1.0(11)\,\%$ for $S^{zz}(\mathrm M)$ (\cref{fig:app-tdvp8}a).
TDVP obtains the same quantities from the overlap estimator of \cref{sec:compare} with the 4096 samples of one trajectory.
A single trajectory deviates by up to 18\,\% ($\langle Z_0Z_{(4,4)}\rangle$) and 11\,\% ($S^{zz}(\mathrm M)$), and the mean of three by $-3.7(16)\,\%$, $+2.9(64)\,\%$ and $-4.9(31)\,\%$.
This error is present before any evolution: it is set by the sample size of each trajectory, not by the dynamics.

\emph{Lines.}
In the production window $t\le0.30$, all lines lie above the QMC magnon energies for $L=8$, 2.273\,$J$ at $(\pi,0)$ and 2.440\,$J$ at $(\pi/2,\pi/2)$ (\cref{fig:app-tdvp8}b--d): PP-NQS by 0.16(3) and 0.15(1)\,$J$, TDVP by 0.09(9) and 0.09(19)\,$J$, and the regularised driver by 0.26(6) and 0.24(9)\,$J$.
The common offset comes from the short window.
The rank-2 fit does not separate the magnon from the transverse continuum above it, which carries 26\,\% of the transverse weight at $(\pi,0)$ and 12\,\% at $(\pi/2,\pi/2)$ for $L=8$ (\cite{SandvikSingh2001}, Fig.~2a).
As the window grows, the PP-NQS lines move towards the QMC values: 2.43, 2.40 and 2.40\,$J$ at $(\pi,0)$, and 2.59, 2.59 and 2.57\,$J$ at $(\pi/2,\pi/2)$, for $t_{\max}=0.30$, 0.35 and 0.40.
The TDVP lines reach the QMC values within their errors at $t\le0.30$, but those errors are 2--20 times larger than for PP-NQS.
The TDVP lines also change by up to 0.5\,$J$ between windows, and the two drivers differ by up to 0.24\,$J$ at the same window.
A single trajectory, the usual way TDVP is run, gives lines that differ between seeds by 0.12\,$J$ (median; 0.09\,$J$ for the regularised driver).
Along the path (\cref{fig:app-tdvp8}d), the methods agree within the TDVP errors except near M.
There, both TDVP drivers place the line at 0.27--0.33\,$J$ in every trajectory and PP-NQS at 0.16\,$J$; no published QMC value for $L=8$ is available at M.

\emph{Fidelity of the evolving state.}
The fidelity of the TDVP state with the exactly evolved state, $F(t)=|\langle\psi_{\rm exact}(t)|\psi_{\rm TDVP}(t)\rangle|^2$, needs the exact state.
It cannot be measured on 8$\times$8 and is shown for 4$\times$4 in \cref{fig:app-tdvp-fid}.
At $\delta t=0.005$ it decreases steadily with time, from 0.99999 to 0.981 at $t=0.30$ and 0.971 at $t=0.40$ for $J_2=0$, the model of the 8$\times$8 comparison, and from 0.9966 to 0.866 and 0.821 for $J_2=0.5$.
The loss is the same with exact sums and with 2000 samples, so it is systematic and does not average out with more samples or trajectories.
In one of four sampled runs at $J_2=0.5$, both drivers fall to $F=0.64$--0.70 by $t=0.40$.
The loss also depends strongly on the time step: at $t=0.30$, $F=0.98$ for $\delta t\le0.005$, 0.97 for 0.01, 0.83 for 0.02, 0.52 for 0.025 and 0.15 for 0.05, the Trotter step of PP-NQS, where most of it occurs in the first step.
PP-NQS never evolves the state, so the fidelity of its state stays that of the ground state at all times; its time error enters only through the truncation of $W(t)$ and the Trotter step.

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_fidelity_4x4.pdf}
\caption{Fidelity of the TDVP-NQS state with the exactly evolved state, $F(t)=|\langle\psi_{\rm exact}(t)|\psi_{\rm TDVP}(t)\rangle|^2$, on the 4$\times$4 torus, the only size with an exact reference.
TDVP-NQS: NetKet, $C_{4v}$-projected complex RBM ($\alpha=4$) plus a non-symmetric RBM ($\alpha_x=1$), RK4.
(a) $J_2=0$, $\delta t=0.005$: exact sums (thick) and four runs with 2000 samples (thin).
(b) $J_2=0.5$, $\delta t=0.005$: exact sums and four seeds with 2000 samples for each driver (standard: solid; signal-to-noise regularised: dashed).
(c) $J_2=0$, exact sums: fidelity after the first output step ($t=0.05$) and at $t=0.30$ against the RK4 time step; dotted: the Trotter step of PP-NQS.
Dotted horizontal lines in (a, b): fidelity of the ground state, which PP-NQS keeps at all times because it does not evolve the state.}
\label{fig:app-tdvp-fid}
\end{figure*}

\emph{Cost.}
One TDVP trajectory costs 45--52 core-hours per interval $\Delta t=0.05$ (ten RK4 steps) at every $t$, 4--5.5\,h on 64 cores to $t=0.30$ (\cref{fig:app-tdvp8-cost}).
PP-NQS pays once for the propagation of $W(t)$, 25 core-hours to $t=0.30$ and 131 to $t=0.40$.
It then pays per sample for a contraction whose cost follows the number of string groups, which roughly doubles per step: 20 core-seconds per sample summed to $t=0.30$, and 64 to $t=0.40$.
At equal samples to $t=0.30$, TDVP costs 280 core-hours (318 regularised) against 49 for PP-NQS with 4096 samples.
With 12\,288 samples it costs 841 (955) against 97.
With 190\,000 samples it costs an estimated 6600--13\,000 (7500--14\,800) against the measured 1111.
TDVP is therefore 6--13 times more expensive.
To $t=0.40$ the factor drops to 2--5, because the PP-NQS cost grows with time and the TDVP cost does not.
PP-NQS is thus cheapest for the short-time signal from which the lines are extracted (\cref{app:extract}).
The TDVP cost per step grows with the number of parameters and samples; because the evolving state breaks translation symmetry, the parameter count grows with $N$.
The string groups of PP-NQS are set by the light cone of $W(t)$, not by $N$.
```

### Item 15 — results · Discussion, “Choice of contraction state”: replace from “This factor dwarfs the few-fold gain …” to “… 17--34 times more (\cref{app:tdvp}).” with

```latex
This factor dwarfs the few-fold gain from independent MPS samples.
Evolving the state instead of the operator, by the time-dependent variational principle, from the same 8$\times$8 ground state needs a ten times smaller time step.
A single 4096-sample trajectory deviates from the published QMC correlations by up to 18\,\% already at $t=0$.
The resulting lines change by up to 0.5\,$J$ with the fit window and depend on the regulariser.
At equal numbers of samples, TDVP costs 6--13 times more than PP-NQS to $t=0.30$ (\cref{app:tdvp}).
```

Sources: `paper/tdvp_8x8_bigred/` (tdvp_vs_pp_same_state.py, tdvp_literature_and_timing.py, analysis/summary.txt, analysis/lit/summary_literature_timing.txt, analysis/timing_tdvp_vs_ppnqs_8x8.csv). Sandvik & Singh 2001 L = 8 values read from their Fig. 2 (b: ω(π,0) 2.273, ω(π/2,π/2) 2.440 J; a: magnon weight 0.74, 0.88), ±0.005.

### Item 16 — theory · ratio evaluation: replace

```latex
To avoid overflow, the products over $h$ are accumulated in blocks of 64 hidden units with one logarithm per block.
```
with

```latex
To avoid overflow, the products over $h$ are accumulated in blocks of 64 hidden units, with one logarithm per block: a fixed block size independent of $M$, the last block holding the remaining $M \bmod 64$ units, so a ratio takes $\lceil M/64\rceil$ logarithms.
```

### Item 17 — results · `app:mps`, end of “Cost per sample”: after “… $2.7\times10^4$ times the NQS.” add

```latex
Drawing the configurations is not the bottleneck: perfect sampling costs $O(NdD^2)$ per configuration and already gives independent samples; the cost lies in the amplitude ratios, $(b-a+1)D^2$ per string group (\cref{sec:mps-sampled}).
Reusing partial products between string groups that share their flips along the snake order could reduce this by at most the stretch factor $2L$--$3L$, which would still leave an MPS sample about $10^3$ times as expensive as an NQS sample on 8$\times$8.
```

### Item 18 — results · Fig. 1 caption: replace the whole \caption{…} of `fig:bands-signfree` with

```latex
\caption{Low-energy excitation bands of the sign-problem-free models.
Violet symbols show the PP-NQS line with bootstrap uncertainties, obtained using rank-2 PSD-Prony on $t\le0.30$ except for the $10\times10$ square lattice ($t\le0.35$, 106\,000 samples), the bilayer, plotted from the record to $t\le0.35$ with production values at $t\le0.30$ in \cref{tab:app-bilayer}, and the TFIM, for which the dominant line is extracted on
$t\le0.5$. The green background shows $S(\mathbf k,\omega)$ reconstructed from the fitted poles on a logarithmic scale and normalized separately in each panel. In the Heisenberg panels, open markers at $\Gamma$ indicate the symmetry-imposed endpoint of the dispersion and are not extracted as spectral lines. The square lattice on 4$\times$4 to 10$\times$10 clusters is compared in \cref{fig:square-sizes}. Panels (c) and (d) compare the symmetric ($k_z=0$) and
antisymmetric ($k_z=\pi$) bilayer channels with QMC followed by maximum-entropy continuation on $2\times20\times20$ sites \cite{Lohofer2015}. The TFIM $\Gamma$ gap and static structure factor are compared with the CNN results of Ref.~\cite{MendesSantos2023} in \cref{fig:tfim}.}
```

### Item 18 — results · square appendix: after the figure `fig:square-heat` add

```latex
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{Heisenberg/fig_square_heatmaps_sizes.pdf}
\caption{Square Heisenberg model on four cluster sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony
poles ($C_{\rm iso}=(2C^{xx}+C^{zz})/3$, Gaussian broadening $\sigma=0.1\,J$, log scale) with the PP-NQS lowest line (circles; bars:
bootstrap over tasks; open circles at $\Gamma$: Goldstone mode, $\omega=0$, not fitted). (a) 4$\times$4, $C_{4v}$-projected complex RBM
($\alpha=8$), 16\,000 samples, $t\le0.30$ (the record ends at $t=0.30$); diamonds: exact Lanczos lines (ours). (b) 6$\times$6, real RBM
($\alpha=8$), 240\,000 samples. (c) 8$\times$8, $C_{4v}$-projected complex RBM ($\alpha=8$), 190\,000 samples. (d) 10$\times$10, $C_{4v}$-projected
complex RBM ($\alpha=8$), 106\,000 samples. (b--d) $t\le0.35$. Cutoff $10^{-6}$ ($2\times10^{-6}$ for 10$\times$10), weight cap 8.}
\label{fig:square-sizes}
\end{figure*}
```

### Item 18 — results · square appendix: after “… up to $L=48$ \cite{Shao2017}.” add

```latex
\Cref{fig:square-sizes} compares the 4$\times$4, 6$\times$6, 8$\times$8 and 10$\times$10 spectra. On 4$\times$4 every line lies within 0.03\,$J$ of the exact Lanczos value. With size, the tower-of-states line at M falls from 0.57\,$J$ (exact 0.58\,$J$) through 0.27 and 0.17 to 0.11\,$J$, and the zone boundary settles near 2.4\,$J$ (X: 2.72, 2.50, 2.42 and 2.42\,$J$).
```

### Item 19 — introduction: replace

```latex
For an NQS, the contraction has a particularly simple form.  In the standard variational Monte Carlo estimator, every Pauli string contributes a phase and one amplitude ratio $\psi(\sigma')/\psi(\sigma)$.
```
with

```latex
For an NQS, the contraction has a particularly simple form.
The configurations $\sigma$ are sampled from $|\psi(\sigma)|^2$, and a Pauli string maps $\sigma$ to a single configuration $\sigma'$, flipped wherever the string acts with $X$ or $Y$; its contribution to the Monte Carlo average is therefore a phase times one amplitude ratio $\psi(\sigma')/\psi(\sigma)$, exactly as in the local-energy estimator of variational Monte Carlo.
```

### Item 20 — introduction: replace

```latex
Strings with the same spin-flip pattern share the ratio,
and their coefficients are summed before the Monte Carlo average is taken.
```
with

```latex
All strings that flip the same set of spins map $\sigma$ to the same $\sigma'$ and therefore share one ratio: for each sample, their coefficients, each multiplied by its phase, are added first and then multiplied by that single ratio.
The cost per sample thus scales with the number of distinct flip patterns rather than with the number of strings, which on the $10\times10$ lattice at $t=0.30$ is $3.8\times10^6$ patterns for $1.7\times10^8$ strings.
```

### Item 21 — introduction: replace

```latex
A single source site therefore yields all crystal momenta.
```
with

```latex
Because the state remains translation invariant, the correlation between a source site $c$ and a site $j$ depends only on $\mathbf r_j-\mathbf r_c$: one propagated operator $Z_c(t)$, evaluated against $Z_j$ on every site, gives the full real-space map $C_j(t)$, and its Fourier sum gives $C(\mathbf k,t)$ at every crystal momentum.
```

### Item 22 — introduction: replace

```latex
Benchmarks against TDVP on the same lattices quantify this crossover \tov[: insert the final 8$\times$8 TDVP benchmark].

% (7) Why an NQS and not a QMC or MPS ground state
The stored operator is not tied to an NQS, and we exploit this flexibility for validation.
On sign-free lattices, we contract it with a valence-bond QMC ground state, and in the dimer phase of the Shastry--Sutherland model, the exact product state isolates the
propagation error.
Neither of them is a general solution, as QMC encounters a sign problem in the frustrated systems of interest, and the
dimer product is exact only in one phase.
An MPS avoids the sign problem but makes both stages costly. Preparing an accurate periodic two-dimensional state requires a large bond dimension, and each sampled amplitude ratio involves a sequence of $D\times D$ matrix contractions rather than the cached RBM update.
Direct contraction additionally requires the Pauli sum to be
compressed into a matrix-product operator \cite{CAMPSPP}.
Final wall-time and per-sample comparisons are reported with the benchmarks \tov[: insert verified DMRG and contraction timings].
The NQS therefore supplies the combination needed here, i.e.,
learned signs on frustrated lattices, exact spatial symmetry, and inexpensive amplitude ratios.
```
with

```latex
% (7) Why an NQS and not a QMC or MPS ground state
The stored operator is not tied to an NQS, and we use this for validation: contracted with ground-state samples from valence-bond projector QMC on sign-free lattices, it isolates the error of the variational state, and contracted with the exact dimer product in the dimer phase of the Shastry--Sutherland model, it isolates the error of the propagation.
For the frustrated lattices of interest neither reference exists, and the NQS supplies what the contraction needs there: learned signs, exact spatial symmetry, and inexpensive amplitude ratios.
Time-dependent VMC and matrix-product states as alternatives are discussed in \cref{sec:th-why} and compared quantitatively in the appendices.
```

### Item 22 — theory `sec:th-why` (Neural-network vs alternative contractions): replace

```latex
An MPS can also close the contraction, although in two dimensions both the required bond dimension and the cost of contracting a large Pauli sum become substantial.
```
with

```latex
An MPS can also close the contraction, but in two dimensions both stages become costly: a periodic lattice requires a large bond dimension, each sampled amplitude ratio requires a sequence of $D\times D$ matrix--vector products along the one-dimensional ordering instead of a cached RBM update (\cref{sec:mps-sampled}), and contracting $W(t)$ directly requires compressing the Pauli sum into a matrix-product operator~\cite{CAMPSPP}.
```

and replace

```latex
In this work, we contract the same stored $W(t)$ with NQS, MPS, and valence-bond QMC states where available (\cref{sec:ref,sec:compare}).
```
with

```latex
In this work, we contract the same stored $W(t)$ with NQS and MPS states, with valence-bond projector-QMC samples of the ground state, and with the exact dimer product where available (\cref{sec:ref,sec:compare}); the QMC samples isolate the error of the variational state, the dimer product that of the propagation.
```

### Item 23 — theory · Exact translation symmetry: replace

```latex
For the dynamics this means that $C_{cj}$ depends only on $\mathbf r_j-\mathbf r_c$, so one source site and one operator $W(t)$ give $C(\mathbf k,t)$ at every momentum of the cluster (\cref{sec:th-contract}).
```
with

```latex
For the dynamics this means that $C_{cj}$ depends only on $\mathbf r_j-\mathbf r_c$.
We therefore propagate a single operator $W(t)$ from one source site $c$ and evaluate it against $\sigma^a_j$ at every site $j$ of the lattice; for a point-group-projected state only one site per point-group orbit around $c$ is evaluated and the others take its value (\cref{sec:pg}).
The resulting $C_{cj}(t)$ covers all separations $\mathbf r_j-\mathbf r_c$, and its Fourier sum gives $C(\mathbf k,t)$ at every momentum of the lattice (\cref{sec:th-contract}).
```

### Item 24 — theory · Exact translation symmetry: replace

```latex
The symmetry-projected RBM used here provides a complementary representation as its cluster-spanning filters can support volume-law entanglement~\cite{DengLiDasSarma2017}, while parameter sharing under lattice translations keeps the number of independent parameters linear in \(N\).
```
with

```latex
The symmetry-projected RBM used here is complementary: each filter $f_\ell$ couples a hidden unit to every site of the lattice, so the RBM can support volume-law entanglement~\cite{DengLiDasSarma2017}, while sharing $f_\ell$ under translations keeps the number of independent couplings at $\alpha N$, linear in $N$ (512 for $\alpha=8$ on $8\times8$).
```

### Item 25 — results · square appendix (`app:sys-square`): after “… the long-wavelength part of the NQS is its least accurate part.” add

```latex
\paragraph{Offset from the QMC magnon energy.} For $L=8$, QMC places the zone-boundary magnon at 2.273\,$J$ at $(\pi,0)$ and
2.440\,$J$ at $(\pi/2,\pi/2)$, carrying 74\,\% and 88\,\% of the spectral weight; the rest is a continuum above the magnon
\cite{SandvikSingh2001}. At $t\le0.30$ our lines lie 0.13--0.16\,$J$ above both values, for PP-NQS and PP-QMC alike
(\cref{tab:app-square,app:tdvp}). Since PP-QMC contracts the same $W(t)$ with the QMC ground state, the offset comes from the
window, not from the NQS state. At $t_{\max}=0.30$ a line near 2.4\,$J$ completes about one ninth of a period ($\omega t_{\max}\approx0.7$),
and the rank-2 model cannot separate the magnon from a continuum a few tenths of $J$ above it; its lowest pole lies between the two.
In the short-window limit the fit is fixed by the lowest moments of the spectral weight, and two poles matched to the moments of a
non-negative weight (a two-point Gauss quadrature) place the lower pole above the lowest frequency that carries weight. The lowest
line is therefore an upper bound to the magnon energy, approached from above as the window grows, as on 4$\times$4
(\cref{app:window}); on 8$\times$8 it moves by at most 0.03\,$J$ between $t\le0.30$ and $t\le0.40$, so the accessible windows do not
remove it. Because the offset is nearly the same at both momenta, the ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)=0.934$ agrees with the
QMC ratio at the same size, $2.273/2.440=0.932$; the infinite-lattice values, 0.914 \cite{ZhengOitmaaHamer2005} and 0.90
\cite{SandvikSingh2001}, are lower because the dip at $(\pi,0)$ deepens with $L$ (QMC: 0.905 at $L=16$). QMC also finds the magnon
weight at $(\pi,0)$ falling to 63\,\% at $L=16$, so on larger lattices the continuum lifts the $(\pi,0)$ line further and a longer
window is needed there than at $(\pi/2,\pi/2)$. The QMC value is the reference for the magnon pole itself; the accuracy of PP-NQS is
tested at equal window, against PP-QMC (above) and against exact dynamics on 4$\times$4 (\cref{app:16sites}).
```

### Item 26 — results · square appendix, paragraph “10×10 and finite size”: replace

```latex
contracted with 6000 samples.
Its spectrum (\cref{fig:square-heat}b) has the same shape as 8$\times$8: a tower-of-states line at M, which falls from 0.16\,$J$ (8$\times$8) to 0.078(9)\,$J$, falling with size as expected for the lowest level of the Anderson tower (a strict $1/N$ scaling from 8$\times$8 would give 0.10\,$J$), and a flat zone boundary near 2.4--2.6\,$J$.
```
with

```latex
contracted with 106\,000 samples (\cref{fig:square-sizes}d, $t\le0.35$); \cref{fig:square-heat,fig:square-fss,fig:square-fullbz} show an earlier run with 6000 samples at $t\le0.30$.
Its spectrum has the same shape as 8$\times$8: a tower-of-states line at M, which falls from 0.168(1)\,$J$ (8$\times$8) to 0.109(3)\,$J$ at $t\le0.35$, as expected for the lowest level of the Anderson tower (a strict $1/N$ scaling from 8$\times$8 gives 0.108\,$J$), and a flat zone boundary near 2.4--2.6\,$J$.
```
and replace

```latex
At 10$\times$10 the zone-boundary lines are sampling-limited: on the verified windows X moves from 2.69(14)\,$J$ at $t\le0.25$ to 2.62(7)\,$J$ at $t\le0.30$, and the X--$(\pi/2,\pi/2)$ dip seen at 8$\times$8 remains within the statistical uncertainty.
```
with

```latex
The zone-boundary dip of 8$\times$8 is also resolved at 10$\times$10, where $(\pi/2,\pi/2)$ is not a lattice momentum: at $t\le0.35$ the line rises along the boundary from 2.43(5)\,$J$ at X and 2.43(2)\,$J$ at $(4\pi/5,\pi/5)$ to 2.56(1)\,$J$ at $(3\pi/5,2\pi/5)$, a dip of 0.13(5)\,$J$, against 0.17(1)\,$J$ between X and $(\pi/2,\pi/2)$ on 8$\times$8 at the same window.
```

### Item 27 — results · square appendix (`app:sys-square`): 10×10 figures and text on the 106k run

**Delete** the whole figure `fig:square-heat` (`\begin{figure*}` … `\includegraphics{Heisenberg/fig_square_heatmaps.pdf}` … `\label{fig:square-heat}` … `\end{figure*}`); `fig:square-sizes` (item 18) now follows the “10×10 and finite size” paragraph directly. No other `\cref{fig:square-heat}` remains.

**Re-upload** `figures/Heisenberg/fig_square_fss.pdf` and `figures/Heisenberg/fig_square_fullbz.pdf`; `fig_square_heatmaps.pdf` is no longer used.

replace (end of the first sentence of “10×10 and finite size”)

```latex
contracted with 106\,000 samples (\cref{fig:square-sizes}d, $t\le0.35$); \cref{fig:square-heat,fig:square-fss,fig:square-fullbz} show an earlier run with 6000 samples at $t\le0.30$.
```
with

```latex
contracted with 106\,000 samples (\cref{fig:square-sizes}d, $t\le0.35$).
```

replace (same paragraph, static structure factor)

```latex
The static structure factor follows QMC (\cref{fig:square-fss}a): $S(\pi,\pi)/N=0.0528$ against 0.0531 at $L=10$\cite{Sandvik1997}, while at $L=8$ the NQS is 2.2\,\% high and PP-QMC on the same operator matches QMC.
```
with

```latex
The static structure factor follows QMC (\cref{fig:square-fss}a): $S(\pi,\pi)/N=0.0538(3)$ against 0.0531 at $L=10$ \cite{Sandvik1997}, 1.3\,\% high, and $0.0606(3)$ against 0.0593 at $L=8$, 2.2\,\% high, where PP-QMC on the same operator matches QMC (\cref{fig:ppqmc}).
```

replace the caption of `fig:square-fss`

```latex
\caption{Square Heisenberg model, size dependence. (a) $S(\pi,\pi)/N$ against $1/L$: QMC for $L=6$--16 \cite{Sandvik1997}, PP-QMC
(8$\times$8) and PP-NQS (8$\times$8, 10$\times$10). (b) Zone-boundary lines against $1/L$ (rank 2, $t\le0.30$); open: 10$\times$10, 6000
samples; at $1/L=0$: series expansion \cite{ZhengOitmaaHamer2005}.}
```
with

```latex
\caption{Square Heisenberg model, size dependence, PP-NQS on 8$\times$8 (190\,000 samples) and 10$\times$10 (106\,000 samples). (a) $S(\pi,\pi)/N$ against $1/L$: QMC for $L=6$--16 \cite{Sandvik1997} and PP-NQS. (b) Zone-boundary lines against $1/L$, $(\pi,0)$ (circles) and $(\pi/2,\pi/2)$ (triangles; not a momentum of 10$\times$10): PP-NQS (rank 2, $t\le0.35$), QMC magnon energies for $L=8$--32 (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b) and, at $1/L=0$, the series expansion \cite{ZhengOitmaaHamer2005}.}
```

replace (sentence before `fig:square-fullbz`)

```latex
zone boundary at 2.3--2.6\,$J$, and a linear rise from $\Gamma$; the momenta next to $\Gamma$, where $S(\mathbf k)$ is smallest, are sampling-limited at 6000 samples (hatched: bootstrap error above 0.3\,$J$).
```
with

```latex
zone boundary at 2.3--2.6\,$J$, and a linear rise from $\Gamma$. With 106\,000 samples every momentum except $\Gamma$ is fitted with a bootstrap error below 0.3\,$J$; the largest, 0.14--0.30\,$J$, are at the momenta closest to $\Gamma$, $(\pi/5,0)$, $(\pi/5,\pi/5)$ and $(2\pi/5,0)$, where $S(\mathbf k)$ is smallest.
```

replace the start of the caption of `fig:square-fullbz` (rest unchanged)

```latex
\caption{Square Heisenberg model, 10$\times$10, full Brillouin zone ($t\le0.30$). All $L^2$ momenta of the site grid fitted independently by rank-2 PSD-Prony; top: lowest line (white: $\omega\to0$; hatched: bootstrap error above 0.3\,$J$), bottom: $S(\mathbf k)=C(\mathbf k,0)$ (log scale);
```
with

```latex
\caption{Square Heisenberg model, 10$\times$10, full Brillouin zone (106\,000 samples, $t\le0.35$). All $L^2$ momenta of the site grid fitted independently by rank-2 PSD-Prony; (a) lowest line (white: $\omega\to0$; hatched: bootstrap error above 0.3\,$J$, none here), (b) $S(\mathbf k)=C(\mathbf k,0)$ (log scale);
```

### Item 28 — proofs and propositions checked (21 Nov): corrections in theory + appendix (applied to overleaf_main_merged_nov20.tex)

Checked numerically on the production states by `NQS-PP/test/verify_propositions.jl` (all PASS): Prop. 1 incl. the Marshall sign (8×8, 8.5e-14), s·det F and the projected RBM×PP state translation invariant and ψ_χ(gσ) = χ(g)ψ_χ(σ) (6×6 J2 = 0.5, ≤ 2e-13), spin parity (8×8), 36-site dimer product χ = −1 on C4, C4³ and two reflections, push-through (1e-11).
Fixes: (A) Prop. 1 proof names s₀; one sentence why the Marshall sign is translation invariant ((−1)^{N/2} = +1); (B, C) Shastry–Sutherland 0.72/0.80 production states use the Néel (Marshall) prior, not s₀ = 1 (`check.txt`: prior=neel); (D) couplings αmN in general (αN only on the square lattice); (E) spin parity with the Marshall prior needs N_A even; (F) glide step: translations are a normal subgroup; (G) variance equality needs no zeros of ψ.

replace (theory · NQS paragraph (s₀ sentences))

```latex
For the $J_1$--$J_2$ model at $J_2/J_1=0.2$, we retain the Marshall factor as a prior while the complex RBM learns additional phase corrections. At $J_2/J_1=0.5$, we set $s_0=1$ and multiply the complex RBM by a variational pair-product factor, so that the sign structure is learned without imposing the Marshall rule~\cite{Nomura2017,NomuraImada2021}.
```
with

```latex
For the $J_1$--$J_2$ model at $J_2/J_1=0.2$ and the Shastry--Sutherland model at $J'/J=0.72$ and $0.80$, we retain the Marshall factor of the square lattice as a prior while the complex RBM learns additional phase corrections. At $J_2/J_1=0.5$, we set $s_0=1$ and multiply the complex RBM by a variational pair-product factor, so that the sign structure is learned without imposing the Marshall rule~\cite{Nomura2017,NomuraImada2021}.
```

replace (theory · Exact translation symmetry (coupling count))

```latex
The symmetry-projected RBM used here is complementary: each filter $f_\ell$ couples a hidden unit to every site of the lattice, so the RBM can support volume-law entanglement~\cite{DengLiDasSarma2017}, while sharing $f_\ell$ under translations keeps the number of independent couplings at $\alpha N$, linear in $N$ (512 for $\alpha=8$ on $8\times8$).
```
with

```latex
The symmetry-projected RBM used here is complementary: each filter $f_\ell$ couples a hidden unit to every site of the lattice, so the RBM can support volume-law entanglement~\cite{DengLiDasSarma2017}, while sharing $f_\ell$ under translations keeps the number of independent couplings linear in $N$ ($\alpha N$ on the square lattice, 512 for $\alpha=8$ on $8\times8$; \cref{sec:transl}).
```

replace (appendix · RBM, factor s₀ paragraph)

```latex
On bipartite lattices, it is the Marshall sign $(-1)^{N_\uparrow(A)}$~\cite{Marshall1955}, where $N_\uparrow(A)$ is the number of up spins on sublattice A, and otherwise $s_0=1$.
```
with

```latex
For the square lattice, the bilayer, the $J_1$--$J_2$ model at $J_2/J_1=0.2$ and the Shastry--Sutherland model at $J'/J=0.72$ and $0.80$, it is the Marshall sign $(-1)^{N_\uparrow(A)}$~\cite{Marshall1955} of the underlying square lattice, where $N_\uparrow(A)$ is the number of up spins on sublattice A; otherwise $s_0=1$.
```

replace (appendix · RBM, factor s₀ paragraph, last two sentences)

```latex
For the $J_1$--$J_2$ model at $J_2/J_1=0.2$, it is retained as a prior, and the complex RBM learns the remaining phase corrections (\cref{sec:th-gs}).
For the $J_1$--$J_2$ model at $J_2/J_1=0.5$ and for the Shastry--Sutherland lattice, it is not exact, and the phase has to be learned by the complex RBM.
```
with

```latex
For the two frustrated models it is retained only as a prior, and the complex RBM learns the remaining phase corrections (\cref{sec:th-gs}).
For the $J_1$--$J_2$ model at $J_2/J_1=0.5$, $s_0=1$, and the sign structure is learned entirely by the complex RBM and the pair-product factor (\cref{sec:pp-factor}).
```

replace (appendix · Translation symmetry by weight sharing (Prop. 1))

```latex
The visible term is unchanged because $a_q$ depends only on the basis index of $q$.
```
with

```latex
The visible term is unchanged because $a_q$ depends only on the basis index of $q$, and $s_0$ is unchanged by assumption.
```

replace (appendix · Translation symmetry by weight sharing (Prop. 1))

```latex

```
with

```latex
The Marshall sign satisfies the assumption in the sector $S^z_{\rm tot}=0$: a translation that exchanges the two sublattices maps $N_\uparrow(A)$ to $N_\uparrow(B)=N/2-N_\uparrow(A)$ and therefore multiplies $s_0$ by $(-1)^{N/2}$, which is $+1$ because $N$ is a multiple of 4 on every cluster with a Marshall prior used here.
```

replace (appendix · Point-group projection (Prop. 2 proof, glides))

```latex
By \cref{prop:transl} such a translation acts trivially on $\pr$, so each glide can be represented by its coset representative and the argument is unchanged.
```
with

```latex
Translations form a normal subgroup, so moving such a translation past a group element leaves a translation, which acts trivially on $\pr$ by \cref{prop:transl}; each glide can therefore be represented by its coset representative and the argument is unchanged.
```

replace (appendix · Spin-parity projection)

```latex
For an RBM without biases, $\pr(-\sigma)=\pr(\sigma)$ and the projection is redundant, whereas it becomes relevant in combination with the pair-product factor.
```
with

```latex
For an RBM without biases, $\pr(-\sigma)=\pr(\sigma)$ (with the Marshall prior because $N_A=N/2$ is even) and the projection is redundant, whereas it becomes relevant in combination with the pair-product factor.
```

replace (appendix · Variance · Wavefunction support)

```latex
In the $z$ channel, $W$ conserves $S^z_{\rm tot}$, so $WZ_j\psi$ remains in the $S^z_{\rm tot}=0$ sector in which $\psi$ is supported, and the bound is an equality.
```
with

```latex
In the $z$ channel, $W$ conserves $S^z_{\rm tot}$, so $WZ_j\psi$ remains in the $S^z_{\rm tot}=0$ sector in which $\psi$ is supported, and the bound is an equality wherever $\psi$ has no zeros in that sector.
```

### Item 29 — own QMC removed from the paper (21 Nov; applied to overleaf_main_merged_nov20.tex)

Rule (user): compare only with published QMC; our VB-QMC / PP-QMC / SSE QMC are kept for another project. Removed: the VB-QMC
and PP-QMC method sections (appendix `sec:ref` keeps only the exact dimer product; `sec:ppqmc` deleted), the PP-QMC figure
`fig:ppqmc` (`Heisenberg/fig_square_8x8.pdf`, no longer used; 8×8 band → `fig:square-sizes`c, literature check → `fig:app-tdvp8`a),
PP-QMC points/columns (`fig_accuracy`, `fig_fss`a, `fig_square_correlations`, `tab:app-square`), the bilayer panel (d) of `fig_fss`
and every 'our SSE QMC' bilayer energy (text, training table, `fig_var_energy`). Main-text S(π,π)/N at L = 10 updated to 0.0538(3).
Figures to re-upload: main/fig_accuracy, main/fig_fss, Heisenberg/fig_square_correlations, appendix/fig_var_energy. Compiles: 0 errors, 70 pages.

replace

```latex
The stored operator is not tied to an NQS, and we use this for validation: contracted with ground-state samples from valence-bond projector QMC on sign-free lattices, it isolates the error of the variational state, and contracted with the exact dimer product in the dimer phase of the Shastry--Sutherland model, it isolates the error of the propagation.
For the frustrated lattices of interest neither reference exists, and the NQS supplies what the contraction needs there: learned signs, exact spatial symmetry, and inexpensive amplitude ratios.
```
with

```latex
The stored operator is not tied to an NQS, and we use this for validation: contracted with the exact dimer product in the dimer phase of the Shastry--Sutherland model, it isolates the error of the propagation.
For the frustrated lattices of interest no exact reference state exists, and the NQS supplies what the contraction needs there: learned signs, exact spatial symmetry, and inexpensive amplitude ratios.
```

replace

```latex
In this work, we contract the same stored $W(t)$ with NQS and MPS states, with valence-bond projector-QMC samples of the ground state, and with the exact dimer product where available (\cref{sec:ref,sec:compare}); the QMC samples isolate the error of the variational state, the dimer product that of the propagation.
```
with

```latex
In this work, we contract the same stored $W(t)$ with NQS and MPS states and with the exact dimer product where available (\cref{sec:ref,sec:compare}); the dimer product isolates the error of the propagation.
```

replace

```latex
\caption{Accuracy of the extracted lowest line against references on the same cluster, using rank 2 and $t\le0.30$. (a) PP-NQS line versus the corresponding reference line. The references are exact dynamics of the exact ground state on $4\times4$ clusters (violet), PP-QMC contracted with the same propagated operator on the $8\times8$ square lattice (green), and exact Lanczos spectra on the $6\times6$ $J_1$--$J_2$ cluster \cite{FerrariBecca2018} (magenta). The $4\times4$ signals are averaged over the star of $\mathbf k$ and use 16\,000 samples per time for the square lattice and 8000 for the $J_1$--$J_2$ model at $J_2=0.5$. The diagonal denotes exact agreement and the shaded region marks deviations smaller than $0.1\,J$. Error bars are bootstrap uncertainties of PP-NQS; for the $8\times8$ comparison, the PP-QMC uncertainty is included. A bootstrap estimate is not available for the $4\times4$, $J_2=0.2$ data. (b) Absolute deviation from the reference line as a function of the static structure factor $S(\mathbf k)$ at the same momentum.}
```
with

```latex
\caption{Accuracy of the extracted lowest line against references on the same cluster, using rank 2 and $t\le0.30$. (a) PP-NQS line versus the corresponding reference line. The references are exact dynamics of the exact ground state on $4\times4$ clusters (violet) and exact Lanczos spectra on the $6\times6$ $J_1$--$J_2$ cluster \cite{FerrariBecca2018} (magenta). The $4\times4$ signals are averaged over the star of $\mathbf k$ and use 16\,000 samples per time for the square lattice and 8000 for the $J_1$--$J_2$ model at $J_2=0.5$. The diagonal denotes exact agreement and the shaded region marks deviations smaller than $0.1\,J$. Error bars are bootstrap uncertainties of PP-NQS. A bootstrap estimate is not available for the $4\times4$, $J_2=0.2$ data. (b) Absolute deviation from the reference line as a function of the static structure factor $S(\mathbf k)$ at the same momentum.}
```

replace

```latex
\caption{Size dependence. (a) Square lattice: $S(\pi,\pi)/N$ against $1/L$, QMC \cite{Sandvik1997} (diamonds), PP-QMC on 8$\times$8 (green
square) and PP-NQS on 8$\times$8 and 10$\times$10 (circles). (b) Shastry--Sutherland model: $S(M)/N$ against $1/L$ at $J'/J=0.72$ and 0.80;
```
with

```latex
\caption{Size dependence. (a) Square lattice: $S(\pi,\pi)/N$ against $1/L$, QMC \cite{Sandvik1997} (diamonds) and PP-NQS on 8$\times$8 and 10$\times$10 (circles). (b) Shastry--Sutherland model: $S(M)/N$ against $1/L$ at $J'/J=0.72$ and 0.80;
```

replace

```latex
Ref.~\cite{MendesSantos2023} (diamonds); dashed: $A\,L^{1-\eta}$ with the 3D Ising $\eta$~\cite{Kos2016}, $A$ fixed at $L=8$ and 12. (d) Square bilayer,
$J_\perp=J$: staggered structure factor $S(\pi,\pi,\pi)/N$ ($z$ component) against $1/L$, our SSE QMC (diamonds) and PP-NQS on
$L=6$, 8, 10 (circles; bootstrap errors over tasks).}
```
with

```latex
Ref.~\cite{MendesSantos2023} (diamonds); dashed: $A\,L^{1-\eta}$ with the 3D Ising $\eta$~\cite{Kos2016}, $A$ fixed at $L=8$ and 12.}
```

replace

```latex
On the square lattice, contracting the same propagated operator with an independently sampled valence-bond QMC ground state isolates the effect of the NQS approximation.
The PP-NQS and PP-QMC lines agree within their statistical uncertainties along the magnetic-zone boundary.
In particular, they give $2.41(2)$ and $2.40(4)\,J$ at X, and $2.58(1)$ and $2.60(2)\,J$ at $(\pi/2,\pi/2)$, respectively.
The largest differences are at the two smallest nonzero momenta, where $S(\mathbf k)<0.3$ and the PP-NQS lines are $0.17$--$0.19\,J$ below PP-QMC; at M (0.163(3) against 0.178(1)\,$J$) and $(\pi,3\pi/4)$ (1.378(4) against 1.32(1)\,$J$) the differences are small but exceed the statistical errors.
The NQS also overestimates $S(\pi,\pi)$ by $2.2\,\%$.
```
with

```latex
On the $8\times8$ square lattice, the PP-NQS lines along the magnetic zone boundary are $2.41(2)\,J$ at X and $2.58(1)\,J$ at $(\pi/2,\pi/2)$ at $t\le0.30$, 0.13--0.16\,$J$ above the QMC magnon energies for $L=8$ \cite{SandvikSingh2001}; this common offset is set by the short window (\cref{app:sys-square}).
The equal-time correlations agree with QMC \cite{Sandvik1997} to within $2.2\,\%$ ($S(\pi,\pi)$), and the weakest lines, at the two smallest nonzero momenta where $S(\mathbf k)<0.3$, are sampling-limited.
```

replace

```latex
On the square lattice, $S(\pi,\pi)/N=0.0528$ at $L=10$, compared with 0.0531 from QMC \cite{Sandvik1997}.
At $L=8$, the PP-NQS value is $2.2\,\%$ above QMC, whereas PP-QMC contracted with the same propagated operator agrees with the QMC reference.
```
with

```latex
On the square lattice, $S(\pi,\pi)/N=0.0538(3)$ at $L=10$, compared with 0.0531 from QMC \cite{Sandvik1997}, and $2.2\,\%$ above QMC at $L=8$.
```

replace

```latex
The bilayer staggered structure factor follows the decrease found by SSE QMC: PP-NQS agrees within $0.4\,\%$ at $L=6$ and is $2.5$--$2.7\,\%$ higher at $L=8$ and 10, comparable to the offset observed for the $8\times8$ square lattice.
```
with

```latex

```

replace

```latex
Contracting the same 8$\times$8 operator with a QMC state isolates the state error: the zone-boundary lines agree within their errors, and only the weak long-wavelength lines, where $S(\mathbf k)<0.4$, differ.
```
with

```latex
On 8$\times$8 the equal-time correlations agree with QMC to 2\,\%, and the zone-boundary lines lie 0.13--0.16\,$J$ above the QMC magnon energies, the offset expected from the short window (\cref{app:sys-square}).
```

replace

```latex
At $J_2=0.2$ all states, exact and trained, obey the Marshall sign (\cref{fig:app-marshall}). A state is therefore accepted on its energy, variance, total spin and symmetry sector together; spectral weight at $\omega<0$ flags a failed state for free, and where an exact or QMC state exists its correlators are compared directly.
```
with

```latex
At $J_2=0.2$ all states, exact and trained, obey the Marshall sign (\cref{fig:app-marshall}). A state is therefore accepted on its energy, variance, total spin and symmetry sector together; spectral weight at $\omega<0$ flags a failed state for free, and where an exact state or published QMC data exist, its correlators are compared directly.
```

replace

```latex
The stored $W(t)$ does not depend on the state, so the same operator can be contracted with an NQS, a QMC state or an MPS, and the comparison among them isolates the ground-state error.
```
with

```latex
The stored $W(t)$ does not depend on the state, so the same operator can be contracted with an NQS, an MPS or an exact state such as the dimer product, and the comparison among them isolates the ground-state error.
```

replace

```latex
\section{Reference ground states: valence-bond QMC and the dimer product}
```
with

```latex
\section{Reference ground state: the exact dimer product}
```

replace

```latex
For the sign-free lattices we use valence-bond projector QMC, and for the Shastry--Sutherland model in its dimer phase the exact dimer product.
Contracting the same operator with these states and with the NQS separates the error of the variational state from the error of the propagated operator.

\subsection{Valence-bond projector QMC (sign-free models)}
\label{sec:vbqmc}
On a bipartite lattice with $J_{ij}>0$, the exchange of \cref{eq:H} can be written as $4\sum_{\langle i,j\rangle}J_{ij}\,\mathbf S_i\cdot\mathbf S_j=-4\sum_{\langle i,j\rangle}J_{ij}P_{ij}+\mathrm{const}$, where $P_{ij}=\tfrac14-\mathbf S_i\cdot\mathbf S_j$ is the singlet projector on bond $\langle i,j\rangle$.
For a reference A--B valence-bond covering $V_0$ and a large power $m$, the ground state is then obtained as $\ket{\psi_0}\propto(\sum_{\langle i,j\rangle}J_{ij}P_{ij})^m\ket{V_0}$~\cite{Sandvik2005}.
A configuration is a list of $2m$ bonds.
The first $m$ bonds act on $V_0$ to give $V_R$, and the last $m$ give $V_L$.
Acting on a covering, $P_{ij}$ returns a factor 1 if $(i,j)$ is already a valence bond, and otherwise rewires $(i,l)(n,j)\to(i,j)(n,l)$ with a factor $\tfrac12$.
With all bonds oriented from A to B, every amplitude and overlap is positive (Marshall sign rule).
The weight of a configuration is $\prod J_{ij}\prod(\text{factors})\,\braket{V_L}{V_R}$, with $\braket{V_L}{V_R}=2^{N_{\rm loops}-N/2}$, where $N_{\rm loops}$ is the number of loops in the transition graph, and there is no sign problem.
% Updates replace one bond, proposed with probability proportional to $J_{ij}$, and are accepted by the Metropolis rule on $\prod(\text{factors})\,2^{N_{\rm loops}}$.
Configurations are sampled with the loop updates of Ref.~\cite{SandvikEvertz2010}, with projection power $m=20N$ on each side (on 4$\times$4 the results do not change for $m=10N$--$40N$), 2000 equilibration sweeps and one sample per sweep, and errors are taken from ten bins per task.
The projector gives no amplitude $\psi_0(\sigma)$ as the ground state is represented only through the sampled pairs $(V_L,V_R)$, and only expectation values are accessible.
The amplitude-ratio estimator of \cref{eq:K} therefore does not apply, and each Pauli string is instead evaluated between $V_L$ and $V_R$ (\cref{sec:ppqmc}).
For the same reason, the VB-QMC state cannot be evolved in time or compared with another state by its overlap; it serves as a numerically exact reference ground state for the sign-free models, not as an alternative variational state.

\subsubsection{Pauli strings in a valence-bond basis}
For a Pauli string $P=\bigotimes_u\sigma^{\mu_u}_u$,
\begin{equation}
\bra{\psi_0}P\ket{\psi_0}=\E\big[\bra{V_L}P\ket{V_R}/\braket{V_L}{V_R}\big],
\end{equation}
where the average is over QMC configurations, and the ratio factorizes over the loops of the transition graph.
On one loop, we take the N\'eel configuration $s_{\rm N}$, with $\uparrow$ on A and $\downarrow$ on B, which is antiparallel on every bond.
The string flips the sites with $x_u=1$, that is, those carrying $X$ or $Y$.
The spin configurations $s$ in $V_R$ for which $s\oplus x$ appears in $V_L$ are $s=s_{\rm N}\oplus t\oplus c$ with $c\in\{0,1\}$.
Here $t$ is constant along the R-bonds and toggles across an L-bond $(u,v)$ if and only if $x_u\oplus x_v=1$.
Such a $t$ exists only if the loop contains an even number of flipped sites, and otherwise the loop factor vanishes.
The loop factor is
\begin{equation}
\begin{aligned}
\ell={}&\prod_{\rm R\text{-}bonds}(-1)^{t_A}\prod_{\rm L\text{-}bonds}(-1)^{t_A\oplus x_A}\\
&\times\frac{{\rm ph}(s_{\rm N}\oplus t)+{\rm ph}(s_{\rm N}\oplus t\oplus1)}{2},
\end{aligned}
\label{eq:loop}
\end{equation}
where A denotes the A-site of each bond and ${\rm ph}(s)$ is the product of the phases of $\sigma^{\mu_u}$ acting on $s_u$.
These phases are $\pm1$ for $Z$ and 1 for $X$, while $Y\ket\uparrow=i\ket\downarrow$ and $Y\ket\downarrow=-i\ket\uparrow$.
Loops untouched by $P$ contribute a factor 1.
For $V_L=V_R$ equal to a dimer product, the expression reduces to that of \cref{sec:dimer}.
```
with

```latex
For the Shastry--Sutherland model in its dimer phase the ground state is known exactly, and contracting the same operator with it and with the NQS separates the error of the variational state from the error of the propagated operator.
```

replace

```latex
It is then read by any number of contraction tasks and by every ground state, whether NQS, VB-QMC or dimer product.
```
with

```latex
It is then read by any number of contraction tasks and by every ground state, whether NQS, MPS or dimer product.
```

replace

```latex
This appendix gives the Monte Carlo estimator of \cref{eq:C}, proves its variance bound, and describes the kernels that evaluate it for the plain, projected and pair-product states and for the valence-bond QMC state.
```
with

```latex
This appendix gives the Monte Carlo estimator of \cref{eq:C}, proves its variance bound, and describes the kernels that evaluate it for the plain, projected and pair-product states.
```

replace

```latex

\subsection{PP-QMC: the same operator, a QMC state}
\label{sec:ppqmc}
With the VB-QMC state of \cref{sec:vbqmc}, $C_j(t)=\sum_Pc_P\bra{\psi_0}P\sigma^a_j\ket{\psi_0}$ is evaluated for each configuration by visiting only the loops touched by each string.
For $a=z$, every touched loop must contain an even number of flipped sites and $j$ must lie on one of them.
For $a=x$, exactly one touched loop must be odd, and $j$ must lie on it.
For each configuration, we precompute the loop identifier of each site as a one-bit key $2^{\ell-1}$, the toggle colouring $t$, and the N\'eel reference.
The loop parity of the flip set of a string is then an XOR of keys, and the factor in \cref{eq:loop} reduces to a closed form in bit operations,
\begin{equation}
\begin{aligned}
\bra{\psi_0}P\,Z_j\ket{\psi_0}_{\rm conf}&=(-1)^{|x\wedge A|}\,i^{|x\wedge z|}\,(-1)^{z\cdot s_x}\,(-1)^{s_x[j]},\\
s_x&=s_{\rm N}\oplus\textstyle\bigoplus_{u\in x}t[u],
\end{aligned}
\end{equation}
where $x$ and $z$ are the bit masks of the string and $A$ is the mask of sublattice A.
This expression is non-zero only when $x$ is even on every loop and $z$ is odd exactly on the loop that contains $j$.
A difference array over loop positions accumulates all sites $j$ at once.
The cost is $O(|P|)$ bit operations per string and configuration, about 10\,ns on 4$\times$4, which is 100--200 times faster than an explicit walk over the loops, with which it agrees to $2\times10^{-15}$.
The result agrees with the exact contraction of the same $W(t)$ on 4$\times$4 within statistical error (rms deviation 0.7--0.9$\sigma$ with 8000 samples).
Because the same stored operator is used, the comparison of PP-QMC with PP-NQS isolates the ground-state error from the propagation error.
```
with

```latex

```

replace

```latex
ansatz & finite $\alpha$, symmetry and sign restrictions & $\operatorname{var}(E)/N$, $\langle S^2\rangle$, energy relative to a named reference; PP-QMC on sign-free models \\
```
with

```latex
ansatz & finite $\alpha$, symmetry and sign restrictions & $\operatorname{var}(E)/N$, $\langle S^2\rangle$, energy relative to a named reference; exact dynamics on 4$\times$4 \\
```

replace

```latex
Second, a single $W(t)$ serves every ground state, since the NQS, the VB-QMC state and the dimer product are contracted with the same stored operator.
```
with

```latex
Second, a single $W(t)$ serves every ground state, since the NQS, the MPS and the dimer product are contracted with the same stored operator.
```

replace

```latex
Here this is realized with a sampled NQS and with valence-bond QMC, through the local estimator of \cref{eq:K}.
```
with

```latex
Here this is realized with a sampled NQS, through the local estimator of \cref{eq:K}.
```

replace

```latex
\item One operator is contracted with three states, namely the NQS for any lattice and sign structure, VB-QMC for sign-free models and the dimer product as an exact reference, which gives an error budget in which the state error and the propagation error are separated.
```
with

```latex
\item One operator is contracted with different states, namely the NQS for any lattice and sign structure, a sampled MPS for comparison and the dimer product as an exact reference, which gives an error budget in which the state error and the propagation error are separated.
```

replace

```latex
\paragraph{Same operator, QMC ground state.} Contracting the same stored $W(t)$ with a valence-bond projector QMC ground state
separates the state error from everything else (\cref{fig:ppqmc}).
PP-QMC reproduces the QMC structure factor, $S(\pi,\pi)=3.795$ vs
3.7939(2) \cite{Sandvik1997}; the NQS gives 3.876(17), 2.2\,\% high. At $t\le0.30$ the zone-boundary lines agree: X 2.41(2) (NQS) vs 2.40(4)\,$J$ (QMC), $(\pi/2,\pi/2)$ 2.58(1) vs 2.60(2)\,$J$, $(\pi,3\pi/4)$ 1.38 vs 1.32\,$J$.
The NQS lines are 0.17--0.19\,$J$ low only at the smallest momenta, $(\pi/4,\pi/4)$ and $(0,\pi/4)$, where $S(\mathbf k)<0.3$: the long-wavelength part of the NQS is its least accurate part.
```
with

```latex
\paragraph{Equal-time correlations.} The 8$\times$8 state gives $S(\pi,\pi)=3.876(17)$ against 3.7939(2) from QMC \cite{Sandvik1997},
2.2\,\% high; the nearest-neighbour and longest-distance correlations are compared with the same QMC data in \cref{fig:app-tdvp8}a.
The 8$\times$8 band from 190\,000 samples is shown in \cref{fig:square-sizes}c, and its lines are listed in \cref{tab:app-square}.
The momenta closest to $\Gamma$, where $S(\mathbf k)<0.3$, carry the least weight on the path and are sampling-limited.
```

replace

```latex
\cite{SandvikSingh2001}. At $t\le0.30$ our lines lie 0.13--0.16\,$J$ above both values, for PP-NQS and PP-QMC alike
(\cref{tab:app-square,app:tdvp}). Since PP-QMC contracts the same $W(t)$ with the QMC ground state, the offset comes from the
window, not from the NQS state. At $t_{\max}=0.30$ a line near 2.4\,$J$ completes about one ninth of a period ($\omega t_{\max}\approx0.7$),
```
with

```latex
\cite{SandvikSingh2001}. At $t\le0.30$ our lines lie 0.13--0.16\,$J$ above both values
(\cref{tab:app-square,app:tdvp}), while the equal-time correlations of the same state agree with QMC to 2\,\%. At $t_{\max}=0.30$ a line near 2.4\,$J$ completes about one ninth of a period ($\omega t_{\max}\approx0.7$),
```

replace

```latex
window is needed there than at $(\pi/2,\pi/2)$. The QMC value is the reference for the magnon pole itself; the accuracy of PP-NQS is
tested at equal window, against PP-QMC (above) and against exact dynamics on 4$\times$4 (\cref{app:16sites}).
```
with

```latex
window is needed there than at $(\pi/2,\pi/2)$. The QMC value is the reference for the magnon pole itself; the accuracy of PP-NQS at equal window is
tested against exact dynamics on 4$\times$4 (\cref{app:16sites}).
```

replace

```latex
\begin{figure}[t]
\centering
\includegraphics[width=0.47\linewidth]{Heisenberg/fig_square_8x8.pdf}
\caption{Square Heisenberg model, 8$\times$8. (a) Lowest line along $\Gamma$--X--M--$\Gamma$ from one Pauli-propagated $W(t)$
($10^{-6}$+w8) contracted with the NQS (PP-NQS, circles) and with a valence-bond projector QMC ground state (PP-QMC, squares); rank-2 PSD-Prony on $t\le0.30$, bootstrap errors over tasks; $\Gamma$ is not measured ($C(\Gamma,t)=0$ for a singlet) and the band is drawn to $\omega=0$ there. Dashed and dotted lines: series expansion for the infinite lattice, $\omega(\pi/2,\pi/2)$ and  $\omega(\pi,0)$\cite{ZhengOitmaaHamer2005}. (b) Static structure factor $S(\mathbf k)=C(\mathbf k,0)$.}
\label{fig:ppqmc}
\end{figure}
```
with

```latex

```

replace

```latex
\paragraph{Time signals.} \Cref{fig:square-corr} shows the data behind \cref{fig:ppqmc}: at X, $(\pi/2,\pi/2)$ and $(\pi,3\pi/4)$ the
PP-NQS and PP-QMC signals coincide within errors over the whole window $t\le0.30$, and their rank-2 extensions stay together for about
one period.
At M the signal barely decays in the window, the signature of the low tower-of-states line (0.16\,$J$ NQS, 0.18\,$J$ QMC).
```
with

```latex
\paragraph{Time signals.} \Cref{fig:square-corr} shows the 8$\times$8 data behind \cref{tab:app-square}: at X, $(\pi/2,\pi/2)$ and $(\pi,3\pi/4)$ the
signals are smooth over the whole window $t\le0.30$ and determine the rank-2 lines to 0.01--0.02\,$J$.
At M the signal barely decays in the window, the signature of the low tower-of-states line (0.16\,$J$).
```

replace

```latex
Points: PP-NQS (circles) and PP-QMC (squares) from the same stored $W(t)$, bootstrap errors over tasks; shaded: fit window
```
with

```latex
Points: PP-NQS, bootstrap errors over tasks; shaded: fit window
```

replace

```latex
The static structure factor follows QMC (\cref{fig:square-fss}a): $S(\pi,\pi)/N=0.0538(3)$ against 0.0531 at $L=10$ \cite{Sandvik1997}, 1.3\,\% high, and $0.0606(3)$ against 0.0593 at $L=8$, 2.2\,\% high, where PP-QMC on the same operator matches QMC (\cref{fig:ppqmc}). The zone-boundary dip of 8$\times$8 is also resolved at 10$\times$10, where $(\pi/2,\pi/2)$ is not a lattice momentum: at $t\le0.35$ the line rises along the boundary from 2.43(5)\,$J$ at X and 2.43(2)\,$J$ at $(4\pi/5,\pi/5)$ to 2.56(1)\,$J$ at $(3\pi/5,2\pi/5)$, a dip of 0.13(5)\,$J$, against 0.17(1)\,$J$ between X and $(\pi/2,\pi/2)$ on 8$\times$8 at the same window.
```
with

```latex
The static structure factor follows QMC (\cref{fig:square-fss}a): $S(\pi,\pi)/N=0.0538(3)$ against 0.0531 at $L=10$ \cite{Sandvik1997}, 1.3\,\% high, and $0.0606(3)$ against 0.0593 at $L=8$, 2.2\,\% high. The zone-boundary dip of 8$\times$8 is also resolved at 10$\times$10, where $(\pi/2,\pi/2)$ is not a lattice momentum: at $t\le0.35$ the line rises along the boundary from 2.43(5)\,$J$ at X and 2.43(2)\,$J$ at $(4\pi/5,\pi/5)$ to 2.56(1)\,$J$ at $(3\pi/5,2\pi/5)$, a dip of 0.13(5)\,$J$, against 0.17(1)\,$J$ between X and $(\pi/2,\pi/2)$ on 8$\times$8 at the same window.
```

replace

```latex
\begin{tabular}{@{}lccccc@{}}
```
with

```latex
\begin{tabular}{@{}lccc@{}}
```

replace

```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & PP-QMC, $t\le0.30$ & $S(\mathbf k)$, PP-QMC \\
```
with

```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ \\
```

replace

```latex
$(\pi/2,\pi/2)$ & 0.67 & 2.55(2) & 2.58(1) & 2.60(2) & 0.67 \\
$(3\pi/4,\pi/4)$ & 0.67 & 2.48(2) & 2.50(1) & 2.46(4) & 0.68 \\
$(\pi,0)$ & 0.67 & 2.39(4) & 2.41(2) & 2.40(4) & 0.67 \\
$(\pi,\pi/4)$ & 0.78 & 2.37(3) & 2.42(1) & 2.43(3) & 0.78 \\
$(\pi,\pi/2)$ & 1.15 & 2.21(1) & 2.221(4) & 2.21(1) & 1.15 \\
$(\pi,3\pi/4)$ & 2.09 & 1.407(5) & 1.378(4) & 1.32(1) & 2.18 \\
$(\pi,\pi)$ & 15.51 & 0.13(1) & 0.163(3) & 0.178(1) & 15.18 \\
$(3\pi/4,3\pi/4)$ & 1.53 & 1.865(5) & 1.860(4) & 1.86(1) & 1.54 \\
$(\pi/4,\pi/4)$ & 0.26 & 1.49(11) & 1.68(3) & 1.85(4) & 0.25 \\
$(0,\pi/4)$ & 0.18 & 1.20(5) & 1.25(3) & 1.44(4) & 0.16 \\
$(0,\pi/2)$ & 0.37 & 2.08(5) & 2.11(2) & 2.18(4) & 0.37 \\
$(0,3\pi/4)$ & 0.57 & 2.47(2) & 2.44(1) & 2.46(4) & 0.57 \\
```
with

```latex
$(\pi/2,\pi/2)$ & 0.67 & 2.55(2) & 2.58(1) \\
$(3\pi/4,\pi/4)$ & 0.67 & 2.48(2) & 2.50(1) \\
$(\pi,0)$ & 0.67 & 2.39(4) & 2.41(2) \\
$(\pi,\pi/4)$ & 0.78 & 2.37(3) & 2.42(1) \\
$(\pi,\pi/2)$ & 1.15 & 2.21(1) & 2.221(4) \\
$(\pi,3\pi/4)$ & 2.09 & 1.407(5) & 1.378(4) \\
$(\pi,\pi)$ & 15.51 & 0.13(1) & 0.163(3) \\
$(3\pi/4,3\pi/4)$ & 1.53 & 1.865(5) & 1.860(4) \\
$(\pi/4,\pi/4)$ & 0.26 & 1.49(11) & 1.68(3) \\
$(0,\pi/4)$ & 0.18 & 1.20(5) & 1.25(3) \\
$(0,\pi/2)$ & 0.37 & 2.08(5) & 2.11(2) \\
$(0,3\pi/4)$ & 0.57 & 2.47(2) & 2.44(1) \\
```

replace

```latex
\caption{Square lattice, 8$\times$8: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS on $t\le0.25$ and $t\le0.30$ and PP-QMC on the same $W(t)$ ($t\le0.30$); bootstrap errors in the last digits; $S(\mathbf k)=C(\mathbf k,0)$ of both states.}
```
with

```latex
\caption{Square lattice, 8$\times$8: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS on $t\le0.25$ and $t\le0.30$; bootstrap errors in the last digits; $S(\mathbf k)=C(\mathbf k,0)$.}
```

replace

```latex
\paragraph{What is resolved.} The zone boundary and M are resolved (\cref{tab:app-square}): the two windows agree within 0.05\,$J$, and
PP-NQS agrees with PP-QMC within 0.06\,$J$. At M (0.163(3) against 0.178(1)\,$J$) and at $(\pi,3\pi/4)$ (1.378(4) against 1.32(1)\,$J$)
this difference exceeds the statistical errors; it is the error of the NQS state, which PP-QMC isolates.
The three momenta closest to $\Gamma$, $(\pi/4,\pi/4)$, $(0,\pi/4)$ and $(0,\pi/2)$, carry the smallest weight on the path ($S(\mathbf k)<0.4$) and are the most demanding: they move by up to 0.2\,$J$ between the windows and lie 0.07--0.19\,$J$ below PP-QMC, the long-wavelength error of the NQS state rather than of the operator.
```
with

```latex
\paragraph{What is resolved.} The zone boundary and M are resolved (\cref{tab:app-square}): the two windows agree within 0.05\,$J$.
The three momenta closest to $\Gamma$, $(\pi/4,\pi/4)$, $(0,\pi/4)$ and $(0,\pi/2)$, carry the smallest weight on the path ($S(\mathbf k)<0.4$) and are
sampling-limited: they move by up to 0.2\,$J$ between the windows.
```

replace

```latex
\paragraph{Ground state.} C$_{4v}$-projected complex $\alpha=8$ with the spin penalty, from a cold start: 6$\times$6 $+0.063\,\%$, 8$\times$8
$+0.110\,\%$ vs our SSE QMC, $\langle S^2\rangle=0.033$ and 0.097. The older $\alpha=4$ states had similar energies but
```
with

```latex
\paragraph{Ground state.} C$_{4v}$-projected complex $\alpha=8$ with the spin penalty, from a cold start: $\langle S^2\rangle=0.033$ (6$\times$6) and 0.097
(8$\times$8), and $\operatorname{var}(E)/N=0.115$, $V=0.012$ on 8$\times$8 (\cref{app:nqs}). The older $\alpha=4$ states had similar energies but
```

replace

```latex
bilayer $8\times8\times2$ & 128 & our SSE QMC & $+0.105\,\%$ & $+0.022\,\%$ & 0.115 & 0.012 & 0.09 \\
```
with

```latex
bilayer $8\times8\times2$ & 128 & -- & -- & -- & 0.115 & 0.012 & 0.09 \\
```

### Item 30 — introduction, Pauli-propagation paragraph (before “The correlator itself suggests how to close this gap.”): replace

```latex
At the times of interest, a propagated local spin operator may contain $10^8$--$10^9$ strings, whose expectation values in a correlated state cannot be evaluated one at a time.
```
with

```latex
At the times of interest, a propagated local spin operator may contain $10^8$--$10^9$ strings.
For product or stabilizer states each string has a closed-form expectation value, but in a correlated ground state each string would need its own contraction with the state, for example a full MPS contraction, which is prohibitive for this many strings; estimating the strings separately by Monte Carlo instead lets the statistical error grow with their number.
```

### Item 31 — Discussion · Scope and outlook: after “which together would extend the method from quasiparticle li…” add (move to the Conclusion once it is written)

```latex
Because the stored $W(t)$ does not depend on the state, it can also be contracted with any other ground state that gives access to Pauli expectation values, for example projector quantum Monte Carlo on sign-free lattices or tensor networks, which would separate the error of the variational state from that of the propagation on large clusters.
```

### Item 32 — introduction, “Why an NQS” paragraph (revised 21 Nov: introduction style, no results): replace the last paragraph of the
NQS-contraction part, from “The stored operator is not tied to an NQS …” to “… compared quantitatively in the appendices.”, with

```latex
Because the propagated operator does not depend on the ground state, the errors of the two stages can be separated: wherever an exact ground state is known, the same operator can be contracted with it and with the variational state.
On the large frustrated lattices of interest no exact state is available, and an NQS provides what the contraction needs there: a learned sign structure, exact spatial symmetry, and inexpensive amplitude ratios.
```

(Overleaf may still have the pre-item-29 version with the valence-bond QMC clause; replace that whole paragraph.)

### Item 33 — introduction, last three paragraphs (user's Overleaf version, edited 21 Nov): replace them with

```latex
Because the propagated operator is independent of the ground-state representation, errors from propagation and state preparation can be assessed separately whenever an exact reference state is available. No such reference exists for the large frustrated lattices considered here, where the NQS provides the required combination of a learned sign structure, exact spatial symmetries, and inexpensive amplitude ratios. A simple alternative is to prepare the ground state as an MPS, for example by DMRG, and to draw configurations from it by perfect sampling~\cite{FerrisVidal2012}; the propagated operator is then contracted with these samples through the same local estimator, which provides a direct benchmark for the contraction stage. Ref.~\cite{CAMPSPP} instead closed the contraction by compressing the propagated operator into a matrix-product operator.

% (8) This work
We call the resulting method PP-NQS. It combines reusable Heisenberg-picture operator propagation with Monte Carlo contraction over a symmetry-resolved variational ground state, while retaining separate diagnostics for ground-state preparation, Pauli-string truncation, sampling, and spectral extraction. We apply a common protocol to five model families spanning eight parameter settings: the square-lattice Heisenberg model and the square bilayer, for which published QMC results provide controlled references; the TFIM at its critical point, compared with the convolutional NQS results of Ref.~\cite{MendesSantos2023}; the Shastry--Sutherland model at three couplings, including a regime with an exact dimer ground state; and the frustrated $J_1$--$J_2$ model at $J_2/J_1=0.2$ and $0.5$, where sign-free QMC is unavailable.

These applications test whether a common short-time protocol can recover the square-lattice zone-boundary anomaly, separate the acoustic and optical bilayer modes, track the evolution of the Shastry--Sutherland triplon spectrum toward N\'eel order, and resolve the frustration-induced softening and redistribution of spectral weight in the $J_1$--$J_2$ model. On 36-site clusters, we additionally compare the extracted low-energy lines with exact Lanczos spectra within the combined sampling and spectral-extraction uncertainties. Section~\ref{sec:theory} introduces the method, the subsequent sections present its validation and applications, and the appendices provide the derivations, the error analysis, and the comparison with the sampled-MPS contraction.
```

Bib (references2.bib, if missing): FerrisVidal2012 (doi 10.1103/PhysRevB.85.165146, arXiv:1201.3974). OPEN: if the TDVP-NQS appendix stays, append “and with time-dependent VMC” to the last sentence.

### Item 34 — introduction, last paragraph: headline results, inserted just before “Section~\ref{sec:theory} introduces the method …”

```latex
On the square lattice the method resolves the zone-boundary dip between $(\pi,0)$ and $(\pi/2,\pi/2)$ on $8\times8$ and $10\times10$ clusters, with the $8\times8$ ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)=0.934$ matching QMC on the same cluster (0.932~\cite{SandvikSingh2001}); the bilayer bands follow QMC~\cite{Lohofer2015} to within about $0.1\,J$ on average, and the TFIM gap on $24\times24$ agrees with the convolutional NQS to 2\,\%. In the frustrated $J_1$--$J_2$ model at $J_2/J_1=0.5$ the lines on the $6\times6$ lattice agree with the exact Lanczos peaks~\cite{FerrariBecca2018} to within $0.11\,J$, and in the dimer phase of the Shastry--Sutherland model the exact dimer state gives the nearly flat triplon band at 0.61--0.63\,$J$.
```

Numbers: 8×8 X 2.41(2), (π/2,π/2) 2.58(1) → 0.934 vs QMC L = 8 2.273/2.440 = 0.932; 10×10 dip 0.13(5) J at t ≤ 0.35; bilayer 8×8×2 median offset vs Lohöfer +0.10 (k_z = 0), +0.02 J (k_z = π); TFIM 24×24 Γ gap 0.208(7) vs CNN 0.212; 6×6 J2 = 0.5: M 0.50(2) vs 0.50, (2π/3,π/3) 1.47(8) vs 1.45, X 0.89(8) vs 0.78; SS 0.63 flat 0.61–0.63 J.

### Item 35 — introduction (user's Overleaf version): (5) replace

```latex
The expensive ground-state optimisation is completed only once, and the same stored operator can subsequently be evaluated with different states or independent Monte Carlo samples.
```
with

```latex
The expensive ground-state optimisation is completed only once, and the stored operator can be reused for any number of independent Monte Carlo samples.
```

and in (6) replace

```latex
Sampling noise therefore does not propagate between time steps, and the spatial symmetries of the trained state remain fixed throughout the calculation.
A single source site therefore yields all crystal momenta.
```
with

```latex
Sampling noise therefore does not propagate between time steps, and the spatial symmetries of the trained state remain exact throughout the calculation.
Because the state is translation invariant, the correlator depends only on the separation $\mathbf r_j-\mathbf r_c$, so one operator propagated from a single source site $c$ and evaluated at every site $j$ yields the dynamical structure factor at every crystal momentum.
```

(Local introduction.tex already has the item-21 translation sentence in its longer (6); only the (5) change applied locally.)

### Item 36 — introduction, last paragraph (fixes the duplicate created by item 34): in your version replace
```latex
For $J_1$--$J_2$ model at $J_2/J_1=0.5$ at 6x6 lattice, we further compare the extracted low-energy lines with exact Lanczos spectra for, including uncertainties from sampling and spectral extraction. On the square lattice … 0.61--0.63\,$J$.
```
(the whole block up to the roadmap sentence) with
```latex
On the square lattice the method resolves the zone-boundary dip between $(\pi,0)$ and $(\pi/2,\pi/2)$ on $8\times8$ and $10\times10$ clusters, with the $8\times8$ ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)=0.934$ matching QMC on the same cluster (0.932~\cite{SandvikSingh2001}); the bilayer bands follow QMC~\cite{Lohofer2015} to within about $0.1\,J$ on average, and the TFIM gap on $24\times24$ agrees with the convolutional NQS to 2\,\%.
For the $J_1$--$J_2$ model at $J_2/J_1=0.5$ on the $6\times6$ lattice, the extracted low-energy lines agree with the exact Lanczos peaks~\cite{FerrariBecca2018} within the uncertainties from sampling and spectral extraction (largest difference $0.11\,J$, at X), and in the dimer phase of the Shastry--Sutherland model the exact dimer state gives the nearly flat triplon band at 0.61--0.63\,$J$.
```
Supersedes item 34's insertion. Applied to overleaf_upload/introduction.tex (user's version), introduction.tex and the merged file.

### Item 37 — Fig. fss panel (d) restored without reference (user, 21 Nov)
Figure `main/fig_fss.pdf` regenerated with four panels; (d) shows PP-NQS only (no own SSE QMC). Caption end:
```latex
$A$ fixed at $L=8$ and 12. (d) Square bilayer, $J_\perp=J$: staggered structure factor $S(\pi,\pi,\pi)/N$ ($z$ component) against $1/L$, PP-NQS on $L=6$, 8 and 10 (bootstrap errors over tasks).}
```
Finite-size trends, in place of the deleted SSE sentence:
```latex
The bilayer staggered structure factor decreases monotonically with size, from $0.0675(9)$ at $L=6$ to $0.0589(10)$ at $L=10$ (\cref{fig:fss}d).
```

### Item 38 — Fig. fss panel (a): square PP-NQS 4×4–10×10 + exact 4×4; layout 1×4, linear y (user, 21 Nov)
`main/fig_fss.pdf` regenerated: row of four panels, linear y (log tried and rejected). (a) now has PP-NQS at L = 4, 6, 8, 10 (4×4, 6×6 from
the t = 0 C_iso signals behind fig_square_heatmaps_sizes; 8×8, 10×10 unchanged) and the exact 4×4 point S/N = 0.092176 (our ED,
E/N = −0.70178). Numbers: 4×4 0.0920(6) vs exact 0.0922 (−0.2 %); 6×6 0.0705(2) vs QMC 0.0699 (+0.8 %); 8×8 0.0606(3) vs 0.0593
(+2.2 %); 10×10 0.0538(3) vs 0.0531 (+1.3 %). Caption (a), replace “QMC \cite{Sandvik1997} (diamonds) and PP-NQS on 8$\times$8 and
10$\times$10 (circles).” with
```latex
QMC for $L=6$--16 \cite{Sandvik1997} and exact diagonalisation for $L=4$ (diamonds), PP-NQS from 4$\times$4 to 10$\times$10 (circles).
```
Results, Finite-size paragraph: replace the square sentence with
```latex
On the square lattice, $S(\pi,\pi)/N$ agrees with the exact 4$\times$4 value to $0.2\,\%$ and lies $0.8$, $2.2$ and $1.3\,\%$ above QMC \cite{Sandvik1997} at $L=6$, 8 and 10 ($0.0538(3)$ against 0.0531 at $L=10$).
```

### Item 39 — Results · Square-lattice Heisenberg model (both paragraphs; live Overleaf still had the PP-QMC version, 21 Nov)
Para 1: the five PP-QMC sentences (“On the square lattice, contracting the same propagated operator …” to “The NQS also overestimates
$S(\pi,\pi)$ by $2.2\,\%$.”) replaced by the item-29 text with a pointer to Fig. fss(a). Para 2: after “resolves the dip at $(\pi,0)$ on the
$8\times8$ cluster.” the “This is consistent with …” sentence replaced by the same-size QMC ratio (0.932) + why the infinite-lattice values
are lower (appendix square, “Offset from the QMC magnon energy”), the 10×10 dip 0.13(5) J added, missing space before \cref fixed.

### Item 40 — Results · Square bilayer (both paragraphs, 21 Nov)
Rewritten for clarity, numbers unchanged (all from tab:app-bilayer / app:sys-bilayer): channels defined (k_z = 0 / π); “on average 0.1 J”
→ “median 0.10 J”, within 0.24 J except three momenta; offset attributed to the short window (as for the square) plus cluster size; the
garbled “Every method that does not split, the record to t = 0.35, and …” sentence split into what splits (1.98/3.37 J) and what gives
one line; the other two exceptions ((π,3π/4,π) window-limited, (0,0,π) sampling-limited) named.

### Item 41 — Discussion (21 Nov)
Pending from earlier items, now listed together: Error budget (Trotter measured on 4×4; PP-QMC sentence → QMC 2 % + window offset);
Ground-state acceptance (“published QMC data”); Choice of contraction state (first sentence without QMC state; TDVP sentence → 4
sentences). New: Symmetry and sampling, last sentence deleted, previous one ends “…independent check (\cref{app:nqs}); this is the state used for the $J_2=0.5$ band.” (user: mention 10×10 only, no reason for 8×8); What the short record
resolves, grammar (“as that needs a longer time propagation” → “; that needs a longer window”). Scope and outlook: item-31 sentence.

### Item 42 — Table 1 (tab:norm) fits the column; no J2 = 0.45; protocol sentences (21 Nov)
Table rebuilt (\footnotesize, tabcolsep 4pt, model names as group rows; 203 pt wide vs 244 pt column, no overfull box). Rows: J2 = 0.45
removed (user: no J2 = 0.45 in the paper); J2 = 0.5 now 6 (1e-6+w10) and 10 (2e-6+w10: 0.9983, 0.9944, TO_RUN 19 Nov); 10×10 square
added (2e-6+w8: 0.9995, 0.9970, from app. time-window paragraph). Bilayer row L = 6, 8, 10 (user: 10×10 bilayer in for now, numbers replaced when its runs finish; 10×10 at t = 0.30 = 0.9827 per app. time-window paragraph, t = 0.25 not in a local log — verify from the prop output on Big Red). Protocol (Results, workflow): pair product and w = 10 “at J2 ≥ 0.45” →
“at J2 = 0.5”; ε sentence notes 2e-6 for the 10×10 square and J1–J2 operators. Global: “$(W(t)$)” → “$W(t)$”.
Still to check in appendix pass: app. time-window sentence gives 0.9917 for the 10×10 J2 = 0.5 operator at t = 0.30 (TO_RUN: 0.9944 for the
2e-6+w10 production run); other J2 = 0.45 mentions (VMC trapping 8 seeds, warm start 0.5 → 0.45, app. NQS +1.61–1.85 %).

### Item 43 — “cluster” → “lattice” everywhere (user, 20 + 21 Nov) and theory-appendix part 5a
Global, case-sensitive: clusters → lattices, cluster → lattice (78 in merged, 72 in live; no \label/\ref/path contains the word; section
titles “Validation on 16-site lattices”, “Two energy levels on frustrated 8×8 lattices”, “No transfer across lattice sizes”, “Large-lattice
comparison with TDVP-NQS”). Fix after the replace: Fig. bands-signfree caption “The square lattice on 4×4 to 10×10 lattices is compared” →
“The square lattice from 4×4 to 10×10 is compared”. Part 5a (theory appendix): user's s0 and spin-parity versions adopted in merged; Prop. 1
condition sentence kept before the proof (user); Prop. 2 glide without “normal subgroup”; spin parity: “N/2 is even” + 8×8 J2 = 0.5 sentence
deleted; V-score, Trotter, storage, contraction intro, wavefunction support as in OVERLEAF_TODO.

### Item 44 — trapped chains reduced to 3 sentences; 8×8 J2 = 0.5 and J2 = 0.45 removed everywhere (user, 21 Nov)
VMC appendix: “Trapped chains” → 3-sentence paragraph (region, cut, “removed no chain” for 10×10 J2 = 0.5: 600/600 chains kept in the
60 local draws — confirm on Big Red); “Two energy levels on frustrated 8×8 lattices” deleted; warm-start example dropped. Discussion:
“Symmetry on frustrated lattices”, sampling paragraph deleted, 10×10 +0.24 % sentence added; Scope: sampler clause and “samplers that
move between basins” dropped. Error table MC row without trapped chains. app:sys-j1j2-05: 8×8 ground-state sentence → 10×10 (+0.240 %,
⟨S²⟩ 0.019(2)); 8×8 paragraph deleted. NQS appendix: 8×8 variance-plateau + excursion sentences → 10×10 sentence; 8×8 J2 = 0.5 row of
tab:app-nqs deleted. Merged compiles (70 pp.); undefined: fig:j1j2-8 (J2 = 0.2 appendix cref, fix in appendix-results pass), tab:systems
(old), sec:dimer-rbm (exists only in the live file).

### Item 45 — results appendix vs Nov-22 Overleaf (22 Nov): 3-way merge per section → overleaf_upload/paste_blocks/
00 time window (comma fix only; user's 4×4 paragraph kept), 04 square (whole subsection), 05 bilayer ground state (no SSE), 07 J1–J2 0.2
(\cref{fig:j1j2}), 09 NQS appendix (whole section; user's commented 8×8 lines kept as applied), 10 TDVP 8×8 (whole section), 11 PP-MPS
(2 sentences). Figures regenerated: fig_training (8×8 J2 = 0.5 → 10×10 J2 = 0.5, snapshot iter ≤ 2474), fig_var_energy ((a) 10×10 instead
of 8×8; (b) 17 states, 8×8 J2 = 0.45/0.5/0.55 removed). Text: “all 20” → “all 17 production states”; VarBench comparison 6×6/10×10 only
(“15 and 4 times below ours”); training caption “bilayer and Shastry–Sutherland, no reference”. Includes: figures/appendix/ → appendix/.
Blocks 10 and 11 cite fig:tdvp-dt and sec:mps-sampled, which come with the theory-appendix part 5b.

### Item 46 — figure consolidation (22 Nov)
New figures: bilayer-heis/fig_bilayer_sizes (2x6x6 t<=0.30, 2x8x8 t<=0.35, 2x10x10 zz t<=0.35; both channels; error bars) replaces
fig:bilayer + fig:bilayer-heat; J1J2/fig_j1j2_sizes (J2=0.2: 4,6,8; J2=0.5: 4,6,10; Γ–X–M–Γ) replaces fig_j1j2_6x6 (label fig:j1j2 kept);
appendix/fig_correlations_all (3x3, momenta overlaid) replaces square/bilayer/ss/j1j2/tfim correlation figures; fig:ss deleted (duplicate of
fig:bands-frustrated a–c). Main fig_bands_signfree: p_bilayer generalised (BIL_MAIN_L env, default 8); switch to 10 once 2x10x10 tasks
17–48 are in (now 8000 zz samples, errors 0.1–0.8 J, k_z=π Γ–X 2–3σ off QMC). 10x10 J2=0.5 pool re-run with TFULL=0.35: unchanged
(X 0.98(29), M 0.14(36) at t<=0.35; 13.5k xx / 48k zz). Abstract + Conclusion drafted (paste_blocks/abstract_conclusion.tex).

## Findings already in hand for the WAITING items (numbers to use)

- **Trotter step (items 3–5).** The paper's 4×4 "exact" reference is untruncated Strang Trotter at δt = 0.05, not exp(−iHt).
  Against exact exp(−iHt), δt = 0.05 shifts the rank-2 lines by a median of +0.004 J (max 0.02 J), J2 = 0.2 and 0.5, t ≤ 0.25–0.40.
- **Cutoff vs step (items 3, 5).** 4×4 square, ε = 10⁻⁶, w ≤ 8, rms_j |C_PP×exact − C_exact|: δt = 0.05 → 0.004 (t = 0.2), 0.014 (t = 0.3);
  δt = 0.005 → 0.008, 0.033. A smaller step at fixed ε truncates more (each rotation's increment falls below ε more often).
- **ε = 10⁻⁸, w ≤ 12 on 4×4 is not feasible:** J2 = 0.5 at δt = 0.05 already 1.38×10⁷ strings at t = 0.1 (28× the 10⁻⁶/w10
  operator), growing ~9× per step. The tightest PP used instead is the untruncated Strang product evaluated exactly on 2¹⁶ states
  (`benchmarks/compare4/trotterW_nqs.py`, validated against `test_lattice_trotter.jl` to 8×10⁻⁸).
- **V-score (items 6–7).** Wu et al. (Science 386, 296, 2024): V = N Var E/(E − E∞)², E∞ = Tr H/dim H; fit log₁₀(rel. err.) = log₁₀ V − 1.80.
  VarBench (J1–J2, J2 = 0.5, Pauli units): Nomura–Imada RBM+PP V = 2.5×10⁻⁴ (6×6), 9.8×10⁻⁴ (8×8), 2.0×10⁻³ (10×10); DMRG D = 1024
  10×10: 0.043. Ours: 0.0039 (6×6), 0.061 (8×8), 0.0085 (10×10).
- **PP-MPS cost (item 8).** 8×8, D = 2000: 1.33×10⁶ core-s per sample per step at t = 0.30 (1.7 core-s per string group) vs ~50 for
  PP-NQS: 2.7×10⁴; 1.9×10⁴ at t = 0.05.
- **8×8 state (item 9).** The PP-NQS 8×8 square state is `heis8-singlet/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin`: complex RBM α = 8,
  translation-shared filters (512 parameters), zero biases, Marshall sign, +0.16 % vs QMC, ⟨S²⟩ 0.058, var/N 0.086. Ported to NetKet
  (`benchmarks/cluster_tdvp_8x8/ours_rbm.py`): log ψ matches PauliNQS to 10⁻¹³; E/N −2.6901(5) (NetKet) vs −2.68959(26).

- **TDVP time step (item 12).** 4×4 J2 = 0, same cached ground state, exact sums: δt = 0.005 → fidelity 0.971 at t = 0.4,
  energy conserved to 5×10⁻⁴; δt = 0.05 → fidelity 0.99999 → 0.159 after one step, E/N −2.339 → −2.000; 2000 samples at δt = 0.05 →
  F 0.040 (t = 0.05), 0.001 (t = 0.1). 8×8 smoke test (512 samples) at δt = 0.05: E/N −2.581 → −2.379 in one step.
  δt scan (exact sums, `benchmarks/compare4/tdvp_dt_scan.py`, figure `fig_tdvp_dt_4x4`): F(t = 0.3) = 0.981, 0.973, 0.831, ~0.52, 0.151
  for δt = 0.005, 0.01, 0.02, 0.025, 0.05; energy error after the first step 5e-4, 3.6e-3, 2.3e-2, 8.3e-2, 0.145, then flat:
  the damage is done in the FIRST step (stiff start: Z_c|ψ0⟩ with the extra RBM near zero). Wording: fixed-step RK4 needs
  δt ≤ 0.01 for F > 0.97 at t = 0.3; an adaptive integrator with small initial steps was not tried.
  δt = 0.0025 gives F(0.3) = 0.9808 vs 0.9809 at δt = 0.005: δt = 0.005 is CONVERGED, so the remaining ~2 % infidelity is the
  variational (ansatz) error of TDVP, not its time step. Cost consequence: TDVP needs
  ≥ 10× the steps of PP's δt = 0.05, each step 4 QGT solves.

- **4×4 TDVP vs PP-NQS, same state, same δt = 0.005, same samples (items 2–4; `benchmarks/compare4/compare4_v3.py`, figure
  `fig_tdvp_vs_ppnqs`, 2026-11-19 ~01:20; J2 = 0.5 TDVP repeats 3–4 still running).** Shared state = TDVP's NetKet C4v RBM α = 4
  (fidelity 0.99999 at J2 = 0, 0.99661 at J2 = 0.5). rms_j |C − C_exact| (t ≤ 0.4): PP-NQS 4×2000 ≈ 0.010 flat (sampling noise);
  TDVP 4×2000: 0.01→0.04 (J2 = 0), 0.025→0.057 (J2 = 0.5, SNR driver the same); exact sums: PP 0.000 / 0.001–0.002, TDVP up to
  0.09 (J2 = 0) and 0.055 (J2 = 0.5) at t = 0.4 — TDVP's error is systematic (|C| drifts: non-unitary), not sampling. Lines
  (rank 2, t ≤ 0.40) vs the exact signal with the same fit, median |Δω|: PP 0.010 / 0.034 J, TDVP 0.029 / 0.107 J (SNR 0.101 J)
  at J2 = 0 / 0.5. TDVP infidelity at t = 0.4: 3 % (J2 = 0), 18–19 % (J2 = 0.5). PP Trotter error at the C level: exact sums at
  δt = 0.05 vs 0.005 differ by 0.002–0.003 rms (vs sampling noise 0.010).

## Numbers that may change when the running cluster jobs land (re-check these passages, 21 Nov)

- **2×10×10 bilayer** (tasks 17–48 to t = 0.35, more samples): X k_z = 0 single line 3.06(20) J at t ≤ 0.30 — Results · Square bilayer
  (item 40, “2.85–3.06 J”), app:sys-bilayer “Acoustic and optical bands” and “What is resolved” (two places); Fig. fss(d) L = 10 point
  0.0589(10) and the item-37 sentence; Γ at k_z = π still unresolved.
- **10×10 J1–J2, J2 = 0.5** (t = 0.45 restart props 13024048–79, more xx/zz samples to 0.40): all 10×10 J2 = 0.5 lines, (3π/5,0)
  window-limited statement, size_compare figure.
- **8×8 J1–J2, J2 = 0.5**: NOT reported (user, 21 Nov): J2 = 0.5 = 6×6 vs exact Lanczos + 10×10 only. Results orange placeholder to be replaced by the 10×10 paragraph when the runs land.

## Change history of this file
- 2026-11-18 ~23:00 — created; item 1 done; items 2–11 listed.
- 2026-11-18 ~23:30 — item 12 (TDVP time-step limit) added.
- 2026-11-18 ~23:25 — δt scan numbers + new figure fig_tdvp_dt_4x4 (item 12).
- 2026-11-19 ~01:20 — same-state 4×4 comparison numbers (items 2–4); fig_tdvp_vs_ppnqs regenerated (final after J2 = 0.5 repeats 3–4).
- 2026-11-19 ~02:00 — items 2–8 and 12 applied locally; paste-ready blocks added; figures fig_tdvp_vs_ppnqs, fig_tdvp_dt_4x4, fig_var_energy final.
- 2026-11-19 — item 13 (TDVP procedure, NetKet role, NetKet 3 citation) applied locally; paste-ready block added.
- 2026-11-19 — item 14 (VB-QMC loop updates + parameters, no-wavefunction statement, Appendix placeholder, Sandvik–Evertz citation) applied locally.
- 2026-11-20 — item 15 (8×8 TDVP appendix rewritten around the same-state Big Red runs; literature-QMC and matched-cost figures; Discussion sentence updated) applied locally; results-combined compiles, 0 errors, 0 undefined refs.
- 2026-11-20 — item 15 updated: panel (e) of fig_tdvp_vs_literature_qmc_8x8 is now the 4×4 TDVP fidelity F(t); caption + new “Loss of fidelity” paragraph; PDF re-copied.
- 2026-11-20 — item 15: panel (e) removed again (user: no 4×4 data in the 8×8 figure; no 8×8 fidelity exists); (d) spans the row; fidelity paragraph removed.
- 2026-11-20 — item 15: separate 4×4 fidelity figure (fig:app-tdvp-fid, fig_tdvp_fidelity_4x4.pdf) + “Fidelity of the evolving state” paragraph added to app:tdvp.
- 2026-11-20 — item 16 (blocked-product sentence: fixed 64, remainder block, ⌈M/64⌉ logs) applied locally.
- 2026-11-20 — item 17 (MPS sampling not the bottleneck; prefix-sharing bound) applied locally.
- 2026-11-20 — item 18 (Fig. 1 square panel → 10×10, t ≤ 0.35; new 4-size square heatmap figure) applied locally.
- 2026-11-20 — item 19 (introduction: contraction/VMC-estimator sentence) applied locally.
- 2026-11-20 — item 20 (introduction: string-grouping sentence) applied locally.
- 2026-11-20 — item 21 (introduction: single-source sentence) applied locally.
- 2026-11-20 — item 22 (intro “Why an NQS” paragraph moved to theory sec:th-why; placeholders removed) applied locally.
- 2026-11-20 — item 23 (theory: single source site, measured at every site) applied locally.
- 2026-11-20 — item 23 revised: “lattice” instead of “cluster”; point-group orbit evaluation (code: PROJ_FAST) stated.
- 2026-11-20 — item 24 (theory: filter sentence) applied locally.
- 2026-11-20 — item 24 revised: filter sentence refers to f_ℓ defined above (no redefinition).
- 2026-11-20 — item 25 (square appendix: offset from the QMC magnon energy, window bias, ratio at L = 8) applied locally; results-combined compiles, 0 errors.
- 2026-11-20 — item 26 (10×10 square paragraph: 106k samples, M line, zone-boundary dip resolved) applied locally; compiles, 0 errors.
- 2026-11-20 — item 27 (10×10 square: fig:square-heat deleted; fss and fullbz regenerated from 106k at t ≤ 0.35; S(π,π) sentence) applied locally; compiles, 0 errors.
- 2026-11-20 — location index “WHERE things changed since 19 Nov (morning)” added at the top (user merges with PI edits in Overleaf).
- 2026-11-20 ~19:30 — Overleaf snapshot overleaf_main_nov20.tex merged with items 1–27 → overleaf_main_merged_nov20.tex (user edits kept; 10 conflicts resolved; 3 typos fixed); waiting for the PI's edits before upload.
- 2026-11-21 — item 28 (proof/proposition check; 7 corrections) applied to overleaf_main_merged_nov20.tex; compiles, 0 errors.
- 2026-11-21 — item 29 (own QMC removed; 34 blocks; 4 figures regenerated) applied to overleaf_main_merged_nov20.tex; compiles, 0 errors, 70 pages.
- 2026-11-21 — item 30 (intro: why strings cannot be evaluated one at a time) applied to merged file and introduction.tex.
- 2026-11-21 — item 31 (outlook sentence: contraction with QMC / tensor-network states) added to the merged file.
- 2026-11-21 — item 32 (intro validation paragraph) applied to merged file and introduction.tex.
- 2026-11-21 — item 32 revised: introduction style (no results).
- 2026-11-21 — item 32: last sentence (time-dependent VMC / MPS, “we discuss them in…”) dropped; paragraph ends on the NQS sentence.
- 2026-11-21 — item 33 (intro MPS sentence, FerrisVidal2012) logged as paste-ready for the user's Overleaf paragraph.
- 2026-11-21 — item 33 expanded: full edited intro paragraphs (MPS sampling, literature QMC, PP-NQS hyphen, sampled-MPS appendix).
- 2026-11-21 — item 33 applied to introduction.tex (both copies) and the merged file; introduction compiles, 0 errors.
- 2026-11-21 — item 34 (intro headline results) applied to introduction.tex and the merged file.
- 2026-11-21 — item 35 (intro (5) de-duplicated, (6) single-source reason) logged; (5) applied locally.
- 2026-11-21 — item 36: duplicate 6×6 Lanczos statement (from item 34) merged; overleaf_upload/introduction.tex now holds the user's own Overleaf intro.
- 2026-11-21 — item 37: fig_fss panel (d) restored (PP-NQS only), caption + text sentence.

**47 (2026-11-22). Pair-product sign mechanism + same-alpha Marshall test** — paste_blocks/pp_sign_mechanism.tex: new appendix
subsubsection "Sign structure" (end of sec:pp-factor Initialization, before "Fast updates"), one Theory sentence after the J2 = 0.5
s_0 = 1 sentence, two <s>_M cells in tab:app-ansatz (alpha=4 x PP 0.9694; alpha=4 x PP x spin parity 0.9711), one sentence after the
Marshall paragraph. New numbers (4x4 exact sums): violating weight 0.33 % (alpha=4 RBM) -> 1.48 % / 1.45 % (alpha=4 x PP / x SP), exact 1.27 %.

**48 (2026-11-22). fig_marshall at J2 = 0.2, 0.3, 0.5 (+8x8, 10x10 band states)** — paste_blocks/fig_marshall_edits.tex: figure -> figure*
with new caption (A); appendix sign text: 10x10 sentence (B1), same-alpha PP sentence (B2), J2 = 0.2/0.3 paragraph (B3); tab:app-ansatz:
alpha=4 PP cells, J2 = 0.2 and 0.3 blocks, 10x10 row, caption (C1-C4); Discussion "Ground-state acceptance" (D1, D2); D3 only if J2 = 0.3
bands are reported. Supersedes items (3)-(4) of item 47. 8x8 sampled with 64 chains (first 32-chain run had one stuck chain, discarded).
