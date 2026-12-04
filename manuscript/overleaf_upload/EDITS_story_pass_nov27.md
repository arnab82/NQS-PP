# Repetition / wording pass with the story in mind (27 Nov, file of 19:58)

Rule used: a repeated sentence stays if it is a transition, a topic sentence, the payoff of a comparison, or a caption that must
stand alone; it goes only if it repeats something said in the same or the previous paragraph, or adds nothing.
Line numbers = current Nov26-overleaf.tex. Physics/consistency fixes (window rule, L813, L683, L641, L964, L2300, L2809, bilayer
L2684, L3051, rank-1 L694, L2426, Γ captions) are unchanged: see EDITS_review_fixes_nov27_compact.md.

## 1. Keep (withdrawn from the earlier cut list: they carry the story)
- L178 "The correlator itself suggests how to close this gap." — bridge from the problem (contraction) to the idea.
- L200 variance ≤ 1 in the intro — main selling point belongs in the intro.
- L540 "Ground-state errors, propagation errors, and sampling uncertainty can therefore be assessed separately." — payoff of the
  state-vs-operator comparison.
- L542 "The trade-off is ..." — keeps the comparison fair (states the cost of operator evolution).
- L618 "Translation symmetry allows ... to all momenta." — one-line reminder that opens a new subsection.
- L696 "Sampling-limited momenta are reported with their bootstrap errors; for window-limited momenta, the spread of the extraction
  methods is included in the uncertainty." — not a repeat after all: it is the only place that says how the two classes are reported.
- L789 "Negative-frequency spectral weight flags a poor state at no extra cost." — practical takeaway that closes the paragraph.
- L1419 "Energy accuracy alone does not certify the variational state." — topic sentence of the appendix subsection.
- L1974 "In \cref{sec:th-why} we noted ..." — transition that opens the TDVP appendix.
- L3143 caption sentence on the sign problem — the figure's main interpretive point; captions must stand alone.

## 2. Cut (said in the same or previous paragraph, or no content)
- L561: delete only ", and the variance remains bounded as in \cref{eq:m-var}" (the bound and its proof pointer are 55 lines up).
- L611: delete the last sentence "Using short-time data also avoids propagating $W(t)$ to times when its Pauli expansion becomes
  prohibitively large." (L570, two paragraphs up, opens the subsection with exactly this).
- L619–624: the $C_{\rm iso}$ equation is eq:Ciso (L436) again →
  "We use the isotropic correlator $C_{\mathrm{iso}}(\mathbf k,t)$ of \cref{eq:Ciso} and average signals at momenta related by the point group."
- L684 (third $C_{\rm iso}$) → "For the Heisenberg models the two channels are combined into $C_{\mathrm{iso}}$ (\cref{eq:Ciso}); the TFIM uses only $C^{zz}$."
- L685 + L690: two consecutive sentences give the protocol. Merge (end of L685 → "...; each line is checked against a shorter window,
  rank 3 and the symmetric matrix pencil, with errors from a bootstrap over tasks (\cref{sec:th-spectra}); $\Gamma$, where
  $S(\mathbf k)=0$ for a singlet, is not fitted.") and delete L690.
- Appendix "Cost analysis": L2234–2251 ("Separation of time and state", "Exact lattice symmetry") and L2285–2296 ("Relation to earlier
  uses") only point back to the main text. Keep "The contraction parallelizes trivially: tasks share $W(t)$ read-only ..." and change
  L1096 \cref{sec:why-sym} → \cref{sec:th-gs}.
- L2982–2983 (optional): "($t\le0.35$): negative-frequency weight is a free contamination test." → "($t\le0.35$)."

## 3. Rewrite (keep the idea / transition, fix the wording)
- L163: "(\Cref{sec:theory})" → "(\cref{sec:theory})".
- L182: "So, the expensive ground-state optimization is completed only once, and the same stored operator can subsequently be
  evaluated with independent Monte Carlo samples." → "The ground state is therefore optimized only once, and the stored operator is
  then evaluated with independent Monte Carlo samples."
- L204: "However, this separation also permits" → "This separation also permits" (no contrast with the previous sentence).
- L298: "By preparing NQS-based ground state, $\ket{\psi}$ introduced in \cref{sec:th-gs}," → "With the NQS ground state $\ket{\psi}$ of \cref{sec:th-gs},"
- L335: "The ability of the RBM wavefunction to preserve translational symmetry is a particularly valuable feature compared to the more
  commonly used matrix-product state (MPS) ansatz." → "Exact translation symmetry is an advantage of the RBM over the more commonly
  used matrix-product state (MPS) ansatz."
- L381: keep as the first, forward-looking mention of flip groups, but shorten →
  "This ratio structure makes the contraction affordable: the network is evaluated once per group of strings with the same flip set
  and per sample, not once per string (\cref{sec:th-contract})."
- L496: "Importantly, this order of summation" → "This order of summation"
- L536: "the dynamics,~\cite{Hofmann2022} while" → "the dynamics~\cite{Hofmann2022}, while"
- L548–549: keep the story (why not QMC dynamics), but make it lead to the contraction argument →
  "For sign-free bipartite magnets, valence-bond QMC provides numerically exact ground-state data~\cite{Sandvik2005}, but its dynamics
  is available only in imaginary time, and the continuation to real frequency is ill-conditioned~\cite{JarrellGubernatis1996,Shao2017}.
  Contracting the real-time $W(t)$ with a QMC state would avoid the continuation, but only on lattices without a sign problem~\cite{TroyerWiese2005}."
- L556–558: this is the payoff of the "alternative contractions" comparison, so keep it but drop what L335–340 already say →
  "An RBM has no one-dimensional path, and its amplitude ratios cost $\mathcal{O}(\alpha N|F|)$ wherever the flipped sites lie, while
  translation symmetry and point-group projection fix its spatial quantum numbers (\cref{sec:th-gs})."
- L693: "In our study, rank-2 PSD-Prony" → "Rank-2 PSD-Prony"
- L783: "Long-range correlations behave the same way:" → "Long-range correlations are similarly invisible in the energy:"
- L784: "Similarly, sign structure matters as well:" → "The sign structure matters too:"; "gets it right" → "reproduces it"
- L858: "The bilayer probes two capabilities of PP-NQS beyond the single-layer limit: it must resolve" → "The bilayer adds two tests: PP-NQS must resolve"
- L863: "window--which ... $+0.14\,J$--and" → "window, which ... $+0.14\,J$, and"
- L904: "Frustration reshapes the excitation spectrum in a characteristic manner: it softens" → "Frustration softens"
- L924: "However, the line at $X$ decreases" → "The line at $X$ decreases" (the sentence does not contrast with the previous one).
  If you want a transition from the 10×10 discussion, use "Across the three couplings, the line at $X$ decreases with frustration, ..."
- L938: "Thus, NQS is the practically more feasible contraction state for two-dimensional tori, with QMC providing a reference where the
  model is sign-problem-free." → "On two-dimensional tori the NQS is therefore the cheaper contraction state; where the model is
  sign-free, QMC remains the reference."
- L960: "However, a matrix-product state, which orders" → "A matrix-product state, by contrast, orders the sites along a one-dimensional path and does not have this symmetry."
- L1148: missing full stop → "... ends at $+1.1\,\%$, but the saved state checks at $+6.6\,\%$ (\cref{sec:vmc})."
- L1432: "Together, these checks ensure that the state is close to an eigenstate and sufficiently pure in the singlet sector." →
  "These checks test whether the state is close to an eigenstate and to the singlet sector."
- L1822: "a window set by the physics," → "a window around the expected line,"
- L2353: "so rank 2 is the converged fitting we are using for this study." → "so we use rank 2."
- L2436: "therefore cannot be inferred from the isolated $4\times4$ window bias." → "are therefore not explained by the $4\times4$ window bias alone."
- L2970–2972: broken sentence → "... on the independent check ($+0.162\,\%$ averaged over the last 100 training iterations,
  \cref{tab:app-nqs}; $\langle S^2\rangle=0.0030$, var$/N$ 0.039), below the CNN of Choo \emph{et al.}~\cite{Choo2019} ($+0.39\,\%$)."
- Spelling (APS, American): L130 realisations, L160 favourable, L226 coloured, L720 analysed, L803/805 centres, L901 neighbour,
  L937 regulariser, L1707 relabelling, L2340 colours, L2719 normalising.
