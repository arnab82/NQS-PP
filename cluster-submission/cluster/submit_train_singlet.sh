#!/bin/bash
#
# Square Heisenberg L×L: train SINGLET ground states (new criteria) — symmetric RBM α = 8 with the spin penalty
# ⟨H⟩ + λ⟨S²_tot⟩, then an independent acceptance check (check_rbm_state.jl: fresh samples, E/N, var/N, V-score, ⟨S²⟩).
#
# Why: the α = 4 RBMs used so far are not singlets (8×8: ⟨S²⟩ = 0.49 ± 0.02, from both C^xx(Γ,0) and a direct estimator)
# although E/N is 0.2 % above QMC. At α = 4 the penalty can only buy S² with energy (8×8, λ = 1 / 4: S² 0.30 / 0.20,
# E up 0.03 / 0.09 %, var doubled). At α = 8 it does not have to: 6×6, λ = 4, iteration 200: E/N −2.7133 (exact −2.71549),
# var/N 0.091, ⟨S²⟩ 0.03 — already below the old α = 4 network (−2.7099, 0.106).
#
# Per size (override any with the env var in brackets):
#   L    ITERS  samples  S2_SUBSET  cpus  mem   time      old α = 4 E/N (Pauli) = E_PREV for the check
#   8    1500   4000     0 (all)    32    64G   24:00:00  −2.68859
#   10   2000   4000     1000       48    96G   48:00:00  −2.68151
#   12   2000   4000     500        48    128G  72:00:00  −2.67849
#   14   2400   4000     300        64    160G  96:00:00  —
#   16   2400   4000     250        64    220G  96:00:00  — (resubmit to resume from the checkpoint; STOP_AT for staged runs)
# samples double after 60 % of ITERS (train_rbm.jl schedule). S2_SUBSET = samples per iteration on which the exact all-pairs S²
# is computed (penalty force reweighted, unbiased); 0 = all samples.
#
#   export ACCOUNT=<account> PART=general            # BASE_DIR defaults to /N/slate/$USER/PP-NQS/singlet
#   DRY_RUN_SUBMIT=1 ./submit_train_singlet.sh            # print the sbatch lines only
#   ./submit_train_singlet.sh                             # sizes 8 10 12 16
#   SIZES="8 10" COMPLEX=1 ./submit_train_singlet.sh      # complex RBM (≈ 5× the cost per iteration: raise TRAIN_TIME)
#   SIZES=16 STOP_AT=600 ./submit_train_singlet.sh        # staged: stop at 600 of 2400, check, resubmit with a larger STOP_AT
# Output: $BASE_DIR/<L>x<L>/rbm_<L>x<L>_alpha<α>[_c]_s2_sym.bin (+ .sym .meta .ckpt .log.csv with S2 column),
#         logs/train_<id>.out, check_<L>x<L>_a<α>[_c].txt (ACCEPTED / REJECTED)
# Then contract with the accepted RBM: RBM_FILE_<L>X<L>=<that .bin> ALPHA=<α> STAGES="fused post" ./submit_pp_nqs_fused.sh
set -euo pipefail
NQS_CLUSTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export NQS_CLUSTER_DIR
ACCOUNT="${ACCOUNT:-r01859}"; PART="${PART:-general}"
JULIAENV="${JULIAENV:-$(cd "$NQS_CLUSTER_DIR/../env" && pwd)}"; export JULIAENV
BASE_DIR="${BASE_DIR:-/N/slate/$USER/PP-NQS/singlet}"                 # results on Slate (Quartz)
SIZES="${SIZES:-8 10 12 16}"; ALPHA="${ALPHA:-8}"; COMPLEX="${COMPLEX:-0}"; S2_LAMBDA="${S2_LAMBDA:-4}"
# train as low as it goes: η steps down on each 50-iteration plateau of E / var / S², stop at a plateau on the last step
export PLATEAU_PATIENCE="${PLATEAU_PATIENCE:-50}" PLATEAU_WINDOW="${PLATEAU_WINDOW:-20}"
DRY_RUN_SUBMIT="${DRY_RUN_SUBMIT:-0}"
ctag="$([ "$COMPLEX" = 1 ] && echo _c || true)"
if julia +1.11 --version >/dev/null 2>&1; then JL="julia +1.11"; else JL="julia"; fi
defaults() {   # iters subset cpus mem time eprev
    case "$1" in
        8)  echo "4000 0    32 64G  48:00:00 -2.68859" ;;     # ITERS = cap (plateau stop)
        10) echo "4000 1000 48 96G  72:00:00 -2.68151" ;;
        12) echo "4000 500  48 128G 96:00:00 -2.67849" ;;
        14) echo "2400 300  64 160G 96:00:00 nan" ;;
        16) echo "2400 250  64 220G 96:00:00 nan" ;;
        *)  echo "2000 500  48 128G 72:00:00 nan" ;;
    esac
}
submit() { echo "+ $*" >&2; if [ "$DRY_RUN_SUBMIT" = 1 ]; then echo "DRY_RUN_JOBID"; else "$@" | tail -n 1; fi; }
echo "singlet training: sizes [$SIZES], α = $ALPHA, complex = $COMPLEX, λ = $S2_LAMBDA, output $BASE_DIR"
for L in $SIZES; do
    read -r IT SUB CPU MEM TIME EPREV <<< "$(defaults "$L")"
    IT="${TRAIN_ITERS:-$IT}"; SUB="${S2_SUBSET:-$SUB}"; CPU="${TRAIN_CPUS:-$CPU}"; MEM="${TRAIN_MEM:-$MEM}"; TIME="${TRAIN_TIME:-$TIME}"
    D="$BASE_DIR/${L}x${L}"; [ "$DRY_RUN_SUBMIT" = 1 ] || mkdir -p "$D/logs"
    RBM="$D/rbm_${L}x${L}_alpha${ALPHA}${ctag}_s2_sym.bin"
    echo; echo "---- ${L}x${L}: $IT iters, S2_SUBSET=$SUB, $CPU cpus $MEM $TIME -> $RBM"
    j=$(export NX="$L" NY="$L" ALPHA="$ALPHA" SYMMETRIC=1 COMPLEX="$COMPLEX" ITERS="$IT" STOP_AT="${STOP_AT:-$IT}" \
               N_SAMPLES="${TRAIN_SAMPLES:-4000}" S2_LAMBDA="$S2_LAMBDA" S2_SUBSET="$SUB" OUTDIR="$D" RBM_FILE="$RBM" RESUME=1 \
               MAX_REVERTS="$([ "$L" -ge 16 ] && echo 100 || echo 20)"; \
        submit sbatch --parsable -J "s2_train_$L" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPU" --mem="$MEM" -t "$TIME" \
               --export=ALL -o "$D/logs/train_%j.out" "$NQS_CLUSTER_DIR/run_train_rbm.sh")
    S2N=$([ "$L" -le 8 ] && echo 20000 || { [ "$L" -le 12 ] && echo 4000 || echo 1000; })
    chk="export PATH=\$HOME/.juliaup/bin:\$PATH; NX=$L ALPHA=$ALPHA COMPLEX=$COMPLEX RBM_FILE=$RBM N_SAMPLES=20000 S2_SAMPLES=$S2N"
    [ "$EPREV" != nan ] && chk+=" E_PREV=$EPREV"
    chk+=" OUT=$D/check_${L}x${L}_a${ALPHA}${ctag}.txt $JL --project=$JULIAENV -t $CPU $NQS_CLUSTER_DIR/check_rbm_state.jl"
    c=$(submit sbatch --parsable --dependency=afterok:"$j" -J "s2_check_$L" -A "$ACCOUNT" -p "$PART" -N1 -n1 -c"$CPU" --mem=32G \
               -t 12:00:00 -o "$D/logs/check_%j.out" --wrap="$chk")
    echo "[train] -> $j   [check] -> $c"
done
