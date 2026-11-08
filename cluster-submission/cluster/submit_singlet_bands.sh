#!/bin/bash
#
# L×L square Heisenberg (10, 12, 16, …): better ground state + magnon bands with bootstrap errors, end to end on the cluster.
#   1. train   singlet RBM: α = 8, spin penalty λ⟨S²⟩, plateau-adaptive schedule      (submit_train_singlet.sh)
#   2. check   independent check, 20k fresh samples; the job FAILS if REJECTED (⟨S²⟩ ≥ 0.05 or E/N above the old α = 4)
#   3. bands   ONLY if the check accepts: PP-NQS contraction, 1e-6 + w6, t ≤ 0.4, N_CHUNKS (24) × N_SAMPLES (10k) fresh
#              samples per t, channels xtx + ztz  ->  post locally with NQS/heisenberg_sizes/s2_test/post_bands_L.sh
# 6×6 with this recipe: E/N 0.12 % above exact, ⟨S²⟩ 0.02, rank-2 ω(X) to ±0.013 J (bootstrap), Γ weight 0.1 % of X.
#
#   export ACCOUNT=r01859 PART=general                     # BASE defaults to /N/slate/$USER/PP-NQS/singlet-bands
#   DRY_RUN_SUBMIT=1 ./submit_singlet_bands.sh             # print the sbatch lines only
#   ./submit_singlet_bands.sh                              # sizes 10 12 16, real α = 8
#   SIZES="10 12" COMPLEX=1 ./submit_singlet_bands.sh      # complex α = 8 (lower variance on 6×6; ≈ 3–5× the cost)
#   STEPS=bands SIZES=12 RBM=<accepted .bin> ./submit_singlet_bands.sh   # contraction only, for an RBM already trained
# Output: $BASE/train/<L>x<L>/ (RBM, check_<L>x<L>_a8[_c].txt, logs)  and  $BASE/bands/<L>x<L>/results/ (chunk CSVs)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export ACCOUNT="${ACCOUNT:-r01859}" PART="${PART:-general}" DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
BASE="${BASE:-/N/slate/$USER/PP-NQS/singlet-bands}"
SIZES="${SIZES:-10 12 16}"; ALPHA="${ALPHA:-8}"; COMPLEX="${COMPLEX:-0}"; STEPS="${STEPS:-train bands}"
NCH="${N_CHUNKS:-24}"; NS="${N_SAMPLES:-10000}"
ctag="$([ "$COMPLEX" = 1 ] && echo _c || true)"
has() { case " $STEPS " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
# contraction resources per task (cpus mem time), for 10k samples, α = 8, w6, t ≤ 0.4; complex ≈ ×3–5 in time
res() { case "$1" in 8) echo "32 64G 24" ;; 10) echo "32 96G 36" ;; 12) echo "48 128G 48" ;; 14) echo "64 192G 72" ;; *) echo "64 220G 96" ;; esac; }
for L in $SIZES; do
    echo; echo "######## ${L}x${L}"
    rbm="${RBM:-$BASE/train/${L}x${L}/rbm_${L}x${L}_alpha${ALPHA}${ctag}_s2_sym.bin}"
    dep=""
    if has train; then
        out=$(SIZES=$L ALPHA=$ALPHA COMPLEX=$COMPLEX BASE_DIR="$BASE/train" ./submit_train_singlet.sh 2>&1 | tee /dev/stderr)
        cj=$(echo "$out" | sed -n 's/.*\[check\] -> \([^ ]*\).*/\1/p' | tail -1)
        [ -n "$cj" ] || { echo "could not read the check job id"; exit 1; }
        dep="afterok:$cj"; echo "-> bands for ${L}x${L} wait for check $cj (run only if ACCEPTED)"
    fi
    if has bands; then
        read -r C M H <<< "$(res "$L")"
        [ "$COMPLEX" = 1 ] && H=$(( H * 4 > 96 ? 96 : H * 4 ))
        export "RBM_FILE_${L}X${L}=$rbm"
        EXTRA_DEP="$dep" SIZES=$L STAGES=fused BASE_DIR="$BASE/bands" ALPHA=$ALPHA COMPLEX=$COMPLEX \
            OBSERVABLES="xtx ztz" PAULI_CUTOFF=1e-6 WEIGHT_TRUNCATION="${W:-6}" T_MAX="${T_MAX:-0.4}" DT=0.05 \
            N_SAMPLES="$NS" SAMPLE_N_CHUNKS="$NCH" RESAMPLE=1 MAX_TERMS=0 \
            FUSED_CPUS="${FUSED_CPUS:-$C}" FUSED_MEM="${FUSED_MEM:-$M}" FUSED_TIME="${FUSED_TIME:-$H:00:00}" \
            ./submit_pp_nqs_fused.sh
    fi
done
