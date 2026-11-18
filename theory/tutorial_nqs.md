# Neural Quantum States: a tutorial aimed at PP-NQS

This tutorial teaches neural quantum states (NQS) by building one from scratch on the
same problem as `Correlations/correction_study/`: the **4×4 PBC Heisenberg model**,
`H = Σ_<ab> (X_aX_b + Y_aY_b + Z_aZ_b)`. It ends where your PP-NQS project begins:
contracting a Pauli-propagated operator `W(t)` with an NQS in place of the DMRG/MPS state.

Everything is plain Julia (no new packages) and uses the **same bit conventions** as
`pp_corr_correction.jl` and PauliOperators, so the results are directly comparable to the
DMRG vector `psi_4x4_pbc.bin`.

**Start with [`tutorial.ipynb`](tutorial.ipynb)** (Julia kernel, e.g. *Julia 8 threads 1.11*).
It walks through everything below with live code and plots. This README is the
reference version, and the scripts are the command-line drivers.

| File | What it does | Runtime (8 threads) |
|---|---|---|
| [`tutorial.ipynb`](tutorial.ipynb) | The tutorial notebook: §1–9, built on `nqs_core.jl` | ~5 min with `TRAIN = false` |
| [`nqs_core.jl`](nqs_core.jl) | The whole toolkit: RBM, sampler, local energy, SR, Pauli estimators | – |
| [`01_rbm_basics.jl`](01_rbm_basics.jl) | Unit checks of every building block | ~4 s |
| [`02_vmc_ground_state.jl`](02_vmc_ground_state.jl) | Train the RBM ground state, benchmark vs DMRG | ~50 s |
| [`03_pauli_expectations.jl`](03_pauli_expectations.jl) | Pauli strings / sums / correlator form on the NQS | ~6 s |
| [`04_pp_nqs_preview.jl`](04_pp_nqs_preview.jl) | First PP-NQS run: propagate `X₂(t)`, contract with the NQS and an exact-Trotter reference | ~15 s |

```bash
julia --project=. -t 8 NQS/01_rbm_basics.jl
```
```bash
julia --project=. -t 8 NQS/02_vmc_ground_state.jl
```
```bash
julia --project=. -t 8 NQS/03_pauli_expectations.jl
```
```bash
julia --project=. -t 8 NQS/04_pp_nqs_preview.jl
```

---

## 0. MPS vs NQS: what changes conceptually

An MPS is a state you **contract**: `⟨ψ|S|ψ⟩` is an exact tensor-network contraction
(or, at 16 sites, a lookup in a dense vector, which is what the correction study does).

An NQS is a state you **query**: a neural network is a function

$$
\sigma = (\sigma_1, \dots, \sigma_N) \in \{\pm 1\}^N \;\longmapsto\; \psi(\sigma) \in \mathbb{C}
$$

that returns one amplitude at a time, unnormalised. You never see the whole vector.
Everything is done with two primitives:

1. **Sampling** configurations `σ ~ |ψ(σ)|²` (Markov chain Monte Carlo).
2. **Amplitude ratios** `ψ(σ')/ψ(σ)` for configurations `σ'` that differ from `σ` by a few flips.

Every expectation value becomes an average of a **local estimator**:

$$
\begin{aligned}
\frac{\langle\psi|O|\psi\rangle}{\langle\psi|\psi\rangle}
 &= \frac{\sum_\sigma |\psi(\sigma)|^2\, \langle\sigma|O|\psi\rangle/\psi(\sigma)}{\sum_\sigma |\psi(\sigma)|^2}
  = \mathbb{E}_{\sigma\sim|\psi|^2}\big[O_{\rm loc}(\sigma)\big], \\
O_{\rm loc}(\sigma) &= \sum_{\sigma'} \langle\sigma|O|\sigma'\rangle\, \frac{\psi(\sigma')}{\psi(\sigma)}
\end{aligned}
$$

For a sparse operator (a Pauli string, a local Hamiltonian) the sum over `σ'` has only a
few terms, so `O_loc` costs a handful of ratio evaluations. **The normalisation never
appears**, which is why an unnormalised network is enough.

| | MPS (your current pipeline) | NQS (this tutorial) |
|---|---|---|
| Ground state | DMRG sweeps (deterministic) | VMC + stochastic reconfiguration (stochastic) |
| `⟨ψ|S V|ψ⟩` | exact contraction | Monte Carlo average of a local estimator |
| Error source | bond dimension χ | network size α **and** sampling noise |
| Entanglement limit | area law (χ grows exponentially with width) | none in principle |
| Reusable artefact | the MPS | the network parameters + a stored sample set |

---

## 1. The ansatz: a restricted Boltzmann machine (RBM)

The Carleo–Troyer RBM (Science 2017) has `N` visible spins and `M = α·N` hidden units.
Tracing out the hidden units gives a closed form:

$$
\psi(\sigma) = \exp\Big(\sum_q a_q\sigma_q\Big) \prod_{j=1}^{M} \cosh\theta_j, \qquad \theta = b + W\sigma
$$

- `a` (N), `b` (M), `W` (M×N) are the variational parameters (560 of them for α = 2, N = 16).
- **α is the expressivity knob**, the NQS analogue of the MPS bond dimension χ.

Code: `RBM`, `theta`, `logabs`, `amplitude` in [`nqs_core.jl`](nqs_core.jl).
We work with `log|ψ|` and use an overflow-safe `lncosh`, because amplitudes span many
orders of magnitude.

### Two pieces of physics we build in

**Sz = 0 sector.** `H` conserves `Σ Z_q`, and the ground state has total `Sz = 0`.
We define `ψ(σ) = 0` outside that sector and only propose moves that stay inside it
(exchange an up spin with a down spin). That shrinks the space from 65 536 to 12 870
states, and it has a consequence you will see again: **any Pauli string whose flips
change the magnetisation of σ has local value exactly 0**.

**Marshall sign rule.** For the bipartite Heisenberg antiferromagnet, the ground state's
signs are known exactly: `sign ψ(σ) = (−1)^{# up spins on sublattice A}`. With the sign
fixed, a **real-parameter** RBM only has to learn the (positive) magnitudes. This removes
the hardest part of the problem. For frustrated models (J₁–J₂, triangular), no such rule
exists, and you need complex parameters or a separate sign network. That is where NQS
research is most active. `sublattice_A` builds the checkerboard on the same snake ordering
as `TDVP/dmrg_2dHeis.jl`.

---

## 2. The workhorse: fast amplitude ratios

Almost every cost in NQS comes down to `ψ(σ')/ψ(σ)` where `σ'` flips a few sites `F`.
With θ cached, flipping site `q` changes `θ ← θ − 2 W[:,q] σ_q`, so

$$
\frac{\psi(\sigma')}{\psi(\sigma)} = (-1)^{\#\text{flips on } A}\, \exp\Big(-2\sum_{q\in F} a_q\sigma_q + \sum_j \big[\ln\cosh\theta'_j - \ln\cosh\theta_j\big]\Big)
$$

costs `O(M·|F|)` instead of a full `O(M·N)` evaluation (`ratio` in `nqs_core.jl`).
It returns exactly 0 if `F` changes the magnetisation.

**Step 1** (`01_rbm_basics.jl`) checks this against brute force, checks the gradients
against finite differences, and checks that the Monte Carlo energy matches the exact
energy of the same (random) RBM:

```
1. ratio: max relative error over 200 random exchanges = 3.01e-15
2. ∂log ψ/∂p: max |analytic − finite difference| over 50 parameters = 3.57e-10
3. ⟨H⟩: exact (dense) = -29.21175   MC = -29.18849 ± 0.09101   (0.3σ apart)
```

Always do this before training anything. An NQS bug usually does not crash. It just
converges to the wrong state.

---

## 3. Sampling |ψ|²

`sample` runs independent Metropolis chains (threaded). One move picks a random up spin
and a random down spin and proposes to exchange them. It is accepted with probability
`min(1, |ψ(σ')/ψ(σ)|²)`. Practical knobs:

- `nburn`: thermalisation sweeps (1 sweep = N proposals) before recording.
- `thin`: sweeps between recorded samples (reduces autocorrelation).
- `nchains`: independent chains. More chains give better independence and use threads.

The acceptance rate (~0.35 for the trained state) is a health check. Near 0 means the
proposals are bad and the chain is stuck; near 1 at late training means the state is too
flat.

Error bars in this tutorial use `std/√N_s`, which **ignores autocorrelation** and so is
slightly optimistic. For publication-quality numbers, use binning or several independent
runs.

---

## 4. Finding the ground state: VMC + stochastic reconfiguration

**Local energy.** For `H = Σ (XX + YY + ZZ)`: a parallel bond contributes `+1`; an
antiparallel bond contributes `−1 + 2·ψ(σ with the pair exchanged)/ψ(σ)`.
Its average is `⟨H⟩`, and its **variance is zero exactly for an eigenstate**. So
`var(E_loc)` is a free, reference-free quality metric. Watch it fall during training.

**Gradient.** With log-derivatives `O_k(σ) = ∂ log ψ(σ)/∂p_k` (for the RBM:
`σ_q`, `tanh θ_j`, `tanh θ_j σ_q`), the energy gradient is a covariance:

$$
F_k = \langle O_k E_{\rm loc}\rangle - \langle O_k\rangle\langle E_{\rm loc}\rangle
$$

**Stochastic reconfiguration (SR)** preconditions it with the quantum geometric tensor
`S_kl = ⟨O_k O_l⟩ − ⟨O_k⟩⟨O_l⟩` and updates `p ← p − η (S + ε𝟙)⁻¹ F`. This is
imaginary-time evolution projected onto the variational manifold. Plain gradient
descent on an RBM is much slower and gets stuck more easily. `ε` (the diagonal shift)
regularises the noisy, near-singular `S`.

It is the same idea as TDVP. Real-time TDVP for NQS (the same `S` with `F → i·F`) is the
NQS counterpart to your MPS TDVP workflows.

**Step 2** (`02_vmc_ground_state.jl`) trains 600 SR iterations with an annealed schedule:
`η = 0.05 → 0.02 → 0.005`, and 4× more samples for the last 40%. The annealing matters:
without it, the energy jitters at ~2×10⁻³ relative error because the last steps chase
Monte Carlo noise.

```
  iter            E          ±     var(E)    rel.err      acc
     1    -36.58690    0.22909   104.9629   1.85e-01     0.97
    25    -44.56267    0.05461     5.9650   7.82e-03     0.37
   ...
   600    -44.87717    0.01267     1.2846   8.19e-04     0.34

⟨ψ_RBM|H|ψ_RBM⟩ = -44.868314   DMRG E0 = -44.913933   relative error = 1.02e-03
fidelity |⟨ψ_RBM|ψ_DMRG⟩|² = 0.998275
```

The final check is **exact**: at 16 sites we can enumerate the sector (`rbm_vector`) and
overlap with your DMRG vector. On larger lattices you lose that luxury and rely on
`E` and `var(E)`.

### α as the expressivity knob

Same schedule (600 SR iterations, 2000 → 8000 samples), different hidden-unit density:

| α | parameters | relative energy error | fidelity with DMRG |
|---|---|---|---|
| 1 | 288 | 4.5×10⁻³ | 0.9900 |
| 2 | 560 | 1.0×10⁻³ | 0.9983 |
| 4 | 1104 | 3.5×10⁻⁴ | 0.9995 |

This is the NQS analogue of a χ sweep. Unlike χ, more α is not guaranteed to help: the
optimisation also has to find the better state. Here it does.

---

## 5. Pauli strings on an NQS (the PP-NQS building block)

With the convention `S(z,x)|i⟩ = i^{pc(x&z)} (−1)^{pc(i&z)} |i ⊻ x⟩`:

$$
S_{\rm loc}(\sigma) = \frac{\langle i|S|\psi\rangle}{\psi(i)} = i^{\,\mathrm{pc}(x\,\&\,z)}\, (-1)^{\mathrm{pc}((i\oplus x)\,\&\,z)}\, \frac{\psi(i\oplus x)}{\psi(i)}
$$

- **Z-only strings** (`x = 0`) are diagonal: no network call at all.
- **Strings sharing a flip mask `x` share the ratio** `ψ(i⊻x)/ψ(i)`. So a Pauli sum
  `Σ c_S S` costs one ratio per *distinct x*, not per string (`group_by_flip`,
  `paulisum_local`). Groups whose combined mask flips an odd number of
  sites can never conserve Sz, so they are dropped before sampling. In step 3, 3000
  random strings leave 570 groups. For a propagated `X₂(t)` (step 4), 458 000 strings
  leave 6454 groups.
- **Correlator form** `f(S) = ⟨ψ|S V|ψ⟩`, exactly what `pp_corr_correction.jl` contracts:
  the flip masks combine (`x_S ⊻ x_V`) and the phases chain (`pauli_local`, `zV`/`xV`
  keywords). `S·V` is not Hermitian, so the estimate is complex. Keep both parts.

**Step 3** output (MC = sampled NQS, RBM = exact contraction with the same RBM, DMRG =
exact contraction with your state):

```
   string                             MC ± err        RBM       DMRG
   Z1 Z2                    -0.46190 ± 0.00627   -0.46347   -0.46785
   X1 X2                    -0.47047 ± 0.00510   -0.47002   -0.46785
   X1 X3                     0.28480 ± 0.00364    0.28931    0.28502
   X1 (odd flip)             0.00000 ± 0.00000    0.00000    0.00000
   X1 X2 X7 X8               0.40380 ± 0.00494    0.40285    0.40155
```

Two things to read off:

- `MC − RBM` is **sampling error** (it shrinks as 1/√N_s); `RBM − DMRG` is **ansatz
  error** (it shrinks with α and better training). They are different knobs, so always
  report them separately.
- The DMRG state is SU(2) symmetric (`⟨ZZ⟩ = ⟨XX⟩` exactly), but the RBM is not
  (`−0.4635` vs `−0.4700`). The ansatz only enforces Sz conservation. Imposing more
  symmetry (translations, SU(2) projections) is a standard way to improve an NQS.

### Why the variance stays bounded

For any operator `O`, `E|O_loc|² = Σ_σ |⟨σ|O|ψ⟩|² = ⟨ψ|O†O|ψ⟩`. For the exact `X_i(t) X_j`,
that is 1, independent of how many Pauli strings `X_i(t)` has. The per-sample spread
therefore does not grow with `|W|`, as long as you evaluate the **whole sum on the same
samples** (not each string independently, which would add the string-wise variances).
Step 4 shows this.

---

## 6. First PP-NQS run (step 4)

`04_pp_nqs_preview.jl` evolves `W(0) = X₂` with **your** engine
(`trotter_step_2nd_order!`, SparsePauliVector backend, `CoeffTruncation`, `dt = 0.05`).
It contracts the truncated `W(t)` with `V = X₁` in three ways, and adds one reference:

| Column | What it is | Difference to the previous column measures |
|---|---|---|
| PP-NQS (MC) | local estimator on one fixed sample set σ ~ \|ψ_RBM\|² | – |
| PP-RBM | same `W(t)`, dense RBM vector | sampling error |
| PP-DMRG | same `W(t)`, dense DMRG vector | NQS (ansatz) error |
| exact-Trotter | untruncated Trotter circuit on the DMRG state (statevector) | **truncation error** |

The exact-Trotter column reproduces `references()` in `pp_corr_correction.jl`.
`--dense 0` skips the three dense columns, which is what a large lattice forces on you.

### Truncation dominates at cutoff 10⁻³

```
julia --project=. -t 8 NQS/04_pp_nqs_preview.jl --cutoff 1e-3 --steps 8
    t     |W| groups       PP-NQS (MC) re, im ± err    PP-RBM   PP-DMRG exact-Trotter re, im
 0.00       1      1  -0.47337   0.00000 ± 0.00507  -0.47002  -0.46785  -0.46785   0.00000
 0.10     273     45  -0.41241   0.15291 ± 0.00520  -0.40892  -0.40673  -0.40901   0.16054
 0.20    1717    246  -0.26958   0.21886 ± 0.00567  -0.26616  -0.26432  -0.29250   0.24451
 0.30    5957    451  -0.10106   0.17800 ± 0.00684  -0.09388  -0.09088  -0.18665   0.26114
 0.40    8911    525   0.06261   0.09150 ± 0.00755   0.07254   0.07648  -0.12047   0.23692
```

The three contractions agree with each other to within about 0.01. All three are wrong
by about 0.2 at t = 0.4, because they contract the **same badly truncated operator**.
Agreement between NQS and MPS says nothing about truncation, so always keep an
independent reference (exact, TDVP, or a cutoff sweep).

### At cutoff 10⁻⁴ the NQS tracks the exact answer until truncation catches up again

```
julia --project=. -t 8 NQS/04_pp_nqs_preview.jl --cutoff 1e-4 --steps 8
    t     |W| groups       PP-NQS (MC) re, im ± err    PP-RBM   PP-DMRG exact-Trotter re, im MC time
 0.00       1      1  -0.47337   0.00000 ± 0.00507  -0.47002  -0.46785  -0.46785   0.00000   0.37s
 0.10    2956    372  -0.41063   0.15836 ± 0.00514  -0.40712  -0.40494  -0.40901   0.16054   0.62s
 0.20   32448   1336  -0.30045   0.22739 ± 0.00533  -0.29488  -0.29179  -0.29250   0.24451   2.16s
 0.25   77430   2376  -0.23803   0.24503 ± 0.00584  -0.23255  -0.22942  -0.23637   0.25956   3.83s
 0.30  170321   3662  -0.16620   0.24714 ± 0.00674  -0.16677  -0.16615  -0.18665   0.26114   6.31s
 0.40  457730   6454  -0.05652   0.16397 ± 0.00846  -0.06438  -0.06590  -0.12047   0.23692  11.82s
```

### Two-level truncation and t = 1.0

`--cutoff` sets the propagation truncation, which compounds in time. `--contract-cutoff`
cuts only the copy that gets contracted, a one-shot error. The script records the dropped
piece Γ: its norm ‖Γ‖₂ and its exact DMRG contribution f(Γ). "DMRG-full" contracts the
whole propagated W with DMRG, via `contract_dense_wht` (one Walsh–Hadamard transform per
flip mask, so the cost does not grow with |W|).

Re C(t), DMRG-full (pure propagation-truncation effect) vs exact Trotter:

| t | exact Trotter | cut 10⁻⁴ | cut 5×10⁻⁵ | cut 2×10⁻⁵ |
|---|---|---|---|---|
| 0.30 | −0.1867 | −0.1662 | −0.1442 | −0.1635 |
| 0.50 | −0.1138 | +0.0204 | +0.1207 | +0.0598 |
| 0.75 | −0.0109 | −0.0068 | +0.0139 | +0.0826 |
| 1.00 | +0.3434 | −0.0737 | −0.0466 | −0.0223 |

- **Normalisation check:** every piece uses H = Σ(XX+YY+ZZ), with no ¼. The DMRG gives
  ⟨H⟩ = −44.9139 (the ¼ form would be −11.23). One PP-convention Strang step matches
  exp(−iHdt) for H = Σ(XX+YY+ZZ) to 3×10⁻⁵ at dt = 0.01, and misses the ¼ form by
  1.4×10⁻². The exact continuous-time result (Krylov,
  `data/runs/exact_X2X1_t1.csv`) differs from exact Trotter by ≤ 0.021 up to t = 1, so
  Trotter error is negligible next to truncation error.
- **Beyond t ≈ 0.3, coefficient-truncated PP is far from exact at all three cutoffs, and
  not monotonically better as the cutoff shrinks.** At t = 0.5, 5×10⁻⁵ is *worse* than
  10⁻⁴. On this correlated initial state, the propagation truncation is the bottleneck,
  not the contraction.
- **The NQS faithfully contracts whatever W it is given.** |PP-NQS − DMRG-full| stays
  ≲ 0.01 (≈ 1–2σ) throughout, with 2.9M strings in 18k flip groups.
- **A contraction cutoff of 5×10⁻⁴ is too coarse**: on 10⁻⁵ propagation, ‖Γ‖₂ reaches
  0.13 by t = 0.25 and 0.54 by t = 0.45. **10⁻⁴ is fine for 5×10⁻⁵ propagation** (|f(Γ)| ≤ 0.007). For
  2×10⁻⁵ propagation the dropped tail grows (|f(Γ)| ≈ 0.016 by t = 0.5), so the
  contraction cutoff has to shrink with the propagation cutoff.
- ‖Γ‖₁ is a useless bound here (10²–10³). ‖Γ‖₂ is the right scale to monitor, and f(Γ)
  is typically about 10× smaller.
- Memory: at 10⁻⁵ the propagated operator reached 23.5M strings and 8 GB by t = 0.45,
  growing about 1.6× per step, so t = 1.0 is out of reach on this machine. At 2×10⁻⁵ it
  is 16M strings at t = 0.6.

What this tells you before you start the real project:

- **The error bar barely moves** while `|W|` grows from 1 to 458 000 strings
  (0.005 → 0.008). This is the bounded-variance result from §5 in action.
- **Cost scales with flip groups, not strings**: 6454 groups × 20 000 samples in 12 s.
- **Keep the imaginary part.** It is as large as the real part here (≈ 0.25), and the
  NQS reproduces it.
- **One sample set serves all t.** The flip side is that MC errors are *correlated in
  time*: the MC curve sits consistently ~1σ below the RBM curve at every t. Do not read
  a smooth MC curve as evidence of small error. Resample with different seeds to see
  the real spread.
- **Your correction-study machinery carries over unchanged.** The `f(Γ_k)` accounting of
  discarded pieces needs only `f`, and `f(Γ)` becomes a Monte Carlo estimate on the
  same samples.

---

## 7. Pitfalls checklist

1. **Test the primitives first** (step 1). Wrong ratios or gradients fail silently.
2. **Watch `var(E_loc)`**, not just `E`. It is the reference-free convergence metric.
3. **Autocorrelation:** naive error bars are optimistic. Use binning or independent chains.
4. **Support problem:** if the true `ψ(σ) ≈ 0` where `(Oψ)(σ)` is not, samples rarely
   visit there and the estimator becomes heavy-tailed or biased. Exact zeros (like the
   Sz sector here) are fine only when they are exact symmetries of the true state.
5. **Sign structure:** the Marshall rule makes this model easy. Without it, use a complex
   RBM (complex `a, b, W`; SR with `Re S`, `Re F`) and expect much harder training.
6. **Shared samples give correlated errors** across t and observables (see §6).
7. **Non-Hermitian estimators:** for `⟨ψ|W(t)V|ψ⟩`, keep the imaginary part. Only
   `⟨ψ|O|ψ⟩` with Hermitian `O` is real.

---

## 8. Exercises, with tested results

All of these were run on the 4×4 model. The timings were taken on a heavily loaded
machine, so treat them as upper bounds.

**1. α sweep** (`02_vmc_ground_state.jl --alpha 1|2|4`, then `04_pp_nqs_preview.jl --alpha …`,
cutoff 10⁻³, t ≤ 0.5). The NQS error in the contraction shrinks with α:

| α | max \|PP-RBM − PP-DMRG\| over t ≤ 0.5 |
|---|---|
| 1 | 0.012 |
| 2 | 0.004 |
| 4 | 0.0016 |

**2. Sample-size sweep** (`--samples 5000|20000|80000`). The error bar halves for every 4×
more samples (0.010 → 0.005 → 0.0025 at t = 0), and MC − RBM stays within about 2σ.
The NQS error (RBM − DMRG) does not change with sample size, because it is a different
knob. Shown at t = 0.25:

| samples | MC ± err | PP-RBM | PP-DMRG |
|---|---|---|---|
| 5 000 | −0.1115 ± 0.0122 | −0.1347 | −0.1328 |
| 20 000 | −0.1393 ± 0.0062 | −0.1347 | −0.1328 |
| 80 000 | −0.1342 ± 0.0031 | −0.1347 | −0.1328 |

**3. Truncation sweep** (`--cutoff 1e-2|1e-3|1e-4`). The error bar stays put while `|W|`
grows by more than 10⁴×, but the answer moves a lot (see §6). At t = 0.25 the MC values
are −0.122, −0.139 and −0.238, against an exact-Trotter value of −0.236. At cutoff
10⁻², `|W|` stalls at about 90 strings and the curve flattens out.

**4. Drop the Marshall sign** (`02_vmc_ground_state.jl --marshall 0 [--complex 1]`).

| model | result |
|---|---|
| real RBM, no sign | E = −8.0, acceptance 0, fidelity 8×10⁻⁵, 91% of \|ψ\|² on one configuration |
| complex RBM, no sign | E = −12.0, acceptance 0, fidelity 3×10⁻⁴, 100% of \|ψ\|² on one configuration |
| complex RBM, no sign, `--eta 0.01 --shift 0.02 --guard 1` | no freeze, but stalls at E = −32.87 (≈ Néel energy), fidelity 0.099 |

*Why the real one cannot work:* with ψ ≥ 0, every off-diagonal element of H (+2) can only
raise the energy, so the best a positive state can do is suppress hopping.
*Why both collapse the same way:* SR concentrates \|ψ\|² on a few low-ZZ configurations,
Metropolis then rejects every move, all samples become identical, S and F vanish, and
training freezes permanently. Acceptance → 0 together with var(E_loc) → 0 far above E₀
means *collapsed*, not converged.
*Expressivity is not the problem for the complex RBM:* the Marshall sign is exactly a
complex visible bias a_q → a_q + iπ/2 on sublattice A. Building that from the trained real
RBM reproduces E = −44.868 with no explicit sign (notebook §6). The failure is in the
optimisation. `--guard 1` reverts any step after which acceptance drops below 0.05 and
halves η. Tested with `--eta 0.01 --shift 0.02`: it prevents the freeze, but the 0.05
threshold fired 429 times and drove η to ~0, leaving the state in the Néel trap
(E ≈ −32: classical Néel order without the phases that let hopping lower the energy).
Next: a lower threshold, a floor on η, or a sign-aware initialisation (Im a = π/2 on A).
For PP-NQS on the Heisenberg model, keep the Marshall sign.

**5. Imaginary parts**: built into step 4 now (see §6).

**6. Scale up** (not run yet): 6×6 and 8×8, the size of your TDVP runs. The dense checks
disappear, so run step 4 with `--dense 0` and validate against your MPS energies and
TDVP correlators instead. This is where NQS should start to pay off relative to MPS.

When you need more than an RBM (deep or convolutional networks, transformers, real-time
TDVP, symmetry projections), the standard production library is **NetKet**
(Python/JAX). The concepts and estimators above carry over directly, and NetKet's
`PauliStrings` operator implements the grouped local estimator of §5.

### References

- G. Carleo, M. Troyer, *Solving the quantum many-body problem with artificial neural networks*, Science 355, 602 (2017).
- S. Sorella, *Green function Monte Carlo with stochastic reconfiguration*, PRL 80, 4558 (1998).
- F. Becca, S. Sorella, *Quantum Monte Carlo Approaches for Correlated Systems* (CUP, 2017), chapters on VMC and SR.
- W. Marshall, *Antiferromagnetism*, Proc. R. Soc. A 232, 48 (1955).
- F. Vicentini et al., *NetKet 3*, SciPost Phys. Codebases 7 (2022).
