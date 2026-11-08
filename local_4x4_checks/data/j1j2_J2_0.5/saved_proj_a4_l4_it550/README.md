# Saved state: 4×4 J1–J2, J2 = 0.5, C4v-projected complex RBM, α = 4, λ = 4 (saved at iteration 550, 2026-11-07)

The parameters are the trainer's best-so-far checkpoint (lowest sampled E), written at iteration 550. Files: `.bin`,
`.sym`, `.irrep` (A1), the training log, and `eval_exact.jl`.

**Exact evaluation** on the full 2^16 basis (`exact_eval.txt`). Energies are E/N in Pauli units; the S·S value is ¼ of that.

| quantity | value |
|---|---|
| E/N | −2.108475 (S·S −0.527119) |
| vs exact Lanczos (−2.114481, computed here) | +0.28 % |
| var(E)/N | 0.091 |
| ⟨S²_tot⟩ | 0.0069 |
| fidelity with the exact ground state | 0.9903 |

The sampled energy at iteration 550 was −2.1113 (+0.15 %). It is optimistic, because the "best" step is picked from noisy
samples (σ ≈ 0.0007 per step). The exact +0.28 % is the true error.
