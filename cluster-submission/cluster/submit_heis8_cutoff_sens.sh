#!/bin/bash
#
# Square Heisenberg 8×8: truncation sensitivity at t = 0.4, with rank-2 PSD-Prony extension.
# Same trained RBM for every run (../trained/rbm_8x8_alpha4_sym.bin), fresh samples at every time (RESAMPLE=1),
# channels xtx + ztz (-> C_iso), t ≤ 0.4, dt 0.05, 4 chunks × 20000 samples. Only the truncation changes:
#   composite cutoff:max_weight   1e-6:8   1e-6:6   1e-6:4   1e-6:0 (1e-6 alone, no weight cap)
# Cluster runs only the fused stage (propagation + contraction). Post-processing (combine chunks, D4-symmetrise, C_iso,
# PSD-Prony rank 2 with t ≤ 0.4) is done locally: NQS/heisenberg_sizes/post_heis8_cutoff_sens.sh.
#
# Expected cost (8×8 log at 1e-6:6: 13M strings / 3.7 GB at t = 0.4; J1-J2 8×8 logs for w8 / w0):
#   w4, w6 small; w8 ~10^8 strings (tens of GB); w0 grows ~3× per step after t = 0.25 and is given 360 GB (480 GB fallback:
#   FUSED_MEM=480G TRUNCS=1e-6:0 ./submit_heis8_cutoff_sens.sh, resumes from the finished times). Every finished time is flushed to the CSV, so an OOM in the last step still keeps t ≤ 0.35.
#   MAX_TERMS is off (0) by default: t = 0.4 is the last step, so a clean stop would only throw it away.
#
#   export ACCOUNT=<account> PART=general BASE_DIR=$HOME/PP-NQS-heis8-cutsens
#   DRY_RUN_SUBMIT=1 ./submit_heis8_cutoff_sens.sh        # print the sbatch lines only
#   ./submit_heis8_cutoff_sens.sh                         # all four truncations
#   TRUNCS="1e-6:4 1e-6:0" ./submit_heis8_cutoff_sens.sh  # a subset
# Output: $BASE_DIR/8x8/results/ (copy back the whole folder):
#   nqs_corr_{xtx,ztz}_8x8_cut1e-6_w<w>_a4_t1_s{1..4}.csv, timing_*.csv
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
RBM="${RBM:-$(cd .. && pwd)/trained/rbm_8x8_alpha4_sym.bin}"          # RBM=<singlet .bin> ALPHA=8 [COMPLEX=1] to use another state
[ -f "$RBM" ] || [ -n "${EXTRA_DEP:-}" ] || { echo "missing $RBM"; exit 1; }
export ALPHA="${ALPHA:-4}" COMPLEX="${COMPLEX:-0}"
TRUNCS="${TRUNCS:-1e-6:8 1e-6:6 1e-6:4 1e-6:0}"
STAGES="${STAGES:-fused}"
export RESAMPLE="${RESAMPLE:-1}" MAX_TERMS="${MAX_TERMS:-0}"

# per-weight resources: cpus mem time (override with FUSED_CPUS / FUSED_MEM / FUSED_TIME)
res() {
    case "$1" in
        4|6) echo "32 64G  24:00:00" ;;
        8)   echo "64 128G 48:00:00" ;;
        0)   echo "64 360G 96:00:00" ;;          # not enough -> FUSED_MEM=480G TRUNCS=1e-6:0 ./submit_heis8_cutoff_sens.sh
        *)   echo "64 360G 96:00:00" ;;
    esac
}
# CHUNKS_BY_W="w:n ..." sets the number of chunks per weight cap (e.g. "8:32 6:32 4:32 0:16"); others use SAMPLE_N_CHUNKS
nchunks() { local w=$1 x; for x in ${CHUNKS_BY_W:-}; do [ "${x%%:*}" = "$w" ] && { echo "${x##*:}"; return; }; done; echo "${SAMPLE_N_CHUNKS:-4}"; }
for tr in $TRUNCS; do
    w="${tr##*:}"; read -r C M TT <<< "$(res "$w")"
    echo; echo "==== truncation $tr (cutoff ${tr%%:*}, weight ≤ $w; 0 = no cap)"
    SIZES=8 STAGES="$STAGES" RBM_FILE_8X8="$RBM" OBSERVABLES="${OBSERVABLES:-xtx ztz}" \
        PAULI_CUTOFF="${tr%%:*}" WEIGHT_TRUNCATION="$w" T_MAX="${T_MAX:-0.4}" DT="${DT:-0.05}" \
        N_SAMPLES="${N_SAMPLES:-20000}" SAMPLE_N_CHUNKS="$(nchunks "${tr##*:}")" \
        FUSED_CPUS="${FUSED_CPUS:-$C}" FUSED_MEM="${FUSED_MEM:-$M}" FUSED_TIME="${FUSED_TIME:-$TT}" \
        ./submit_pp_nqs_fused.sh
done
