# Local 4×4 checks

Every system is checked on a 4×4 cluster on a laptop, where exact diagonalization (or our SSE QMC for the 32-site
bilayer) gives the reference. Data in `data/<system>/`, figures in `figures/` (`make_figures.py` regenerates
`fig_training_4x4.png` and `fig_bands_4x4.png`). Scripts in `data/` use `../code` (run with `julia --project=code/env`).

| system | state | E/N error | ⟨S²⟩ | fidelity | bands | folder |
|---|---|---|---|---|---|---|
| square Heisenberg | RBM α = 2–4 (Marshall) | see tutorial | — | — | PP-NQS vs exact dynamics and PP-DMRG (`bands_psd_prony/`) | `square_heisenberg/` |
| bilayer J⊥ = 1 (32 sites) | C4v-projected real α = 8, λ = 4 | +0.052 % vs our SSE | 0.013 | — | — | `bilayer/` |
| bilayer J⊥ = 1 | C4v-projected complex α = 8, λ = 4 | ≈ 0 (sampled, within error) | ≈ 0 | — | — | `bilayer/` |
| triangular | C6v-projected complex α = 4, λ = 4 | +0.10 % vs exact | 0.004 | 0.9984 | within 0.013 J at every k | `triangular/` |
| triangular | plain complex α = 8, λ = 4 (no projection) | +3.04 % | 0.065 | 0.394 | — | `triangular/` |
| J1–J2, J2 = 0.2 | complex RBM | see folder | — | — | exact vs PP-NQS bands (`figures/`) | `j1j2_J2_0.2/` |
| J1–J2, J2 = 0.5 | C4v-projected complex α = 4, λ = 4 | +0.28 % vs exact | 0.007 | 0.990 | within 0.01 J except (π/2, 0) | `j1j2_J2_0.5/` |
| J1–J2, J2 = 0.5 | plain complex α = 8, λ = 4 | +0.72 % | — | — | — | `j1j2_J2_0.5/` |
| TFIM g = 3.044 (benchmark) | RBM | — | — | — | gap vs exact (`figures/tfim_*`) | `tfim/` |

Conclusion carried to the cluster runs: point-group projection + spin penalty, cold start, complex parameters for the
frustrated systems; α = 8 on the large clusters.
