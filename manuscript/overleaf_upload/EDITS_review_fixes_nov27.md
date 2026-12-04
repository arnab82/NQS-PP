# Review fixes, 27 Nov (all except removing filter diagonalization)

Line numbers = Nov26-overleaf.tex as of 27 Nov 19:20. Patched copy: overleaf_upload/Nov27-review-fixed.tex (compiles).
Empty 'replace with' = delete.

## L130 — D spelling
Before:
```latex
realisations
```
Replace with:
```latex
realizations
```

## L141 — C 141
Before:
```latex
No single established method treats all of these regimes without a serious compromise.
```
Replace with:
```latex
Each established method is limited in at least one of these regimes.
```

## L146 — C 146
Before:
```latex
These limitations are particularly restrictive for periodic
```
Replace with:
```latex
These limitations matter most for periodic
```

## L152 — B low energy != good state (intro repeat)
Before:
```latex
The ground state needs to be validated by its energy along with its variance and total spin before using it for dynamics study.
```
Replace with:
```latex
(delete)
```

## L160 — D spelling
Before:
```latex
favourable
```
Replace with:
```latex
favorable
```

## L178 — C 178
Before:
```latex
The correlator itself suggests how to close this gap.
```
Replace with:
```latex
(delete)
```

## L182 — C 182
Before:
```latex
So, the expensive ground-state optimization is completed only once, and the same stored operator can subsequently be evaluated with independent Monte Carlo samples.
```
Replace with:
```latex
The ground state is optimized once, and the stored operator is then evaluated with independent Monte Carlo samples.
```

## L200 — B variance bound (intro repeat)
Before:
```latex
For the exact propagated Pauli operator, the corresponding real-space local estimator has variance at most one, independent of the number of strings.
```
Replace with:
```latex
(delete)
```

## L204 — C 204
Before:
```latex
However, this separation also permits comparisons
```
Replace with:
```latex
The separation also permits comparisons
```

## L219 — C 219
Before:
```latex
~\cref{sec:theory} introduces the method,
```
Replace with:
```latex
\Cref{sec:theory} introduces the method,
```

## L226 — D spelling
Before:
```latex
(coloured)
```
Replace with:
```latex
(colored)
```

## L264 — C 264
Before:
```latex
It resolves the spatial and temporal propagation of spin correlations between sites $j$ and $c$.
```
Replace with:
```latex
(delete)
```

## L298 — C 298
Before:
```latex
By preparing NQS-based ground state, $\ket{\psi}$ introduced in \cref{sec:th-gs},
```
Replace with:
```latex
With the NQS ground state $\ket{\psi}$ of \cref{sec:th-gs},
```

## L335 — C 335
Before:
```latex
The ability of the RBM wavefunction to preserve translational symmetry is a particularly valuable feature compared to the more commonly used matrix-product state (MPS) ansatz.
```
Replace with:
```latex
Exact translation symmetry is an advantage of the RBM over the more commonly used matrix-product state (MPS) ansatz.
```

## L355 — C 355
Before:
```latex
This constraint is particularly valuable on frustrated lattices,
```
Replace with:
```latex
This constraint matters most on frustrated lattices,
```

## L381 — B flip groups (third statement in theory)
Before:
```latex
This ratio structure makes the contraction affordable. Pauli strings with the same flip set share the same wavefunction ratio, so the expensive neural evaluation is performed once per flip group (the strings that share a flip set) and sample, rather than once per string; the remaining string-dependent coefficients and phases are combined separately (\cref{sec:th-contract}).
```
Replace with:
```latex
This ratio structure makes the contraction affordable: the network is evaluated once per group of strings with the same flip set and per sample, not once per string (\cref{sec:th-contract}).
```

## L386 — B low energy != good state (theory repeat)
Before:
```latex
the TFIM state is optimized using the energy alone. The spin penalty is required because an accurate energy does not by itself guarantee a singlet state.
```
Replace with:
```latex
the TFIM state is optimized using the energy alone (\cref{sec:objective}).
```

## L496 — C 496
Before:
```latex
Importantly, this order of summation
```
Replace with:
```latex
This order of summation
```

## L536 — C 536
Before:
```latex
the dynamics,~\cite{Hofmann2022} while
```
Replace with:
```latex
the dynamics~\cite{Hofmann2022}, while
```

## L540 — B separation of errors (repeat)
Before:
```latex
Ground-state errors, propagation errors, and sampling uncertainty can therefore be assessed separately.
```
Replace with:
```latex
(delete)
```

## L542 — B short-time restriction (repeat)
Before:
```latex
The trade-off is that the number of Pauli strings grows rapidly, restricting direct propagation to short and intermediate times.
```
Replace with:
```latex
(delete)
```

## L549 — B analytic continuation (repeat of intro)
Before:
```latex
Moreover, conventional QMC naturally produces imaginary-time correlations, whose continuation to real frequency is ill-conditioned~\cite{JarrellGubernatis1996,Shao2017}.
```
Replace with:
```latex
(delete)
```

## L556 — B MPS/RBM structure (repeat of Sec. II B)
Before:
```latex
An RBM represents the two-dimensional lattice without introducing a one-dimensional path or site ordering.
Using the cached hidden fields, an amplitude ratio $\psi(\sigma\oplus F)/\psi(\sigma)$ can be evaluated in $\mathcal{O}(\alpha N|F|)$ operations, independently of the spatial arrangement of the flipped sites.
The nonlocal connectivity can support entanglement beyond an area law~\cite{DengLiDasSarma2017}, while translation symmetry and point-group projection impose the spatial quantum numbers described in \cref{sec:th-gs}.
```
Replace with:
```latex
An RBM has no one-dimensional path, and its amplitude ratios cost $\mathcal{O}(\alpha N|F|)$ wherever the flipped sites lie (\cref{sec:th-gs}).
```

## L561 — B variance bound (theory repeat)
Before:
```latex
All retained Pauli strings are summed within each sample, without an additional contraction-stage cutoff, and the variance remains bounded as in \cref{eq:m-var}.
```
Replace with:
```latex
All retained Pauli strings are summed within each sample, without an additional contraction-stage cutoff.
```

## L611 — B short-time restriction (repeat in Sec. II E)
Before:
```latex
 Using short-time data also avoids propagating $W(t)$ to times when its Pauli expansion becomes prohibitively large.
```
Replace with:
```latex
(delete)
```

## L618 — B one source -> all momenta (repeat)
Before:
```latex
Translation symmetry allows the correlations from one source site to be Fourier transformed to all momenta.
```
Replace with:
```latex
(delete)
```

## L619 — B C_iso defined again
Before:
```latex
We form the isotropic correlator
\begin{equation}
C_{\mathrm{iso}}(\mathbf k,t)
=\frac{2C^{xx}(\mathbf k,t)+C^{zz}(\mathbf k,t)}{3}
\end{equation}
and average signals at momenta related by the point group.
```
Replace with:
```latex
We use the isotropic correlator $C_{\mathrm{iso}}(\mathbf k,t)$ of \cref{eq:Ciso} and average signals at momenta related by the point group.
```

## L641 — A 'magnon band' -> excitation line
Before:
```latex
We identify the lowest stable positive-frequency pole as the magnon band. 
```
Replace with:
```latex
We report the lowest stable positive-frequency pole as the excitation line; in the N\'eel phases it is the magnon.
```

## L683 — A truncation removes norm
Before:
```latex
$W(t)$ is propagated with a combination of coefficient and weight cutoff truncation values ($\varepsilon, w_{\max}$) (see \cref{tab:norm} for details) as the norm of the propagated operator is retained throughout the evolution.
```
Replace with:
```latex
$W(t)$ is propagated with a coefficient cutoff $\varepsilon$ and a Pauli-weight cap $w_{\max}$ (\cref{tab:norm}), and the retained norm is monitored at every step.
```

## L684 — B C_iso third time
Before:
```latex
For the Heisenberg models, the independently contracted channels are combined as $C_{\mathrm{iso}}=(2C^{xx}+C^{zz})/3$, while the TFIM uses only $C^{zz}$.
```
Replace with:
```latex
For the Heisenberg models the two channels are combined into $C_{\mathrm{iso}}$ (\cref{eq:Ciso}); the TFIM uses only $C^{zz}$.
```

## L685 — B protocol stated twice (merge into one sentence)
Before:
```latex
all production trajectories reach $t_{\max}=0.30$, with longer windows used when needed, provided this norm threshold is still met.
```
Replace with:
```latex
each line is checked against a shorter window, rank 3 and the symmetric matrix pencil, with errors from a bootstrap over tasks (\cref{sec:th-spectra}); $\Gamma$, where $S(\mathbf k)=0$ for a singlet, is not fitted.
```

## L690 — B protocol stated twice (delete the second statement)
Before:
```latex
Each line is extracted and checked as described in \cref{sec:th-spectra}: rank-2 PSD-Prony on $t\le0.30$ ($t\le0.40$ for the two exceptions), tested against a shorter window, rank 3 and the symmetric matrix pencil, with errors from a bootstrap over tasks; $\Gamma$, where $S(\mathbf k)=0$ for a singlet, is not fitted.
```
Replace with:
```latex
(delete)
```

## L693 — C 693
Before:
```latex
In our study, rank-2 PSD-Prony, rank 3
```
Replace with:
```latex
Rank-2 PSD-Prony, rank 3
```

## L694 — A rank-1 offset: quote the table
Before:
```latex
lies $0.1$--$0.4\,J$ higher (\cref{fig:extract}),
```
Replace with:
```latex
lies higher, by a median of $0.12$--$0.35\,J$ (\cref{fig:extract,tab:app-methods}),
```

## L696 — B window/sampling-limited defined again
Before:
```latex
Sampling-limited momenta are reported with their bootstrap errors; for window-limited momenta, the spread of the extraction methods is included in the uncertainty.
```
Replace with:
```latex
(delete)
```

## L720 — D spelling
Before:
```latex
ground state analysed
```
Replace with:
```latex
ground state analyzed
```

## L782 — A spin contamination mechanism
Before:
```latex
and its admixed components relax into lower levels, placing 52--54\,\% of the weight at $\mathrm{M}$ at $\omega<0$;
```
Replace with:
```latex
and, because it is not an eigenstate, its admixed components connect to lower-lying levels, so that 52--54\,\% of the weight at $\mathrm{M}$ appears at $\omega<0$;
```

## L783 — C 783
Before:
```latex
Long-range correlations behave the same way:
```
Replace with:
```latex
Long-range correlations are similarly invisible in the energy:
```

## L784 — C 784
Before:
```latex
Similarly, sign structure matters as well: on
```
Replace with:
```latex
The sign structure matters too: on
```

## L784 — C 784b
Before:
```latex
whereas the pair-product state gets it right
```
Replace with:
```latex
whereas the pair-product state reproduces it
```

## L789 — B negative-frequency test (repeat)
Before:
```latex
Negative-frequency spectral weight flags a poor state at no extra cost.
```
Replace with:
```latex
(delete)
```

## L803 — D spelling
Before:
```latex
(cell centres
```
Replace with:
```latex
(cell centers
```

## L805 — D spelling
Before:
```latex
(marker centres
```
Replace with:
```latex
(marker centers
```

## L813 — A QMC spectra are not 'unbiased'
Before:
```latex
so for the two Heisenberg models, published QMC spectra are an unbiased reference, and for the TFIM we compare with the convolutional neural-network (CNN) quantum states of Ref.~\cite{MendesSantos2023}, evolved with TDVP principle.
```
Replace with:
```latex
so for the two Heisenberg models we compare with published QMC spectra, obtained by analytic continuation of imaginary-time data, and for the TFIM with the convolutional neural-network (CNN) quantum states of Ref.~\cite{MendesSantos2023}, evolved with TDVP.
```

## L820 — A TFIM gap scaling
Before:
```latex
$\Delta(\Gamma)L$ varies by less than $10\,\%$, consistent with a $(1/L$) gap closing
```
Replace with:
```latex
$\Delta(\Gamma)L$ varies by about $10\,\%$, consistent with a $1/L$ gap closing
```

## L858 — C 858
Before:
```latex
The bilayer probes two capabilities of PP-NQS beyond the single-layer limit: it must resolve
```
Replace with:
```latex
The bilayer adds two tests: PP-NQS must resolve
```

## L863 — C 863
Before:
```latex
short fitting window--which on the single layer, relative to QMC on the same $8\times8$ lattice, is $+0.14\,J$--and
```
Replace with:
```latex
short fitting window, which on the single layer, relative to QMC on the same $8\times8$ lattice, is $+0.14\,J$, and
```

## L901 — D spelling
Before:
```latex
nearest-neighbour exchange
```
Replace with:
```latex
nearest-neighbor exchange
```

## L904 — C 904
Before:
```latex
Frustration reshapes the excitation spectrum in a characteristic manner: it softens
```
Replace with:
```latex
Frustration softens
```

## L924 — C 924
Before:
```latex
However, the line at $X$ decreases with frustration,
```
Replace with:
```latex
The line at $X$ decreases with frustration,
```

## L937 — D spelling
Before:
```latex
the regulariser
```
Replace with:
```latex
the regularizer
```

## L938 — C 938
Before:
```latex
Thus, NQS is the practically more feasible contraction state for two-dimensional tori, with QMC providing a reference where the model is sign-problem-free.
```
Replace with:
```latex
On two-dimensional tori the NQS is therefore the cheaper contraction state; where the model is sign-free, QMC remains the reference.
```

## L960 — C 960
Before:
```latex
However, a matrix-product state, which orders
```
Replace with:
```latex
A matrix-product state, which orders
```

## L964 — A accumulated variational (not time-step) errors
Before:
```latex
nor control of accumulated time-step errors.
```
Replace with:
```latex
nor control of accumulated variational errors.
```

## L1096 — B reference to the removed subsection
Before:
```latex
which is the property used in \cref{sec:why-sym}.
```
Replace with:
```latex
which is the property used in \cref{sec:th-gs}.
```

## L1148 — B +1.1 % vs +6.6 % (missing full stop; pointer)
Before:
```latex
On 6$\times$6 its training ends at $+1.1\,\%$ (the saved state checks at $+6.6\,\%$)
```
Replace with:
```latex
On 6$\times$6 its training ends at $+1.1\,\%$, but the saved state checks at $+6.6\,\%$ (\cref{sec:vmc}).
```

## L1419 — B low energy != good state (acceptance repeat)
Before:
```latex
Energy accuracy alone does not certify the variational state.
Moreover, the sampled training energy
```
Replace with:
```latex
The sampled training energy
```

## L1432 — C 1432
Before:
```latex
Together, these checks ensure that the state is close to an eigenstate and sufficiently pure in the singlet sector.
```
Replace with:
```latex
These checks test whether the state is close to an eigenstate and to the singlet sector.
```

## L1707 — D spelling
Before:
```latex
relabelling the sites
```
Replace with:
```latex
relabeling the sites
```

## L1822 — C 1822
Before:
```latex
a window set by the physics,
```
Replace with:
```latex
a window around the expected line,
```

## L1900 — A window rule (protocol step 1)
Before:
```latex
\item We use the longest common window for which
$\sum_P|c_P(t)|^2\ge0.98$ and the correlator remains stable under the
available truncation checks. All trajectories used for the reported bands
reach $t_{\max}=0.30$.
```
Replace with:
```latex
\item We use the longest window for which
$\sum_P|c_P(t)|^2\ge0.98$ and the correlator remains stable under the
available truncation checks, at least $t_{\max}=0.30$; the $10\times10$ lattice at $J_2/J_1=0.5$ and the $8\times8$ lattice at $0.3$ use $t\le0.40$ (\cref{sec:res-protocol}).
```

## L1906 — A window rule (protocol step 2)
Before:
```latex
compare the result with a shorter window, $t_{\max}=0.25$, a rank-3 fit,
```
Replace with:
```latex
compare the result with a shorter window ($t_{\max}=0.25$; $0.30$ and $0.35$ for $t\le0.40$), a rank-3 fit,
```

## L1935 — A window list
Before:
```latex
The fit uses the longest window that passes the norm rule, $t\le0.30$, except for the 10$\times$10 square lattice ($t\le0.35$), the 10$\times$10 $J_1$--$J_2$ lattice at $J_2/J_1=0.5$ ($t\le0.40$, \cref{sec:res-frustrated}) and the TFIM bands ($t\le0.5$), and it is checked against $t\le0.25$.
```
Replace with:
```latex
The fit uses $t\le0.30$, the longest window that passes the norm rule for every operator, except for the 10$\times$10 square lattice ($t\le0.35$, inside the rule), the TFIM bands ($t\le0.5$) and the $J_1$--$J_2$ lattices 10$\times$10 at $J_2/J_1=0.5$ and 8$\times$8 at $0.3$ ($t\le0.40$, below the rule, \cref{sec:res-protocol}); each is checked against a shorter window.
```

## L1974 — B TDVP drawbacks (repeat)
Before:
```latex
In \cref{sec:th-why} we noted that the errors of time-dependent VMC can accumulate during the evolution, whereas PP-NQS keeps the state fixed.
```
Replace with:
```latex
(delete)
```

## L2234 — B appendix cost: 'Separation of time and state' is a cross-reference
Before:
```latex
\subsection{Separation of time and state}
The separation of the time dependence, carried by $W(t)$, from the static state, and what it implies for error control and for reusing $W(t)$ with other states, is described in \cref{sec:th-corr,sec:th-pp,sec:th-why}.
For the cost it adds one point: the contraction parallelizes trivially.
Tasks share $W(t)$ read-only
```
Replace with:
```latex
The contraction parallelizes trivially: tasks share $W(t)$ read-only
```

## L2239 — B appendix cost: 'Exact lattice symmetry' repeats Sec. II B
Before:
```latex
\subsection{Exact lattice symmetry}
\label{sec:why-sym}
\subsubsection{Translation}
With the weight-shared RBM (\cref{prop:transl}) and a translation-invariant pair product, $\bra\psi W_c(t)\sigma_j\ket\psi$ depends only on $\mathbf r_j-\mathbf r_c$.
One source site and one operator $W(t)$ therefore give $C_j(t)$ for all $j$, and hence $C(\mathbf k,t)$ at every momentum of the lattice, exactly.
The momentum resolution comes from the sum over $j$ within each sample (\cref{sec:kernel}), not from additional propagations.

\subsubsection{Point group}
\Cref{prop:orbit} reduces the sites to one per orbit of $G_c$, which compensates for the $|G|$ terms of the projection (\cref{sec:orbit}).

\subsubsection{Comparison with MPS}
The structural differences between an MPS and the translation-tied RBM, the one-dimensional path, the approximate translation symmetry and the area law, are discussed in \cref{sec:th-gs}.
For the contraction, their practical consequence is that without a symmetry projection $C_{cj}$ depends on the source site $c$, so the correlators must be averaged over sources.
```
Replace with:
```latex
(delete)
```

## L2285 — B appendix cost: 'Relation to earlier uses' repeats the intro
Before:
```latex
\subsection{Relation to earlier uses of Pauli propagation}
Earlier closures of Pauli propagation and the state-evolution route of neural-network dynamics are reviewed in \cref{sec:intro,sec:th-why}.
Ref.~\cite{CAMPSPP} noted that any method that produces Pauli expectation values efficiently could use the propagated operator; here this is realized with a sampled NQS, through the local estimator of \cref{eq:K}.
It has four properties that are relevant for the applications in this work.
\begin{enumerate}
\item Each string costs an amplitude ratio, $\mathcal{O}(M)$ amortized over about $10^2$ strings per flip group, rather than an MPS contraction or a compression of $W(t)$ into a matrix-product operator.
No contraction-stage truncation is needed, and all $1.95\times10^8$ strings of the 8$\times$8 operator with $\varepsilon=10^{-6}$ and $w=8$ are retained (\cref{sec:compare}).
\item The variance is bounded (\cref{prop:var}), $\Var K_j\le1$ for all $t$.
The strings interfere within each sample, so the growth of $|W(t)|$ increases the cost linearly but does not increase the noise.
\item Lattice symmetry is used at no additional cost, with all momenta from one source (translation) and one site per orbit (point group).
\item One operator is contracted with different states, namely the NQS for any lattice and sign structure, a sampled MPS for comparison and the dimer product as an exact reference, which gives an error budget in which the state error and the propagation error are separated.
\end{enumerate}
```
Replace with:
```latex
(delete)
```

## L2300 — A operator growth is not 'at least exponential'
Before:
```latex
The number of strings $|W(t)|$ grows at least exponentially with time.
```
Replace with:
```latex
The number of strings $|W(t)|$ grows rapidly with time, by four orders of magnitude between $t=0.05$ and $0.4$ on 8$\times$8 (\cref{sec:pp}).
```

## L2340 — D spelling
Before:
```latex
solid colours
```
Replace with:
```latex
solid colors
```

## L2353 — C 2353
Before:
```latex
so rank 2 is the converged fitting we are using for this study.
```
Replace with:
```latex
so we use rank 2.
```

## L2426 — A window-shift direction consistent with the median statement
Before:
```latex
the line moves by a median of 0.02--0.15\,$J$, mostly downward and within the bootstrap errors.
```
Replace with:
```latex
the line moves by a median of 0.02--0.15\,$J$, in both directions and within the bootstrap errors.
```

## L2436 — C 2436
Before:
```latex
therefore cannot be inferred from the isolated $4\times4$ window bias.
```
Replace with:
```latex
are therefore not explained by the $4\times4$ window bias alone.
```

## L2580 — A Gamma marker wording (full zone)
Before:
```latex
open circle at $\Gamma$: Goldstone mode, not measured;
```
Replace with:
```latex
open circle at $\Gamma$: $\omega=0$ with zero weight for a singlet, not fitted;
```

## L2630 — A Gamma marker wording (square sizes)
Before:
```latex
open circles at $\Gamma$: Goldstone mode, $\omega=0$, not fitted)
```
Replace with:
```latex
open circles at $\Gamma$: $\omega=0$ with zero weight for a singlet, not fitted)
```

## L2684 — A bilayer 2x8x8 window: text matches the figures
Before:
```latex
The common verified window is $t\le0.30$. The signals also exist to $t=0.35$, and fits to
this longer record are shown as a sensitivity test, but they are not used as production values because the retained operator norm at
$t=0.35$ has not been established.
```
Replace with:
```latex
The production window is $t\le0.30$ (retained norm $98.3\,\%$). The signals also exist to $t=0.35$, where the retained norm was not
computed; the $2\times8\times8$ figures (\cref{fig:bilayer,fig:bilayer-sizes}, \cref{fig:fullbz-all}b, c) show this longer record as a
sensitivity extension, because at $t\le0.30$ rank 2 splits the $k_z=0$ line at X (below).
```

## L2719 — D spelling
Before:
```latex
normalising value
```
Replace with:
```latex
normalizing value
```

## L2727 — A Gamma marker wording (bilayer 2x8x8)
Before:
```latex
channel: Goldstone mode, not measured)
```
Replace with:
```latex
channel: $\omega=0$ with zero weight for a singlet, not fitted)
```

## L2742 — A Gamma marker wording (bilayer sizes)
Before:
```latex
open circles at $\Gamma$ of $k_z=0$: Goldstone mode, not fitted)
```
Replace with:
```latex
open circles at $\Gamma$ of $k_z=0$: $\omega=0$ with zero weight for a singlet, not fitted)
```

## L2772 — A Gamma marker wording (bilayer table)
Before:
```latex
Goldstone: $\omega=0$, not measured.
```
Replace with:
```latex
Goldstone: $\omega=0$ with zero weight for a singlet, not fitted.
```

## L2809 — A Shastry-Sutherland 0.63: dominant line, not the triplon band
Before:
```latex
The dominant line, the one-triplon band of the dimer phase, is flat, 0.61--0.63\,$J$ over the whole path on $8\times8$ (\cref{fig:ss-bands}a), and the line at X is $0.618\,J$ on the $6\times6$, $8\times8$ and $10\times10$ lattices, a test of propagation and extraction free of any state or sampling error.
```
Replace with:
```latex
The dominant line is flat, 0.61--0.63\,$J$ over the whole path on $8\times8$ (\cref{fig:ss-bands}a), and the line at X is $0.618\,J$ on the $6\times6$, $8\times8$ and $10\times10$ lattices, free of any state or sampling error.
```

## L2970 — C 2970-2972 broken sentence
Before:
```latex
on the independent check
($+0.162\,\%$ averaged over the last 100 training iterations, \cref{tab:app-nqs});
($\langle S^2\rangle=0.0030$, var$/N$ 0.039), below
```
Replace with:
```latex
on the independent check
($+0.162\,\%$ averaged over the last 100 training iterations, \cref{tab:app-nqs}; $\langle S^2\rangle=0.0030$, var$/N$ 0.039), below
```

## L2982 — B negative-frequency test (appendix repeat)
Before:
```latex
($t\le0.35$): negative-frequency weight
is a free contamination test.
```
Replace with:
```latex
($t\le0.35$).
```

## L3051 — A 0.06 % is the 10x10 square state
Before:
```latex
The sign-free states converge within 300--500 iterations to $0.06\,\%$ above QMC and then improve slowly;
```
Replace with:
```latex
The sign-free states converge within 300--500 iterations and then improve slowly (the $10\times10$ square state ends $0.06\,\%$ above QMC, \cref{tab:app-nqs});
```

## L3143 — B sign problem (caption repeat)
Before:
```latex
A Marshall-sign ground state does not remove the QMC sign problem, which the $J_2$ terms of the Hamiltonian cause at every $J_2>0$.}
```
Replace with:
```latex
}
```

