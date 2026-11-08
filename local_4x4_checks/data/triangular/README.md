# 4×4 triangular Heisenberg: C6v-projected complex RBM vs exact (2026-11-08)

No sign prior (A = all false): the complex RBM learns the full sign structure. Cold start, λ = 4, 600 iterations,
2000 samples/iteration, all-pairs S² on every sample (`train_proj_a{4,8}_l4.log`).

Exact ground state (`exact_gs.txt`): E0/N = −2.1388787 (Pauli) = −0.5347197 (S·S); singlet; momentum Γ; A1 of C6v (|G| = 12).

Exact evaluation of the saved states (`exact_eval.txt`, full 2^16 vector):

| state | E/N (Pauli) | rel. err | var/N | ⟨S²⟩ | fidelity |
|---|---|---|---|---|---|
| α = 4 | −2.1367102 | +0.101 % | 0.062 | 4.0e-3 | 0.99842 |
| α = 8 | −2.1346171 | +0.199 % | 0.118 | 8.1e-3 | 0.99670 |
| plain α = 8, no projection (translation symmetry only) | −2.0738323 | +3.04 % | 0.771 | 6.5e-2 | 0.39417 |

The point-group projection is essential: without it, α = 8 stalls at +3 % with fidelity 0.39 after 1500
iterations (`train_plain_a8_l4.log`). (Projected α = 8 converges more slowly from a cold start; the best *sampled* energies, −2.1395 and −2.1379, are luck-biased low.)

Bands (`bands/compare_proj_exact_a4.csv`): exact ground state vs the α = 4 projected state, both evolved exactly to t = 1
(no sampling, no truncation), C_iso = (2C^xx + C^zz)/3, PSD-Prony, ω in J. Three symmetry classes of k on the 4×4 grid
(Γ has S = 0 for a singlet; K is not on the grid):

| k (class) | S(k,0) exact / proj | rank 1, t ≤ 1, exact / proj | rank 2 lower line, t ≤ 1, exact / proj [weight] |
|---|---|---|---|
| M = b1/2 (×3) | 1.757 / 1.773 | 0.951 / 0.948 | 0.923 / 0.917 [0.92] |
| (2b1 + b2)/4 (×6) | 1.405 / 1.397 | 1.046 / 1.048 | 1.043 / 1.044 [0.83] |
| b1/4 (×6) | 0.383 / 0.384 | 2.363 / 2.361 | 2.059 / 2.056 [0.56] |

All differences ≤ 0.013 J (t ≤ 0.5 as well); max |ΔC(k,t)|/|C(k,0)| ≤ 0.013. The window dependence of the exact fits
themselves (t ≤ 0.5 vs 1.0: up to 0.15 J) is larger than the state error.
