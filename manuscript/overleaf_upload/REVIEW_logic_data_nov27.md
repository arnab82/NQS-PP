# Logic / story / data check — Nov26-overleaf.tex as of 27 Nov 21:00 (3329 lines)

Compiles: 0 errors, 0 undefined \ref (citations not checkable locally: references2.bib is only on Overleaf).
Deep read: main text L91–990 (twice today) and every passage changed since 19:20. Appendices: full read earlier today; changed
passages re-read now. Data: every number below marked ✓ was recomputed from the result files.

## A. Numbers checked against the data (all ✓ unless listed in B)
- J1–J2 0.2, 8×8: X 1.35(18), Σ 2.16(10), M 0.12(1), (3π/4,π/4) 1.89(6), (3π/4,3π/4) 1.62(1); S(M)/N 0.054 ✓
- J1–J2 0.3, 8×8 (t ≤ 0.40 pool): Σ 1.97(5), X 1.08(9), (0,3π/4) 1.29(7), S(M)/N 0.048; 6×6 X 1.39(6), M 0.32; 4×4 X 1.72(11), M 0.64 ✓
- J1–J2 0.5, 6×6: M 0.50(2), (2π/3,π/3) 1.47(8), X 0.89(8), S(M)/N 0.034 ✓
- J1–J2 0.5, 10×10: X 0.88(8) at t ≤ 0.40, S(M)/N 0.0173(2) (t ≤ 0.30 pool, as in fig:fss) ✓
- Square 8×8: (π,0) 2.414(17) → 2.41(2), (π/2,π/2) 2.582(7) → 2.58(1), M 0.163–0.168 ✓  (ratio: see B2)
- Bilayer 2×10×10: (π,π,0) 2.52(10), (π,0,0) 2.95(10), (π,0,π) 2.96(7) ✓
- 16-site medians in L715 = tab:4x4 (0.033, 0.015, 0.024, 0.018, 0.013, 0.015) ✓; largest 0.15(28) at (π/2,0) ✓
- Bilayer 2×8×8 norm at t = 0.30: 0.98270 → 98.3 % ✓ (t = 0.35 never computed)
- 10×10 J2 = 0.5 energy +0.24 % / +0.239 % / +0.240 %: consistent (training average vs independent check) ✓
Not re-checked today: TFIM gap 0.208(7)/0.183(5), square 10×10 S/N 0.0538(3), TDVP timings (checked in earlier sessions).

## B. New errors / inconsistencies (fix)
B1  L767 footnote f, wrong by a factor 4 (units). "advance the phase by less than $0.1$" uses ω in J times code time. The paper's
    own convention (L1950: 2.4 J at t = 0.30 → 2.9 rad) gives 4ω t: the S=1 gap advances 4×0.221×0.40 = 0.35 rad, the pole 0.14 rad.
    → "Over $t\le0.40$ this gap advances the phase by only $0.35$\,rad (about 6\,\% of a period) and the fitted pole by $0.14$\,rad, so the window does not separate them."
B2  Square-lattice ratio computed from rounded lines. From the data: 2.414/2.582 = 0.935(7) at t ≤ 0.30 and 2.394/2.553 = 0.938 at t ≤ 0.25.
    L738 "$0.934$" → "$0.935(7)$";  L965 "is $0.934$" → "is $0.935(7)$";  L2589 "ratios of 0.937 and 0.934" → "ratios of 0.938 and 0.935";
    L2607 "=0.934," → "=0.935(7),". (Still agrees with QMC 0.932; the error bar makes the agreement quantitative.)
B3  L930 "On the 8×8 torus, however, DMRG takes several times more compute yet gives a higher energy than NQS." Appendix (L3300–3305):
    DMRG 252 core-h to +0.46 %; NQS reaches +0.46 % in 45 core-h and +0.16 % after 378 core-h (more than DMRG). "Several times more
    compute" holds only at equal energy. →
    "On the $8\times8$ torus, DMRG at $D=2000$ needs 252 core-hours to reach $0.46\,\%$ above the QMC energy, which the NQS reaches in 45 core-hours before converging to $0.16\,\%$ (\cref{app:mps})."
B4  L972 "Here, the main limitation is the quality of the ground state." contradicts L971 ("resolving it directly would require a
    longer propagation window"). → "Beyond the time window, the main limitation at this coupling is the ground state:"
    (then L973 "On 4×4 ... misses an excitation by 0.45 J ..." follows as the example).
B5  L913 "The variational state violates the Marshall sign rule over $1.05(5)\,\%$ of its weight" — this number appears nowhere else,
    and the sentence does not say which state (6×6?). Add it to tab:app-ansatz (6×6 row: violating weight) or to the L3129 paragraph,
    and name the lattice: "The $6\times6$ state violates ...". Also note it is compared with the exact 4×4 value (different lattice).
B6  10×10 J2 = 0.5 variance: tab:app-nqs (last-100-iteration average) var E/N 0.034, ⟨S²⟩ 0.014, V 0.0085; tab:app-ansatz (independent
    check) var E/N 0.060, ⟨S²⟩ 0.019. Main text quotes ⟨S²⟩ = 0.02 (check) and V = 0.0085 (training). Say which estimate each quote uses,
    or quote the V-score from the check as well (≈0.015 if var/N = 0.060).
B7  J2 = 0.3 appendix L2953 "rank 3 and the matrix pencil agree with rank 2 within errors at every momentum" — not at M (rank 3
    −0.09(4), pencil −0.13(5), rank 2 0.02(2)). → "...at every momentum except M, where all three place the pole within $0.15\,J$ of zero;"
B8  J2 = 0.3 sample counts (L2953 "86 000 xx and 108 000 zz") are from the partial copy (12 xx tasks still running). Re-pool after the
    remaining tasks finish and update the counts (and, if they move, Σ, X, (0,3π/4) in L907, tab:compare, tab:app-j1j2-03).

## C. Story / flow
C1  L906 uses t ≤ 0.40 for J2 = 0.3 before L918 explains the norm exception for 10×10. Readers meet the exception first at 0.3.
    Move the norm statement to L906: "...so we use $t\le0.40$ (retained norm $96.4\,\%$, below the $98\,\%$ rule of \cref{sec:res-protocol}), where rank 3 ..."
    and in L918 drop "The $8\times8$ calculation at $J_2/J_1=0.3$ uses a similar retained norm, $96.4\,\%$."
C2  Abstract L98 "The resulting bands agree with available quantum Monte Carlo and convolutional neural-network results." — the 8×8
    square lines sit +0.14 J above same-lattice QMC (only the ratio agrees) and the bilayer reference is on a larger lattice, which
    the paper now calls qualitative. → "The resulting bands reproduce the band shapes of available quantum Monte Carlo and
    convolutional neural-network results, and the zone-boundary dip of the square lattice agrees with QMC on the same lattice."
C3  L966 "both branches of the Heisenberg bilayer follow the QMC dispersion obtained with stochastic analytic continuation" — add the
    lattice (your rule for cross-size comparisons): "...follow the QMC dispersion on the larger $2\times20\times20$ lattice, obtained with stochastic analytic continuation."
C4  L216 uses "\(J_1\)–\(J_2\)" (unicode en dash, \( \) math) — rest of the paper uses "$J_1$--$J_2$". Same for "\(M\)" there.
C5  The flow Results → validation → sign-free → frustrated → choice of contraction state → outlook → conclusion reads well; no change.

## D. Earlier fixes still not applied (line numbers now)
Physics: L640 "magnon band"; L682 "norm ... retained throughout the evolution"; L694 rank-1 "0.1–0.4 J" (table: median 0.12–0.35);
L782 "relax into lower levels"; L813 "QMC spectra are an unbiased reference" + "TDVP principle"; L820 "less than 10 %" and "$(1/L$)";
L960 "accumulated time-step errors" (→ variational); L1928 window list misses 8×8 J2 = 0.3; L2807 Shastry–Sutherland "one-triplon band".
Wording: L128 "particularly revealing"; L163 "(\Cref" → "(\cref"; L205 "However, this separation"; L296 "Using NQS-based ground state,
$\ket{\psi}$ introduced in" (→ "Using the NQS ground state $\ket{\psi}$ of \cref{sec:th-gs}, we evaluate"); L333 "particularly valuable
feature"; L494 "Importantly,"; L534 ",~\cite{Hofmann2022} while"; L693 "In our study,"; L784 "Similarly ... as well", "gets it right";
L858 "probes two capabilities"; L863 "--which ... --and"; L904 "characteristic manner"; L934 "practically more feasible";
L2969–2970 broken sentence; L901 "neighbour". Exact before → after for all of these: EDITS_review_fixes_nov27_compact.md.
