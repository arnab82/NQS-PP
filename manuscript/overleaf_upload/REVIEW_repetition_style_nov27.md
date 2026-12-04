# Full read of Nov26-overleaf.tex (27 Nov, 19:20 version): repetition, physics wording, AI-sounding text

Line numbers refer to that file. "→" = replace with. "cut" = delete the sentence.
Deep read: main text (L91–990) line by line; appendices read in full, numbers spot-checked against the text/tables.

---------------------------------------------------------------------------------------------------
## A. Physics / consistency (fix before resubmission)

A1  L1935 window list misses 8×8 J2 = 0.3, and "the longest window that passes the norm rule" is false for the t ≤ 0.40 cases.
    → The fit uses $t\le0.30$, the longest window that passes the norm rule for every operator, except for the 10$\times$10 square lattice ($t\le0.35$, inside the rule), the TFIM bands ($t\le0.5$) and the $J_1$--$J_2$ lattices 10$\times$10 at $J_2/J_1=0.5$ and 8$\times$8 at $0.3$ ($t\le0.40$, below the rule, \cref{sec:res-protocol}); each is checked against a shorter window.

A2  L1900–1907 (protocol, steps 1–2) say "longest common window" and "compare with t_max = 0.25" — not true for the t ≤ 0.40 cases.
    step 1 → We use the longest window for which $\sum_P|c_P(t)|^2\ge0.98$ and the correlator is stable under the truncation checks; all bands use at least $t_{\max}=0.30$, and the two $J_1$--$J_2$ exceptions of \cref{sec:res-protocol} use $t\le0.40$.
    step 2: "compare the result with a shorter window, $t_{\max}=0.25$," → "compare the result with a shorter window ($t_{\max}=0.25$, or $0.30$ and $0.35$ for $t\le0.40$),"

A3  L813 "published QMC spectra are an unbiased reference" — the QMC spectra used (Sandvik–Singh, Shao, Lohöfer) come from analytic continuation, which your own intro (L143) calls ill-posed.
    → "...so for the two Heisenberg models we compare with published QMC spectra (imaginary-time QMC with analytic continuation), and for the TFIM with..."
    Same line: "evolved with TDVP principle" → "evolved with TDVP".

A4  L683 "propagated with ... truncation values (...) as the norm of the propagated operator is retained throughout the evolution" — truncation removes norm; the sentence says the opposite.
    → $W(t)$ is propagated with a coefficient cutoff $\varepsilon$ and a Pauli-weight cap $w_{\max}$ (\cref{tab:norm}), and the retained norm is monitored at every step.

A5  L641 "We identify the lowest stable positive-frequency pole as the magnon band." — at J2 = 0.5 and in the Shastry–Sutherland model this is not a magnon.
    → "We report the lowest stable positive-frequency pole as the excitation line; in the Néel phases it is the magnon."

A6  L964 "nor control of accumulated time-step errors" — PP-NQS has a Trotter error too (L1489–1490). What it avoids is accumulated *variational* error.
    → "...so the method requires neither repeated inversion of the quantum geometric tensor nor control of accumulated variational errors."

A7  L782 "its admixed components relax into lower levels, placing 52–54 % ... at ω<0" — vague mechanism.
    → "...has $\langle S^2\rangle=0.49$; because it is not an eigenstate, its admixed components connect to lower-lying levels, and 52--54\,\% of the weight at M appears at $\omega<0$;"

A8  L2300 "|W(t)| grows at least exponentially with time" — your own numbers (L1525: 2.5e4, 2.5e5, 7.9e6, 1.95e8 at t = 0.05, 0.1, 0.2, 0.4) grow by ×10 per 0.05 early and ×25 per 0.2 later, i.e. slower than exponential, and the weight cap bounds it.
    → "The number of strings $|W(t)|$ grows rapidly with time, by four orders of magnitude between $t=0.05$ and $0.4$ on 8$\times$8 (\cref{sec:pp})."

A9  L2809 Shastry–Sutherland 0.63: "The dominant line, the one-triplon band of the dimer phase, is flat, 0.61–0.63 J ... a test of propagation and extraction free of any state or sampling error." Next line (L2810) says the exact lowest triplet is 0.436 J. Earlier check: the 0.62 J line is the short-window result for two nearby lines, not the triplon. Don't call it the triplon band or a clean extraction test.
    → "The dominant line is flat, 0.61--0.63\,$J$ over the whole path on $8\times8$ (\cref{fig:ss-bands}a), and the line at X is $0.618\,J$ on the $6\times6$, $8\times8$ and $10\times10$ lattices, free of any state or sampling error."
    (L2810 already explains that the short window does not separate the 0.436 J triplet.)

A10 Γ marker labelled "Goldstone mode" in L2580, L2630, L2727, L2772, while the main text (L802, L846) says Γ carries no weight for a singlet. Use one wording.
    L2630 "open circles at $\Gamma$: Goldstone mode, $\omega=0$, not fitted" → "open circles at $\Gamma$: $S(\Gamma)=0$ for a singlet, not fitted"
    L2580 / L2727 "Goldstone mode, not measured" → "$S=0$ for a singlet, not fitted"
    L2772 "Goldstone: $\omega=0$, not measured." → "$\Gamma$ ($k_z=0$): $S=0$ for a singlet, not fitted."

A11 Bilayer 2×8×8 window. L2684–2686 says t ≤ 0.35 is not used because its norm "has not been established", yet the bilayer figures use it: L2726 ("rank-2 PSD-Prony on the exploratory extension to t ≤ 0.35"), L2580 (full zone (b, c), t ≤ 0.35), and the bilayer-sizes figure. The 2×8×8 operator is at 98.27 % at t = 0.30, so t = 0.35 is below 98 %. Either redraw those panels on t ≤ 0.30, or say they are shown at t ≤ 0.35 as a sensitivity check (state the norm).

A12 Rank-1 offset quoted six ways: 0.1–0.4 J (L694), 0.03–0.17 (L1829, 8×8 square), 0.1–0.5 (L1835, L1954), 0.08–0.18 (L1947), median 0.12–0.35 (L2346, tab:app-methods). Main text should quote the table: L694 "lies $0.1$--$0.4\,J$ higher" → "lies higher, by a median of $0.12$--$0.35\,J$ (\cref{tab:app-methods})". Keep the system-specific numbers in the appendix only.

A13 Window-shift direction is stated three ways: L1937 "the two windows do not differ systematically", L2426 "mostly downward", L2416 square 8×8 "+0.025 (0.25→0.30)". Pick one. Suggest L2426: "the line moves by a median of 0.02–0.15 J, in both directions and within the bootstrap errors."

A14 L3051 "The sign-free states converge within 300–500 iterations to 0.06 % above QMC" — the 8×8 square state is +0.16 % (L2588, L3186). Check which state 0.06 % refers to (6×6?) and say so, or change the number.

A15 L820 "ΔL varies by less than 10 %" — L2536 gives 4.6–5.1 (11 % spread). → "varies by about 10 %". Same line: "a $(1/L$) gap closing" → "a $1/L$ gap closing".

A16 Filter diagonalization is still in the paper (L611, L1801–1830, L1961, L2212, L2689). If FDM stays out (only PSD-Prony rank 2 + symmetric pencil), remove: "and windowed filter diagonalization" and \cite{MandelshtamTaylor1997} in L611; the "Filter diagonalization" subsubsection (L1820–1823) and the FDM numbers in L1826; "and windowed filter diagonalization" in L1961; the FDM entry in tab:budget (L2212); "and filter diagonalization in a window around the line" in L2689.

A17 Optional, Shastry–Sutherland L2813: a "finite-size tower-of-states signature of Néel correlations" at J'/J = 0.72 (plaquette phase, gapped) is odd; with spin-contaminated states, "...consistent with residual Néel correlations or spin contamination of the variational state, rather than a resolved gap" is safer.

---------------------------------------------------------------------------------------------------
## B. Repetition (said 3–9 times; keep the first full statement + one later pointer)

B1  Variance ≤ 1, independent of strings: abstract L95, intro L200, theory L496–505, L561, App L1600–1634, L2255, L2292–2293, L3283, conclusion L963.
    cut L200 ("For the exact propagated Pauli operator, ... number of strings."); cut L561 first sentence; cut L2292–2293 item.
B2  One source site → all momenta: abstract L94, L199, Fig. 1(e), L332, L618, L2242–2244, L2294, conclusion L958.
    cut L618 ("Translation symmetry allows ... to all momenta."); cut L2241–2244 subsubsection; cut L2294 item.
B3  "Low energy does not certify the state" + the α=4, 0.2 %, ⟨S²⟩=0.49, 52–54 % example: L151–152, L386 (last sentence), L781–782, L1229–1231, L1322–1324, L1419, L2981–2983.
    keep L781–782 (results) and L1322–1324 (objective); cut L152, cut last sentence of L386, cut L1419, cut "The spin-contaminated α=4 state on 8×8 ... free contamination test." (L2981–2983).
B4  Negative-frequency weight as a free test: L288, L789, L2983 → keep L288; cut L789.
B5  α=4 RBM misses (π/2,0) by 0.45 J: L784, L3133 (+ conclusion). Keep L784 and L3133; fine.
B6  MPS lacks translation symmetry / large D / 2×10⁴ cost: L335–340, L382–383, L551, L556–558, L933–935, L960–961, L2102, L2249–2251.
    cut L556–558 (repeat of L339–340: RBM has no path, O(αN|F|) ratio, volume-law); cut L2249–2251 subsubsection; conclusion L960–961 can stay (it is the summary).
B7  TDVP drawbacks: L156–160, L534–537, L937, L1974, conclusion L964–965. Keep intro + L534–537; cut L1974 ("In sec:th-why we noted ... keeps the state fixed.").
B8  "Restricted to short and intermediate times": L201, L542, L570, L611 (last sentence). cut L542; cut last sentence of L611 ("Using short-time data also avoids ...").
B9  Separation of truncation / state / sampling errors: abstract L96, L183–184, L540, L2234–2237, L2295. cut L540 ("Ground-state errors, propagation errors, and sampling uncertainty can therefore be assessed separately."); cut L2234–2237 subsection (keep only the parallelization sentence if wanted, moved to L2312).
B10 QMC sign problem / analytic continuation: L142–143, L548–549, L901, L2254, L2787, L3143. cut L548–549 (intro already says it); cut the last caption sentence L3143.
B11 C_iso defined three times: eq:Ciso (L436–442), L619–623, L684. L619–623 → "We use the isotropic correlator of \cref{eq:Ciso} and average signals at momenta related by the point group."; cut L684.
B12 Window-/sampling-limited definition: L644, L696, L1920–1926. cut L696.
B13 Protocol stated twice in a row: L685 and L690 (L690 repeats L638–643). Merge: delete L690 and append to L685: "...; each line is checked against a shorter window, rank 3 and the symmetric matrix pencil, with errors from a bootstrap over tasks (\cref{sec:th-spectra})."
B14 Flip-group idea in theory three times: L381, L470–472, L508–510. cut L381 second sentence ("Pauli strings with the same flip set share ... combined separately"); keep L470–472 and L508–510.
B15 1.95×10⁸ strings / 9.4×10⁵ groups: L518, L1525, L1658, L2112, L2291. cut L2291 sentence ("No contraction-stage truncation is needed, and all 1.95×10⁸ ...").
B16 Appendix "Cost analysis and limitations" (L2230–2312): 2234–2251 and 2285–2295 are cross-references and repeats of the main text. Keep the intro sentence, "Learned signs at small constant cost" with tab:costs (L2253–2282), and "What limits the method" (L2298–2312); cut L2234–2251 and L2285–2295.
B17 Model list: L212, L667–668, Fig. 2 caption. L667 → "We apply PP-NQS to the models of \cref{fig:lattices}; the Shastry--Sutherland model is treated in \cref{app:ss}." (cut L668 or merge).
B18 "+1.1 % training vs +6.6 % check": L1148, L1395, L2969–2970. Keep L1395; L1148 → "On 6$\times$6 its training ends at $+1.1\,\%$ but the saved state checks at $+6.6\,\%$ (\cref{sec:vmc})."; L2969 keep the pointer only.
B19 Trotter breaks SU(2) → C_iso: theory L431–442 and App L1495–1499. Fine, but L435–442 can drop the reasoning and point to \cref{sec:trotter}.
B20 Each appendix opens with "This appendix describes/gives ..." (L1002, L1220, L1453, L1583, L1748, L2232, L2557). Keep where it adds a roadmap; cut the one-liners at L1220, L1748, L2232.

---------------------------------------------------------------------------------------------------
## C. AI-sounding / non-physics phrasing (rewrite)

C1  L141 "No single established method treats all of these regimes without a serious compromise." → "Each established method is limited in at least one of these regimes."
C2  L152 "The ground state needs to be validated by its energy along with its variance and total spin before using it for dynamics study." → cut (B3), or "The state must therefore be checked through its variance and total spin, not its energy alone."
C3  L178 "The correlator itself suggests how to close this gap." → cut; start the paragraph with L179.
C4  L182 "So, the expensive ground-state optimization is completed only once, and ..." → "The ground state is optimized once, and ..."
C5  L204 "However, this separation also permits comparisons ..." → "The separation also permits comparisons ..."
C6  L264 "It resolves the spatial and temporal propagation of spin correlations between sites $j$ and $c$." → cut (filler).
C7  L298 "By preparing NQS-based ground state, $\ket{\psi}$ introduced in \cref{sec:th-gs}, we evaluate" → "With the NQS ground state $\ket\psi$ of \cref{sec:th-gs}, we evaluate"
C8  "particularly" ×4: L128 "particularly revealing", L146 "particularly restrictive", L335 "particularly valuable feature", L355 "particularly valuable". Keep one at most; e.g. L335 → "Exact translation symmetry is an advantage over the matrix-product state (MPS) ansatz." L355 → "This matters most on frustrated lattices, where ..."
C9  L496 "Importantly, this order of summation ..." → "This order of summation ..."
C10 L536 "dynamics,~\cite{Hofmann2022} while" → "dynamics~\cite{Hofmann2022}, while"
C11 L693 "In our study, rank-2 PSD-Prony, ..." → "Rank-2 PSD-Prony, ..."
C12 L784 "Similarly, sign structure matters as well: ... whereas the pair-product state gets it right" → "The sign structure matters too: ... whereas the pair-product state reproduces it"
C13 L783 "Long-range correlations behave the same way:" → "Long-range correlations are similarly invisible in the energy:"
C14 L858 "The bilayer probes two capabilities of PP-NQS beyond the single-layer limit:" → "The bilayer adds two tests:"
C15 L863 "short fitting window--which on the single layer" → "short fitting window, which on the single layer" (or "---")
C16 L904 "Frustration reshapes the excitation spectrum in a characteristic manner: it softens ..." → "Frustration softens ..."
C17 L924 "However, the line at $X$ decreases with frustration" → "The line at $X$ decreases with frustration"
C18 L938 "Thus, NQS is the practically more feasible contraction state for two-dimensional tori, with QMC providing a reference where the model is sign-problem-free." → "On two-dimensional tori the NQS is therefore the cheaper contraction state; where the model is sign-free, QMC remains the reference."
C19 L960 "However, a matrix-product state, which orders ..." → "A matrix-product state, which orders ..., does not have this symmetry."
C20 L1432 "Together, these checks ensure that the state is close to an eigenstate and sufficiently pure in the singlet sector." → "These checks test whether the state is close to an eigenstate and to the singlet sector."
C21 L1822 "a window set by the physics" → "a window around the expected line" (if FDM stays).
C22 L2236 "For the cost it adds one point: the contraction parallelizes trivially." → "The contraction parallelizes trivially:" (if B16 keeps it).
C23 L2353 "so rank 2 is the converged fitting we are using for this study" → "so we use rank 2"
C24 L2436 "cannot be inferred from the isolated 4×4 window bias" → "are not explained by the 4×4 window bias alone"
C25 L1148 missing full stop after "(the saved state checks at $+6.6\,\%$)".
C26 L2970–2972 broken: "...on the independent check\n($+0.162\,\%$ ...);\n($\langle S^2\rangle=0.0030$, var$/N$ 0.039), below the CNN ..." →
    "With the pair product the 6$\times$6 state is $+0.170\,\%$ vs exact \cite{SchulzZimanPoilblanc1996} on the independent check ($+0.162\,\%$ averaged over the last 100 training iterations, \cref{tab:app-nqs}; $\langle S^2\rangle=0.0030$, var$/N$ 0.039), below the CNN of Choo \emph{et al.}~\cite{Choo2019} ($+0.39\,\%$)."

---------------------------------------------------------------------------------------------------
## D. Spelling (APS: American, the rest of the paper already is)
L130 realisations→realizations; L160 favourable→favorable; L226 coloured→colored; L2340 colours→colors; L720 analysed→analyzed;
L901 nearest-neighbour→nearest-neighbor; L937 regulariser→regularizer; L803, L805 centres→centers; L2719 normalising→normalizing;
L1707 relabelling→relabeling. Also L219 sentence starts with "~\cref{sec:theory}" → "\Cref{sec:theory}".
