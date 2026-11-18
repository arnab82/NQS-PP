# PP-NQS with point-group-projected RBMs: theory, step by step

This note derives every formula used by the production code, in one notation, and points to the function that
implements it. `tutorial_nqs.md` is the gentler introduction (RBM, VMC, sampling, first PP-NQS runs).

**Units.** The code works with Pauli operators, H = Σ_b J_b (X_aX_b + Y_aY_b + Z_aZ_b) = 4 Σ_b J_b S_a·S_b, so Pauli
energies are 4× the spin (S·S) energies and Pauli frequencies are 4× spin frequencies. Bands are reported in J (S·S
units, ω_Pauli/4). Spins σ_q = ±1 are Z eigenvalues; S^z_tot = 0 throughout.

---

## 1. The variational state

### 1.1 Translation-symmetric RBM (`code/nqs_core.jl`: `RBM`, `SymRBM`, `expand!`)

For N spins and M = αN hidden units,

$$
\psi_{\rm RBM}(\sigma) = s(\sigma)\, \exp\Big(\sum_q a_q\sigma_q\Big) \prod_h \cosh\theta_h(\sigma), \qquad \theta_h(\sigma) = b_h + \sum_q W_{hq}\sigma_q,
$$

with an optional fixed sign s(σ) (the Marshall sign (−1)^{#up on sublattice A} for bipartite lattices; s ≡ 1 for the
triangular lattice). Parameters may be complex: their phases learn the sign structure beyond s(σ).
`SymRBM` ties the parameters by translations: α·m filters f_k (one weight per site of the cluster, m = basis sites)
generate all hidden units by translation, W_{(k,T),q} = f_k(T⁻¹q), so ψ_RBM(Tσ) = ψ_RBM(σ) exactly (momentum Γ).

### 1.2 Point-group projection (`code/projected.jl`: `pstate`, `plog`, `pweights`)

Let G be the point group of the cluster about a site (C4v, |G| = 8, on the square and bilayer; C6v, |G| = 12, on the
triangular lattice), acting on configurations by (gσ)_{g(q)} = σ_q. For a one-dimensional irrep with characters χ(g),

$$
\psi_P(\sigma) = \sum_{g\in G} \chi(g)\, \psi_{\rm RBM}(g\sigma).
$$

**Claim.** ψ_P transforms in the irrep: ψ_P(hσ) = χ(h) ψ_P(σ) for every h ∈ G (real one-dimensional characters).
*Proof.* ψ_P(hσ) = Σ_g χ(g) ψ_RBM(g h σ). Substitute g′ = g h: χ(g) = χ(g′h⁻¹) = χ(g′) χ(h⁻¹), so
ψ_P(hσ) = χ(h⁻¹) Σ_{g′} χ(g′) ψ_RBM(g′σ) = χ(h⁻¹) ψ_P(σ), and χ(h⁻¹) = χ(h) because χ(h) = ±1. ∎
Combined with the translation symmetry of ψ_RBM, ψ_P lies in one irrep of the full space group. The ground states
used here are all in A1 (χ ≡ 1): 4×4 J1–J2 J2 = 0.5, 4×4 triangular, 4×4 bilayer, checked against exact diagonalization
(`PG_CHARS=auto`).

Numerically, per configuration the code stores L_g = log ψ_RBM(gσ) + log χ(g) (sign as iπ) and

$$
\log\psi_P(\sigma) = L_{\max} + \log\sum_g e^{L_g - L_{\max}}, \qquad w_g(\sigma) = \frac{\chi(g)\,\psi_{\rm RBM}(g\sigma)}{\psi_P(\sigma)} = e^{L_g - \log\psi_P}, \qquad \sum_g w_g = 1.
$$

### 1.3 Ratios after flipping a set F (`ratio`, `pratio`)

Flipping the spins in F changes θ_h → θ_h + d_h with d_h = −2 Σ_{q∈F} W_hq σ_q, so for the plain RBM

$$
\frac{\psi_{\rm RBM}(\sigma\oplus F)}{\psi_{\rm RBM}(\sigma)} = \frac{s(\sigma\oplus F)}{s(\sigma)}\, \exp\Big(-2\sum_{q\in F} a_q\sigma_q\Big) \prod_h \frac{\cosh(\theta_h + d_h)}{\cosh\theta_h}.
$$

For the projected state, g maps F to g(F) in gσ, hence

$$
\frac{\psi_P(\sigma\oplus F)}{\psi_P(\sigma)} = \sum_g w_g(\sigma)\, \frac{\psi_{\rm RBM}(g\sigma \oplus g(F))}{\psi_{\rm RBM}(g\sigma)} \tag{1}
$$

### 1.4 Ratios without transcendental functions (`ptables`, `ρof`, `flogratio`, `flip_logratio!`)

Write ρ_h = e^{θ_h}/(e^{θ_h} + e^{−θ_h}) = 1/(1 + e^{−2θ_h}). Then

$$
\frac{\cosh(\theta + d)}{\cosh\theta} = \frac{e^{\theta}e^{d} + e^{-\theta}e^{-d}}{e^{\theta} + e^{-\theta}} = \rho\, e^{d} + (1 - \rho)\, e^{-d}, \tag{2}
$$

$$
\tanh(\theta + d) = \frac{\rho\, e^{d} - (1 - \rho)\, e^{-d}}{\rho\, e^{d} + (1 - \rho)\, e^{-d}}. \tag{3}
$$

Because e^{±d_h} = Π_{q∈F} e^{∓2W_hq σ_q}, both follow from the state-independent tables e^{−2W} and e^{+2W} (built once
per parameter update) and ρ_h (cached per g, updated after an accepted move): a few complex multiplications per hidden
unit instead of two log-cosh evaluations. The product over h is accumulated in blocks of 64 with one logarithm per
block, so it neither overflows nor underflows. Tested against the log-cosh path to 1e-13 (`test/test_fast_kernels.jl`).

---

## 2. Sampling and local estimators

### 2.1 Metropolis (`psample`)

Exchange moves (one up and one down spin) keep S^z_tot = 0; acceptance min(1, |ψ_P(σ′)/ψ_P(σ)|²) uses (1)–(2). One
chain per thread, burn-in, thinning by sweeps of N moves.

### 2.2 Local energy (`plocal_energy`)

For a bond (a, b) with coupling J, (XX + YY + ZZ)|σ⟩ = |σ⟩ if σ_a = σ_b and 2|σ ⊕ {a,b}⟩ − |σ⟩ otherwise, so

$$
E_{\rm loc}(\sigma) = \sum_b J_b \begin{cases} 1, & \sigma_a = \sigma_b,\\ -1 + 2\,\dfrac{\psi_P(\sigma\oplus\{a,b\})}{\psi_P(\sigma)}, & \sigma_a \ne \sigma_b. \end{cases}
$$

### 2.3 Total spin (`ps2_local`)

S² = Σ_ij S_i·S_j = Σ_ij [S^z_i S^z_j + ½(S^+_i S^-_j + S^-_i S^+_j)]. In the S^z = 0 sector the S^z part vanishes;
the i = j terms give ½(S^+S^- + S^-S^+) = ½ per site; and ⟨σ|S^+_i S^-_j|ψ⟩ (i ≠ j) is non-zero only when σ_i = ↑,
σ_j = ↓, where it equals ψ(σ with i, j exchanged). Hence the exact all-pairs local estimator

$$
S^2_{\rm loc}(\sigma) = \frac{N}{2} + \sum_{i:\,\sigma_i=\uparrow}\ \sum_{j:\,\sigma_j=\downarrow} \frac{\psi(\sigma^{ij})}{\psi(\sigma)}, \qquad \langle S^2\rangle = \mathbb{E}_{\sigma\sim|\psi|^2}\big[S^2_{\rm loc}\big].
$$

For ψ_P, insert (1): g is a bijection that maps the up (down) sites of σ to the up (down) sites of gσ, so the double
sum for the g-term is the plain-RBM all-pairs sum at gσ, weighted by w_g. With (2) the pair ratio is a product of
ρ_h e^{−2W_hi} e^{+2W_hj} + (1 − ρ_h) e^{+2W_hi} e^{−2W_hj}: (N/2)² · M multiply-adds per g, 37× faster than log-cosh at
12×12. The cost still grows as N³, which is why large runs evaluate it on a random subset (§3.2).

---

## 3. Training (`psr_step!`, `code/train_projected.jl`)

### 3.1 Objective and force

We minimise L = ⟨H⟩ + λ⟨S²⟩ (λ = 4 in Pauli units). With O_p(σ) = ∂ log ψ_P/∂p
(`plogderivs!`: O = Σ_g w_g O_RBM(gσ), since ∂ψ_P = Σ_g χ ∂ψ_RBM(g·)), the gradient of an expectation ⟨A⟩ is
2 Re E[O*(A_loc − ⟨A⟩)], so the force uses the combined local value

$$
G(\sigma) = E_{\rm loc}(\sigma) + \lambda\, \frac{N_s}{m}\, \mathbf{1}[\sigma \in \text{subset}]\, \big(S^2_{\rm loc}(\sigma) - \overline{S^2_{\rm loc}}^{\,\text{subset}}\big),
$$

an unbiased estimate when S²_loc is computed only on m < N_s random samples (`S2_SUBSET`).

### 3.2 minSR and SR are the same update (`sr_mode`)

Let Ō be the N_s × P matrix of centred log-derivatives divided by √N_s and ḡ the centred G divided by √N_s.
minSR solves an N_s × N_s system, SR a P × P one:

$$
\delta_{\rm minSR} = \bar O^\dagger\big(\bar O\bar O^\dagger + \varepsilon I\big)^{-1} \bar g, \qquad \delta_{\rm SR} = \big(\bar O^\dagger\bar O + \varepsilon I\big)^{-1} \bar O^\dagger \bar g.
$$

*Proof that they are equal.* Ō†(ŌŌ† + εI) = Ō†ŌŌ† + εŌ† = (Ō†Ō + εI)Ō†. Multiply on the left by (Ō†Ō + εI)⁻¹ and on the
right by (ŌŌ† + εI)⁻¹ (both invertible for ε > 0): (Ō†Ō + εI)⁻¹Ō† = Ō†(ŌŌ† + εI)⁻¹. ∎
The code takes the smaller system (`SR_MODE=auto`): P × P when N_s > P. Memory drops from N_s² to P² (from tens of GB to
< 6 GB at 12×12); the two updates agree to 6e-12 (`test/test_sr_minsr.jl`). The step is η δ, capped in norm (`MAX_STEP`).

### 3.3 Guards

A step is undone (parameters reset to the best so far, η halved down to a floor, then recovered ×1.05 per accepted step)
when E or the parameters are non-finite, acceptance collapses, E jumps far above the best, var(E) or ⟨S²⟩ spikes above
the recent median (`VAR_SPIKE`), or — once E/N is within 2 % of the reference — ⟨S²⟩ jumps from below 1 to ≥ 4
(`S2_JUMP`, `S2_JUMP_EWIN`). Checkpoints every 25 iterations allow `RESUME=1` across walltime limits.

### 3.4 Acceptance of a state (`check_projected.jl`)

Fresh samples (100k), E/N against a named reference, var(E)/N, and the all-pairs ⟨S²⟩ on 20k samples; accept
⟨S²⟩ < 0.05. The sampled training energy is a minimum over noisy estimates and is biased low; only the independent
check (or the exact value on small clusters) is quoted.

---

## 4. Pauli propagation (`code/cluster/pp_nqs_fused.jl`, `pp_propagate_save.jl`)

W(t) = e^{iHt} σ^a_c e^{−iHt} is evolved in the Heisenberg picture as a sum of Pauli strings, W = Σ_S c_S S. Second-order
Trotter (Strang) steps apply each Hamiltonian term P with angle J dt forward and then in reverse order; for a Pauli P,
e^{iθP} S e^{−iθP} = S if [P, S] = 0 and cos(2θ) S + i sin(2θ) P S otherwise. After every rotation the sum is truncated:
strings with |c_S| < cutoff, or with more than w non-identity sites (weight cap w), are dropped (`1e-6 + w8` etc.).
Truncation is the only approximation in W; it is controlled by the cutoff, the cap, and the time window.

**Propagate once.** W(t) does not depend on the state or the samples, so `pp_propagate_save.jl` writes it after each
step (`pauli_w_io.jl`: z-bits, x-bits, coefficients) and the sample chunks read it back (`W_DIR`). Building the flip
groups from the file is term-by-term identical to building them from the live operator; tested to machine precision
(`test/test_save_load.sh`).

---

## 5. Contraction with the state

### 5.1 Estimator

With ⟨ψ| = Σ_σ ψ*(σ)⟨σ| and normalisation,

$$
C_j(t) = \frac{\langle\psi|W(t)\,\sigma^a_j|\psi\rangle}{\langle\psi|\psi\rangle} = \mathbb{E}_{\sigma\sim|\psi|^2}\big[K_j(\sigma)\big], \qquad K_j(\sigma) = \frac{\langle\sigma|W(t)\,\sigma^a_j|\psi\rangle}{\psi(\sigma)}.
$$

Every Pauli string is used (no projection onto a reduced basis); only W itself is truncated.

### 5.2 One string, all sites j (`corr_all_j!`, `corr_all_j_zz!` in `pp_nqs_lib.jl`)

For S = c X^{F∖Y}Y^{Y}Z^{Z} (flip set F = X ∪ Y), ⟨σ|S = c (−i)^{n_Y} Π_{q∈Z∪Y} σ_q ⟨σ ⊕ F|, so for the XX channel

$$
\frac{\langle\sigma|S X_j|\psi\rangle}{\psi(\sigma)} = c\,(-i)^{n_Y} \prod_{q\in Z\cup Y}\sigma_q\, \frac{\psi(\sigma\oplus F\oplus j)}{\psi(\sigma)}.
$$

The phase factor does not depend on j, so strings are grouped by F: A_F(σ) = Σ_{S∈F} c(−i)^{n_Y}Π σ_q is computed once,
θ is updated once for F, and only j with σ ⊕ F ⊕ j in the S^z = 0 sector contribute. For the extra flip j,
cosh(θ^F + d_j)/cosh θ^F = cosh d_j + tanh θ^F sinh d_j = Ch_hj − s τ_h Sh_hj with tables Ch = cosh 2W, Sh = sinh 2W and
τ = tanh θ^F (from (3)). The ZZ channel needs one ratio per group and a sign per site.

### 5.3 Projected state (`estimate_corr_projected`, `estimate_corr_projected_fast`)

Insert ψ_P: ⟨σ|W σ_j|ψ_P⟩/ψ_P(σ) = Σ_g w_g ⟨gσ|(gWg⁻¹) σ_{g(j)}|ψ_RBM⟩/ψ_RBM(gσ). Relabelling the strings by g
(sites q → g(q); coefficients and phases unchanged) turns the g-term into the plain kernel on gσ evaluated at site g(j):

$$
K_j^P(\sigma) = \sum_g w_g(\sigma)\, K^{\rm RBM}_{g(j)}\big(g\sigma;\, gWg^{-1}\big) \tag{4}
$$

**Fast path.** C_j and C_{h(j)} are equal for every h ∈ G that fixes the source site c (the state and the exact
dynamics are invariant), so (4) is evaluated only at one representative per orbit of {h : h(c) = c}, and the other
sites of the orbit receive its value — the same average the downstream point-group symmetrisation would take. Each
g-term then costs |reps| · M (≈ N/8 sites) instead of N · M, and the group factor uses (2)–(3) instead of log-cosh/tanh.
At the representatives the result is identical to the generic path per sample (4×4 J1–J2 and bilayer: all
representative site-times equal to 1e-10); the other sites differ from the generic path only by sampling noise; 6×6:
6× faster.

### 5.4 Isotropic correlator, momentum and spectra

A state with small but non-zero ⟨S²⟩ breaks spin-rotation symmetry slightly; we report
C_iso = (2 C^xx + C^zz)/3, equal to C^xx for an exact singlet. C(k, t) = Σ_j e^{ik·(r_j − r_c)} C_j(t) on the cluster's
k-grid (two-band lattices use the basis-resolved matrix, `lattice_bands.jl`). PSD-Prony fits C(k, t) on t ≤ t_max by a
sum of rank-r positive-weight poles (rank 1: the spectral centroid / dominant line; rank 2: magnon + continuum),
`code/psd_prony/`.

### 5.5 Errors

Each chunk uses independent samples (fresh samples at every t, `RESAMPLE=1`, so the noise is white in t); chunks give
the pooled mean and standard error (`combine_nqs_corr.jl`) and bootstrap/jackknife errors for fitted frequencies. The
statistical error scales as 1/√(samples); the truncation error is checked by varying the cutoff and the weight cap.
