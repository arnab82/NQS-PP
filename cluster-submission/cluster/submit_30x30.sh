#!/bin/bash
#
# 30×30 square Heisenberg (N = 900, the largest size the 1024-bit Pauli words allow is 32×32):
# PP-NQS train -> fused (xtx, ztz) -> post.
#
# Scaling from the measured 24×24 propagation probe and 10×10/12×12 runs (estimates, not measurements):
#   X_c(t) has the same ~13M strings at t = 0.4 as on 10×10 (light cone): ~30 GB, propagation ≈ 15–25 h per task
#   (1.6× the 24×24 Hamiltonian terms); contraction and training scale ∝ N² (81× the 10×10 cost):
#   training  3000 iterations, ≈ 60–80 h on 64 cores: it will likely need one resubmission (resumes from the .ckpt)
#   fused     8 tasks per channel × 10k samples (80k total), each ≈ 40–60 h on 64 cores
# Calibrate first: the timing_<obs>_*.csv of the 12×12 and 24×24 runs give contract_s per time step.
#
#   export ACCOUNT=<slurm_account> PART=<partition> BASE_DIR=$HOME/PP-NQS
#   DRY_RUN_SUBMIT=1 ./submit_30x30.sh        # inspect first
#   ./submit_30x30.sh
#   (if training stops at the time limit: rerun ./submit_30x30.sh; it resumes from the checkpoint)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
SIZES=30 ALPHA="${ALPHA:-4}" N_SAMPLES="${N_SAMPLES:-10000}" SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-8}" \
    exec ./submit_pp_nqs_fused.sh
