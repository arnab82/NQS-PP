# DMRG + sampled MPS + Pauli propagation, 8×8 square Heisenberg (appendix cost comparison with PP-NQS)

Periodic 8×8 torus, H = Σ(XX+YY+ZZ) on nearest-neighbour bonds, PP-MPS snake site order: the same lattice, site order
and Hamiltonian as the stored PP operators and the NQS. Reference energy: Sandvik 1997, E/N = −0.673487(4) (S·S).

What it measures
1. **Ground-state cost**: DMRG (ITensors/ITensorMPS, U(1)) at D = 200, 400, 800, 1200, 1600, 2000, 6 sweeps each:
   E/N vs Sandvik 1997, truncation error and wall time per stage (`dmrg_8x8.csv`). Compare with the NQS training
   time of the production state (`square-projected/square_8x8/c8l4/*.log.csv`).
2. **Contraction cost**: perfect sampling of the MPS (independent samples, no Markov chain) and the same local estimator
   as PP-NQS on the same operator files; every amplitude ratio costs O(N D²) (prefix/suffix vectors, one pass per flip
   group) instead of O(αN(|F| + n_j)) for the RBM.
   Validated on 4×4 against exact dynamics: C^xx, C^zz within 0.75–0.81σ (rms), 400 samples.

Steps on Big Red
```bash
./setup_env.sh                                   # once: ITensors, ITensorMPS into ./env
ACCOUNT=r01859 PART=general ./submit_dmrg.sh     # 3 chained 48 h jobs, resumable; DRY=1 to print first
cat /N/slate/$USER/PP-NQS/benchmarks/dmrg_8x8/dmrg_8x8.csv
# after mps_D2000.jls exists (or chain with AFTER=<last dmrg job id>):
ls /N/scratch/$USER/PP-NQS/square-projected/square_8x8/c8l4/dyn_cut1e-6_w8/W | head      # W_DIR and labels
ACCOUNT=r01859 PART=general MODE=timing ./submit_mps_contract.sh         # cost per sample at t = 0 … 0.30
# optional accuracy run (expensive): MODE=full ARRAY=1-4 NSAMPLES=64 STEPS="0 1 2 3" ./submit_mps_contract.sh
```
Copy back: `dmrg_8x8.csv`, `logs/dmrg_*.out`, `contract/*_timing.csv`, `contract/*_corr.csv`, `logs/mpspp_*.out`
(not the `mps_D*.jls` files).
