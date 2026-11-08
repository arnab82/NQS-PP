#!/bin/bash
#
# 8×8 Heisenberg campaign with a proper SINGLET ground state (replaces the runs on the spin-contaminated α = 4 RBM,
# 8×8 ⟨S²⟩ ≈ 0.5):
#   1. train   α = 8 RBM with the spin penalty λ⟨S²⟩ (submit_train_singlet.sh) + independent check (check_<L>x<L>.txt)
#   2. cutoff  1e-6 + weight ≤ 8 / 6 / 4 / no cap, t ≤ 0.4, 80k fresh samples per t   (submit_heis8_cutoff_sens.sh)
#   3. errors  16 standard + 8 slow-mixing chunks, 1e-6 + w6                            (submit_heis8_errors.sh)
# 2 and 3 wait for 1 (afterok). Read check_8x8_a<α>[_c].txt before trusting 2 and 3: accept ⟨S²⟩ < 0.05.
#
# 6×6 evidence for the choice of state (NQS/data/6x6_s2/RESULTS.md, same checks):
#   real α = 8, λ = 4 → 8:   E/N −2.71210, var/N 0.085, ⟨S²⟩ 0.024
#   complex α = 8, λ = 4:    E/N −2.71263, var/N 0.058, ⟨S²⟩ 0.018 (150 iterations; ~5× the cost per iteration)
#
#   export ACCOUNT=<account> PART=general            # BASE defaults to /N/slate/$USER/PP-NQS/heis8-singlet
#   DRY_RUN_SUBMIT=1 ./submit_heis8_singlet_campaign.sh       # print the sbatch lines only
#   ./submit_heis8_singlet_campaign.sh                        # real α = 8 (default)
#   COMPLEX=1 ./submit_heis8_singlet_campaign.sh              # complex α = 8 (800 iterations, 48 h training limit)
#   STEPS="train cutoff" ./submit_heis8_singlet_campaign.sh   # a subset (cutoff / errors alone need RBM=<trained .bin>)
# Output: $BASE/train/8x8/ (RBM, check_8x8.txt), $BASE/cutoff/8x8/results/, $BASE/errors/{std,mix}/8x8/results/
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
BASE="${BASE:-/N/slate/$USER/PP-NQS/heis8-singlet}"                 # results on Slate (Quartz)
COMPLEX="${COMPLEX:-0}"; ALPHA="${ALPHA:-8}"; STEPS="${STEPS:-train cutoff errors}"
ctag="$([ "$COMPLEX" = 1 ] && echo _c || true)"
export ACCOUNT="${ACCOUNT:-r01859}" PART="${PART:-general}" DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
RBM="${RBM:-$BASE/train/8x8/rbm_8x8_alpha${ALPHA}${ctag}_s2_sym.bin}"
has() { case " $STEPS " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
dep=""
if has train; then
    [ "$COMPLEX" = 1 ] && it_default=3000 && time_default=96:00:00 || { it_default=4000; time_default=48:00:00; }   # caps: plateau stop
    out=$(SIZES=8 ALPHA="$ALPHA" COMPLEX="$COMPLEX" BASE_DIR="$BASE/train" TRAIN_ITERS="${TRAIN_ITERS:-$it_default}" \
          TRAIN_TIME="${TRAIN_TIME:-$time_default}" ./submit_train_singlet.sh 2>&1 | tee /dev/stderr)
    tj=$(echo "$out" | sed -n 's/.*\[train\] -> \([^ ]*\).*/\1/p' | tail -1)
    cj=$(echo "$out" | sed -n 's/.*\[check\] -> \([^ ]*\).*/\1/p' | tail -1)
    [ -n "$cj" ] || { echo "could not read the check job id"; exit 1; }
    dep="afterok:$cj"; echo; echo "training $tj, check $cj -> later steps start only if the check ACCEPTS the state"
fi
if has cutoff; then
    echo; echo "######## cutoff study with $RBM"
    # complex contraction is ~2–4× slower per sample: same 80k samples as 8 tasks × 10k so each task fits its time limit
    # (memory per task is set by the Pauli sum, not the samples: w0 = 8 tasks × 360G; override SAMPLE_N_CHUNKS=4 N_SAMPLES=20000)
    [ "$COMPLEX" = 1 ] && export SAMPLE_N_CHUNKS="${SAMPLE_N_CHUNKS:-8}" N_SAMPLES="${N_SAMPLES:-10000}"
    # samples per channel: 320k for w8 / w6 / w4 (32 × 10k), 160k for no cap (16 × 10k; each no-cap task holds the full
    # Pauli sum, 360G) — on 6×6 rank-2 ω(X) needs ~240k for ±0.04 J. Override with CHUNKS_BY_W="8:n 6:n 4:n 0:n".
    export CHUNKS_BY_W="${CHUNKS_BY_W:-8:32 6:32 4:32 0:16}" N_SAMPLES="${N_SAMPLES:-10000}"
    EXTRA_DEP="$dep" RBM="$RBM" ALPHA="$ALPHA" COMPLEX="$COMPLEX" BASE_DIR="$BASE/cutoff" ./submit_heis8_cutoff_sens.sh
fi
if has errors; then
    echo; echo "######## sampling-error study with $RBM"
    EXTRA_DEP="$dep" RBM="$RBM" ALPHA="$ALPHA" COMPLEX="$COMPLEX" BASE_DIR="$BASE/errors" ./submit_heis8_errors.sh
fi
