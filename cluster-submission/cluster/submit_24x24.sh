#!/bin/bash
#
# 24×24 square Heisenberg (N = 576): PP-NQS train -> fused (xtx, ztz) -> post.
# Same size as the largest NQS dynamical structure factor reported (Mendes-Santos, Schmitt, Heyl, PRL 131, 046501 (2023),
# 2D Ising) and 2.25× the largest NQS Heisenberg dynamics (N = 256).
#
# Measured locally (Pauli propagation, cutoff 1e-6 + weight 6): X_c(t) on 24×24 has the same number of strings and
# flip groups as on 10×10 (light cone): t = 0.15 -> 404k strings, 12.7k groups (10×10: 417k, 13.2k). Each string is stored
# in 1024-bit words, so propagation is ~20× slower per step than 10×10 and ~2 KB/string: ~30 GB at t = 0.4 (13M strings).
# Contraction and training scale ∝ N² (33× the 10×10 cost):
#   training  ≈ 25–40 h on 64 cores (2400 iterations; restartable from the .ckpt if it hits the time limit)
#   fused     8 tasks per channel × 10k samples (80k total), each ≈ 25–35 h on 64 cores:
#             propagation to t = 0.4 ≈ 10–15 h (measured 286 s for the t = 0.2 step, ×3.3 per step) + contraction ≈ 10–20 h
#
#   export ACCOUNT=<slurm_account> PART=<partition> BASE_DIR=$HOME/PP-NQS
#   DRY_RUN_SUBMIT=1 ./submit_24x24.sh        # inspect first
#   ./submit_24x24.sh
#   (if training stops at the time limit: rerun ./submit_24x24.sh; it resumes from the checkpoint)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
SIZES=24 ALPHA="${ALPHA:-4}" N_SAMPLES="${N_SAMPLES:-10000}" SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-8}" \
    exec ./submit_pp_nqs_fused.sh
