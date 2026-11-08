#!/bin/bash
# Bilayer 6x6, 8x8, and 10x10: check supplied spin-pure RBM checkpoints,
# then run PP-NQS at coefficient cutoff 1e-6 and maximum Pauli weight 8.
#
# Required:
#   export RBM_FILE_6X6=/path/rbm_6x6.bin
#   export RBM_FILE_8X8=/path/rbm_8x8.bin
#   export RBM_FILE_10X10=/path/rbm_10x10.bin
# Preview: ALPHA=8 COMPLEX=1 DRY_RUN_SUBMIT=1 ./submit_bilayer_singlet_w8.sh
# Submit:  ALPHA=8 COMPLEX=1 ./submit_bilayer_singlet_w8.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
SIZES="${SIZES:-6 8 10}"
export ALPHA="${ALPHA:-8}" COMPLEX="${COMPLEX:-1}" JPERP="${JPERP:-1.0}"
export TRUNCS="1e-6:8" STAGES="check fused post" RESAMPLE=1
export T_MAX="${T_MAX:-0.4}" DT="${DT:-0.05}"
export N_SAMPLES="${N_SAMPLES:-10000}" SAMPLE_N_CHUNKS="${N_CHUNKS:-24}"
export CHECK_SAMPLES="${CHECK_SAMPLES:-20000}" S2_SAMPLES="${S2_SAMPLES:-1000}" S2_MAX="${S2_MAX:-0.05}"
export MAX_TERMS="${MAX_TERMS:-3e8}"
export FUSED_CPUS="${FUSED_CPUS:-64}" FUSED_MEM="${FUSED_MEM:-360G}" FUSED_TIME="${FUSED_TIME:-96:00:00}"
export CHECK_CPUS="${CHECK_CPUS:-64}" CHECK_MEM="${CHECK_MEM:-128G}" CHECK_TIME="${CHECK_TIME:-12:00:00}"
export BASE_DIR="${BASE_DIR:-/N/slate/$USER/PP-NQS/bilayer-singlet-w8}"
for L in $SIZES; do
    var="RBM_FILE_${L}X${L}"
    [ -n "${!var:-}" ] || { echo "Set $var to the accepted spin-pure checkpoint"; exit 2; }
    [ -f "${!var}" ] || { echo "$var does not exist: ${!var}"; exit 2; }
done
SIZES="$SIZES" ./submit_bilayer_fused.sh
