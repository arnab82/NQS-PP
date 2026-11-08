#!/bin/bash
#
# Square Heisenberg 8×8: measure the sampling error properly, from many independent repeats.
# With n independent chunks the error estimate is itself uncertain by ≈ 1/√(2(n−1)): 41 % for n = 4, 18 % for n = 16.
#
#   set "std"   : N_CHUNKS (16) independent chunks × 20000 samples, standard Metropolis (NBURN 100, THIN 2), seeds 1 + 1000 k
#   set "mix"   : MIX_CHUNKS (8) more chunks, 10× longer burn-in and 5× more thinning (NBURN 1000, THIN 10), other seeds
#                 -> if the sampler mixes well, "mix" and "std" agree within their errors; a difference = sampler bias
#                    (the one sampling error the chunk scatter cannot see). MIX_CHUNKS=0 skips it.
# Everything else = the run analysed so far: real α = 4 RBM (../trained/rbm_8x8_alpha4_sym.bin), 1e-6 + weight ≤ 6,
# t ≤ 0.4, dt 0.05, channels xtx + ztz, but fresh samples at every time (RESAMPLE=1).
#
#   export ACCOUNT=<account> PART=general BASE_DIR=$HOME/PP-NQS-heis8-errors
#   DRY_RUN_SUBMIT=1 ./submit_heis8_errors.sh     # print the sbatch lines only
#   ./submit_heis8_errors.sh
# Output (copy back the whole $BASE_DIR): std/8x8/results/nqs_corr_{xtx,ztz}_8x8_cut1e-6_w6_a4_t1_s{1..16}.csv,
#                                          mix/8x8/results/... _s{1..8}.csv  (+ timing files and logs)
# Post locally: NQS/heisenberg_sizes/errors/chunk_errors.sh <copied BASE_DIR>
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
RBM="${RBM:-$(cd .. && pwd)/trained/rbm_8x8_alpha4_sym.bin}"          # RBM=<singlet .bin> ALPHA=8 [COMPLEX=1] to use another state
[ -f "$RBM" ] || [ -n "${EXTRA_DEP:-}" ] || { echo "missing $RBM"; exit 1; }
export ALPHA="${ALPHA:-4}" COMPLEX="${COMPLEX:-0}"
BASE_DIR="${BASE_DIR:-${SCRATCH:-$HOME}/PP-NQS-heis8-errors}"
N_CHUNKS="${N_CHUNKS:-16}"; MIX_CHUNKS="${MIX_CHUNKS:-8}"
export RESAMPLE="${RESAMPLE:-1}" MAX_TERMS=0

run_set() {   # name chunks seed nburn thin
    echo; echo "==== set $1: $2 chunks × ${N_SAMPLES:-20000} samples, SEED=$3, NBURN=$4, THIN=$5"
    SEED="$3" NBURN="$4" THIN="$5" \
    SIZES=8 STAGES=fused BASE_DIR="$BASE_DIR/$1" RBM_FILE_8X8="$RBM" OBSERVABLES="${OBSERVABLES:-xtx ztz}" \
        PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION=6 T_MAX="${T_MAX:-0.4}" DT=0.05 \
        N_SAMPLES="${N_SAMPLES:-20000}" SAMPLE_N_CHUNKS="$2" \
        FUSED_CPUS="${FUSED_CPUS:-32}" FUSED_MEM="${FUSED_MEM:-64G}" FUSED_TIME="${FUSED_TIME:-24:00:00}" \
        ./submit_pp_nqs_fused.sh
}
export SEED NBURN THIN                       # read by pp_nqs_fused.jl through sbatch --export=ALL
SETS="${SETS:-std mix}"                      # SETS=mix (or std) submits only that set (e.g. ARRAY=6-8 to resubmit tasks)
case " $SETS " in *" std "*) run_set std "$N_CHUNKS" 1 100 2 ;; esac
case " $SETS " in *" mix "*) [ "$MIX_CHUNKS" -gt 0 ] && run_set mix "$MIX_CHUNKS" 500001 1000 10 ;; esac
exit 0
