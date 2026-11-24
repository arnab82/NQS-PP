# MPS sampling and contraction, step by step (for the PP-NQS primer, section 7)

Grounded in `benchmarks/cluster_dmrg_8x8/mps_sample_contract.jl` (the PP-MPS timing runs) and `src/pp_nqs_lib.jl` (the RBM side).

## 7.4 The MPS and its amplitudes

The DMRG ground state is a matrix product state on the N sites taken in snake order (row by row, odd rows reversed):

```latex
\psi(\sigma)=A^{[1]\sigma_1}A^{[2]\sigma_2}\cdots A^{[N]\sigma_N},\qquad A^{[k]\sigma_k}\in\mathbb C^{D_{k-1}\times D_k},\ D_0=D_N=1
```

Each amplitude is a product of N matrices of size at most D × D. On 8×8 the paper uses D = 2000.

**Step 1: environments.** For a fixed configuration σ, build the prefix row vectors and suffix column vectors once:

```latex
L_0=1,\quad L_k=L_{k-1}A^{[k]\sigma_k};\qquad R_{N+1}=1,\quad R_k=A^{[k]\sigma_k}R_{k+1}
```

Then ψ(σ) = L_k R_{k+1} for every k. Building all L_k and R_k costs O(N D²) per sample (a row vector times a D × D matrix is D² operations).

## 7.5 Perfect sampling (no Markov chain)

**Step 2: bring the MPS to right-canonical form**, so that for every site k > 1

```latex
\sum_{s}A^{[k]s}A^{[k]s\,\dagger}=\mathbb 1_{D_{k-1}}
```

**Step 3: why this gives the marginals for free.** With right-canonical tensors, summing |ψ|² over all spins to the right of site k collapses the right part to the identity:

```latex
\sum_{\sigma_{k+1},\dots,\sigma_N}|\psi(\sigma)|^2=\big\|L_{k-1}A^{[k]\sigma_k}\big\|^2=\|L_k\|^2
```

**Step 4: sample site by site.** Draw σ₁ with probability ‖A^{[1]σ₁}‖², then for k = 2 … N draw σ_k from the conditional

```latex
p(\sigma_k\mid\sigma_1,\dots,\sigma_{k-1})=\frac{\big\|L_{k-1}A^{[k]\sigma_k}\big\|^2}{\|L_{k-1}\|^2},\qquad L_k=L_{k-1}A^{[k]\sigma_k}
```

The product of the conditionals is exactly |ψ(σ)|² (the denominators telescope). Each sample costs O(N D² d) with d = 2, and samples are **independent**: no burn-in, no autocorrelation (Ferris & Vidal 2012). For S^z_tot = 0 the U(1)-symmetric MPS only allows sectors that end at zero magnetisation.

## 7.6 The PP estimator with MPS amplitude ratios

**Step 5: the same estimator as PP-NQS.**

```latex
C_j(t)=\mathbb E_{\sigma\sim|\psi|^2}\big[K_j(\sigma)\big],\qquad K_j(\sigma)=\sum_{S\in W(t)}c_S(t)\,\epsilon_S(\sigma)\,\frac{\psi(\sigma\oplus F_S\oplus j)}{\psi(\sigma)}
```

F_S is the set of sites where S has X or Y (the flips), ε_S(σ) = (−i)^{n_Y} Π_{q∈Y∪Z} σ_q is a sign/phase read off σ, and ⊕ j adds the flip of the probe operator at site j (xx channel; for zz the probe only multiplies by σ_j, no flip). Strings with the same flip set share one amplitude ratio, so the sum is organised by **flip groups**.

**Step 6: zz channel, one ratio per flip group.** If F spans chain sites a … b (first and last flipped site in snake order):

```latex
\psi(\sigma\oplus F)=L_{a-1}\Big[\prod_{k=a}^{b}A^{[k](\sigma\oplus F)_k}\Big]R_{b+1}
```

Cost (b − a + 1) D². In 2D a compact flip set covers two or three lattice rows, i.e. tens of chain sites: b − a + 1 ~ 2L–3L.

**Step 7: xx channel, one ratio per flip group and target site j.** Build the flipped prefix and suffix vectors once per group:

```latex
f_{a-1}=L_{a-1},\quad f_k=f_{k-1}A^{[k](\sigma\oplus F)_k}\ (k\ge a);\qquad g_{b+1}=R_{b+1},\quad g_k=A^{[k](\sigma\oplus F)_k}g_{k+1}\ (k\le b)
```

then for every j

```latex
\psi(\sigma\oplus F\oplus j)=f_{j-1}\,A^{[j](\sigma\oplus F\oplus j)_j}\,g_{j+1}
```

Cost O((N + n_j) D²) per group, where n_j is the number of target sites evaluated.

**Step 8: the RBM ratio, for comparison.** With θ_h(σ) = b_h + Σ_q W_hq σ_q, flipping the sites in F changes each angle by a short sum:

```latex
\theta_h(\sigma\oplus F)=\theta_h(\sigma)-2\sum_{q\in F}W_{hq}\sigma_q,\qquad \frac{\psi(\sigma\oplus F)}{\psi(\sigma)}=e^{-2\sum_{q\in F}a_q\sigma_q}\prod_{h=1}^{M}\frac{\cosh\theta_h(\sigma\oplus F)}{\cosh\theta_h(\sigma)}
```

(times the change of the fixed Marshall sign, (−1) to the number of flipped up-spins on sublattice A). Cost O(M |F|) with M = αN hidden units and |F| ≤ w (×|G| for a projected state). For 8×8, α = 8, w = 8: about 10⁴ operations, against N D² ≈ 64 × 4×10⁶ ≈ 10⁸ for the MPS.

**Step 9: the cost ratio.** Both methods do the same number of flip groups (set by W(t)), so

```latex
\frac{\text{cost}_{\rm MPS}}{\text{cost}_{\rm RBM}}\simeq\frac{(b-a+1)\,D^2}{|G|\,M\,|F|}\sim\frac{D^2}{|G|\,\alpha\,w}\approx\frac{4\times10^6}{8\cdot8\cdot8}\approx8\times10^3
```

measured: 1.9×10⁴ (t = 0.05) to 2.7×10⁴ (t = 0.30) per sample per step; 1.7 core-s per string group. Since D must grow exponentially with L for a fixed accuracy (area law across a cut of length 2L), the ratio grows with system size, while the RBM cost per ratio is polynomial in N.

## 7.7 The other MPS route: W(t) as a matrix-product operator

Instead of sampling, W(t) can be written as an MPO and contracted exactly, ⟨ψ|W(t)σ_j|ψ⟩, at cost O(N D² χ_W d²) for MPO bond dimension χ_W. W(t) has ~10⁸ strings on 8×8 at t = 0.30, so χ_W is huge; Ref. CAMPS-PP therefore truncated the MPS to D ≤ 1200 and dropped strings with |c| < 10⁻³–5×10⁻³ before building the MPO, then extrapolated in the discarded weight. PP-NQS keeps every string of W(t).
