#!/bin/bash
#
# Square Heisenberg 8×8: sensitivity of C(k,t) / the X point to the RBM state. Train COMPLEX symmetric RBMs with
# α = 2, 4, 8, then contract each with the same PP trajectory (1e-6 + weight ≤ 6, t ≤ 0.4, dt 0.05).
# 80k samples per run: 4 chunks × 20000, fresh samples at every time (RESAMPLE=1), channels xtx + ztz (-> C_iso).
# Baseline: the existing REAL α = 4 RBM (../trained/rbm_8x8_alpha4_sym.bin, 600 iters, E/N = −0.67211 in S·S units
# vs QMC −0.67349) contracted at the same settings by submit_heis8_cutoff_sens.sh (truncation 1e-6:6).
#
# Each α: train -> fused (2 arrays × 4 tasks, after train). Training scales with α (more parameters need more steps and
# samples): α = 2: 2000 iters / 4000 samples, α = 4: 3000 / 6000, α = 8: 5000 / 8000 (samples ×2 after 60 % of the run).
# Reference cost: 12×12 real α = 4, 1200 iters = 78 min on 32 threads, so these fit well inside the time limits.
# Convergence check before using an RBM: E/N(α = 8) ≤ E/N(α = 4) ≤ E/N(α = 2) (QMC 8×8: −0.67349 in S·S units).
# If α = 8 is not below α = 4: resubmit with more iterations (resumes from .ckpt, e.g. ALPHAS=8 TRAIN_ITERS=8000);
# the learning-rate schedule is then set by the new TRAIN_ITERS (warm restart).
# RBM files carry a _c tag (complex), so they never collide with the real RBMs:
#   $BASE_DIR/8x8/rbm_8x8_alpha<α>_c_sym.bin (+ .log.csv training log, .meta, .sym, .ckpt)
# Training resumes from .ckpt if resubmitted; an existing finished RBM is reused (FORCE_TRAIN=1 retrains).
#
#   export ACCOUNT=<account> PART=general BASE_DIR=$HOME/PP-NQS-heis8-rbmsens
#   DRY_RUN_SUBMIT=1 ./submit_heis8_rbm_sens.sh     # print the sbatch lines only
#   ./submit_heis8_rbm_sens.sh                      # α = 2 4 8
#   ALPHAS="8" ./submit_heis8_rbm_sens.sh           # a subset;  COMPLEX=0 ... for real RBMs (tag _r)
# Output (copy back the whole $BASE_DIR/8x8 folder):
#   results/nqs_corr_{xtx,ztz}_8x8_cut1e-6_w6_a<α>_t1_s{1..4}.csv, results/timing_*.csv, rbm_*  (logs/ for training)
# Post locally: ALPHAS="2 4 8" TRUNCS=1e-6:6 NQS/heisenberg_sizes/post_heis8_cutoff_sens.sh <copied 8x8/results>
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
ALPHAS="${ALPHAS:-2 4 8}"
export COMPLEX="${COMPLEX:-1}"
ctag="$([ "$COMPLEX" = 1 ] && echo c || echo r)"
BASE_DIR="${BASE_DIR:-${SCRATCH:-$HOME}/PP-NQS-heis8-rbmsens}"
export RESAMPLE="${RESAMPLE:-1}" MAX_TERMS="${MAX_TERMS:-0}"

# per-α training: iters samples cpus mem time (override with TRAIN_ITERS / TRAIN_SAMPLES / TRAIN_CPUS / TRAIN_MEM / TRAIN_TIME)
tres() {
    case "$1" in
        2) echo "2000 4000 16 32G 24:00:00" ;;
        4) echo "3000 6000 32 64G 48:00:00" ;;
        *) echo "5000 8000 32 64G 96:00:00" ;;
    esac
}
for a in $ALPHAS; do
    read -r TI TS TC TM TT <<< "$(tres "$a")"
    echo; echo "==== α = $a, COMPLEX=$COMPLEX"
    SIZES=8 STAGES="${STAGES:-train fused}" BASE_DIR="$BASE_DIR" ALPHA="$a" \
        RBM_FILE_8X8="$BASE_DIR/8x8/rbm_8x8_alpha${a}_${ctag}_sym.bin" \
        TRAIN_ITERS="${TRAIN_ITERS:-$TI}" TRAIN_SAMPLES="${TRAIN_SAMPLES:-$TS}" \
        TRAIN_CPUS="${TRAIN_CPUS:-$TC}" TRAIN_MEM="${TRAIN_MEM:-$TM}" TRAIN_TIME="${TRAIN_TIME:-$TT}" \
        OBSERVABLES="${OBSERVABLES:-xtx ztz}" PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=6 T_MAX="${T_MAX:-0.4}" DT="${DT:-0.05}" \
        N_SAMPLES="${N_SAMPLES:-20000}" SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-4}" \
        FUSED_CPUS="${FUSED_CPUS:-32}" FUSED_MEM="${FUSED_MEM:-64G}" FUSED_TIME="${FUSED_TIME:-24:00:00}" \
        ./submit_pp_nqs_fused.sh
done
