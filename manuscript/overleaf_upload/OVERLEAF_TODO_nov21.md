# Checklist — sections to edit in Overleaf (live file overleaf_nov21.tex, 21 Nov 16:03)

Exact find/replace blocks for every item are below, in document order (search the "Find" text in Overleaf).
Already in your live file: item 30 (“one at a time”), FerrisVidal2012 MPS sentence, sec:ref renamed + MPS pointer, PP-QMC subsection commented out, N\'eel and \ref{sec:theory} fixes.

**Introduction** (your rewrite stays): (6) single-source sentence → translation-invariance reason; last paragraph: add the two headline-results sentences before the roadmap (item 36); optional (5) reuse sentence; PP--NQS → PP-NQS (5×).
**Theory**: Neural-network ground states (s0: add Shastry–Sutherland 0.72/0.80); Exact translation symmetry (single-source sentences; filter sentence, αN wording); Neural-network vs alternative contractions (MPS / “In this work” sentences without QMC).
**Results**: Fig. 1 caption (10×10 square, t ≤ 0.35, sizes figure); Shastry–Sutherland figure caption (duplicated phrase); Fig. accuracy and Fig. fss captions (no PP-QMC, no bilayer panel); square-lattice paragraph; Shastry–Sutherland paragraph typos; Finite-size trends (S(π,π)/N = 0.0538(3), delete bilayer SSE sentence).
**Discussion**: Error budget (Trotter sentence; QMC sentence); Ground-state acceptance (“published QMC data”); Choice of contraction state (MPS/exact state; TDVP sentence); Scope and outlook (add outlook sentence).
**Appendix, theory**: RBM s0 paragraph (you edited — compare); Prop. 1 proof + Marshall-sign sentence; Prop. 2 glide sentence; spin parity (you edited — compare); Acceptance of a state (V-score); Second-order Trotter steps (measured Trotter error); storage sentence (“NQS, MPS or dimer product”); contraction-appendix intro (no VB-QMC); variance › wavefunction support; TDVP-NQS vs PP-NQS on 4×4 (rewritten body + 2 figures); sampled MPS (8×8 cost + label); error table row; cost & limitations (3 sentences).
**Appendix, results**: Time window (fig caption (c) + new paragraph); Square (equal-time paragraph, offset paragraph, delete fig:ppqmc, time signals, 10×10 paragraph, new fig:square-sizes, delete fig:square-heat, fss/fullbz captions, table columns, what is resolved); Bilayer ground state; NQS training (V-score text, figure caption, table row); TDVP 8×8 (whole section + 3 figures); PP-MPS cost per sample (2 sentences).

**Figures to upload**: main/fig_bands_signfree, main/fig_accuracy, main/fig_fss; Heisenberg/fig_square_heatmaps_sizes (new), fig_square_fss, fig_square_fullbz, fig_square_correlations; appendix/fig_window_norm, fig_var_energy, fig_tdvp_vs_ppnqs (new), fig_tdvp_dt_4x4 (new), fig_tdvp_vs_literature_qmc_8x8 (new), fig_tdvp_vs_ppnqs_timing_8x8 (new), fig_tdvp_fidelity_4x4 (new). **No longer used**: fig_square_8x8, fig_square_heatmaps, fig_tdvp_vs_pp_8x8. No new bibliography keys needed.

---

# Changes still to make in Overleaf (live file overleaf_nov21.tex)

61 pending, 6 where you edited the same passage, 5 already in Overleaf.

## [PENDING] Introduction  (merged file line 160)

Find (old text):

```latex
The expensive ground-state optimisation is completed only once, and the same stored operator can subsequently be evaluated with different states or independent Monte Carlo samples.
```

Replace with:

```latex
The expensive ground-state optimisation is completed only once, and the stored operator can be reused for any number of independent Monte Carlo samples.
```

## [YOURS] Introduction  (merged file line 166)

Find (old text):

```latex
For an NQS, the contraction has a particularly simple form.  In the standard variational Monte Carlo estimator, every Pauli string contributes a phase and one amplitude ratio $\psi(\sigma')/\psi(\sigma)$.
A restricted Boltzmann machine (RBM) obtains this ratio from cached hidden activations in $O(\alpha N|F|)$ operations, where $|F|$ is the number of flipped spins. Strings with the same spin-flip pattern share the ratio,
and their coefficients are summed before the Monte Carlo average is taken.
```

Replace with:

```latex
For an NQS, the contraction has a particularly simple form.
The configurations $\sigma$ are sampled from $|\psi(\sigma)|^2$, and a Pauli string maps $\sigma$ to a single configuration $\sigma'$, flipped wherever the string acts with $X$ or $Y$; its contribution to the Monte Carlo average is therefore a phase times one amplitude ratio $\psi(\sigma')/\psi(\sigma)$, exactly as in the local-energy estimator of variational Monte Carlo.
A restricted Boltzmann machine (RBM) obtains this ratio from cached hidden activations in $O(\alpha N|F|)$ operations, where $|F|$ is the number of flipped spins. All strings that flip the same set of spins map $\sigma$ to the same $\sigma'$ and therefore share one ratio: for each sample, their coefficients, each multiplied by its phase, are added first and then multiplied by that single ratio.
The cost per sample thus scales with the number of distinct flip patterns rather than with the number of strings, which on the $10\times10$ lattice at $t=0.30$ is $3.8\times10^6$ patterns for $1.7\times10^8$ strings.
```

## [PENDING] Introduction  (merged file line 172)

Find (old text):

```latex
A single source site therefore yields all crystal momenta.  For the exact propagated Pauli operator, the corresponding real-space local estimator has variance at most one, independent of the number of strings.
```

Replace with:

```latex
Because the state remains translation invariant, the correlation between a source site $c$ and a site $j$ depends only on $\mathbf r_j-\mathbf r_c$: one propagated operator $Z_c(t)$, evaluated against $Z_j$ on every site, gives the full real-space map $C_j(t)$, and its Fourier sum gives $C(\mathbf k,t)$ at every crystal momentum.
For the exact propagated Pauli operator, the corresponding real-space local estimator has variance at most one, independent of the number of strings.
```

## [YOURS] Introduction  (merged file line 177)

Find (old text):

```latex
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

Replace with:

```latex
Because the propagated operator is independent of the ground-state representation, errors from propagation and state preparation can be assessed separately whenever an exact reference state is available. No such reference exists for the large frustrated lattices considered here, where the NQS provides the required combination of a learned sign structure, exact spatial symmetries, and inexpensive amplitude ratios. A simple alternative is to prepare the ground state as an MPS, for example by DMRG, and to draw configurations from it by perfect sampling~\cite{FerrisVidal2012}; the propagated operator is then contracted with these samples through the same local estimator, which provides a direct benchmark for the contraction stage. Ref.~\cite{CAMPSPP} instead closed the contraction by compressing the propagated operator into a matrix-product operator.
```

## [YOURS] Introduction  (merged file line 180)

Find (old text):

```latex
We call the resulting method PP--NQS.
It combines a reusable Heisenberg-picture operator evolution with a symmetry-resolved, Monte Carlo representation of the ground state, and it keeps separate error estimates for ground-state preparation, Pauli-string truncation, sampling, and spectral extraction.
We apply one protocol to six settings: the square-lattice Heisenberg model and the square bilayer, for which QMC supplies unbiased references; the TFIM at its critical point, compared with the convolutional NQS of Ref.~\cite{MendesSantos2023}; the Shastry--Sutherland model at three couplings, including a regime with an exact dimer ground state; and the frustrated $J_1$--$J_2$ model at $J_2=0.2$ and $0.5$, where sign-free QMC is not
available.
The working hypotheses are that the same controlled short-time protocol can recover the square-lattice zone-boundary anomaly, separate the acoustic and optical bilayer modes, follow the evolution of the Shastry--Sutherland triplon
spectrum towards N\'eel order, and resolve the softening and redistribution of spectral weight in the $J_1$--$J_2$ model. For the 36-site clusters, we further test whether the extracted low-energy lines agree with exact Lanczos spectra within the combined sampling and spectral-extraction uncertainties.
{\color{red}These statements are retained as hypotheses until the corresponding production runs and error analyses are complete.}
Section~\ref{sec:theory} introduces the method, where the subsequent sections present its validation and applications; and the appendices give the derivations, error analysis, and comparisons with DMRG and TDVP.
```

Replace with:

```latex
We call the resulting method PP-NQS. It combines reusable Heisenberg-picture operator propagation with Monte Carlo contraction over a symmetry-resolved variational ground state, while retaining separate diagnostics for ground-state preparation, Pauli-string truncation, sampling, and spectral extraction. We apply a common protocol to five model families spanning eight parameter settings: the square-lattice Heisenberg model and the square bilayer, for which published QMC results provide controlled references; the TFIM at its critical point, compared with the convolutional NQS results of Ref.~\cite{MendesSantos2023}; the Shastry--Sutherland model at three couplings, including a regime with an exact dimer ground state; and the frustrated $J_1$--$J_2$ model at $J_2/J_1=0.2$ and $0.5$, where sign-free QMC is unavailable.

These applications test whether a common short-time protocol can recover the square-lattice zone-boundary anomaly, separate the acoustic and optical bilayer modes, track the evolution of the Shastry--Sutherland triplon spectrum toward N\'eel order, and resolve the frustration-induced softening and redistribution of spectral weight in the $J_1$--$J_2$ model. On the square lattice the method resolves the zone-boundary dip between $(\pi,0)$ and $(\pi/2,\pi/2)$ on $8\times8$ and $10\times10$ clusters, with the $8\times8$ ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)=0.934$ matching QMC on the same cluster (0.932~\cite{SandvikSingh2001}); the bilayer bands follow QMC~\cite{Lohofer2015} to within about $0.1\,J$ on average, and the TFIM gap on $24\times24$ agrees with the convolutional NQS to 2\,\%.
For the $J_1$--$J_2$ model at $J_2/J_1=0.5$ on the $6\times6$ lattice, the extracted low-energy lines agree with the exact Lanczos peaks~\cite{FerrariBecca2018} within the uncertainties from sampling and spectral extraction (largest difference $0.11\,J$, at X), and in the dimer phase of the Shastry--Sutherland model the exact dimer state gives the nearly flat triplon band at 0.61--0.63\,$J$.
Section~\ref{sec:theory} introduces the method, the subsequent sections present its validation and applications, and the appendices provide the derivations, the error analysis, and the comparison with the sampled-MPS contraction.
```

## [PENDING] Theory › Neural-network ground states  (merged file line 276)

Find (old text):

```latex
For the $J_1$--$J_2$ model at $J_2/J_1=0.2$, we retain the Marshall factor as a prior while the complex RBM learns additional phase corrections. At $J_2/J_1=0.5$, we set $s_0=1$ and multiply the complex RBM by a variational pair-product factor, so that the sign structure is learned without imposing the Marshall rule~\cite{Nomura2017,NomuraImada2021}.
```

Replace with:

```latex
For the $J_1$--$J_2$ model at $J_2/J_1=0.2$ and the Shastry--Sutherland model at $J'/J=0.72$ and $0.80$, we retain the Marshall factor of the square lattice as a prior while the complex RBM learns additional phase corrections. At $J_2/J_1=0.5$, we set $s_0=1$ and multiply the complex RBM by a variational pair-product factor, so that the sign structure is learned without imposing the Marshall rule~\cite{Nomura2017,NomuraImada2021}.
```

## [PENDING] Theory › Exact translation symmetry  (merged file line 282)

Find (old text):

```latex
For the dynamics, this means that $C_{cj}$ depends only on $\mathbf r_j-\mathbf r_c$, so one source site and one operator $W(t)$ give $C(\mathbf k,t)$ at every momentum of the cluster (\cref{sec:th-contract}).
```

Replace with:

```latex
For the dynamics, this means that $C_{cj}$ depends only on $\mathbf r_j-\mathbf r_c$.
We therefore propagate a single operator $W(t)$ from one source site $c$ and evaluate it against $\sigma^a_j$ at every site $j$ of the lattice; for a point-group-projected state only one site per point-group orbit around $c$ is evaluated and the others take its value (\cref{sec:pg}).
The resulting $C_{cj}(t)$ covers all separations $\mathbf r_j-\mathbf r_c$, and its Fourier sum gives $C(\mathbf k,t)$ at every momentum of the lattice (\cref{sec:th-contract}).
```

## [PENDING] Theory › Exact translation symmetry  (merged file line 290)

Find (old text):

```latex
The symmetry-projected RBM used here provides a complementary representation, as its cluster-spanning filters can support volume-law entanglement~\cite{DengLiDasSarma2017}, while parameter sharing under lattice translations keeps the number of independent parameters linear in \(N\).
```

Replace with:

```latex
The symmetry-projected RBM used here is complementary: each filter $f_\ell$ couples a hidden unit to every site of the lattice, so the RBM can support volume-law entanglement~\cite{DengLiDasSarma2017}, while sharing $f_\ell$ under translations keeps the number of independent couplings linear in $N$ ($\alpha N$ on the square lattice, 512 for $\alpha=8$ on $8\times8$; \cref{sec:transl}).
```

## [PENDING] Theory › Neural-network vs alternative contractions.  (merged file line 461)

Find (old text):

```latex
An MPS can also close the contraction, although in two dimensions both the required bond dimension and the cost of contracting a large Pauli sum become substantial.
In this work, we contract the same stored $(W(t)$) with NQS, MPS, and valence-bond QMC states where available (see Appendix..).
```

Replace with:

```latex
An MPS can also close the contraction, but in two dimensions both stages become costly: a periodic lattice requires a large bond dimension, each sampled amplitude ratio requires a sequence of $D\times D$ matrix--vector products along the one-dimensional ordering instead of a cached RBM update (\cref{sec:mps-sampled}), and contracting $W(t)$ directly requires compressing the Pauli sum into a matrix-product operator~\cite{CAMPSPP}.
In this work, we contract the same stored $W(t)$ with NQS and MPS states and with the exact dimer product where available (\cref{sec:ref,sec:compare}); the dimer product isolates the error of the propagation.
```

## [PENDING] Results › Truncation criteria  (merged file line 642)

Find (old text):

```latex
Violet symbols show the PP-NQS line with bootstrap uncertainties, obtained using rank-2 PSD-Prony on $t\le0.30$ except for the bilayer, plotted from the record to $t\le0.35$ with production values at $t\le0.30$ in \cref{tab:app-bilayer}, and the TFIM, for which the dominant line is extracted on $t\le0.5$. The green background shows $S(\mathbf k,\omega)$ reconstructed from the fitted poles on a logarithmic scale and normalized separately in each panel. In the Heisenberg panels, open markers at $\Gamma$ indicate the symmetry-imposed endpoint of the dispersion and are not extracted as spectral lines.
% Black symbols in panel (b) show the same propagated operator contracted with a valence-bond projector-QMC ground state (PP-QMC).
Panels (c) and (d) compare the symmetric ($k_z=0$) and
```

Replace with:

```latex
Violet symbols show the PP-NQS line with bootstrap uncertainties, obtained using rank-2 PSD-Prony on $t\le0.30$ except for the $10\times10$ square lattice ($t\le0.35$, 106\,000 samples), the bilayer, plotted from the record to $t\le0.35$ with production values at $t\le0.30$ in \cref{tab:app-bilayer}, and the TFIM, for which the dominant line is extracted on
$t\le0.5$. The green background shows $S(\mathbf k,\omega)$ reconstructed from the fitted poles on a logarithmic scale and normalized separately in each panel. In the Heisenberg panels, open markers at $\Gamma$ indicate the symmetry-imposed endpoint of the dispersion and are not extracted as spectral lines. The square lattice on 4$\times$4 to 10$\times$10 clusters is compared in \cref{fig:square-sizes}. Panels (c) and (d) compare the symmetric ($k_z=0$) and
```

## [PENDING] Results › Validation on 16-site clusters  (merged file line 680)

Find (old text):

```latex
cluster. In the dimer phase, $J'/J=0.63$, the propagated operator is contracted directly with the exact dimer-product ground state (black diamonds), without an NQS or Monte Carlo sampling. At $J'/J=0.72$ and $0.80$, the dominant pole at M carries $60$--$72\,\%$ of the fitted weight and lies within $|\omega|\lesssim0.2\,J$;weight and lies within $|\omega|\lesssim0.2\,J$; because it cannot be distinguished from zero at the available window, it is displayed at $\omega=0$ as an open marker. Panels (d) and (e) show the $J_1$--$J_2$ model. Panel (d) compares the $8\times8$, $J_2/J_1=0.2$ result with the $22\times22$ VMC dispersions at $J_2/J_1=0$ and $0.3$ \cite{FerrariBecca2018}. Panel (e) compares the $6\times6$,
```

Replace with:

```latex
cluster. In the dimer phase, $J'/J=0.63$, the propagated operator is contracted directly with the exact dimer-product ground state (black diamonds), without an NQS or Monte Carlo sampling. At $J'/J=0.72$ and $0.80$, the dominant pole at M carries $60$--$72\,\%$ of the fitted weight and lies within $|\omega|\lesssim0.2\,J$; because it cannot be distinguished from zero at the available window, it is displayed at $\omega=0$ as an open marker. Panels (d) and (e) show the $J_1$--$J_2$ model. Panel (d) compares the $8\times8$, $J_2/J_1=0.2$ result with the $22\times22$ VMC dispersions at $J_2/J_1=0$ and $0.3$ \cite{FerrariBecca2018}. Panel (e) compares the $6\times6$,
```

## [PENDING] Results › Validation on 16-site clusters  (merged file line 689)

Find (old text):

```latex
\caption{Accuracy of the extracted lowest line against references on the same cluster, using rank 2 and $t\le0.30$. (a) PP-NQS line versus the corresponding reference line. The references are exact dynamics of the exact ground state on $4\times4$ clusters (violet), PP-QMC contracted with the same propagated operator on the $8\times8$ square lattice (green), and exact Lanczos spectra on the $6\times6$ $J_1$--$J_2$ cluster \cite{FerrariBecca2018} (magenta). The $4\times4$ signals are averaged over the star of $\mathbf k$ and use 16\,000 samples per time for the square lattice and 8000 for the $J_1$--$J_2$ model at $J_2=0.5$. The diagonal denotes exact agreement and the shaded region marks deviations smaller than $0.1\,J$. Error bars are bootstrap uncertainties of PP-NQS; for the $8\times8$ comparison, the PP-QMC uncertainty is included. A bootstrap estimate is not available for the $4\times4$, $J_2=0.2$ data. (b) Absolute deviation from the reference line as a function of the static structure factor $S(\mathbf k)$ at the same momentum.}
```

Replace with:

```latex
\caption{Accuracy of the extracted lowest line against references on the same cluster, using rank 2 and $t\le0.30$. (a) PP-NQS line versus the corresponding reference line. The references are exact dynamics of the exact ground state on $4\times4$ clusters (violet) and exact Lanczos spectra on the $6\times6$ $J_1$--$J_2$ cluster \cite{FerrariBecca2018} (magenta). The $4\times4$ signals are averaged over the star of $\mathbf k$ and use 16\,000 samples per time for the square lattice and 8000 for the $J_1$--$J_2$ model at $J_2=0.5$. The diagonal denotes exact agreement and the shaded region marks deviations smaller than $0.1\,J$. Error bars are bootstrap uncertainties of PP-NQS. A bootstrap estimate is not available for the $4\times4$, $J_2=0.2$ data. (b) Absolute deviation from the reference line as a function of the static structure factor $S(\mathbf k)$ at the same momentum.}
```

## [PENDING] Results › Validation on 16-site clusters  (merged file line 696)

Find (old text):

```latex
\caption{Size dependence. (a) Square lattice: $S(\pi,\pi)/N$ against $1/L$, QMC \cite{Sandvik1997} (diamonds), PP-QMC on 8$\times$8 (green
square) and PP-NQS on 8$\times$8 and 10$\times$10 (circles). (b) Shastry--Sutherland model: $S(M)/N$ against $1/L$ at $J'/J=0.72$ and 0.80;
```

Replace with:

```latex
\caption{Size dependence. (a) Square lattice: $S(\pi,\pi)/N$ against $1/L$, QMC \cite{Sandvik1997} (diamonds) and PP-NQS on 8$\times$8 and 10$\times$10 (circles). (b) Shastry--Sutherland model: $S(M)/N$ against $1/L$ at $J'/J=0.72$ and 0.80;
```

## [PENDING] Results › Validation on 16-site clusters  (merged file line 698)

Find (old text):

```latex
Ref.~\cite{MendesSantos2023} (diamonds); dashed: $A\,L^{1-\eta}$ with the 3D Ising $\eta$~\cite{Kos2016}, $A$ fixed at $L=8$ and 12. (d) Square bilayer,
$J_\perp=J$: staggered structure factor $S(\pi,\pi,\pi)/N$ ($z$ component) against $1/L$, our SSE QMC (diamonds) and PP-NQS on
$L=6$, 8, 10 (circles; bootstrap errors over tasks).}
```

Replace with:

```latex
Ref.~\cite{MendesSantos2023} (diamonds); dashed: $A\,L^{1-\eta}$ with the 3D Ising $\eta$~\cite{Kos2016}, $A$ fixed at $L=8$ and 12.}
```

## [PENDING] Results › Square-lattice Heisenberg model  (merged file line 723)

Find (old text):

```latex
On the square lattice, contracting the same propagated operator with an independently sampled valence-bond QMC ground state isolates the effect of the NQS approximation.
The PP-NQS and PP-QMC lines agree within their statistical uncertainties along the magnetic-zone boundary.
In particular, they give $2.41(2)$ and $2.40(4)\,J$ at X, and $2.58(1)$ and $2.60(2)\,J$ at $(\pi/2,\pi/2)$, respectively.
The largest differences are at the two smallest nonzero momenta, where $S(\mathbf k)<0.3$ and the PP-NQS lines are $0.17$--$0.19\,J$ below PP-QMC; at M (0.163(3) against 0.178(1)\,$J$) and $(\pi,3\pi/4)$ (1.378(4) against 1.32(1)\,$J$) the differences are small but exceed the statistical errors.
The NQS also overestimates $S(\pi,\pi)$ by $2.2\,\%$.
```

Replace with:

```latex
On the $8\times8$ square lattice, the PP-NQS lines along the magnetic zone boundary are $2.41(2)\,J$ at X and $2.58(1)\,J$ at $(\pi/2,\pi/2)$ at $t\le0.30$, 0.13--0.16\,$J$ above the QMC magnon energies for $L=8$ \cite{SandvikSingh2001}; this common offset is set by the short window (\cref{app:sys-square}).
The equal-time correlations agree with QMC \cite{Sandvik1997} to within $2.2\,\%$ ($S(\pi,\pi)$), and the weakest lines, at the two smallest nonzero momenta where $S(\mathbf k)<0.3$, are sampling-limited.
```

## [PENDING] Results › Shastry--Sutherland model  (merged file line 755)

Find (old text):

```latex
The retained operator norm is $99.98\,\%$ at $t=0.30$, and and the dominant line is nearly dispersionless at $0.61$--$0.63\,J$.
It lies above the lowest triplet of the exact 16-site spectrum ($0.436\,J$), which carries little weight and is not separated at $t\le0.30$, but the flatness of the curve is main feature here (not the gap).
```

Replace with:

```latex
The retained operator norm is $99.98\,\%$ at $t=0.30$, and the dominant line is nearly dispersionless at $0.61$--$0.63\,J$.
It lies above the lowest triplet of the exact 16-site spectrum ($0.436\,J$), which carries little weight and is not separated at $t\le0.30$, but the flatness of the curve is the main feature here (not the gap).
```

## [PENDING] Results › Finite-size trends.  (merged file line 795)

Find (old text):

```latex
On the square lattice, $S(\pi,\pi)/N=0.0528$ at $L=10$, compared with 0.0531 from QMC \cite{Sandvik1997}.
At $L=8$, the PP-NQS value is $2.2\,\%$ above QMC, whereas PP-QMC contracted with the same propagated operator agrees with the QMC reference.
```

Replace with:

```latex
On the square lattice, $S(\pi,\pi)/N=0.0538(3)$ at $L=10$, compared with 0.0531 from QMC \cite{Sandvik1997}, and $2.2\,\%$ above QMC at $L=8$.
```

## [PENDING] Results › Finite-size trends.  (merged file line 799)

Find (old text):

```latex
The bilayer staggered structure factor follows the decrease found by SSE QMC: PP-NQS agrees within $0.4\,\%$ at $L=6$ and is $2.5$--$2.7\,\%$ higher at $L=8$ and 10, comparable to the offset observed for the $8\times8$ square lattice.
```

Delete it.

## [PENDING] Discussion › Error budget.  (merged file line 811)

Find (old text):

```latex
The Trotter step is fixed at $\delta t=0.05$ ($\delta t\,J=0.2$, second order) in all production runs and was not varied on the large clusters. Within these settings the state, the sampling and the extraction dominate, and they compound: on 4$\times$4 at $J_2=0.2$ the median line error at $t\le0.30$ is 0.012\,$J$ for the exact state and 0.037\,$J$ for the trained one.
Contracting the same 8$\times$8 operator with a QMC state isolates the state error: the zone-boundary lines agree within their errors, and only the weak long-wavelength lines, where $S(\mathbf k)<0.4$, differ.
```

Replace with:

```latex
The Trotter step is fixed at $\delta t=0.05$ ($\delta t\,J=0.2$, second order) in all production runs; on 4$\times$4, where it can be evaluated without truncation, it shifts the lines by a median of 0.004\,$J$ and at most 0.02\,$J$ (\cref{sec:compare}). Within these settings the state, the sampling and the extraction dominate, and they compound: on 4$\times$4 at $J_2=0.2$ the median line error at $t\le0.30$ is 0.012\,$J$ for the exact state and 0.037\,$J$ for the trained one.
On 8$\times$8 the equal-time correlations agree with QMC to 2\,\%, and the zone-boundary lines lie 0.13--0.16\,$J$ above the QMC magnon energies, the offset expected from the short window (\cref{app:sys-square}).
```

## [PENDING] Discussion › Ground-state acceptance.  (merged file line 820)

Find (old text):

```latex
At $J_2=0.2$ all states, exact and trained, obey the Marshall sign (\cref{fig:app-marshall}). A state is therefore accepted on its energy, variance, total spin and symmetry sector together; spectral weight at $\omega<0$ flags a failed state for free, and where an exact or QMC state exists its correlators are compared directly.
```

Replace with:

```latex
At $J_2=0.2$ all states, exact and trained, obey the Marshall sign (\cref{fig:app-marshall}). A state is therefore accepted on its energy, variance, total spin and symmetry sector together; spectral weight at $\omega<0$ flags a failed state for free, and where an exact state or published QMC data exist, its correlators are compared directly.
```

## [PENDING] Discussion › Choice of contraction state.  (merged file line 844)

Find (old text):

```latex
The stored $W(t)$ does not depend on the state, so the same operator can be contracted with an NQS, a QMC state or an MPS, and the comparison among them isolates the ground-state error.
```

Replace with:

```latex
The stored $W(t)$ does not depend on the state, so the same operator can be contracted with an NQS, an MPS or an exact state such as the dimer product, and the comparison among them isolates the ground-state error.
```

## [PENDING] Discussion › Choice of contraction state.  (merged file line 848)

Find (old text):

```latex
This factor dwarfs the few-fold gain from independent MPS samples. Evolving the state instead of the operator, by the time-dependent variational principle, gives a reasonable 8$\times$8 band, but its lines lie 0.13--0.15\,$J$ (median) from PP-QMC against 0.04\,$J$ for PP-NQS, depend on the regulariser, carry no internal error estimate, and at
the PP-NQS sample count would cost an estimated 17--34 times more (\cref{app:tdvp}).
```

Replace with:

```latex
This factor dwarfs the few-fold gain from independent MPS samples.
Evolving the state instead of the operator, by the time-dependent variational principle, from the same 8$\times$8 ground state needs a ten times smaller time step.
A single 4096-sample trajectory deviates from the published QMC correlations by up to 18\,\% already at $t=0$.
The resulting lines change by up to 0.5\,$J$ with the fit window and depend on the regulariser.
At equal numbers of samples, TDVP costs 6--13 times more than PP-NQS to $t=0.30$ (\cref{app:tdvp}).
```

## [PENDING] Discussion › Scope and outlook.  (merged file line 862)

Insert after the line

> pair-product networks, samplers that move between basins, a convergence test in $\delta t$, and split propagation to longer windows, which together would extend the method from quasiparticle lines tow

```latex
Because the stored $W(t)$ does not depend on the state, it can also be contracted with any other ground state that gives access to Pauli expectation values, for example projector quantum Monte Carlo on sign-free lattices or tensor networks, which would separate the error of the variational state from that of the propagation on large clusters.
```

## [YOURS] Neural-network ground state: construction › Restricted Boltzmann machine  (merged file line 922)

Find (old text):

```latex
On bipartite lattices, it is the Marshall sign $(-1)^{N_\uparrow(A)}$~\cite{Marshall1955}, where $N_\uparrow(A)$ is the number of up spins on sublattice A, and otherwise $s_0=1$.
```

Replace with:

```latex
For the square lattice, the bilayer, the $J_1$--$J_2$ model at $J_2/J_1=0.2$ and the Shastry--Sutherland model at $J'/J=0.72$ and $0.80$, it is the Marshall sign $(-1)^{N_\uparrow(A)}$~\cite{Marshall1955} of the underlying square lattice, where $N_\uparrow(A)$ is the number of up spins on sublattice A; otherwise $s_0=1$.
```

## [YOURS] Neural-network ground state: construction › Restricted Boltzmann machine  (merged file line 924)

Find (old text):

```latex
For the $J_1$--$J_2$ model at $J_2/J_1=0.2$, it is retained as a prior, and the complex RBM learns the remaining phase corrections (\cref{sec:th-gs}).
For the $J_1$--$J_2$ model at $J_2/J_1=0.5$ and for the Shastry--Sutherland lattice, it is not exact, and the phase has to be learned by the complex RBM.
```

Replace with:

```latex
For the two frustrated models it is retained only as a prior, and the complex RBM learns the remaining phase corrections (\cref{sec:th-gs}).
For the $J_1$--$J_2$ model at $J_2/J_1=0.5$, $s_0=1$, and the sign structure is learned entirely by the complex RBM and the pair-product factor (\cref{sec:pp-factor}).
```

## [PENDING] Neural-network ground state: construction › Translation symmetry by weight sharing  (merged file line 973)

Find (old text):

```latex
The visible term is unchanged because $a_q$ depends only on the basis index of $q$.
```

Replace with:

```latex
The visible term is unchanged because $a_q$ depends only on the basis index of $q$, and $s_0$ is unchanged by assumption.
```

## [PENDING] Neural-network ground state: construction › Translation symmetry by weight sharing  (merged file line 975)

Insert after the line

> \end{proof}

```latex
The Marshall sign satisfies the assumption in the sector $S^z_{\rm tot}=0$: a translation that exchanges the two sublattices maps $N_\uparrow(A)$ to $N_\uparrow(B)=N/2-N_\uparrow(A)$ and therefore multiplies $s_0$ by $(-1)^{N/2}$, which is $+1$ because $N$ is a multiple of 4 on every cluster with a Marshall prior used here.
```

## [PENDING] Neural-network ground state: construction › Point-group projection  (merged file line 1000)

Find (old text):

```latex
By \cref{prop:transl} such a translation acts trivially on $\pr$, so each glide can be represented by its coset representative and the argument is unchanged.
```

Replace with:

```latex
Translations form a normal subgroup, so moving such a translation past a group element leaves a translation, which acts trivially on $\pr$ by \cref{prop:transl}; each glide can therefore be represented by its coset representative and the argument is unchanged.
```

## [YOURS] Neural-network ground state: construction › Spin-parity projection  (merged file line 1025)

Find (old text):

```latex
For an RBM without biases, $\pr(-\sigma)=\pr(\sigma)$ and the projection is redundant, whereas it becomes relevant in combination with the pair-product factor.
```

Replace with:

```latex
For an RBM without biases, $\pr(-\sigma)=\pr(\sigma)$ (with the Marshall prior because $N_A=N/2$ is even) and the projection is redundant, whereas it becomes relevant in combination with the pair-product factor.
```

## [PENDING] Variational Monte Carlo: training and acceptance › Acceptance of a state  (merged file line 1298)

Insert after the line

> A state is retained for the dynamics only if these quantities satisfy the prescribed tolerances.

```latex
We also quote the V-score $V=N\operatorname{var}(E)/E^2$~\cite{Wu2024VarBench}, a form of the variance that is independent of the energy unit and of the system size; the Hamiltonians are traceless, so no energy offset is needed.
```

## [PENDING] Pauli propagation: derivations and truncation › Second-order Trotter steps  (merged file line 1361)

Insert after the line

> We use $\delta t=0.05$ ($\delta t\,J=0.2$).

```latex
On 4$\times$4, where the Trotter product can be evaluated without truncation, this step changes the correlators by a root mean square of 0.002--0.003 over the sites relative to $\delta t=0.005$, and the lowest lines by a median of 0.004\,$J$ (at most 0.02\,$J$) relative to the exact evolution (\cref{sec:compare}).
A smaller step is not more accurate at a fixed coefficient cutoff.
Each rotation then produces smaller new coefficients, more of them fall below $\varepsilon$, and on 4$\times$4 at $\varepsilon=10^{-6}$ and $w=8$ the error of the truncated propagation at $t=0.30$ grows from 0.014 at $\delta t=0.05$ to 0.033 at $\delta t=0.005$.
The cutoff must therefore be reduced together with the step.
```

## [PENDING] Pauli propagation: derivations and truncation › Growth, locality and storage  (merged file line 1399)

Find (old text):

```latex
It is then read by any number of contraction tasks and by every ground state, whether NQS, VB-QMC or dimer product.
```

Replace with:

```latex
It is then read by any number of contraction tasks and by every ground state, whether NQS, MPS or dimer product.
```

## [PENDING] Contraction: estimator, variance and kernels  (merged file line 1412)

Find (old text):

```latex
This appendix gives the Monte Carlo estimator of \cref{eq:C}, proves its variance bound, and describes the kernels that evaluate it for the plain, projected and pair-product states and for the valence-bond QMC state.
```

Replace with:

```latex
This appendix gives the Monte Carlo estimator of \cref{eq:C}, proves its variance bound, and describes the kernels that evaluate it for the plain, projected and pair-product states.
```

## [PENDING] Contraction: estimator, variance and kernels › Wavefunction support  (merged file line 1453)

Find (old text):

```latex
In the $z$ channel, $W$ conserves $S^z_{\rm tot}$, so $WZ_j\psi$ remains in the $S^z_{\rm tot}=0$ sector in which $\psi$ is supported, and the bound is an equality.
```

Replace with:

```latex
In the $z$ channel, $W$ conserves $S^z_{\rm tot}$, so $WZ_j\psi$ remains in the $S^z_{\rm tot}=0$ sector in which $\psi$ is supported, and the bound is an equality wherever $\psi$ has no zeros in that sector.
```

## [PENDING] Comparison with time-dependent VMC and with matrix product states › TDVP-NQS against PP-NQS on 4$\times$4  (merged file line 1792)

Find (old text):

```latex
We test this on 4$\times$4 clusters, where the exact dynamics is available.
TDVP-NQS starts from a point-group-projected complex RBM ground state with $\alpha=4$, and PP-NQS contracts $W(t)$ with the $C_{4v}$-projected complex RBM with $\alpha=8$.
For TDVP-NQS, the locally excited state $Z_c\ket{\psi_0}$ is written exactly into the network through a visible bias $i\pi/2$ at the source.
A non-symmetric RBM is added to represent the evolving state, which breaks translation symmetry, and all parameters follow the TDVP equations~\cite{SchmittHeyl2020,MendesSantos2023}.
These are integrated with a fourth-order Runge--Kutta scheme at $\delta t=0.005$ and a regularized quantum geometric tensor, as implemented in NetKet~\cite{NetKet3}.
The correlator $C^{zz}_j(t)=e^{iE_0t}\bra{Z_j\psi_0}e^{-iHt}\ket{Z_c\psi_0}$ is evaluated at the output times of PP-NQS.
We compare two TDVP runs, one with exact sums over all configurations, which has no sampling noise, and one with 2000 samples.
PP-NQS also uses 2000 samples, with $w=8$ at $J_2/J_1=0$ and $w=10$ at $J_2/J_1=0.5$.
Contracting the same $W(t)$ with the exact ground state isolates its truncation error.
```

Replace with:

```latex
We test this on 4$\times$4 clusters at $J_2/J_1=0$ and 0.5, where the exact dynamics is available, with the two methods on equal footing.
Both start from the same ground state, a $C_{4v}$-projected complex RBM with $\alpha=4$ trained once with NetKet and stored (fidelity with the exact ground state 0.99999 and 0.9966).
Both use the same time step, $\delta t=0.005$, and the same number of samples, four independent runs of 2000 samples per time, and the errors are obtained by resampling the four runs.
Both are also evaluated with exact sums over all configurations, which removes the sampling error.
The reference is the exact evolution $e^{-iHt}$ of the exact ground state.
```

## [PENDING] Comparison with time-dependent VMC and with matrix product states › TDVP-NQS against PP-NQS on 4$\times$4  (merged file line 1798)

Find (old text):

```latex
We compare the rms error of $C^{zz}_j(t)$ over the sites.
With exact sums, the TDVP error reaches about 0.03 at $t=0.3$ for both couplings, growing steadily at $J_2/J_1=0.5$ and with oscillations at $J_2/J_1=0$.
This error is systematic, so additional samples do not remove it.
Over the same window, the fidelity of the TDVP state with the exact evolved state decreases by 2\,\% at $J_2/J_1=0$ and by 14\,\% at $J_2/J_1=0.5$, so the frustrated case is considerably harder for the network to follow.
The truncation error of $W(t)$ remains below 0.014 for $w=8$ and 0.003 for $w=10$.
With 2000 samples, the PP-NQS error lies at its own $1\sigma$ sampling noise of about 0.02, which decreases as $1/\sqrt{N_s}$.
At $J_2/J_1=0$ and this sample size, it is comparable to the TDVP error.
The two methods therefore differ mainly in the nature of their errors.
PP-NQS has a statistical error that decreases with more samples and a truncation error that is measured separately, whereas the TDVP error is systematic and grows with time in this test.
```

Replace with:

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

## [PENDING] Comparison with time-dependent VMC and with matrix product states › Contraction with sampled MPS configurations  (merged file line 1886)

Find (old text):

```latex
In the second route, configurations are sampled from the MPS~\cite{FerrisVidal2012}, and the estimator of \cref{eq:K} is evaluated with MPS amplitude ratios.
This avoids the matrix-product operator but not the ratios.
The ratio $\psi(\sigma\oplus F)/\psi(\sigma)$ requires contracting the chain again between the first and the last flipped site along the MPS path, at a cost of $O(D^2)$ per site of that stretch.
Sites that are neighbours on an $L\times L$ lattice can be up to $2L$ apart along the path, and the flip sets of $W(t)$ fill a two-dimensional light cone.
The stretch therefore grows with the width of the cluster whenever $F$ spans more than one row.
We compare this route with the RBM on 4$\times$4, using the same $W(t)$.
Even there, where an MPS with $D=256$ is exact, each sample costs 3.5--6 times as much as with the RBM ($\alpha=8$), because every flip group requires the chain to be contracted again.
This ratio grows as $D^2/\alpha$ with the bond dimension that a larger torus requires.
```

Replace with:

```latex
\label{sec:mps-sampled}
In the second route, configurations are drawn from the MPS and the estimator of \cref{eq:K} is evaluated with MPS amplitude ratios.
This avoids the matrix-product operator, but each sample costs far more than with an NQS.
The difference lies in the cost of one amplitude ratio, which we derive step by step.

\emph{Amplitudes and environments.} With the $N$ sites ordered along a one-dimensional path (row by row, every other row reversed), the MPS amplitude is a product of $N$ matrices,
\begin{equation}
\psi(\sigma)=A^{[1]\sigma_1}A^{[2]\sigma_2}\cdots A^{[N]\sigma_N},\qquad A^{[k]\sigma_k}\in\mathbb C^{D_{k-1}\times D_k},\quad D_k\le D .
\label{eq:mps}
\end{equation}
For a fixed configuration, the left environments $L_k=L_{k-1}A^{[k]\sigma_k}$ ($L_0=1$) and the right environments $R_k=A^{[k]\sigma_k}R_{k+1}$ ($R_{N+1}=1$) are vectors of length at most $D$.
Building all of them costs $O(ND^2)$, and $\psi(\sigma)=L_kR_{k+1}$ for every $k$.

\emph{Sampling.} In right-canonical form, $\sum_sA^{[k]s}A^{[k]s\,\dagger}=\mathbb 1$, the sum of $|\psi(\sigma)|^2$ over the spins to the right of site $k$ reduces to $\|L_k\|^2$.
Drawing $\sigma_k$ site by site from $p(\sigma_k\,|\,\sigma_1\ldots\sigma_{k-1})=\|L_{k-1}A^{[k]\sigma_k}\|^2/\|L_{k-1}\|^2$ therefore gives exact and independent samples of $|\psi|^2$~\cite{FerrisVidal2012}, at a cost of $O(ND^2)$ per sample.
Sampling is a small part of the cost for both routes; the cost lies in the contraction, which needs one amplitude ratio per flip group of $W(t)$ and per sample.

\emph{One amplitude ratio.} For a flip set $F$ whose first and last sites along the path are $a$ and $b$,
\begin{equation}
\frac{\psi(\sigma\oplus F)}{\psi(\sigma)}=\frac{1}{\psi(\sigma)}\,L_{a-1}\Big[\prod_{k=a}^{b}A^{[k](\sigma\oplus F)_k}\Big]R_{b+1},
\label{eq:mps-ratio}
\end{equation}
a vector passed through $b-a+1$ matrices, $(b-a+1)D^2$ operations.
In the $x$ channel the flip at each target site $j$ is added by building the flipped left and right vectors once per group and joining them at $j$, $O\big((N+n_j)D^2\big)$ per group for $n_j$ target sites.
For the RBM the same ratio follows from the $M=\alpha N$ hidden-unit angles, which change by $-2\sum_{q\in F}W_{hq}\sigma_q$, and from the product of $\cosh\theta_h(\sigma\oplus F)/\cosh\theta_h(\sigma)$: $O(M|F|)$ operations, times $|G|$ for the point-group projection.

\emph{Length of the stretch.} The flip sets of $W(t)$ are compact in two dimensions, but two lattice neighbours in adjacent rows are up to $2L$ sites apart along the path.
A flip set that covers two or three rows therefore gives $b-a+1\sim2L$--$3L$, tens of sites on 8$\times$8.

\emph{Cost ratio.} Both routes evaluate the same flip groups, whose number is fixed by $W(t)$, so the ratio of the costs per sample is the ratio of the costs per group,
\begin{equation}
\frac{\text{cost}_{\rm MPS}}{\text{cost}_{\rm NQS}}\simeq\frac{(b-a+1)\,D^2}{|G|\,M\,|F|}\sim\frac{D^2}{|G|\,\alpha\,w}.
\label{eq:mps-cost}
\end{equation}
On 8$\times$8, with $D=2000$, $|G|=8$, $\alpha=8$ and $w=8$, this estimate is about $8\times10^3$, about $10^8$ operations per ratio against $10^4$.
The measured ratio, 1.9--2.7$\times10^4$ per sample at $t=0.05$--0.30, is larger because the $x$ channel joins the chain at every target site and the stretch exceeds the flip set.
Perfect sampling makes the MPS samples independent, which saves the factor $2\tau_{\rm int}\lesssim5$ of the Markov chain used for the NQS, small next to \cref{eq:mps-cost}.

\emph{Growth with system size.} At fixed accuracy the bond dimension grows exponentially with the length $2L$ of a cut through the torus~\cite{StoudenmireWhite2012}, and the cost of a ratio grows as $D^2$, whereas the RBM cost grows only through $M=\alpha N$.
On 4$\times$4, where $D=256$ is exact, one MPS sample already costs 1.2--3.3 times one NQS sample.
On 8$\times$8 the bond dimension for 0.45\,\% of the QMC energy is $D=2000$, and one MPS sample carried through all steps to $t=0.30$ costs 685 core-hours, against 99 core-seconds for the NQS.
```

## [PENDING] Error budget and validation  (merged file line 1947)

Find (old text):

```latex
ansatz & finite $\alpha$, symmetry and sign restrictions & $\operatorname{var}(E)/N$, $\langle S^2\rangle$, energy relative to a named reference; PP-QMC on sign-free models \\
```

Replace with:

```latex
ansatz & finite $\alpha$, symmetry and sign restrictions & $\operatorname{var}(E)/N$, $\langle S^2\rangle$, energy relative to a named reference; exact dynamics on 4$\times$4 \\
```

## [PENDING] Cost analysis and limitations › Separation of time and state  (merged file line 1983)

Find (old text):

```latex
Second, a single $W(t)$ serves every ground state, since the NQS, the VB-QMC state and the dimer product are contracted with the same stored operator.
```

Replace with:

```latex
Second, a single $W(t)$ serves every ground state, since the NQS, the MPS and the dimer product are contracted with the same stored operator.
```

## [PENDING] Cost analysis and limitations › Relation to earlier uses of Pauli propagation  (merged file line 2044)

Find (old text):

```latex
Here this is realized with a sampled NQS and with valence-bond QMC, through the local estimator of \cref{eq:K}.
```

Replace with:

```latex
Here this is realized with a sampled NQS, through the local estimator of \cref{eq:K}.
```

## [PENDING] Cost analysis and limitations › Relation to earlier uses of Pauli propagation  (merged file line 2053)

Find (old text):

```latex
\item One operator is contracted with three states, namely the NQS for any lattice and sign structure, VB-QMC for sign-free models and the dimer product as an exact reference, which gives an error budget in which the state error and the propagation error are separated.
```

Replace with:

```latex
\item One operator is contracted with different states, namely the NQS for any lattice and sign structure, a sampled MPS for comparison and the dimer product as an exact reference, which gives an error budget in which the state error and the propagation error are separated.
```

## [PENDING] Extraction diagnostics › Time window and the operator norm  (merged file line 2166)

Find (old text):

```latex
rank 3 (open, dotted) and the symmetric matrix pencil (open, dashed). (c) Change of the rank-2 line between successive windows,
$\omega(t_{\max})-\omega(t_{\max}-0.05)$, for every resolved momentum of the same cluster (12); box: quartiles, whiskers: 5--95\,\%,
points: momenta.}
```

Replace with:

```latex
rank 3 (open, dotted) and the symmetric matrix pencil (open, dashed). (c) The window alone: exact time evolution of the exact
4$\times$4 ground state at $J_2=0$, 0.2 and 0.5 (no truncation, no sampling); change of the rank-2 line between successive windows,
$\omega(t_{\max})-\omega(t_{\max}-0.05)$, for every momentum of the irreducible wedge (15); box: quartiles, whiskers: full range,
markers: momenta.}
```

## [PENDING] Extraction diagnostics › Time window and the operator norm  (merged file line 2188)

Insert after the line

> The largest spreads are the 8$\times$8 Shastry--Sutherland model at $J'/J=0.80$ and $J_1$--$J_2$ at $J_2=0.2$, where several momenta carry two lines.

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

## [PENDING] System-by-system results › Square Heisenberg model › Equal-time correlations.  (merged file line 2378)

Find (old text):

```latex
\paragraph{Same operator, QMC ground state.} Contracting the same stored $W(t)$ with a valence-bond projector QMC ground state
separates the state error from everything else (\cref{fig:ppqmc}).
PP-QMC reproduces the QMC structure factor, $S(\pi,\pi)=3.795$ vs
3.7939(2) \cite{Sandvik1997}; the NQS gives 3.876(17), 2.2\,\% high. At $t\le0.30$ the zone-boundary lines agree: X 2.41(2) (NQS) vs 2.40(4)\,$J$ (QMC), $(\pi/2,\pi/2)$ 2.58(1) vs 2.60(2)\,$J$, $(\pi,3\pi/4)$ 1.38 vs 1.32\,$J$.
The NQS lines are 0.17--0.19\,$J$ low only at the smallest momenta, $(\pi/4,\pi/4)$ and $(0,\pi/4)$, where $S(\mathbf k)<0.3$: the long-wavelength part of the NQS is its least accurate part.
```

Replace with:

```latex
\paragraph{Equal-time correlations.} The 8$\times$8 state gives $S(\pi,\pi)=3.876(17)$ against 3.7939(2) from QMC \cite{Sandvik1997},
2.2\,\% high; the nearest-neighbour and longest-distance correlations are compared with the same QMC data in \cref{fig:app-tdvp8}a.
The 8$\times$8 band from 190\,000 samples is shown in \cref{fig:square-sizes}c, and its lines are listed in \cref{tab:app-square}.
The momenta closest to $\Gamma$, where $S(\mathbf k)<0.3$, carry the least weight on the path and are sampling-limited.
```

## [PENDING] System-by-system results › Square Heisenberg model › Offset from the QMC magnon energy.  (merged file line 2383)

Find (old text):

```latex
\begin{figure}[t]
\centering
\includegraphics[width=0.47\linewidth]{Heisenberg/fig_square_8x8.pdf}
\caption{Square Heisenberg model, 8$\times$8. (a) Lowest line along $\Gamma$--X--M--$\Gamma$ from one Pauli-propagated $W(t)$
($10^{-6}$+w8) contracted with the NQS (PP-NQS, circles) and with a valence-bond projector QMC ground state (PP-QMC, squares); rank-2 PSD-Prony on $t\le0.30$, bootstrap errors over tasks; $\Gamma$ is not measured ($C(\Gamma,t)=0$ for a singlet) and the band is drawn to $\omega=0$ there. Dashed and dotted lines: series expansion for the infinite lattice, $\omega(\pi/2,\pi/2)$ and  $\omega(\pi,0)$\cite{ZhengOitmaaHamer2005}. (b) Static structure factor $S(\mathbf k)=C(\mathbf k,0)$.}
\label{fig:ppqmc}
\end{figure}
```

Replace with:

```latex
\paragraph{Offset from the QMC magnon energy.} For $L=8$, QMC places the zone-boundary magnon at 2.273\,$J$ at $(\pi,0)$ and
2.440\,$J$ at $(\pi/2,\pi/2)$, carrying 74\,\% and 88\,\% of the spectral weight; the rest is a continuum above the magnon
\cite{SandvikSingh2001}. At $t\le0.30$ our lines lie 0.13--0.16\,$J$ above both values
(\cref{tab:app-square,app:tdvp}), while the equal-time correlations of the same state agree with QMC to 2\,\%. At $t_{\max}=0.30$ a line near 2.4\,$J$ completes about one ninth of a period ($\omega t_{\max}\approx0.7$),
and the rank-2 model cannot separate the magnon from a continuum a few tenths of $J$ above it; its lowest pole lies between the two.
In the short-window limit the fit is fixed by the lowest moments of the spectral weight, and two poles matched to the moments of a
non-negative weight (a two-point Gauss quadrature) place the lower pole above the lowest frequency that carries weight. The lowest
line is therefore an upper bound to the magnon energy, approached from above as the window grows, as on 4$\times$4
(\cref{app:window}); on 8$\times$8 it moves by at most 0.03\,$J$ between $t\le0.30$ and $t\le0.40$, so the accessible windows do not
remove it. Because the offset is nearly the same at both momenta, the ratio $\omega(\pi,0)/\omega(\pi/2,\pi/2)=0.934$ agrees with the
QMC ratio at the same size, $2.273/2.440=0.932$; the infinite-lattice values, 0.914 \cite{ZhengOitmaaHamer2005} and 0.90
\cite{SandvikSingh2001}, are lower because the dip at $(\pi,0)$ deepens with $L$ (QMC: 0.905 at $L=16$). QMC also finds the magnon
weight at $(\pi,0)$ falling to 63\,\% at $L=16$, so on larger lattices the continuum lifts the $(\pi,0)$ line further and a longer
window is needed there than at $(\pi/2,\pi/2)$. The QMC value is the reference for the magnon pole itself; the accuracy of PP-NQS at equal window is
tested against exact dynamics on 4$\times$4 (\cref{app:16sites}).
```

## [PENDING] System-by-system results › Square Heisenberg model › Offset from the QMC magnon energy.  (merged file line 2399)

Find (old text):

```latex
\paragraph{Time signals.} \Cref{fig:square-corr} shows the data behind \cref{fig:ppqmc}: at X, $(\pi/2,\pi/2)$ and $(\pi,3\pi/4)$ the
PP-NQS and PP-QMC signals coincide within errors over the whole window $t\le0.30$, and their rank-2 extensions stay together for about
one period.
At M the signal barely decays in the window, the signature of the low tower-of-states line (0.16\,$J$ NQS, 0.18\,$J$ QMC).
```

Replace with:

```latex
\paragraph{Time signals.} \Cref{fig:square-corr} shows the 8$\times$8 data behind \cref{tab:app-square}: at X, $(\pi/2,\pi/2)$ and $(\pi,3\pi/4)$ the
signals are smooth over the whole window $t\le0.30$ and determine the rank-2 lines to 0.01--0.02\,$J$.
At M the signal barely decays in the window, the signature of the low tower-of-states line (0.16\,$J$).
```

## [PENDING] System-by-system results › Square Heisenberg model › Time signals.  (merged file line 2408)

Find (old text):

```latex
Points: PP-NQS (circles) and PP-QMC (squares) from the same stored $W(t)$, bootstrap errors over tasks; shaded: fit window
```

Replace with:

```latex
Points: PP-NQS, bootstrap errors over tasks; shaded: fit window
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2415)

Find (old text):

```latex
contracted with 6000 samples.
Its spectrum (\cref{fig:square-heat}b) has the same shape as 8$\times$8: a tower-of-states line at M, which falls from 0.16\,$J$ (8$\times$8) to 0.078(9)\,$J$, falling with size as expected for the lowest level of the Anderson tower (a strict $1/N$ scaling from 8$\times$8 would give 0.10\,$J$), and a flat zone boundary near 2.4--2.6\,$J$.
The static structure factor follows QMC (\cref{fig:square-fss}a): $S(\pi,\pi)/N=0.0528$ against 0.0531 at $L=10$\cite{Sandvik1997}, while at $L=8$ the NQS is 2.2\,\% high and PP-QMC on the same operator matches QMC.
At 10$\times$10 the zone-boundary lines are sampling-limited: on the verified windows X moves from 2.69(14)\,$J$ at $t\le0.25$ to 2.62(7)\,$J$ at $t\le0.30$, and the X -$(\pi/2,\pi/2)$ dip seen at 8$\times$8 remains within the statistical uncertainty.
QMC references exist far beyond these sizes: the ground-state energy and order parameter up to $L=96$\cite{Sandvik1997,Sandvik2026} and the dynamical structure factor, by stochastic analytic continuation, up to $L=48$ \cite{Shao2017}.
```

Replace with:

```latex
contracted with 106\,000 samples (\cref{fig:square-sizes}d, $t\le0.35$).
Its spectrum has the same shape as 8$\times$8: a tower-of-states line at M, which falls from 0.168(1)\,$J$ (8$\times$8) to 0.109(3)\,$J$ at $t\le0.35$, as expected for the lowest level of the Anderson tower (a strict $1/N$ scaling from 8$\times$8 gives 0.108\,$J$), and a flat zone boundary near 2.4--2.6\,$J$.
The static structure factor follows QMC (\cref{fig:square-fss}a): $S(\pi,\pi)/N=0.0538(3)$ against 0.0531 at $L=10$ \cite{Sandvik1997}, 1.3\,\% high, and $0.0606(3)$ against 0.0593 at $L=8$, 2.2\,\% high. The zone-boundary dip of 8$\times$8 is also resolved at 10$\times$10, where $(\pi/2,\pi/2)$ is not a lattice momentum: at $t\le0.35$ the line rises along the boundary from 2.43(5)\,$J$ at X and 2.43(2)\,$J$ at $(4\pi/5,\pi/5)$ to 2.56(1)\,$J$ at $(3\pi/5,2\pi/5)$, a dip of 0.13(5)\,$J$, against 0.17(1)\,$J$ between X and $(\pi/2,\pi/2)$ on 8$\times$8 at the same window.
QMC references exist far beyond these sizes: the ground-state energy and order parameter up to $L=96$ \cite{Sandvik1997,Sandvik2026} and the dynamical structure factor, by stochastic analytic continuation, up to $L=48$ \cite{Shao2017}.
\Cref{fig:square-sizes} compares the 4$\times$4, 6$\times$6, 8$\times$8 and 10$\times$10 spectra. On 4$\times$4 every line lies within 0.03\,$J$ of the exact Lanczos value. With size, the tower-of-states line at M falls from 0.57\,$J$ (exact 0.58\,$J$) through 0.27 and 0.17 to 0.11\,$J$, and the zone boundary settles near 2.4\,$J$ (X: 2.72, 2.50, 2.42 and 2.42\,$J$).
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2422)

Find (old text):

```latex
\includegraphics[width=\linewidth]{Heisenberg/fig_square_heatmaps.pdf}
\caption{Square Heisenberg model: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony poles
($t\le0.30$, Gaussian broadening $\sigma=0.1\,J$, log scale), with the PP-NQS lowest line (circles, connected along the path; open
circles at $\Gamma$: $\omega=0$, not measured). (a) 8$\times$8, (b) 10$\times$10 (6000 samples). Dashed, dotted: series expansion for the
infinite lattice \cite{ZhengOitmaaHamer2005}.}
\label{fig:square-heat}
```

Replace with:

```latex
\includegraphics[width=\linewidth]{Heisenberg/fig_square_heatmaps_sizes.pdf}
\caption{Square Heisenberg model on four cluster sizes: $S(\mathbf k,\omega)$ along $\Gamma$--X--M--$\Gamma$ from the pooled rank-2 PSD-Prony
poles ($C_{\rm iso}=(2C^{xx}+C^{zz})/3$, Gaussian broadening $\sigma=0.1\,J$, log scale) with the PP-NQS lowest line (circles; bars:
bootstrap over tasks; open circles at $\Gamma$: Goldstone mode, $\omega=0$, not fitted). (a) 4$\times$4, $C_{4v}$-projected complex RBM
($\alpha=8$), 16\,000 samples, $t\le0.30$ (the record ends at $t=0.30$); diamonds: exact Lanczos lines (ours). (b) 6$\times$6, real RBM
($\alpha=8$), 240\,000 samples. (c) 8$\times$8, $C_{4v}$-projected complex RBM ($\alpha=8$), 190\,000 samples. (d) 10$\times$10, $C_{4v}$-projected
complex RBM ($\alpha=8$), 106\,000 samples. (b--d) $t\le0.35$. Cutoff $10^{-6}$ ($2\times10^{-6}$ for 10$\times$10), weight cap 8.}
\label{fig:square-sizes}
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2434)

Find (old text):

```latex
\caption{Square Heisenberg model, size dependence. (a) $S(\pi,\pi)/N$ against $1/L$: QMC for $L=6$--16 \cite{Sandvik1997}, PP-QMC
(8$\times$8) and PP-NQS (8$\times$8, 10$\times$10). (b) Zone-boundary lines against $1/L$ (rank 2, $t\le0.30$); open: 10$\times$10, 6000
samples; at $1/L=0$: series expansion \cite{ZhengOitmaaHamer2005}.}
```

Replace with:

```latex
\caption{Square Heisenberg model, size dependence, PP-NQS on 8$\times$8 (190\,000 samples) and 10$\times$10 (106\,000 samples). (a) $S(\pi,\pi)/N$ against $1/L$: QMC for $L=6$--16 \cite{Sandvik1997} and PP-NQS. (b) Zone-boundary lines against $1/L$, $(\pi,0)$ (circles) and $(\pi/2,\pi/2)$ (triangles; not a momentum of 10$\times$10): PP-NQS (rank 2, $t\le0.35$), QMC magnon energies for $L=8$--32 (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b) and, at $1/L=0$, the series expansion \cite{ZhengOitmaaHamer2005}.}
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2438)

Find (old text):

```latex
zone boundary at 2.3--2.6\,$J$, and a linear rise from $\Gamma$; the momenta next to $\Gamma$, where $S(\mathbf k)$ is smallest, are sampling-limited at 6000 samples (hatched: bootstrap error above 0.3\,$J$).
```

Replace with:

```latex
zone boundary at 2.3--2.6\,$J$, and a linear rise from $\Gamma$. With 106\,000 samples every momentum except $\Gamma$ is fitted with a bootstrap error below 0.3\,$J$; the largest, 0.14--0.30\,$J$, are at the momenta closest to $\Gamma$, $(\pi/5,0)$, $(\pi/5,\pi/5)$ and $(2\pi/5,0)$, where $S(\mathbf k)$ is smallest.
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2442)

Find (old text):

```latex
\caption{Square Heisenberg model, 10$\times$10, full Brillouin zone ($t\le0.30$). All $L^2$ momenta of the site grid fitted independently by rank-2 PSD-Prony; top: lowest line (white: $\omega\to0$; hatched: bootstrap error above 0.3\,$J$), bottom: $S(\mathbf k)=C(\mathbf k,0)$ (log scale); dashed: the path $\Gamma$--X--M--$\Gamma$ of the band figures. Open circle: $\Gamma$, Goldstone mode, not measured.}
```

Replace with:

```latex
\caption{Square Heisenberg model, 10$\times$10, full Brillouin zone (106\,000 samples, $t\le0.35$). All $L^2$ momenta of the site grid fitted independently by rank-2 PSD-Prony; (a) lowest line (white: $\omega\to0$; hatched: bootstrap error above 0.3\,$J$, none here), (b) $S(\mathbf k)=C(\mathbf k,0)$ (log scale); dashed: the path $\Gamma$--X--M--$\Gamma$ of the band figures. Open circle: $\Gamma$, Goldstone mode, not measured.}
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2448)

Find (old text):

```latex
\begin{tabular}{@{}lccccc@{}}
```

Replace with:

```latex
\begin{tabular}{@{}lccc@{}}
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2450)

Find (old text):

```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & PP-QMC, $t\le0.30$ & $S(\mathbf k)$, PP-QMC \\
```

Replace with:

```latex
$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ \\
```

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2452)

Find (old text):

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

Replace with:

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

## [PENDING] System-by-system results › Square Heisenberg model › 10$\times$10 and finite size.  (merged file line 2466)

Find (old text):

```latex
\caption{Square lattice, 8$\times$8: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS on $t\le0.25$ and $t\le0.30$ and PP-QMC on the same $W(t)$ ($t\le0.30$); bootstrap errors in the last digits; $S(\mathbf k)=C(\mathbf k,0)$ of both states.}
```

Replace with:

```latex
\caption{Square lattice, 8$\times$8: lowest line in $J$ along $\Sigma$--X--M--$\Sigma$--$\Gamma$ (equivalent momenta listed once), PP-NQS on $t\le0.25$ and $t\le0.30$; bootstrap errors in the last digits; $S(\mathbf k)=C(\mathbf k,0)$.}
```

## [PENDING] System-by-system results › Square Heisenberg model › What is resolved.  (merged file line 2469)

Find (old text):

```latex
\paragraph{What is resolved.} The zone boundary and M are resolved (\cref{tab:app-square}): the two windows agree within 0.05\,$J$, and
PP-NQS agrees with PP-QMC within 0.06\,$J$. At M (0.163(3) against 0.178(1)\,$J$) and at $(\pi,3\pi/4)$ (1.378(4) against 1.32(1)\,$J$)
this difference exceeds the statistical errors; it is the error of the NQS state, which PP-QMC isolates.
The three momenta closest to $\Gamma$, $(\pi/4,\pi/4)$, $(0,\pi/4)$ and $(0,\pi/2)$, carry the smallest weight on the path ($S(\mathbf k)<0.4$) and are the most demanding: they move by up to 0.2\,$J$ between the windows and lie 0.07--0.19\,$J$ below PP-QMC, the long-wavelength error of the NQS state rather than of the operator.
```

Replace with:

```latex
\paragraph{What is resolved.} The zone boundary and M are resolved (\cref{tab:app-square}): the two windows agree within 0.05\,$J$.
The three momenta closest to $\Gamma$, $(\pi/4,\pi/4)$, $(0,\pi/4)$ and $(0,\pi/2)$, carry the smallest weight on the path ($S(\mathbf k)<0.4$) and are
sampling-limited: they move by up to 0.2\,$J$ between the windows.
```

## [PENDING] System-by-system results › \texorpdfstring{Square bilayer, $J_\perp=J$ › Ground state.  (merged file line 2476)

Find (old text):

```latex
\paragraph{Ground state.} C$_{4v}$-projected complex $\alpha=8$ with the spin penalty, from a cold start: 6$\times$6 $+0.063\,\%$, 8$\times$8
$+0.110\,\%$ vs our SSE QMC, $\langle S^2\rangle=0.033$ and 0.097. The older $\alpha=4$ states had similar energies but
```

Replace with:

```latex
\paragraph{Ground state.} C$_{4v}$-projected complex $\alpha=8$ with the spin penalty, from a cold start: $\langle S^2\rangle=0.033$ (6$\times$6) and 0.097
(8$\times$8), and $\operatorname{var}(E)/N=0.115$, $V=0.012$ on 8$\times$8 (\cref{app:nqs}). The older $\alpha=4$ states had similar energies but
```

## [PENDING] NQS ground states: training and convergence  (merged file line 2789)

Find (old text):

```latex
training (upper right) to the end; large markers: the final states (median of the last 100 iterations). Dotted: $\Delta E/|E|=0.3\,V$, a guide.
```

Replace with:

```latex
training (upper right) to the end; large markers: the final states (median of the last 100 iterations). Dotted: $\Delta E/|E|=0.3\,V$, a guide; dash-dotted: $\Delta E/|E|=10^{-1.8}\,V$, the fit of Ref.~\cite{Wu2024VarBench} over many models and methods; open diamond: the RBM with pair product of Ref.~\cite{NomuraImada2021} on 6$\times$6 at $J_2=0.5$ (VarBench).
```

## [PENDING] NQS ground states: training and convergence  (merged file line 2791)

Find (old text):

```latex
iterations. All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```

Replace with:

```latex
iterations; open diamonds: Ref.~\cite{NomuraImada2021} on the same clusters (VarBench). All models have ${\rm Tr}\,H=0$, so $V$ needs no energy offset.}
```

## [PENDING] NQS ground states: training and convergence  (merged file line 2801)

Find (old text):

```latex
bilayer $8\times8\times2$ & 128 & our SSE QMC & $+0.105\,\%$ & $+0.022\,\%$ & 0.115 & 0.012 & 0.09 \\
```

Replace with:

```latex
bilayer $8\times8\times2$ & 128 & -- & -- & -- & 0.115 & 0.012 & 0.09 \\
```

## [PENDING] NQS ground states: training and convergence  (merged file line 2822)

Find (old text):

```latex
and bilayer to the frustrated $J_1$--$J_2$ states; for the final states $\Delta E/|E|=(0.09$--$0.4)\,V$. $V$ therefore serves as a proxy for the energy error where no
reference exists. \Cref{fig:app-varE}b gives it for all 19 production states. The TFIM states at $g_c$ have $V=4\times10^{-6}$--$10^{-5}$;
```

Replace with:

```latex
and bilayer to the frustrated $J_1$--$J_2$ states; for the final states $\Delta E/|E|=(0.09$--$0.4)\,V$. Across many models and methods Ref.~\cite{Wu2024VarBench} finds $\Delta E/|E|\approx10^{-1.8}\,V$, an order-of-magnitude relation; our $J_1$--$J_2$ states lie above it, as does the 6$\times$6 state of Ref.~\cite{NomuraImada2021} ($0.075\,V$). $V$ therefore serves as a proxy for the energy error where no
reference exists. \Cref{fig:app-varE}b gives it for all 20 production states. The TFIM states at $g_c$ have $V=4\times10^{-6}$--$10^{-5}$;
```

## [PENDING] NQS ground states: training and convergence  (merged file line 2829)

Insert after the line

> larger networks.

```latex
The 10$\times$10 $J_1$--$J_2$ state at $J_2=0.5$ has $V=0.0085$.
For comparison, the RBM with pair product and full projections of Ref.~\cite{NomuraImada2021} reaches $V=2.5\times10^{-4}$, $9.8\times10^{-4}$ and $2.0\times10^{-3}$ on the 6$\times$6, 8$\times$8 and 10$\times$10 clusters at $J_2=0.5$ (VarBench), 15, 60 and 4 times below ours.
The accuracy of the bands is established by the dynamical checks, not by $V$, and such states can be contracted with the stored $W(t)$ without propagating it again.
```

## [PENDING] Large-cluster comparison with TDVP-NQS  (merged file line 2946)

Find (old text):

```latex
The TDVP formulation and the controlled 4$\times$4 comparison are given in \cref{sec:th-why,sec:why}. Here we report the
corresponding numerical benchmark on the 8$\times$8 square-lattice torus.
```

Replace with:

```latex
The TDVP procedure and the controlled 4$\times$4 comparison with exact dynamics are given in \cref{sec:compare}.
Here both methods are run on the 8$\times$8 square Heisenberg torus from the same ground state and compared with the QMC results published for this lattice.
```

## [PENDING] Large-cluster comparison with TDVP-NQS  (merged file line 2951)

Find (old text):

```latex
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_vs_pp_8x8.pdf}
\caption{TDVP-NQS against PP-NQS on the 8$\times$8 square Heisenberg torus, $zz$ channel, $t\le0.30$. Reference: PP-QMC, the same
stored $W(t)$ ($10^{-6}$, $w_{\max}=8$) contracted with a valence-bond QMC ground state (200\,000 samples); PP-NQS: the same $W(t)$ with
the C$_{4v}$ RBM ($\alpha=8$, 190\,000 samples); TDVP-NQS: NetKet TDVP and its signal-to-noise regularised version
\cite{SchmittHeyl2020}, 4096 samples, one run each from the same seed. (a) $\mathrm{Re}\,C^{zz}(\mathbf k,t)$ at M, X and
$(\pi/2,\pi/2)$, normalised by the PP-QMC $S^{zz}(\mathbf k)$; bars: bootstrap error. (b) Deviation from PP-QMC, root mean square over
the 64 sites; dotted: the combined statistical error of PP-NQS and PP-QMC. (c) Energy of the TDVP state, which the exact evolution
conserves. (d) Lowest line along $\Gamma$--X--M--$\Gamma$ (rank 2, $t\le0.30$, $zz$ only). (e) Cumulative core-hours of the dynamics
to time $t$: TDVP (64 cores allocated) and the PP-NQS contraction for 190\,000 and 4096 samples; the propagation of $W(t)$, 23\,min on
one node per channel and shared by all samples and states, is not included.}
```

Replace with:

```latex
\includegraphics[width=\linewidth]{figures/appendix/fig_tdvp_vs_literature_qmc_8x8.pdf}
\caption{TDVP-NQS and PP-NQS on the 8$\times$8 square Heisenberg torus against published QMC for the same lattice, $zz$ channel.
Both methods start from the same ground state (translation-symmetric complex RBM, $\alpha=8$, $+0.16\,\%$ above QMC).
PP-NQS: stored $W(t)$ ($10^{-6}$, $w_{\max}=8$), 190\,000 samples, task-bootstrap errors.
TDVP-NQS: the standard and the signal-to-noise regularised NetKet drivers, RK4 at $\delta t=0.005$, three trajectories of 4096 samples each, seed-bootstrap errors.
(a) Equal-time correlations at $t=0$ against the SSE QMC values for $L=8$ of Sandvik~\cite{Sandvik1997}: nearest-neighbour $\langle ZZ\rangle$, $\langle Z_0Z_{(4,4)}\rangle$ and $S^{zz}(\mathrm M)$; open triangles: single TDVP trajectories.
At $t=0$ the two TDVP drivers are identical.
(b, c) Lowest line at $(\pi,0)$ and $(\pi/2,\pi/2)$ against the fit window $t_{\max}$; solid line: QMC magnon energy for $L=8$, dotted: its $L\to\infty$ extrapolation (Sandvik and Singh~\cite{SandvikSingh2001}, read from their Fig.~2b); windows beyond $t=0.30$ (shaded) are sensitivity tests only.
(d) Lowest line along $\Gamma$--X--M--$\Gamma$ (rank-2 PSD-Prony, $t\le0.30$); stars: QMC magnon energies for $L=8$.}
```

## [PENDING] Large-cluster comparison with TDVP-NQS  (merged file line 2962)

Find (old text):

```latex
\emph{8$\times$8.} We ran TDVP-NQS on the 8$\times$8 torus with NetKet~\cite{NetKet3}: a C$_{4v}$-projected complex RBM with $\alpha=8$ (512
parameters, the PP-NQS ansatz class) trained by SR for 1000 iterations with 4096 samples ($E/N=-2.6932$, training estimate), then
$Z_c\ket{\psi_0}$ with a non-symmetric RBM ($\alpha_x=1$) added, 4736 parameters, evolved by RK4 ($\delta t=0.005$, 4096 samples, diagonal
shift $10^{-4}$) with two drivers, the standard TDVP and the signal-to-noise regularised one of Schmitt and Heyl
\cite{SchmittHeyl2020}. TDVP measured the $zz$ channel only, so all methods are
compared on $zz$ (\cref{fig:app-tdvp8}); the reference is PP-QMC, which shares the truncation of $W(t)$ with PP-NQS but not its ground
state. TDVP gives a reasonable band, but:
\begin{itemize}
\item \emph{Accuracy.} The lowest lines of TDVP lie a median 0.15\,$J$ (maximum 0.29\,$J$) from PP-QMC, those of the regularised driver
0.13\,$J$ (0.19\,$J$), those of PP-NQS 0.04\,$J$ (0.13\,$J$). TDVP places the zone boundary near X 0.2--0.3\,$J$ high and M at 0.29
and 0.26\,$J$ against 0.18\,$J$. Per site, TDVP deviates by 0.012--0.024 at $t=0.05$--0.30, PP-NQS by 0.003 to $t=0.15$ and 0.009--0.014
at $t=0.20$--0.30, where the PP-NQS and PP-QMC ground states differ.
\item \emph{Sensitivity to regularisation.} The two drivers start from the same state and seed and differ from each other by
0.017--0.034 per site and by up to 0.29\,$J$ in a line ($(\pi/2,\pi/2)$: 2.69 against 2.40\,$J$); the result depends on the
regulariser. Because both trajectories use one seed, their difference is a sensitivity diagnostic rather than an uncertainty estimate.
The overlap estimator is noisy already at $t=0$ (0.043 per site; nearest neighbour $-0.415$ against $-0.448$ from PP-QMC and $-0.449$
from the TDVP state's own energy), and the conserved energy drifts by 0.1--0.24\,\%.
\item \emph{Cost.} The TDVP evolution took 12.2\,h (regularised: 10.9\,h) on 64 cores, 780 (695) core-hours, with on average 29 of
the 64 cores busy, after 17\,h of ground-state training. The PP-NQS contraction costs 20 core-seconds per sample to $t=0.30$ ($zz$): 23
core-hours for the same 4096 samples, 1070 for the 190\,000 of the figure; the propagation, 1400\,s per channel on one node, is done
once for all samples and states. At equal cost, PP-NQS has about 35 times the samples, a 6 times smaller statistical error.
\end{itemize}
The PP-NQS cost per sample follows the number of string groups, which doubles per step near
$t=0.30$, so its 190\,000-sample run reaches the TDVP cost at $t\approx0.28$ (\cref{fig:app-tdvp8}e): PP-NQS is a short-time method,
and the lines come from the short-time signal (\cref{app:extract}). The TDVP cost per step is constant in time but grows with the number of
parameters and samples, and the evolving state breaks translation symmetry, so the parameter count grows with $N$; the string groups
are set by the light cone of $W(t)$, not by $N$.
```

Replace with:

```latex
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

## [PENDING] PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS)  (merged file line 3067)

Insert after the line

> of groups: about 930 core-hours per sample at $t=0.40$, $2.7\times10^4$ times the NQS.

```latex
Drawing the configurations is not the bottleneck: perfect sampling costs $O(NdD^2)$ per configuration and already gives independent samples; the cost lies in the amplitude ratios, $(b-a+1)D^2$ per string group (\cref{sec:mps-sampled}).
Reusing partial products between string groups that share their flips along the snake order could reduce this by at most the stretch factor $2L$--$3L$, which would still leave an MPS sample about $10^3$ times as expensive as an NQS sample on 8$\times$8.
```

## Overview (all hunks)

| merged line | section | status |
|---|---|---|
| 152 | Introduction | APPLIED |
| 160 | Introduction | PENDING |
| 166 | Introduction | YOURS |
| 172 | Introduction | PENDING |
| 175 | Introduction | APPLIED |
| 177 | Introduction | YOURS |
| 180 | Introduction | YOURS |
| 276 | Theory › Neural-network ground states | PENDING |
| 282 | Theory › Exact translation symmetry | PENDING |
| 290 | Theory › Exact translation symmetry | PENDING |
| 461 | Theory › Neural-network vs alternative contractions. | PENDING |
| 642 | Results › Truncation criteria | PENDING |
| 680 | Results › Validation on 16-site clusters | PENDING |
| 689 | Results › Validation on 16-site clusters | PENDING |
| 696 | Results › Validation on 16-site clusters | PENDING |
| 698 | Results › Validation on 16-site clusters | PENDING |
| 723 | Results › Square-lattice Heisenberg model | PENDING |
| 755 | Results › Shastry--Sutherland model | PENDING |
| 795 | Results › Finite-size trends. | PENDING |
| 799 | Results › Finite-size trends. | PENDING |
| 811 | Discussion › Error budget. | PENDING |
| 820 | Discussion › Ground-state acceptance. | PENDING |
| 844 | Discussion › Choice of contraction state. | PENDING |
| 848 | Discussion › Choice of contraction state. | PENDING |
| 862 | Discussion › Scope and outlook. | PENDING |
| 922 | Neural-network ground state: construction › Restricted Boltzmann machine | YOURS |
| 924 | Neural-network ground state: construction › Restricted Boltzmann machine | YOURS |
| 973 | Neural-network ground state: construction › Translation symmetry by weight sharing | PENDING |
| 975 | Neural-network ground state: construction › Translation symmetry by weight sharing | PENDING |
| 1000 | Neural-network ground state: construction › Point-group projection | PENDING |
| 1025 | Neural-network ground state: construction › Spin-parity projection | YOURS |
| 1298 | Variational Monte Carlo: training and acceptance › Acceptance of a state | PENDING |
| 1305 | Reference ground state: the exact dimer product | APPLIED |
| 1308 | Reference ground state: the exact dimer product | APPLIED |
| 1361 | Pauli propagation: derivations and truncation › Second-order Trotter steps | PENDING |
| 1399 | Pauli propagation: derivations and truncation › Growth, locality and storage | PENDING |
| 1412 | Contraction: estimator, variance and kernels | PENDING |
| 1453 | Contraction: estimator, variance and kernels › Wavefunction support | PENDING |
| 1545 | Contraction: estimator, variance and kernels › Pair product and spin parity in the contraction | APPLIED |
| 1792 | Comparison with time-dependent VMC and with matrix product states › TDVP-NQS against PP-NQS on 4$\times$4 | PENDING |
| 1798 | Comparison with time-dependent VMC and with matrix product states › TDVP-NQS against PP-NQS on 4$\times$4 | PENDING |
| 1886 | Comparison with time-dependent VMC and with matrix product states › Contraction with sampled MPS configurations | PENDING |
| 1947 | Error budget and validation | PENDING |
| 1983 | Cost analysis and limitations › Separation of time and state | PENDING |
| 2044 | Cost analysis and limitations › Relation to earlier uses of Pauli propagation | PENDING |
| 2053 | Cost analysis and limitations › Relation to earlier uses of Pauli propagation | PENDING |
| 2166 | Extraction diagnostics › Time window and the operator norm | PENDING |
| 2188 | Extraction diagnostics › Time window and the operator norm | PENDING |
| 2378 | System-by-system results › Square Heisenberg model › Equal-time correlations. | PENDING |
| 2383 | System-by-system results › Square Heisenberg model › Offset from the QMC magnon energy. | PENDING |
| 2399 | System-by-system results › Square Heisenberg model › Offset from the QMC magnon energy. | PENDING |
| 2408 | System-by-system results › Square Heisenberg model › Time signals. | PENDING |
| 2415 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2422 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2434 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2438 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2442 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2448 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2450 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2452 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2466 | System-by-system results › Square Heisenberg model › 10$\times$10 and finite size. | PENDING |
| 2469 | System-by-system results › Square Heisenberg model › What is resolved. | PENDING |
| 2476 | System-by-system results › \texorpdfstring{Square bilayer, $J_\perp=J$ › Ground state. | PENDING |
| 2789 | NQS ground states: training and convergence | PENDING |
| 2791 | NQS ground states: training and convergence | PENDING |
| 2801 | NQS ground states: training and convergence | PENDING |
| 2822 | NQS ground states: training and convergence | PENDING |
| 2829 | NQS ground states: training and convergence | PENDING |
| 2946 | Large-cluster comparison with TDVP-NQS | PENDING |
| 2951 | Large-cluster comparison with TDVP-NQS | PENDING |
| 2962 | Large-cluster comparison with TDVP-NQS | PENDING |
| 3067 | PP-NQS versus a DMRG ground state with sampled MPS (PP-MPS) | PENDING |
