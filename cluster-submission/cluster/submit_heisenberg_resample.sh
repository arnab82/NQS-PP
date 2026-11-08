#!/bin/bash
#
# Square-lattice Heisenberg: rerun ONLY propagation + contraction (+ post) with fresh samples at every time step
# (RESAMPLE=1), reusing the trained RBMs in ../trained (no training). The earlier Heisenberg runs (4×4 – 16×16) reused the
# same samples at every time (RESAMPLE=0): the sampling error was then a smooth function of t, which rank ≥ 2 PSD-Prony can
# mistake for a pole.
#
# Truncations (composite, cutoff:max_weight): 1e-6 + weight ≤ 8, 1e-6 + weight ≤ 6, 1e-8 + weight ≤ 6; t ≤ 0.5.
# MAX_TERMS = 2.2e8 at 220 GB per task: a task that exceeds it stops cleanly and keeps the times it reached.
#
#   export ACCOUNT=<account> PART=general BASE_DIR=$HOME/PP-NQS-heisenberg-resample
#   DRY_RUN_SUBMIT=1 ./submit_heisenberg_resample.sh      # print the sbatch lines only
#   ./submit_heisenberg_resample.sh                       # sizes 8 10 12 16 × 3 truncations
#   SIZES="16" TRUNCS="1e-6:8" ./submit_heisenberg_resample.sh   # a subset
# Output: $BASE_DIR/<L>x<L>/results/{xtx,ztz,iso}_<L>x<L>_cut<c>_w<w>_a4_D4sym.csv (+ combined files and logs)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
T="$(cd ../trained && pwd)"
SIZES="${SIZES:-8 10 12 16}"
TRUNCS="${TRUNCS:-1e-6:8 1e-6:6 1e-8:6}"
export RESAMPLE=1 MAX_TERMS="${MAX_TERMS:-2.2e8}"
export RBM_FILE_8X8="$T/rbm_8x8_alpha4_sym.bin" RBM_FILE_10X10="$T/rbm_10x10_alpha4_sym.bin" \
       RBM_FILE_12X12="$T/rbm_12x12_alpha4_sym.bin" RBM_FILE_16X16="$T/rbm_16x16_alpha4_sym.bin"
for tr in $TRUNCS; do
    SIZES="$SIZES" STAGES="fused post" PAULI_CUTOFF="${tr%%:*}" WEIGHT_TRUNCATION="${tr##*:}" T_MAX="${T_MAX:-0.5}" \
        FUSED_CPUS="${FUSED_CPUS:-64}" FUSED_MEM="${FUSED_MEM:-220G}" FUSED_TIME="${FUSED_TIME:-96:00:00}" \
        ./submit_pp_nqs_fused.sh
done
