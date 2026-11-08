#!/bin/bash
#
# Square Heisenberg 12×12: validation runs for the zone-boundary point X = (π,0) (pole-plus-continuum analysis).
# The existing 12×12 runs (1e-6 + weight ≤ 6, same samples at every time) fail the stability checks: the fitted magnon
# drifts with the fit window, and correlated sampling noise makes the χ² of the fits meaningless. These runs change only
# the truncation and the sampling, with the SAME trained RBM (../trained/rbm_12x12_alpha4_sym.bin):
#   truncations (cutoff:max_weight): 1e-6:8  1e-6:6  1e-8:6  1e-6:0 (no weight cap), all to t = 0.5
#   RESAMPLE=1: fresh Monte Carlo samples at every time step -> independent errors in time (needed for weighted fits)
#   MAX_TERMS = 2.2e8 at 220 GB per task: a task that exceeds it stops cleanly and keeps the times it reached
#   (expected for 1e-6:0 and possibly 1e-6:8 before t = 0.5; the fits use whatever time range each run reaches).
#
#   export ACCOUNT=<account> PART=general BASE_DIR=$HOME/PP-NQS-heis-xpoint
#   DRY_RUN_SUBMIT=1 ./submit_heis_xpoint.sh     # print the sbatch lines only
#   ./submit_heis_xpoint.sh                      # all four truncations
#   TRUNCS="1e-6:8 1e-6:0" ./submit_heis_xpoint.sh   # a subset
# Output: $BASE_DIR/12x12/results/{xtx,ztz,iso}_12x12_cut<c>_w<w>_a4_D4sym.csv and the per-chunk files nqs_corr_*_s<k>.csv
# (copy back the whole results/ folder; the per-chunk files are needed for the chunk-to-chunk error).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
RBM="$(cd .. && pwd)/trained/rbm_12x12_alpha4_sym.bin"
[ -f "$RBM" ] || { echo "missing $RBM"; exit 1; }
TRUNCS="${TRUNCS:-1e-6:8 1e-6:6 1e-8:6 1e-6:0}"
export RESAMPLE="${RESAMPLE:-1}" MAX_TERMS="${MAX_TERMS:-2.2e8}"
for tr in $TRUNCS; do
    echo; echo "==== truncation $tr"
    SIZES=12 STAGES="fused post" RBM_FILE_12X12="$RBM" PAULI_CUTOFF="${tr%%:*}" WEIGHT_TRUNCATION="${tr##*:}" \
        T_MAX="${T_MAX:-0.5}" DT="${DT:-0.05}" N_SAMPLES="${N_SAMPLES:-20000}" SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-4}" \
        PSD_TMAX="${PSD_TMAX:-0.5}" FUSED_CPUS="${FUSED_CPUS:-64}" FUSED_MEM="${FUSED_MEM:-220G}" FUSED_TIME="${FUSED_TIME:-96:00:00}" \
        ./submit_pp_nqs_fused.sh
done
