# Appendix plan: comparisons and NQS convergence (agreed 2026-11-16)

## A. Cost/accuracy comparisons (8×8 square Heisenberg, periodic; cluster packages)
- `cluster_dmrg_8x8/`: DMRG (ITensors) D = 200, 400, 800, 1200, 1600, 2000 × 6 sweeps (time, E vs Sandvik 1997), then
  perfect sampling of the MPS + contraction with the same W(t): cost per sample, O(N D²) per flip group.
  Validated on 4×4 (C^xx, C^zz vs exact within 0.75–0.81σ). Status: package ready, to submit.
- `cluster_tdvp_8x8/`: NQS ground state + TDVP (NetKet TDVP and TDVPSchmitt), C^zz_j(t) to t = 0.30, time per step.
  Validated on 4×4: exact sums, C(t) error 0.01 → 0.06 over t = 0.05–0.30; Monte Carlo estimator (2000 samples) mean
  error 0.013–0.049. Status: package ready, to submit.
- 4×4 side by side, J2 = 0 and 0.5 (local, running): exact dynamics | PP × exact state | PP-NQS; w8 at J2 = 0, w10 at J2 = 0.5 (frustrated models use w10, user 2026-11-16) | TDVP (exact sums).
  Frustration argument: PP has no sign problem (W only knows the Pauli Hamiltonian); TDVP must evolve the sign structure.
- NQS ground-state cost: training time of the production 8×8 square state (cluster log).

## B. NQS convergence (appendix section)
1. **V-score** V = N·var(E)/E² (VarBench, Wu et al. 2024) for every production state, from existing checks.
2. **Energy vs variance** along training, extrapolated to var = 0 (estimate of the exact energy for the 8×8 frustrated
   states); existing training logs.
3. **Bands vs state quality** (key piece): the same stored W(t) contracted with states of increasing quality
   (α = 2, 4, 8, 16, or training snapshots); lowest lines vs α must stop moving. Local: 6×6 square (W propagated locally,
   1e-6 + w8, t ≤ 0.30) and 4×4 J2 = 0.5 (exact bands as reference). Starts after the 4×4 TDVP/PP queue.
4. **Training curves**: E, ⟨S²⟩, var/N vs iteration, one state per system; existing logs.
