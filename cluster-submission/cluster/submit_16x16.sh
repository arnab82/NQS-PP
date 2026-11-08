#!/bin/bash
#
# 16×16 square Heisenberg (N = 256): PP-NQS train -> fused (xtx, ztz) -> post.
# Matches the largest NQS Heisenberg dynamics reported so far (Fabiani & Mentink, SciPost Phys. 7, 004 (2019), N = 256).
# Estimated cost (scaled ∝ N² from 10×10/12×12): training ≈ 6 h on 48 cores; each of the 2 × 4 fused tasks ≈ 4–8 h on 64 cores.
#
#   export ACCOUNT=<slurm_account> PART=<partition> BASE_DIR=$HOME/PP-NQS
#   DRY_RUN_SUBMIT=1 ./submit_16x16.sh        # inspect first
#   ./submit_16x16.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
SIZES=16 ALPHA="${ALPHA:-4}" N_SAMPLES="${N_SAMPLES:-20000}" SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-4}" \
    exec ./submit_pp_nqs_fused.sh
