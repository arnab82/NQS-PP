# Sign-structure edits — everything in one place, in manuscript order (2026-11-22)

This file replaces `pp_sign_mechanism.tex`, `fig_marshall_edits.tex`, `frustration_sign_framing.tex` and `SIGN_EDITS_CHECKLIST.md`.
For each step: go to the section, search for the **Find** text, then do the **Action** with the **Paste** text.

## STATUS after your Nov-22 save (18:17) and the de-duplication check

**Already in the file:** step 1 (Theory, your wording), step 3 (Discussion, your wording), step 5 (Sign structure subsubsection), step 6 (frustration paragraphs), the schematic figure, the Trotter fix.

**Still to paste:** steps 4, 7, 9, 10, 11 (and 2 optional, 12 only if J2 = 0.3 goes in).
**Do NOT paste step 8** — the same-α result (0.33 → 1.48 / 1.45 %) is already in the Sign-structure subsubsection and in the Discussion.

**De-duplication.** The same numbers (1.27 % exact, 0.33 % RBM, 1.14 % α = 8 × PP, the 0.45 J miss) now appear in five places.
Keep them in three: the Discussion (main-text claim), the appendix Sign-structure subsubsection (mechanism and same-α test) and the
appendix *Ansatz, symmetry, and sign structure* paragraph with fig:app-marshall and the table (the evidence). Trim the other two:

**T1. Theory › Neural-network ground states.** Find
`The pair-product determinant carries an RVB sign structure, initialized from a d-wave projected BCS state and optimized jointly with the RBM. On $4\times4$, the projected pair product alone agrees with the exact ground-state sign on $95.1\,\%$ of the exact probability weight. After correction by the RBM, the full state assigns $1.14\,\%$ of its weight to Marshall-violating configurations, close to the exact $1.27\,\%$, compared with $0.33\,\%$ for an RBM without the pair product.`
replace by
```latex
The pair-product determinant carries an RVB sign structure, initialized from a d-wave projected BCS state and optimized jointly with the RBM, which corrects its remaining sign errors (\cref{sec:pp-factor,fig:app-marshall}).
```

**T2. Appendix › Learned signs at small constant cost.** Find
`There, $1$--$2\,\%$ of the probability weight lies on configurations with the opposite sign: $1.27\,\%$ in the exact $4\times4$ ground state and $1.8\,\%$ in the $10\times10$ band state. Although small, this component affects weak spectral features: on $4\times4$, an RBM assigning only $0.33\,\%$ to this sector misses the weak $(\pi/2,0)$ line by $0.45\,J$ despite having a comparable energy (\cref{fig:app-marshall}).`
replace by
```latex
There, $1$--$2\,\%$ of the probability weight carries the opposite sign, a small component that nevertheless controls weak spectral lines (\cref{fig:app-marshall}).
```

**T3. Same subsection, next paragraph.** Delete the sentence
`In PP-NQS the sign structure is represented variationally, which transfers the difficulty from a Monte Carlo sign problem to the optimization of the wavefunction.`
(the new paragraphs above it say this, and the Theory section says it again), and in the next sentence replace
`Four ingredients contribute, and their costs are summarized in \cref{tab:costs}.` by `Four ingredients of the ansatz contribute, and their costs are summarized in \cref{tab:costs}.`

**T4. Appendix › Sign structure subsubsection (wording fix).** Find `With each state normalized separately, adding the RBM reduces` and replace by
`Evaluated with the probability weights of the full state, adding the RBM reduces`.
(The 3.6 % uses the full state's weights; normalized on its own, the pair product alone puts 48 % of its own weight on Marshall-violating configurations.)

**T5 (optional). Discussion › Symmetry on frustrated lattices.** `At $J_2=0.5$ projection does not produce the frustrated sign structure beyond 16 sites; the pair product does.`
repeats the previous paragraph; delete it, or keep it if you want the symmetry paragraph to close the point.

**Schematic (already pasted), two fixes:**
- caption (a): find `at source site $c$ grows with time source.` and replace by `grows in time from the source site $c$.`
- `fig:schematic` is never cited. In Theory › Contraction with the neural-network state, find
  `Once $W(t)$ has been propagated, the remaining task is to contract it with the variational ground state.` and replace by
  `Once $W(t)$ has been propagated, the remaining task is to contract it with the variational ground state (\cref{fig:schematic}).`

---

**Before you start:** upload `overleaf_upload/figures/appendix/fig_marshall.pdf` (new two-column version) to the Overleaf folder `appendix/`.

---

## 1. Theory › Neural-network ground states   ✅ DONE (your wording) — then trim with T1

**Find:**
`At $J_2/J_1=0.5$, we set $s_0=1$ and multiply the complex RBM by a variational pair-product factor, so that the sign structure is learned without imposing the Marshall rule~\cite{Nomura2017,NomuraImada2021}.`

**Action:** add after it.

**Paste:**
```latex
The determinant is the amplitude of a superposition of pairings of up with down spins (a Gutzwiller-projected BCS wavefunction), whose sign changes under spin exchange through the antisymmetry of the determinant; it is initialized in the d-wave form~\cite{Hu2013} and trained together with the RBM, which corrects its sign where it is wrong.
On 4$\times$4 the pair product alone already has the sign of the exact ground state on $95\,\%$ of the exact weight, and the product reproduces the weight of the exact state on Marshall-violating configurations ($1.14$ against $1.27\,\%$, compared with $0.33\,\%$ for an RBM without the pair product; \cref{sec:pp-factor}).
```

---

## 2. Results › Frustrated Heisenberg models  *(optional)*

**Find:** `For the frustrated models, sign-free QMC is unavailable.`

**Action:** replace by.

**Paste:**
```latex
For the frustrated models, sign-free QMC is unavailable, also at $J_2/J_1=0.2$, where the ground state keeps the Marshall sign but the Hamiltonian does not.
```

---

## 3. Discussion › paragraph "Ground-state acceptance"   ✅ DONE (your wording)

**Find:**
`... whereas the $\alpha=8$ pair-product state reproduces the violation (1.14\,\%) and every line within 0.05\,$J$.`

**Action:** add after it.

**Paste:**
```latex
The pair product, not the larger $\alpha$, supplies this sign: at the same $\alpha=4$ it raises the violating weight from 0.33 to 1.45\,\%, and the $10\times10$ band state keeps 1.8\,\%.
```

---

## 4. Discussion › same paragraph

**Find:** `At $J_2=0.2$ all states, exact and trained, obey the Marshall sign (\cref{fig:app-marshall}).`

**Action:** replace by.

**Paste:**
```latex
At $J_2=0.2$ and $0.3$ all states, exact and trained, obey the Marshall sign, including pair products trained without the prior and the sampled 8$\times$8 band states (\cref{fig:app-marshall}).
```

---

## 5. Appendix › Neural-network ground state construction › RBM × pair product   ✅ DONE in Nov-22 (your wording) — one fix needed:

**Fix:** in the factor-ablation paragraph, find `With each state normalized separately, adding the RBM reduces` and replace by `Evaluated with the probability weights of the full state, adding the RBM reduces`. (The 3.6 % is measured with the full state's weights; normalized on its own, the pair product alone puts 48 % of its own weight on Marshall-violating configurations, because its |ψ|² differs strongly from the full state's, fidelity 0.21.)

Original text, for reference:

**Find:** `The boundary condition affects only the initial state, since any $\phi$ indexed by displacement classes gives a translation-invariant factor.`
(last sentence of `\subsubsection{Initialization}`, just before `\subsubsection{Fast updates}`)

**Action:** add after it (a new subsubsection).

**Paste:**
```latex
\subsubsection{Sign structure}
The two factors represent the sign in different ways.
In the RBM, the phase of $\pr(\sigma)$ is a sum of contributions $\arg\cosh\theta_h(\sigma)$, each a function of a single linear combination $\theta_h$ of the spins.
In the pair product, $s(\sigma)\det\mathcal F(\sigma)$ is the amplitude of a Gutzwiller-projected BCS state, a superposition of pairings of up with down spins with amplitudes $f$ (singlets when $f(x,y)=f(y,x)$); exchanging two spins changes its sign through the antisymmetry of the determinant.
No sublattice structure is imposed on $\phi$, so the Marshall rule is not built into the product.
The d-wave initialization starts from the projected BCS state that describes the $J_1$--$J_2$ model near $J_2/J_1=0.5$~\cite{Hu2013}, and $\phi$ and the RBM are then trained together without a sign prior ($s_0=1$).
On 4$\times$4, the exact ground state puts $1.27\,\%$ of its weight on configurations with the sign opposite to the Marshall sign.
The projected $\alpha=4$ RBM puts only $0.33\,\%$ there, whereas the same RBM multiplied by the pair product puts $1.45\,\%$ there (with spin parity, at a comparable energy, $+0.32$ against $+0.28\,\%$), and the $\alpha=8$ product $1.14\,\%$ (\cref{tab:app-ansatz,fig:app-marshall}).
The departure from the Marshall rule therefore comes from the pair product rather than from the size of the RBM.
Switching off one factor of the trained $\alpha=8$ product shows how the sign is shared.
The projected pair product alone has the sign of the exact ground state on $95.1\,\%$ of the exact weight, including the Marshall part, for which no prior is used; the projected RBM alone agrees on $48\,\%$, i.e., it carries no sign information by itself; the product agrees on $99.97\,\%$.
Under the weights of the product, the RBM lowers the Marshall-violating weight of the pair product from $3.6\,\%$ to $1.1\,\%$, close to the exact $1.27\,\%$: the pair product supplies the sign structure, and the RBM corrects it where it is wrong.
```

---

## 6. Appendix › Cost analysis and limitations › Learned signs at small constant cost   ✅ DONE in Nov-22

**Find:** `Exchange or geometric frustration introduces a sign problem in QMC~\cite{TroyerWiese2005}.`

**Action:** add after it.

**Paste:**
```latex
In the spin basis, antiferromagnetic $J_2$ bonds connect sites on the same sublattice, so the Marshall sublattice rotation that makes the $J_1$ off-diagonal matrix elements non-positive cannot do so for the $J_2$ terms. Conventional QMC in this basis therefore encounters a sign problem for every $J_2>0$, even when the ground-state sign remains Marshall-like, as it does on the lattices studied here at $J_2/J_1=0.2$ and $0.3$ (\cref{fig:app-marshall}).

PP-NQS does not sample signed weights. Configurations are drawn from the positive distribution $|\psi|^2$, while the phases of $\psi$ and the Pauli-string coefficients are evaluated deterministically within each local estimator. The variance bound of \cref{prop:var} therefore remains valid in the frustrated regime. Frustration instead makes ground-state preparation more demanding: the variational ansatz must represent a sign structure that remains close to the Marshall rule at weak frustration and departs from it near $J_2/J_1=0.5$, where $1$--$2\,\%$ of the weight carries the opposite sign ($1.27\,\%$ on the exact $4\times4$ ground state, $1.8\,\%$ on the $10\times10$ band state), enough to shift a weak line by $0.45\,J$ when it is missed (\cref{fig:app-marshall}).
```

---

## 7. Appendix › NQS ground states: training and convergence › *Ansatz, symmetry, and sign structure* (J2 = 0.5 paragraph)

**Find:** `Its $6\times6$ counterpart gives $\langle s\rangle_M=0.979(1)$ and a violating weight of $1.05(5)\,\%$.`

**Action:** add after it.

**Paste:**
```latex
The $10\times10$ band state gives $\langle s\rangle_M=0.964(2)$ and a violating weight of $1.81(8)\,\%$, with the violating configurations spread evenly over the sample blocks; no exact reference exists at this size.
```

---

## 8. Same paragraph, its end   ⛔ SKIP (already in the Sign-structure subsubsection and the Discussion)

**Find:** `The relevant difference is therefore not apparent from the energy or $\langle S^2\rangle$ alone, but is visible in the fidelity and sign structure.`

**Action:** add after it.

**Paste:**
```latex
The difference comes from the pair product, not from the larger $\alpha$: at the same $\alpha=4$, multiplying the projected RBM by the pair product raises the violating weight from $0.33$ to $1.48\,\%$ ($\langle s\rangle_M=0.9694$), and to $1.45\,\%$ ($0.9711$) with spin parity, at an energy ($+0.32\,\%$) comparable to that of the RBM alone.
```

---

## 9. Next paragraph (the J2 = 0.2 one)

**Find:** from `For the sampled $6\times6$ band state, $\langle s\rangle_M=0.9999$, and no Marshall-violating configurations were observed among 40\,000 samples.` up to the end of the paragraph, `... the physically relevant departure from that rule must be represented explicitly.`

**Action:** replace by.

**Paste:**
```latex
For the sampled band states, $\langle s\rangle_M=0.9999$ on $6\times6$ and $0.9996$ on $8\times8$, and no Marshall-violating configurations were observed among 40\,000 samples of either.
The same holds at $J_2=0.3$: the exact $4\times4$ ground state has $\langle s\rangle_M=1.00000$, the $\alpha=8$ state with the Marshall prior reaches fidelity 0.99995, a pair-product state trained without the prior recovers the Marshall sign by itself ($\langle s\rangle_M=0.99980$, fidelity 0.9991), and the sampled $8\times8$ band state shows no violating configuration ($\langle s\rangle_M=0.9994$).
Thus, on the lattices examined here, the Marshall prior is consistent with the ground-state sign structure at $J_2=0.2$ and $0.3$, whereas at $J_2=0.5$ the physically relevant departure from that rule must be represented explicitly.
```

---

## 10. Same section, the figure `fig:app-marshall`

**Find:** the whole block from `\begin{figure}[t]` (the one with `\includegraphics[width=0.8\linewidth]{appendix/fig_marshall.pdf}`) to its `\end{figure}`.

**Action:** replace the whole block by.

**Paste:**
```latex
\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{appendix/fig_marshall.pdf}
\caption{Sign structure of the $J_1$--$J_2$ states relative to the Marshall sign $M(\sigma)=(-1)^{N_\uparrow^A}$.
(a--c)~Probability-weighted distribution of the phase difference $|\phi(\sigma)|=|\arg\psi(\sigma)-\arg M(\sigma)|$, after removal of the global phase, at (a)~$J_2=0.2$, (b)~$J_2=0.3$ and (c)~$J_2=0.5$; $|\phi|=0$ is the Marshall sign and $|\phi|=\pi$ the opposite sign.
The $4\times4$ distributions are evaluated over the complete basis; the $6\times6$, $8\times8$ and $10\times10$ band states are sampled from $|\psi|^2$ (40\,000 samples each).
(d)~Weight with $|\phi|>\pi/2$, on configurations whose sign is opposite to the Marshall sign. Hatched bars denote sampled states, with errors from 20 sample blocks; values shown as $0.00\,\%$ are below $0.005\,\%$, and no violating configuration was found among the samples of the $6\times6$ and $8\times8$ states at $J_2=0.2$ and $0.3$.}
\label{fig:app-marshall}
\end{figure*}
```

---

## 11. Same section, the table `tab:app-ansatz` (four small edits)

**11a.** Find `& $\alpha=4$, C$_{4v}$ $\times$ pair product & $+0.683\,\%$ & 0.443 & 0.0357 & 0.9901 & -- \\` and replace the final `--` by `0.9694`.

**11b.** Find `& $\alpha=4$, C$_{4v}$ $\times$ pair product $\times$ spin parity & $+0.319\,\%$ & 0.162 & 0.0142 & 0.9929 & -- \\` and replace the final `--` by `0.9711`.

**11c.** Find `$J_1$--$J_2$ 4$\times$4, $J_2=0.5$ & $\alpha=8$, no projection & $+0.72\,\%$ & -- & -- & -- & -- \\` and paste **before** it:
```latex
$J_1$--$J_2$ 4$\times$4, $J_2=0.2$ & $\alpha=8$, C$_{4v}$, Marshall prior & $+0.0004\,\%$ & 0.0004 & $<10^{-4}$ & 1.0000 & 1.00000 \\
 & $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.077\,\%$ & 0.065 & 0.0012 & 0.9990 & 0.99998 \\
 & exact ground state & 0 & 0 & 0 & 1 & 1.00000 \\
\midrule
$J_1$--$J_2$ 4$\times$4, $J_2=0.3$ & $\alpha=8$, C$_{4v}$, Marshall prior & $+0.004\,\%$ & 0.0036 & 0.0002 & 0.99995 & 0.99998 \\
 & $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.060\,\%$ & 0.044 & 0.0009 & 0.9991 & 0.99980 \\
 & exact ground state & 0 & 0 & 0 & 1 & 1.00000 \\
\midrule
```

**11d.** Find `& $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.170\,\%$ & 0.039 & 0.0030 & -- & 0.979(1) \\` and paste **after** it:
```latex
\midrule
$J_1$--$J_2$ 10$\times$10, $J_2=0.5$ & $\alpha=8$, C$_{4v}$ $\times$ pair product & $+0.240\,\%$ & 0.060 & 0.019 & -- & 0.964(2) \\
```

**11e.** In the table caption, find `6$\times$6 against \cite{SchulzZimanPoilblanc1996}).` and replace by
`6$\times$6 against \cite{SchulzZimanPoilblanc1996}, 10$\times$10 against \cite{NomuraImada2021}; $\langle s\rangle_M$ on 10$\times$10 from 40\,000 samples).`

---

## 12. Only if the J2 = 0.3 bands go into the paper

Two sentences say the Marshall prior is used "at $J_2/J_1=0.2$": in **Theory › Neural-network ground states** (`For the $J_1$--$J_2$ model at $J_2/J_1=0.2$ and the Shastry--Sutherland model ...`) and in **Appendix › RBM** (`For the $J_1$--$J_2$ model at $J_2/J_1=0.2$, the Marshall sign is retained as a prior ...`). Change `$J_2/J_1=0.2$` to `$J_2/J_1=0.2$ and $0.3$` in both. Otherwise leave them.
