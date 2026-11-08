# 2. Square-lattice bilayer Heisenberg model, J⊥/J = 1

H = J Σ_⟨ij⟩,ℓ S_iℓ·S_jℓ + J⊥ Σ_i S_i1·S_i2. Two bands: k_z = 0 (acoustic) and k_z = π (optical).

| quantity | value | source |
|---|---|---|
| Néel–dimer critical point | g_c = J⊥/J = 2.52181(3) (J⊥ = 1 is deep in the Néel phase) | Wang, Beach & Sandvik 2006 |
| order–disorder transition, first QMC | g_c ≈ 2.51 | Sandvik & Scalapino 1994 |
| quantum-critical scaling | QMC + field theory | Sandvik, Chubukov & Sachdev 1995 |
| series expansions | energies and gaps on both sides of g_c | Zheng 1997 |
| **dynamical structure factors at g = 1 and g = 2** | QMC + MaxEnt, bond-operator and spin-wave theory, both k_z channels (their Figs. at g = 1 are the direct comparison) | Lohöfer et al. 2015 |

## Our references

Ground-state energies from our SSE QMC (`NQS/bilayer_analysis/sse_bilayer.jl`, not literature), Pauli E/N:
4×4 −3.222806(32), 8×8 −3.1545192, 10×10 −3.1499052, 12×12 −3.1481056; 6×6 on the cluster.

## Our status

4×4: C4v-projected RBM α = 8, λ = 4 — real state +0.052 % vs our SSE, ⟨S²⟩ 0.013; complex state at the SSE energy,
⟨S²⟩ ≈ 0. 6×6–12×12 training and 1e-6 + w8 dynamics submitted.
