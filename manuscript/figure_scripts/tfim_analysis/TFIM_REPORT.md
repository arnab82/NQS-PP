# TFIM at g = 3.044: PP-NQS vs Mendes-Santos, Schmitt & Heyl, PRL 131, 046501 (2023)

Confidential, local only. Model: H = −Σ Z_aZ_b − g Σ X_q on the L×L periodic lattice. Literature numbers are from the
authors' Zenodo dataset 10.5281/zenodo.7766984 (Fig2.hdf5 for the gaps; GS_data/QIM for their CNN ground states,
using the largest filter at each L). They are stored in `lit_tfim.csv`.

## Data checked

| set | L | t_max | chunks × samples | status |
|---|---|---|---|---|
| update-2026-11-07 / small | 8, 12, 16 | 0.6 | 4 × 20k | complete; new RBMs (800–1200 iterations) |
| update-2026-11-07 / t1 | 24 | 1.0 | 8 × 20k | complete |
| TFIM-t1 (old) | 24 | 1.0 | 3 | subset of the 8-chunk run, same RBM |
| TFIM (old) | 24 | 0.5 | 4 | same RBM, earlier PP run |
| TFIM-t1 (old) | 20 | 1.0 | 3 + 1 partial | **partial chunk 2 is corrupt (48k NUL bytes): excluded** |

All three 24×24 folders use the same RBM (identical md5).

## Ground-state checks

The independent sampling is done by `check_tfim_state.jl`. For L = 16 and 24, until those runs finish, the values come
from the last 100 training iterations and the t = 0 correlations.

- **Parity and sign.** a = b = 0 in every file. The amplitude is ψ(σ) = Π cosh(θ) with real θ, so ψ > 0 and
  ψ(−σ) = ψ(σ). This gives ⟨P⟩ = 1 exactly, which the sampling confirms: min = max = 1, and no amplitude ≤ 0.
- **Energy.** Our E/N is below the CNN's at every common L:

  | L | ΔE/N |
  |---|---|
  | 8 | −5.1e-5 |
  | 12 | −5.1e-5 |
  | 24 | −2.8e-5 |

  Our E/N also follows e∞ − 1.21/L³ with e∞ = −3.23392 for L = 8–24.
- **Variance.** var(E)/N is 4–7 times smaller than the CNN's: 4.1e-5 vs 2.6e-4 at 24×24.
- **Structural check.** E/N = −2⟨ZZ⟩_nn − g⟨X⟩ holds to 1e-6.
- **Critical correlations S(0) = Σ_r⟨Z_0Z_r⟩.** Ours follows A·L^(1−η) (η = 0.036) up to L = 24, where it is 25.45.
  The CNN matches ours up to L = 20, but at 24 it is 23.09: its 24×24 state misses long-range correlations. In the
  same dataset their S(0) goes 18.9 → 23.1 between filter F = 8 and F = 10, so it is not converged.

## Γ gap

- **Fit-free bound.** The first-moment sum rule gives ⟨ω⟩_Γ = 2g⟨X⟩/S(0) ≥ Δ.
- **Literature ratio.** The CNN's own data give Δ/⟨ω⟩ = 0.88–0.92 at every L.
- **Literature ΔL.** It is flat at about 4.37 for L ≤ 12 (exact 4×4: 4.39) and then rises to 4.55 at L = 20 and 5.09
  at L = 24. This happens exactly where their S(0) falls short. The z = 1 value from their own L ≤ 12 data,
  Δ(24) ≈ 4.37/24 = 0.18, suggests their 0.212 is biased high.
- **Our estimate.** Rank 1 at t ≤ 0.5 gives 0.208 ± 0.007, which agrees with the literature's 0.212. But our Δ/⟨ω⟩ is
  0.95–0.98: with a window of t ≤ 0.5 ≪ 1/Δ ≈ 5, a single pole returns roughly the first moment, not the gap.
  - At 12×12 both states have the same ⟨ω⟩ (0.411), yet our "gap" is 0.403 and theirs is 0.3605. The whole
    difference is spectral extraction, not the state.
  - So the agreement at 24 is partly coincidental: two upward biases of similar size.
- **Best estimate of the true 24×24 gap: about 0.18–0.19.** That is the z = 1 scaling of L ≤ 12, or 0.89 × ⟨ω⟩ = 0.19.

## Truncation limit

|S(Γ,t)|/S(0) stays within 2 % of 1 up to t ≈ 0.5. It then collapses at the same time on 16, 20 and 24: 0.91 at
t = 0.6, 0.60 at t = 0.8, and 0.26 at t = 0.9. This is Pauli truncation (cutoff 1e-6, weight ≤ 6), not physics or
sampling.

Beyond t = 0.6 the rank-2 and rank-3 fits give negative frequencies, and rank 1 rises to 0.26–0.27. That violates the
sum-rule bound (0.215), so **the t > 0.55 data must not be used**.

To resolve Δ we need a longer window with a tighter truncation: the 4×4 gap error was 0.8 % without a weight cap,
against 3.5 % with w ≤ 6.

## Files

- `check_tfim_state.jl`: independent sampling checks (`state_checks.txt`).
- `gap_scan_jk.jl`: window × rank scan with jackknife errors over chunks (`gap_scan_jk.csv`).
- `plot_tfim_compare.py`: makes `fig_tfim_compare.png` and `tfim_summary.csv`.
- `lit_tfim.csv`: the literature reference values.
- `tfim_from_logs.csv`: training-log and t = 0 values.

## Update (2026-11-07, evening): independent checks for all sizes

Every size, L = 8–24, now has an independent sampling check (`state_rows_all.txt`), and the figure is regenerated with
checked values only. CNN values are from Mendes-Santos et al., Zenodo data.

| L | E/N (ours) | E/N (CNN) | var/N (ours) | var/N (CNN) | ⟨X⟩ (ours / CNN) | S(Γ) (ours) | S(Γ) (CNN) |
|---|---|---|---|---|---|---|---|
| 8 | −3.236289 | −3.236238 | 1.0e-4 | 7.4e-4 | 0.8899 / 0.8919 | 8.96 ± 0.07 | 8.78 |
| 12 | −3.234628 | −3.234577 | 6.5e-5 | 5.6e-4 | 0.8954 / 0.8953 | 13.27 ± 0.16 | 13.25 |
| 16 | −3.234222 | — | 5.3e-5 | — | 0.8965 | 18.10 ± 0.19 | — |
| 20 | −3.234075 | −3.234049 | 4.3e-5 | 3.7e-4 | 0.8982 / 0.8990 | 21.80 ± 0.62 | 21.80 |
| 24 | −3.234008 | −3.233983 | 4.0e-5 | 2.6e-4 | 0.9002 / 0.9001 | 24.29 ± 1.03 | 23.09 |

- **Energy and variance.** Our E/N is lower at every common L (by 2.5–5.1 × 10⁻⁵), and var/N is 6.5–8.7× smaller.
  ⟨P⟩ = 1 and every sampled amplitude is positive.
- **S(Γ) at 24 × 24.** The independent check gives 24.29 ± 1.03 (6400 samples), 1.2σ above the CNN. The t = 0 PP-NQS
  data on the same state (160k samples) give 25.45 ± 0.41. Combined, about 25.3 ± 0.4, which is still above the CNN's
  23.09, but the independent check alone is not decisive.
- **Sum-rule bound.** The rank-1 t ≤ 0.5 gap exceeds the bound 2g⟨X⟩/S(Γ) at L = 16 by 0.019 (about 2σ) and
  is equal to it at L = 20. With only 4 and 3 chunks, the short-window gap at these sizes is not reliable.
  The 24-chunk campaign (L = 4, 20, 30) is meant to fix this.
