#!/bin/bash
#
# Square Heisenberg 8×8: measure C^yy(t) = ⟨Y_c(t) Y_j⟩ together with C^xx and C^zz, to test whether
# C_avg = (C^xx + C^yy + C^zz)/3 differs from C_iso = (2C^xx + C^zz)/3 (truncation can break C^yy = C^xx).
# Same settings as the original 8×8 run: trained RBM ../trained/rbm_8x8_alpha4_sym.bin, 1e-6 + weight ≤ 6, t ≤ 0.4,
# dt 0.05, 4 chunks × 20000 samples. The three channels use the same seeds and core counts, so chunk k of xtx, yty
# and ztz uses the same Monte Carlo samples: C^yy − C^xx is then measured almost free of sampling noise.
#
#   export ACCOUNT=<account> PART=general BASE_DIR=$HOME/PP-NQS-heis-yy8
#   DRY_RUN_SUBMIT=1 ./submit_heis_yy8.sh      # print the sbatch lines only
#   ./submit_heis_yy8.sh
#   RESAMPLE=1 ./submit_heis_yy8.sh            # optional: fresh samples at every time step
# Output: $BASE_DIR/8x8/results/ (copy back the whole folder):
#   nqs_corr_{xtx,yty,ztz}_8x8_cut1e-6_w6_a4_t1_s{1..4}.csv, {xtx,yty,ztz,iso}_8x8_cut1e-6_w6_a4_D4sym.csv
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
RBM="$(cd .. && pwd)/trained/rbm_8x8_alpha4_sym.bin"
[ -f "$RBM" ] || { echo "missing $RBM"; exit 1; }
export RESAMPLE="${RESAMPLE:-0}"
SIZES=8 STAGES="fused post" RBM_FILE_8X8="$RBM" OBSERVABLES="xtx yty ztz" PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=6 \
    T_MAX="${T_MAX:-0.4}" DT=0.05 N_SAMPLES="${N_SAMPLES:-20000}" SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-4}" PSD_TMAX=0.4 \
    FUSED_CPUS="${FUSED_CPUS:-32}" FUSED_MEM="${FUSED_MEM:-64G}" FUSED_TIME="${FUSED_TIME:-24:00:00}" ./submit_pp_nqs_fused.sh
